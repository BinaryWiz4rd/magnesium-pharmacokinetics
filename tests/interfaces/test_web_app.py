"""Dashboard pages.  Streamlit's AppTest cannot switch between callable pages, so each
page is run on its own through the same ``render`` function the menu uses."""

from pathlib import Path

import pytest

pytest.importorskip("streamlit")
pytest.importorskip("matplotlib")
pytest.importorskip("plotly")

from streamlit.testing.v1 import AppTest

from mg_pk_model.domain.routes import RouteKind
from mg_pk_model.interfaces.web.navigation import PAGES
from mg_pk_model.interfaces.web.pages.monte_carlo import _ROUTES

MAIN = Path(__file__).resolve().parents[2] / "streamlit_app.py"
CHART_PAGES = [p.key for p in PAGES if p.key != "home"]


def page(key):
    code = (
        "from mg_pk_model.interfaces.web.styles import inject_theme\n"
        "from mg_pk_model.interfaces.web.navigation import PAGES\n"
        "inject_theme()\n"
        f"next(p for p in PAGES if p.key == {key!r}).render()\n"
    )
    return AppTest.from_string(code, default_timeout=90).run()


def _slider(app, label):
    return [s for s in app.slider if s.label == label][0]


def _select(app, label):
    return [s for s in app.selectbox if s.label == label][0]


def test_main_app_starts_on_home_with_the_grouped_menu():
    app = AppTest.from_file(str(MAIN), default_timeout=60).run()
    assert not app.exception
    text = " ".join(m.value for m in app.markdown)
    assert "What is magnesium?" in text and "What is this project for?" in text


def test_menu_has_one_section_per_world_and_unique_urls():
    sections = [p.section.title for p in PAGES]
    assert sections[0] == "Start here"
    assert {"Healthy adult", "Kidney disease", "Population"} <= set(sections)
    assert len({p.key for p in PAGES}) == len(PAGES)


def test_home_explains_magnesium_and_the_project_and_links_every_page():
    app = page("home")
    assert not app.exception
    text = " ".join(m.value for m in app.markdown)
    for phrase in ("What is magnesium?", "What is this project for?", "Where to go", "Assumptions and limits"):
        assert phrase in text or any(phrase in e.label for e in app.expander)
    for spec in PAGES[1:]:
        assert spec.title in text


@pytest.mark.parametrize("key", CHART_PAGES)
def test_every_page_renders_and_shows_a_section_label_and_a_chart(key):
    app = page(key)
    assert not app.exception
    assert len(app.get("plotly_chart")) >= 1
    spec = next(p for p in PAGES if p.key == key)
    assert any(spec.section.title in m.value and "page-title" in m.value for m in app.markdown)


@pytest.mark.parametrize("key", ["one-compartment", "two-compartment", "renal-wasting"])
def test_comparison_pages_show_a_table_and_a_reading_note(key):
    app = page(key)
    assert len(app.table) == 1
    assert any("Reading this result" in m.value for m in app.markdown)


def test_sidebar_change_updates_results_and_reset_restores_defaults():
    app = page("one-compartment")
    default_peak = app.table[0].value.iloc[0, 0]
    app.sidebar.expander[2].slider[0].set_value(1000.0).run()      # IV dosing -> dose
    assert app.table[0].value.iloc[0, 0] != default_peak
    [b for b in app.button if b.label == "Reset to defaults"][0].click().run()
    assert _slider(app, "Dose, elemental Mg (mg)").value == 500.0
    assert app.table[0].value.iloc[0, 0] == default_peak
    assert not app.exception


def test_kidney_function_slider_changes_results_and_shows_a_banner():
    app = page("one-compartment")
    assert not app.info
    default_auc = app.table[0].value.iloc[0, 2]
    _slider(app, "eGFR (mL/min/1.73 m\u00b2)").set_value(30.0).run()
    assert app.table[0].value.iloc[0, 2] != default_auc
    assert any("Kidney function applied" in i.value for i in app.info)


def test_healthy_pages_never_mention_disease_controls():
    for key in ("one-compartment", "two-compartment", "repeated-dosing", "dose-planner", "monte-carlo"):
        labels = [w.label for w in page(key).selectbox]
        assert "Condition" not in labels, key


def test_disease_pages_have_their_own_condition_and_no_healthy_sidebar():
    for key in ("renal-wasting", "disease-dosing"):
        app = page(key)
        assert not any(b.label == "Reset to defaults" for b in app.button), key
    assert [s.label for s in page("disease-dosing").selectbox][0] == "Condition"


@pytest.mark.parametrize("route", list(RouteKind), ids=lambda r: r.value)
def test_every_renal_route_runs(route):
    app = page("renal-wasting")
    _select(app, "Administration route").set_value(route).run()
    assert not app.exception and len(app.table) == 1


@pytest.mark.parametrize("route", list(RouteKind), ids=lambda r: r.value)
def test_repeated_dosing_runs_for_every_route(route):
    app = page("repeated-dosing")
    _select(app, "Route of administration").set_value(route).run()
    assert not app.exception and len(app.metric) >= 8


def test_dose_planner_both_goals_and_every_route_run():
    app = page("dose-planner")
    for route in RouteKind:
        _select(app, "Route of administration").set_value(route).run()
        assert not app.exception
    app.radio[0].set_value("Stay in the window between repeated doses").run()
    assert not app.exception
    assert any("dose exists" in m.value or "no single dose fits" in m.value for m in app.markdown)


def test_dose_planner_for_a_condition_explains_an_infeasible_target():
    app = page("disease-dosing")
    assert not app.exception
    assert any("Reading this result" in m.value for m in app.markdown)


@pytest.mark.parametrize("model_route", _ROUTES, ids=lambda mr: f"{mr[0].value}-{mr[1].value}")
def test_every_monte_carlo_route_runs(model_route):
    app = page("monte-carlo")
    _select(app, "Route / model").set_value(model_route).run()
    [b for b in app.button if b.label == "Run simulation"][0].click()
    app.run()
    assert not app.exception