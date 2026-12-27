"""The parts of the app and the colour each one owns.

Colour carries meaning, and each meaning has exactly one colour:

* the *section accent* says which world you are in (it colours the page label,
  callout rule and the chart series that stand for that world);
* *route colours* (``charts.ROUTE_COLORS``) say which route of administration a
  line is, and are used only where routes are being compared;
* grey is always the therapeutic window.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Section:
    key: str
    title: str
    accent: str       # Okabe-Ito hue, readable for colour-blind users
    blurb: str


START = Section("start", "Start here", "#1F1F1F", "What magnesium is and how to use this app.")
HEALTHY = Section(
    "healthy", "Healthy adult", "#0072B2",
    "One reference person with normal kidneys (adjustable). Compare routes and models, repeat doses, plan a dose.",
)
DISEASE = Section(
    "disease", "Kidney disease", "#D55E00",
    "Inherited kidney conditions that waste magnesium, with their own baselines and clearance.",
)
POPULATION = Section(
    "population", "Population", "#009E73",
    "Monte Carlo: many virtual healthy adults, to see how much people differ.",
)

SECTIONS = (START, HEALTHY, DISEASE, POPULATION)
