"""Start page: what magnesium is, what this project is for, and where to go next."""

from __future__ import annotations

from typing import Mapping

import streamlit as st

from ....domain.reference_data import (
    BASELINE_MMOL_L,
    MAGNESIUM_CITRATE,
    MAGNESIUM_OXIDE,
    THERAPEUTIC_WINDOW as WINDOW,
)
from ..components import note, page_header
from ..sections import DISEASE, HEALTHY, POPULATION, START, Section

# (page key, one line on what it answers) per section, in the order shown on the cards.
_GUIDE: tuple[tuple[Section, tuple[tuple[str, str, str], ...]], ...] = (
    (HEALTHY, (
        ("one-compartment", "One compartment", "How do the four routes compare if the body is one pool?"),
        ("two-compartment", "Two compartment", "What changes once tissue distribution is modelled?"),
        ("repeated-dosing", "Repeated dosing", "What happens to the level if I keep dosing? Accumulation and steady state."),
        ("dose-planner", "Dose planner", "What dose keeps the level inside the window?"),
    )),
    (DISEASE, (
        ("renal-wasting", "Compare conditions", "How do inherited tubulopathies change the response to one dose?"),
        ("disease-dosing", "Repeated dosing and planner", "The same two tools, for a person with one of those conditions."),
    )),
    (POPULATION, (
        ("monte-carlo", "Monte Carlo", "How much do results differ between people?"),
    )),
)


def render(pages: Mapping[str, object] | None = None) -> None:
    page_header(
        START, "Magnesium PK simulator",
        "See how a magnesium dose changes the magnesium level in blood plasma over time, and how that depends on who "
        "takes it, how it is given and how well the kidneys work.",
    )

    st.markdown("### What is magnesium?")
    st.markdown(
        "Magnesium is an essential mineral. It helps hundreds of enzymes run, including those that make and use cellular energy, "
        "and it is needed for nerves to conduct, muscles to contract and the heart to keep its rhythm. "
        "The body gets it from food and, when needed, from supplements or hospital infusions."
    )
    a, b, c = st.columns(3, gap="large")
    a.markdown(
        '<div class="fact"><b>~25 g</b><span>in the adult body. Most sits inside bone and muscle, not in the blood.</span></div>',
        unsafe_allow_html=True,
    )
    b.markdown(
        f'<div class="fact"><b>~{BASELINE_MMOL_L} mmol/L</b><span>typical plasma level in this model (lab ranges vary a little). '
        "Plasma holds only about 1% of the body's magnesium, but it is the part a blood test measures.</span></div>",
        unsafe_allow_html=True,
    )
    c.markdown(
        '<div class="fact"><b>Kidneys</b><span>set the balance: they filter magnesium and take most of it back. '
        "When they let too much escape, or filter too little, the level shifts.</span></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "**Why model it?** A dose does not simply raise the blood level and leave. It spreads into tissue, is cleared slowly "
        "(a half-life of around a day in this model), and an oral dose is only partly absorbed: the citrate salt about "
        f"{MAGNESIUM_CITRATE.bioavailability:.0%}, oxide about {MAGNESIUM_OXIDE.bioavailability:.1%}. "
        "Those few facts already make the route, the timing and the person matter a great deal."
    )

    st.markdown("### What is this project for?")
    st.markdown(
        "It is an educational simulator built on pharmacokinetics, the maths of how a substance moves through the body over time. "
        "It answers one question from several angles: **how does a magnesium dose change plasma magnesium, and for whom?**\n\n"
        "- **Compare** IV bolus, IV infusion, oral citrate and oral oxide, in a one-pool and a two-pool model of the body.\n"
        "- **Repeat** doses and watch the level accumulate to a steady state.\n"
        "- **Plan**: ask the question backwards, and get the dose that keeps the level inside the target window.\n"
        "- **Compare people**: a healthy adult (with adjustable kidney function), inherited kidney conditions that waste magnesium, "
        "and a Monte Carlo population of virtual people.\n\n"
        "The curves come from literature-based parameters and the equations in the project report "
        "(`docs/Mg_PK_LabReport.pdf`). Every chart marks a target window of "
        f"**{WINDOW.low:.2f}\u2013{WINDOW.high:.2f} mmol/L**, an assumption of this project and not a clinical standard."
    )

    st.markdown("### Where to go")
    st.caption("Use the menu on the left, or these shortcuts. Each page starts with what it answers and what drives it.")
    cols = st.columns(3, gap="large")
    for col, (section, entries) in zip(cols, _GUIDE):
        with col:
            st.markdown(
                f'<div class="card" style="--accent: {section.accent}"><h4>{section.title}</h4><p>{section.blurb}</p></div>',
                unsafe_allow_html=True,
            )
            for key, label, question in entries:
                _link(pages, key, label)
                st.caption(question)

    st.markdown("### Suggested first route")
    st.markdown(
        "1. **One compartment**: see how the four routes differ for the default person.\n"
        "2. **Repeated dosing**: keep taking the dose and see where the level settles.\n"
        "3. **Dose planner**: flip the question and ask for the dose.\n"
        "4. **Compare conditions**: see why the same dose does little for someone who wastes magnesium.\n"
        "5. **Monte Carlo**: see how far all of this moves from person to person."
    )

    st.markdown("### Reading the numbers")
    st.markdown(
        "- **Cmax / Tmax**: the highest concentration reached, and when.\n"
        "- **AUC**: total exposure, the area under the concentration curve (mmol\u00b7h/L).\n"
        "- **Bioavailability (F)**: the share of an oral dose that reaches plasma.\n"
        "- **Alpha and beta**: the fast (redistribution) and slow (elimination) decline rates of the two-compartment model.\n"
        "- **Accumulation, steady state, trough**: how much repeated doses pile up, the level they settle at, and its lowest point just before the next dose.\n"
        "- **eGFR**: estimated glomerular filtration rate, the usual measure of kidney function. 100 mL/min/1.73 m\u00b2 is the reference "
        "here and changes nothing; lower values slow clearance.\n"
        "- **CV**: coefficient of variation, how widely a parameter spreads across the virtual population."
    )

    with st.expander("Assumptions and limits"):
        st.markdown(
            "- Plasma magnesium is the baseline plus the drug-derived rise; the body does not adjust the baseline in response.\n"
            "- Elimination is first-order and the models are linear, so doubling a dose doubles the rise. This is what lets repeated "
            "doses add up and lets the planner solve for a dose exactly. Real absorption and excretion saturate at high doses.\n"
            "- The two-compartment model shares the one-compartment clearance, so both models give almost the same total exposure "
            "and differ in the shape of the curve.\n"
            "- Kidney function is a simplification: 90% of clearance is assumed to scale in proportion to eGFR and 10% not to. "
            "It is a modelling assumption, not a fitted relationship, and it does not change the baseline level.\n"
            "- The Kidney disease pages use their own clearance model and disease-specific baselines; the healthy sidebar does not apply to them.\n"
            "- Population results come from random sampling; the same seed always gives the same virtual patients.\n"
            "- Gut tolerability, diet, other drugs and the body's own regulation of magnesium are not modelled."
        )

    note(
        "Educational use only",
        paragraph="This tool is for learning and research. It is not for diagnosis, treatment or dosing decisions. "
                  "Anyone with a magnesium problem should speak to a clinician.",
        section=START,
    )


def _link(pages: Mapping[str, object] | None, key: str, label: str) -> None:
    if pages and key in pages:
        st.page_link(pages[key], label=label)
    else:
        st.markdown(f"**{label}**")
