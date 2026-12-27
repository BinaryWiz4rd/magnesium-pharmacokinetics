"""Regenerate the animated tour in docs/images/app/tour.gif from the running dashboard.

    python -m pip install playwright pillow && python -m playwright install chromium
    python scripts/make_preview.py

Starts the app on a free port, visits each page in a real browser, and stitches the
screenshots into a GIF for the README.
"""

from __future__ import annotations

import io
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "images" / "app" / "tour.gif"
TOUR = (("", 0), ("one-compartment", 0), ("repeated-dosing", 0), ("dose-planner", 330), ("renal-wasting", 0), ("monte-carlo", 0))   # (page, scroll px)
SIZE = (1280, 900)           # browser viewport
OUT_WIDTH = 960              # GIF width; height follows
FRAME_MS = 2600


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main() -> None:
    port = _free_port()
    server = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "streamlit_app.py", "--server.headless", "true",
         "--server.port", str(port), "--browser.gatherUsageStats", "false", "--client.toolbarMode", "minimal"],
        cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(120):
            try:
                if urllib.request.urlopen(f"{base}/_stcore/health", timeout=1).status == 200:
                    break
            except OSError:
                time.sleep(0.5)
        frames: list[Image.Image] = []
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": SIZE[0], "height": SIZE[1]})
            for path, scroll in TOUR:
                page.goto(f"{base}/{path}")
                page.wait_for_selector("h1.page-title")
                if path:
                    page.wait_for_selector(".js-plotly-plot .main-svg")
                if scroll:
                    page.evaluate("y => document.querySelector('[data-testid=\"stMain\"]').scrollTo(0, y)", scroll)
                page.wait_for_timeout(1200)                       # let animations and fonts settle
                image = Image.open(io.BytesIO(page.screenshot())).convert("RGB")
                height = round(image.height * OUT_WIDTH / image.width)
                frames.append(image.resize((OUT_WIDTH, height), Image.LANCZOS))
            browser.close()
        quantised = [f.quantize(colors=96, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for f in frames]
        OUT.parent.mkdir(parents=True, exist_ok=True)
        quantised[0].save(OUT, save_all=True, append_images=quantised[1:], duration=FRAME_MS, loop=0, optimize=True)
        print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1024:.0f} KB, {len(frames)} frames)")
    finally:
        server.terminate()
        server.wait(timeout=10)


if __name__ == "__main__":
    main()