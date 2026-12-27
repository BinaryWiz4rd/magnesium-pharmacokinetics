"""Real-browser smoke test: start the app, click through every menu entry.

``AppTest`` runs the script without a browser, so it cannot see broken Plotly rendering,
JavaScript errors, bad CSS or a menu that does not navigate.  This test can.

Run it with ``python -m pytest -m browser``.  It needs Playwright and a browser:

    python -m pip install playwright && python -m playwright install chromium

Without them the test is skipped, unless ``REQUIRE_BROWSER=1`` is set (as in CI), in which
case a missing browser is a failure rather than a silent skip.
"""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

pytestmark = pytest.mark.browser

ROOT = Path(__file__).resolve().parents[2]
REQUIRE = os.environ.get("REQUIRE_BROWSER") == "1"
STARTUP_TIMEOUT_S = 60
PAGE_TIMEOUT_MS = 30_000

# Console messages that come from having no internet, not from the app.
_NOISE = ("ERR_NAME_NOT_RESOLVED", "ERR_INTERNET_DISCONNECTED", "metrics", "Failed to load resource")


def _skip_or_fail(reason: str) -> None:
    if REQUIRE:
        pytest.fail(reason)
    pytest.skip(reason)


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="module")
def app_url(browser):
    port = _free_port()
    proc = subprocess.Popen(
        [
            sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
            "--server.headless", "true", "--server.port", str(port),
            "--browser.gatherUsageStats", "false",
        ],
        cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
    )
    url = f"http://127.0.0.1:{port}"
    deadline = time.time() + STARTUP_TIMEOUT_S
    try:
        while time.time() < deadline:
            if proc.poll() is not None:
                pytest.fail(f"Streamlit exited early:\n{proc.stderr.read().decode(errors='replace')}")
            try:
                if urllib.request.urlopen(f"{url}/_stcore/health", timeout=1).status == 200:
                    break
            except OSError:
                time.sleep(0.5)
        else:
            pytest.fail("Streamlit did not become healthy in time")
        yield url
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()


@pytest.fixture(scope="module")
def browser():
    """Launch Chromium first, so a machine without one skips before any server is started."""
    if not REQUIRE:
        pytest.importorskip("playwright.sync_api", reason="playwright is not installed")
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        try:
            instance = p.chromium.launch()
        except Exception as exc:  # browser binary not installed
            _skip_or_fail(f"Chromium is not available: {exc}")
        yield instance
        instance.close()


@pytest.fixture(scope="module")
def browser_page(browser, app_url):
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.set_default_timeout(PAGE_TIMEOUT_MS)
    page.problems = []
    page.on("pageerror", lambda e: page.problems.append(f"uncaught error: {e}"))
    page.on(
        "console",
        lambda m: page.problems.append(f"console error: {m.text}")
        if m.type == "error" and not any(n in m.text for n in _NOISE) else None,
    )
    page.goto(app_url)
    page.wait_for_selector("h1.page-title")
    yield page
    page.close()


def _pages():
    from mg_pk_model.interfaces.web.navigation import PAGES
    return PAGES


def _heading(page) -> str:
    return page.locator("h1.page-title").first.inner_text()


def _go(page, key: str) -> None:
    """Click a menu entry (client-side navigation, like a user) and wait for the new page."""
    previous = _heading(page)
    href = "/" if key == "home" else f"/{key}"
    page.locator('[data-testid="stSidebarNav"]').locator(f'a[href$="{href}"]').first.click()
    page.wait_for_function(
        "prev => { const h = document.querySelector('h1.page-title'); return h && h.innerText !== prev; }", arg=previous
    )
    page.wait_for_selector('[data-testid="stSpinner"]', state="detached")


def _slider(page, label: str):
    return page.locator(f'input[type="range"][aria-label="{label}"]').first


def test_every_menu_entry_navigates_and_renders(browser_page):
    page = browser_page
    specs = _pages()
    assert page.locator('[data-testid="stSidebarNav"] a').count() == len(specs)

    for spec in reversed(specs):                      # reversed: the first click always changes the page
        _go(page, spec.key)
        assert page.url.rstrip("/").endswith("" if spec.key == "home" else f"/{spec.key}"), spec.key
        assert page.locator('[data-testid="stException"]').count() == 0, f"{spec.key}: Streamlit showed an exception"
        assert spec.section.title.upper() in page.locator(".pill").first.inner_text().upper()
        if spec.key != "home":
            page.wait_for_selector(".js-plotly-plot .main-svg")              # Plotly actually drew something
            assert page.locator(".js-plotly-plot .scatterlayer path.js-line").count() > 0, spec.key

    assert page.problems == []


def test_home_links_open_the_target_pages(browser_page):
    page = browser_page
    _go(page, "monte-carlo")
    _go(page, "home")
    page.get_by_role("link", name="Dose planner").last.click()
    page.wait_for_selector("h1.page-title:has-text('Dose planner')")
    assert page.locator('[data-testid="stException"]').count() == 0

def _wait_until_idle(page) -> None:
    """wait until Streamlit has finished processing every queued interaction"""
    page.wait_for_timeout(1000)                                              # let the last rerun start
    page.wait_for_selector('[data-testid="stStatusWidget"]', state="detached")
    page.wait_for_timeout(500)                                               # and confirm no new one began
    page.wait_for_selector('[data-testid="stStatusWidget"]', state="detached")

def test_sidebar_value_survives_leaving_and_returning(browser_page):
    page = browser_page
    _go(page, "one-compartment")
    weight = _slider(page, "Body weight (kg)")
    weight.focus()
    for _ in range(10):
        weight.press("ArrowRight")                                           # 70 -> 80 kg
        page.wait_for_timeout(100)                                           # a human is not instant either
    _wait_until_idle(page)
    assert weight.input_value() == "80"
    _go(page, "monte-carlo")
    _go(page, "one-compartment")
    assert _slider(page, "Body weight (kg)").input_value() == "80"


def test_monte_carlo_run_button_draws_a_population_chart(browser_page):
    page = browser_page
    _go(page, "monte-carlo")
    page.get_by_role("button", name="Run simulation").click()
    page.wait_for_selector('[data-testid="stSpinner"]', state="detached")
    page.wait_for_selector(".js-plotly-plot .main-svg")
    assert page.locator('[data-testid="stException"]').count() == 0
    assert page.problems == []
