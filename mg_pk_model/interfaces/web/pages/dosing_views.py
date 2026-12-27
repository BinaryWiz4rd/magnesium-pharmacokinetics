"""Repeated-dosing and dose-planner views, shared by the healthy and disease pages.

Both views take a ``PKSubject`` (who) and a ``DosingRegimen`` (formulations, doses),
so neither knows whether it is showing a healthy adult or a renal-wasting condition.
"""

from __future__ import annotations

import math

import streamlit as st

from ....application.results import DosePlan, RepeatedDosingResult
from ....application.scenario import DosingRegimen
from ....application.subjects import PKSubject
from ....application.use_cases import MAX_DOSES
from ..cached import plan_hold_window, plan_steady_state, simulate_repeated_dosing
from ....domain.reference_data import MAX_SIMULATED_DOSE_MG, THERAPEUTIC_WINDOW as WINDOW
from ....domain.routes import RouteKind
from ...labels import ROUTE_LABELS
from .. import state
from ..charts import ROUTE_COLORS, dose_plan_chart, repeated_dosing_chart
from ..components import data_table, note, position_vs_window, show_chart
from ..sections import Section

_ROUTES = [RouteKind.IV_BOLUS, RouteKind.IV_INFUSION, RouteKind.ORAL_CITRATE, RouteKind.ORAL_OXIDE]
_GOAL_HOLD = "Hold the window after one dose"
_GOAL_STEADY = "Stay in the window between repeated doses"
_WINDOW_TEXT = f"{WINDOW.low:.2f}\u2013{WINDOW.high:.2f} mmol/L"


# ----------------------------------------------------------------------------- repeated dosing
def repeated_dosing_view(subject: PKSubject, regimen: DosingRegimen, section: Section, key: str) -> None:
    c1, c2, c3 = st.columns(3, gap="large")
    with c1:
        route = state.select(f"{key}_route", "Route of administration", _ROUTES, RouteKind.ORAL_CITRATE, format_func=ROUTE_LABELS.get)
    with c2:
        interval = state.slider(f"{key}_interval", "Time between doses (h)", 2.0, 48.0, 8.0, 1.0)
    with c3:
        n_doses = state.slider(f"{key}_n", "Number of doses", 1, MAX_DOSES, 10, 1)

    dose = regimen.dose_mg_for(route)
    extra = f" over {regimen.infusion_duration_h:g} h" if route is RouteKind.IV_INFUSION else ""
    st.caption(f"Each administration: {dose:.0f} mg elemental Mg{extra}.")

    result = simulate_repeated_dosing(subject, route, regimen.administration_for(route), interval, n_doses)
    show_chart(repeated_dosing_chart(result, ROUTE_COLORS[route]))
    _repeated_metrics(result)
    _repeated_table(result)
    _repeated_note(result, section)


def _repeated_metrics(result: RepeatedDosingResult) -> None:
    ss = result.steady_state
    st.markdown("#### Steady state")
    a, b, c, d = st.columns(4)
    a.metric("Peak at steady state", f"{ss.cmax:.3f} mmol/L", help="Highest concentration once the regimen has stabilised.")
    b.metric("Trough at steady state", f"{ss.trough:.3f} mmol/L", help="Concentration just before the next dose, once stabilised.")
    c.metric(
        "Peak accumulation", f"\u00d7{ss.peak_accumulation:.2f}",
        help="Steady-state rise above baseline divided by the rise after a single dose.",
    )
    d.metric(
        "Time to steady state", f"~{ss.time_to_90_percent_h:.0f} h",
        help="Time to reach about 90% of steady state, from the terminal half-life.",
    )
    e, f, g, h = st.columns(4)
    e.metric("Time in window", f"{100 * ss.hours_in_window / ss.interval_h:.0f}%", help=f"Share of each steady-state interval inside {_WINDOW_TEXT}.")
    f.metric("Average", f"{ss.average:.3f} mmol/L", help="Area under the curve over one interval, divided by its length.")
    g.metric("Peak after dose", f"{ss.tmax_h:.1f} h", help="When the steady-state peak occurs after a dose.")
    h.metric("Peak-to-trough swing", f"{ss.cmax - ss.trough:.3f} mmol/L", help="How far the level moves between doses at steady state.")


