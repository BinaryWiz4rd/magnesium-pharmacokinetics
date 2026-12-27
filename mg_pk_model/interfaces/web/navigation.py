"""Pages and their menu.  This is the only place that knows the full list of pages."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import streamlit as st

from .pages import (
    disease_dosing,
    dose_planner,
    home,
    monte_carlo,
    one_compartment,
    renal_wasting,
    repeated_dosing,
    two_compartment,
)
from .sections import DISEASE, HEALTHY, POPULATION, START, Section


@dataclass(frozen=True)
class PageSpec:
    key: str              # also the URL path
    title: str
    icon: str
    section: Section
    render: Callable[[], None]


PAGES: tuple[PageSpec, ...] = (
    PageSpec("home", "Home", ":material/home:", START, home.render),
    PageSpec("one-compartment", "One compartment", ":material/water_drop:", HEALTHY, one_compartment.render),
    PageSpec("two-compartment", "Two compartment", ":material/bubble_chart:", HEALTHY, two_compartment.render),
    PageSpec("repeated-dosing", "Repeated dosing", ":material/repeat:", HEALTHY, repeated_dosing.render),
    PageSpec("dose-planner", "Dose planner", ":material/target:", HEALTHY, dose_planner.render),
    PageSpec("renal-wasting", "Compare conditions", ":material/compare_arrows:", DISEASE, renal_wasting.render),
    PageSpec("disease-dosing", "Repeated dosing and planner", ":material/medication:", DISEASE, disease_dosing.render),
    PageSpec("monte-carlo", "Monte Carlo", ":material/groups:", POPULATION, monte_carlo.render),
)


def build_navigation():
    """Create the grouped sidebar menu and return the page to run."""
    streamlit_pages: dict[str, st.Page] = {}

    def make(spec: PageSpec) -> st.Page:
        if spec.key == "home":
            run = lambda: home.render(streamlit_pages)  # noqa: E731
        else:
            run = spec.render
        is_home = spec.key == "home"
        page = st.Page(run, title=spec.title, icon=spec.icon, url_path=None if is_home else spec.key, default=is_home)
        streamlit_pages[spec.key] = page
        return page

    menu: dict[str, list[st.Page]] = {}
    for spec in PAGES:
        menu.setdefault(spec.section.title, []).append(make(spec))
    return st.navigation(menu)