def _repeated_table(result: RepeatedDosingResult) -> None:
    with st.expander("Peak and trough for every dose"):
        n = result.n_doses
        data_table(
            {
                "Time given (h)": [f"{t:g}" for t in result.dose_times_h],
                "Peak (mmol/L)": [f"{v:.3f}" for v in result.peaks],
                "Trough before next dose (mmol/L)": [f"{v:.3f}" for v in result.troughs],
                "Peak position": [position_vs_window(v) for v in result.peaks],
            },
            index=[str(i + 1) for i in range(n)],
            index_name="Dose",
        )


def _repeated_note(result: RepeatedDosingResult, section: Section) -> None:
    ss = result.steady_state
    rise_last = result.troughs[-1] - ss.baseline_mmol_l
    rise_ss = ss.trough - ss.baseline_mmol_l
    reached = 100.0 * rise_last / rise_ss if rise_ss > 1e-9 else 100.0
    bullets = [
        f"<b>Accumulation:</b> each dose adds to what is left of the previous ones, so the peak climbs from "
        f"<b>{result.peaks[0]:.3f}</b> after dose 1 to <b>{ss.cmax:.3f} mmol/L</b> at steady state "
        f"(\u00d7{ss.peak_accumulation:.2f} on the rise above baseline).",
        f"<b>Steady state:</b> after {result.n_doses} dose{'s' if result.n_doses > 1 else ''} "
        f"({result.dosed_hours:g} h) the trough is <b>{reached:.0f}%</b> of its eventual value. "
        f"It takes roughly {ss.time_to_90_percent_h:.0f} h to get to 90%, because the terminal half-life is long.",
        f"<b>Window:</b> at steady state the peak is {position_vs_window(ss.cmax)} the target window and the trough is "
        f"{position_vs_window(ss.trough)} it ({_WINDOW_TEXT}). Over one interval the concentration is inside it "
        f"<b>{100 * ss.hours_in_window / ss.interval_h:.0f}%</b> of the time.",
    ]
    if ss.cmax > WINDOW.high:
        bullets.append("The steady-state peak is above the window: lengthen the interval, lower the dose, or open the Dose planner.")
    elif ss.trough < WINDOW.low:
        bullets.append("The steady-state trough drops below the window before the next dose: shorten the interval or raise the dose.")
    note("Reading this result", bullets=bullets, section=section)


# ----------------------------------------------------------------------------- dose planner
def dose_planner_view(subject: PKSubject, regimen: DosingRegimen, section: Section, key: str) -> None:
    goal = st.radio(
        "What should the dose achieve?", [_GOAL_HOLD, _GOAL_STEADY], horizontal=True, key=f"w_{key}_goal",
        help="Both are solved exactly: the model is linear in dose, so the answer is a range, not a search.",
    )
    c1, c2, c3 = st.columns(3, gap="large")
    with c1:
        route = state.select(f"{key}_route", "Route of administration", _ROUTES, RouteKind.IV_INFUSION, format_func=ROUTE_LABELS.get)

    if goal == _GOAL_HOLD:
        with c2:
            start = state.slider(f"{key}_start", "Hold starts (h after the dose)", 0.0, 24.0, 2.0, 0.5,
                                 help="From this time on the concentration must be inside the window.")
        with c3:
            hold = state.slider(f"{key}_hold", "Hold for (h)", 1.0, 48.0, 12.0, 1.0)
        if route is RouteKind.IV_INFUSION:
            st.caption("For IV infusion the infusion runs until the end of the hold: a continuous infusion at a constant rate.")
        plan = plan_hold_window(subject, regimen, route, start, hold)
    else:
        with c2:
            interval = state.slider(f"{key}_interval", "Time between doses (h)", 2.0, 48.0, 8.0, 1.0)
        with c3:
            st.caption(
                f"Infusion duration {regimen.infusion_duration_h:g} h (only used for IV infusion)."
                if route is RouteKind.IV_INFUSION else "Dose is given at the start of each interval."
            )
        plan = plan_steady_state(subject, regimen, route, interval)

    _verdict(plan, section)
    if plan.recommended_mg > 0:
        _plan_metrics(plan)
        show_chart(dose_plan_chart(plan, ROUTE_COLORS[route]))
    _plan_note(plan, subject, section)


def _fmt_mg(value: float) -> str:
    return "no upper limit" if math.isinf(value) else f"{value:.0f} mg"


def _verdict(plan: DosePlan, section: Section) -> None:
    what = (
        f"from hour {plan.span_start_h:g} to hour {plan.span_end_h:g}" if plan.goal == "hold"
        else f"for the whole interval between doses at steady state ({plan.interval_h:g} h)"
    )
    if plan.feasible:
        rate = (
            f" That is <b>{plan.rate_mg_per_h:.1f} mg/h</b> over {plan.infusion_duration_h:g} h."
            if plan.rate_mg_per_h else ""
        )
        note(
            f"{plan.subject_label}: a dose exists",
            paragraph=(
                f"Any dose from <b>{plan.min_dose_mg:.0f} mg</b> to <b>{_fmt_mg(plan.max_dose_mg)}</b> of elemental magnesium "
                f"keeps plasma magnesium inside {_WINDOW_TEXT} {what}. Centered between the limits: "
                f"<b>{plan.recommended_mg:.0f} mg</b>.{rate}"
            ),
            section=section, tone="ok",
        )
    else:
        hint = ""
        if plan.goal == "hold" and plan.earliest_start_h is not None:
            hint = f" Starting the hold at hour <b>{plan.earliest_start_h:g}</b> or later would work."
        elif plan.goal == "hold":
            hint = " No start time up to hour 48 works for this length of hold; try a shorter hold, an infusion, or repeated doses."
        elif plan.goal == "steady_state":
            hint = " Try a shorter interval, or an infusion or an oral route, which swing less between doses."
        note(
            f"{plan.subject_label}: no single dose fits",
            paragraph=f"{plan.reason}{hint} At the centered dose of {plan.recommended_mg:.0f} mg the concentration is inside the window "
                      f"for <b>{plan.percent_in_window:.0f}%</b> of the time that was asked for.",
            section=section, tone="warn",
        )
    if plan.above_simulated_range:
        note(
            "Beyond the simulator's dose range",
            paragraph=(
                f"The answer is above {MAX_SIMULATED_DOSE_MG:.0f} mg per administration, the largest dose offered elsewhere in this app. "
                "The model treats absorption and clearance as unchanging at any dose; in reality high oral doses cause gut side effects "
                "and the kidneys excrete a larger share as levels rise. Treat this as a sign the route is a poor fit, not as a target."
            ),
            tone="warn",
        )


def _plan_metrics(plan: DosePlan) -> None:
    a, b, c, d = st.columns(4)
    a.metric("Lowest dose that fits", f"{plan.min_dose_mg:.0f} mg" if plan.feasible else "\u2013",
             help="Below this the concentration dips under the lower edge of the window.")
    b.metric("Recommended", f"{plan.recommended_mg:.0f} mg", help="Equal margin to both edges of the window, rounded to whole mg.")
    c.metric("Highest dose that fits", _fmt_mg(plan.max_dose_mg) if plan.feasible else "\u2013",
             help="Above this the concentration pokes above the upper edge of the window.")
    if plan.rate_mg_per_h:
        d.metric("Infusion rate", f"{plan.rate_mg_per_h:.1f} mg/h", help="Recommended dose divided by infusion duration.")
    else:
        d.metric("Inside window", f"{plan.percent_in_window:.0f}%", help="Share of the required time inside the window at the recommended dose.")


def _plan_note(plan: DosePlan, subject: PKSubject, section: Section) -> None:
    bullets = [
        "<b>How it is solved:</b> concentration = baseline + dose \u00d7 (response to 1 mg). The lowest curve point must stay above the "
        "window floor and the highest below the ceiling, which gives the dose range directly.",
        "<b>The shaded stretch</b> is the time that has to stay inside the window; what happens outside it is not constrained.",
    ]
    if subject.baseline_mmol_l <= WINDOW.low + 1e-9:
        bullets.append(
            f"For this person the baseline ({subject.baseline_mmol_l:.2f} mmol/L) already sits at the window's lower edge, so the lower limit is "
            "not binding and the question is how much headroom the dose has. The Kidney disease pages show the opposite case."
        )
    else:
        bullets.append(
            f"The baseline ({subject.baseline_mmol_l:.2f} mmol/L) is below the window, so the dose has to lift the whole stretch above "
            f"{WINDOW.low:.2f} and still stay under {WINDOW.high:.2f}: a narrow target."
        )
    bullets.append("Model output for exploring the maths, not a dosing recommendation.")
    note("Reading this result", bullets=bullets, section=section)