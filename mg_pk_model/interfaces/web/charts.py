"""Interactive Plotly charts for the dashboard.

Hover shows every series at one time point, drag zooms, double-click resets, and
clicking a legend entry hides or shows a series.  The CLI keeps its static
matplotlib figures (``interfaces/plotting``); both read the same application
results, so the numbers are identical.

Series use the Okabe-Ito palette, which stays distinguishable for colour-blind readers.
Colour has one meaning per concept (see ``sections.py``): route colours only where routes
are compared, the section accent for "healthy" and "population", warm hues for diseases.
"""

from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from ...application.results import (
    DosePlan, ModelComparison, PopulationResult, RenalWastingResult, RepeatedDosingResult,
)
from ...domain.reference_data import THERAPEUTIC_WINDOW, TherapeuticWindow
from ...domain.routes import ModelType, RouteKind
from ..labels import ROUTE_LABELS
from .sections import HEALTHY, POPULATION

_ONE, _TWO = ModelType.ONE_COMPARTMENT, ModelType.TWO_COMPARTMENT

# Okabe-Ito: vermilion, reddish purple, blue, bluish green.
ROUTE_COLORS = {
    RouteKind.IV_BOLUS: "#D55E00",
    RouteKind.IV_INFUSION: "#CC79A7",
    RouteKind.ORAL_CITRATE: "#0072B2",
    RouteKind.ORAL_OXIDE: "#009E73",
}
# A second cue besides colour, so routes also differ in greyscale.
ROUTE_DASH = {
    RouteKind.IV_BOLUS: "dash",
    RouteKind.IV_INFUSION: "dashdot",
    RouteKind.ORAL_CITRATE: "solid",
    RouteKind.ORAL_OXIDE: "dot",
}
# Healthy first, in the "Healthy adult" accent; the four conditions are warm hues, so
# "healthy vs disease" reads at a glance and none of them reuses a route colour's job.
CONDITION_COLORS = (HEALTHY.accent, "#E69F00", "#D55E00", "#CC79A7", "#6B3F1D")
POPULATION_COLOR = POPULATION.accent
_POP_RGB = "0,158,115"

_BAND = "rgba(128, 128, 128, 0.16)"
_GRID = "rgba(128, 128, 128, 0.22)"
_AXIS = "rgba(128, 128, 128, 0.6)"
_FONT = "IBM Plex Sans, Helvetica Neue, Arial, sans-serif"
_HOVER = "%{y:.3f} mmol/L"   # no <extra></extra>: unified hover then names each series

PLOT_CONFIG = {
    "displaylogo": False,
    "modeBarButtonsToRemove": ["lasso2d", "select2d"],
    "toImageButtonOptions": {"format": "png", "scale": 2, "filename": "magnesium_pk"},
}


def _base_layout(fig: go.Figure, *, height: int = 440, title: str | None = None, x_range=None) -> None:
    fig.update_layout(
        height=height, hovermode="x unified", font=dict(family=_FONT, size=13),
        margin=dict(l=64, r=24, t=48 if title else 16, b=110),
        title=dict(text=title, x=0, xanchor="left", font=dict(size=15)) if title else None,
        legend=dict(orientation="h", yanchor="top", y=-0.27, x=0, font=dict(size=12)),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    )
    fig.update_xaxes(
        title_text="Time (hours)", title_standoff=10, range=x_range, showgrid=False, zeroline=False,
        showline=True, linecolor=_AXIS, ticks="outside", hoverformat=".1f",
        showspikes=True, spikemode="across", spikethickness=1, spikedash="dot", spikecolor=_AXIS,
    )
    fig.update_yaxes(showgrid=True, gridcolor=_GRID, zeroline=False, showline=True, linecolor=_AXIS, ticks="outside")


def _add_window(fig: go.Figure, window: TherapeuticWindow, **where) -> None:
    fig.add_hrect(y0=window.low, y1=window.high, fillcolor=_BAND, line_width=0, layer="below", **where)


def _window_legend_entry(window: TherapeuticWindow) -> go.Scatter:
    """The band is a shape, so give the legend a swatch for it."""
    return go.Scatter(
        x=[None], y=[None], mode="markers", hoverinfo="skip",
        marker=dict(symbol="square", size=13, color=_BAND, line=dict(color=_AXIS, width=0.5)),
        name=f"Therapeutic window ({window.low:.2f}\u2013{window.high:.2f} mmol/L)",
    )


def one_compartment_chart(
    comparison: ModelComparison, labels: dict[RouteKind, str], window: TherapeuticWindow = THERAPEUTIC_WINDOW
) -> go.Figure:
    fig = go.Figure()
    _add_window(fig, window)
    for route in RouteKind:
        curve = comparison.curve(_ONE, route)
        fig.add_trace(go.Scatter(
            x=curve.time_h, y=np.round(curve.concentration, 4), name=labels[route], mode="lines",
            line=dict(color=ROUTE_COLORS[route], dash=ROUTE_DASH[route], width=2.6), hovertemplate=_HOVER,
        ))
    fig.add_trace(_window_legend_entry(window))
    _base_layout(fig, x_range=[curve.time_h[0], curve.time_h[-1]])
    fig.update_yaxes(title_text="Plasma Mg concentration (mmol/L)")
    return fig


def model_comparison_chart(
    comparison: ModelComparison, window: TherapeuticWindow = THERAPEUTIC_WINDOW
) -> go.Figure:
    """IV and oral panels; colour = route, dashed = 1-compartment, solid = 2-compartment."""
    fig = make_subplots(rows=1, cols=2, shared_yaxes=True, horizontal_spacing=0.04,
                        subplot_titles=("IV routes", "Oral routes"))
    panels = ((RouteKind.IV_BOLUS, RouteKind.IV_INFUSION), (RouteKind.ORAL_CITRATE, RouteKind.ORAL_OXIDE))
    for col, routes in enumerate(panels, start=1):
        for route in routes:
            for model, tag, dash, width in ((_ONE, "1-comp", "dash", 1.8), (_TWO, "2-comp", "solid", 2.8)):
                curve = comparison.curve(model, route)
                fig.add_trace(go.Scatter(
                    x=curve.time_h, y=np.round(curve.concentration, 4), mode="lines",
                    name=f"{ROUTE_LABELS[route]}, {tag}", legendgroup=f"{route.value}-{tag}",
                    line=dict(color=ROUTE_COLORS[route], dash=dash, width=width),
                    opacity=0.75 if model is _ONE else 1.0, hovertemplate=_HOVER,
                ), row=1, col=col)
    for col in (1, 2):
        _add_window(fig, window, row=1, col=col)
    fig.add_trace(_window_legend_entry(window))
    _base_layout(fig, height=460, x_range=[0, float(curve.time_h[-1])])
    fig.update_layout(legend=dict(orientation="h", yanchor="top", y=-0.3, x=0, font=dict(size=12)))
    fig.update_yaxes(title_text="Plasma Mg concentration (mmol/L)", col=1)
    fig.update_xaxes(range=[0, float(curve.time_h[-1])])
    fig.update_annotations(font=dict(size=14))   # panel titles
    return fig


def population_chart(
    result: PopulationResult, title: str, window: TherapeuticWindow = THERAPEUTIC_WINDOW
) -> go.Figure:
    t = np.asarray(result.time_h, dtype=float)
    fig = go.Figure()
    _add_window(fig, window)

    # Individual patients as ONE trace (NaN separates curves): fast, and not hoverable noise.
    sample = result.curves[:: max(1, result.n_patients // 80)]
    xs = np.tile(np.append(t, np.nan), len(sample))
    ys = np.concatenate([np.append(np.round(c, 4), np.nan) for c in sample])
    fig.add_trace(go.Scatter(
        x=xs, y=ys, mode="lines", line=dict(color=f"rgba({_POP_RGB},0.13)", width=0.8),
        hoverinfo="skip", showlegend=False, name="Individual patients",
    ))
    fig.add_trace(go.Scatter(
        x=t, y=np.round(result.percentiles[5], 4), mode="lines", line=dict(width=0),
        name="5th percentile", showlegend=False, hovertemplate=_HOVER,
    ))
    fig.add_trace(go.Scatter(
        x=t, y=np.round(result.percentiles[95], 4), mode="lines", line=dict(width=0),
        fill="tonexty", fillcolor=f"rgba({_POP_RGB},0.20)", name="95th percentile",
        showlegend=False, hovertemplate=_HOVER,
    ))
    fig.add_trace(go.Scatter(
        x=t, y=np.round(result.percentiles[50], 4), mode="lines", name="Median",
        line=dict(color=POPULATION_COLOR, width=2.8), hovertemplate=_HOVER,
    ))
    fig.add_trace(go.Scatter(
        x=[None], y=[None], mode="markers", hoverinfo="skip", name="5th\u201395th percentile",
        marker=dict(symbol="square", size=13, color=f"rgba({_POP_RGB},0.25)"),
    ))
    fig.add_trace(go.Scatter(
        x=[None], y=[None], mode="markers", hoverinfo="skip", name="Individual patients (sample)",
        marker=dict(symbol="line-ew", size=14, color=f"rgba({_POP_RGB},0.4)", line=dict(width=1.5, color=f"rgba({_POP_RGB},0.4)")),
    ))
    fig.add_trace(_window_legend_entry(window))
    _base_layout(fig, height=430, title=title, x_range=[float(t[0]), float(t[-1])])
    fig.update_yaxes(title_text="Plasma Mg concentration (mmol/L)")
    return fig


def renal_wasting_chart(
    result: RenalWastingResult, title: str, window: TherapeuticWindow = THERAPEUTIC_WINDOW
) -> go.Figure:
    fig = go.Figure()
    _add_window(fig, window)
    for profile, color in zip(result.profiles, CONDITION_COLORS):
        healthy = profile.condition.clearance_factor == 1.0
        c = profile.curve
        fig.add_trace(go.Scatter(
            x=c.time_h, y=np.round(c.concentration, 4), mode="lines", name=profile.condition.name,
            line=dict(color=color, width=2.0 if healthy else 2.8, dash="dash" if healthy else "solid"),
            hovertemplate=_HOVER,
        ))
    fig.add_trace(_window_legend_entry(window))
    _base_layout(fig, height=460, title=title, x_range=[0, 48])
    fig.update_xaxes(dtick=4)
    fig.update_yaxes(title_text="Plasma Mg concentration (mmol/L)")
    return fig


def repeated_dosing_chart(
    result: RepeatedDosingResult, route_color: str, window: TherapeuticWindow = THERAPEUTIC_WINDOW
) -> go.Figure:
    """Repeated-dose curve with dose markers, the single-dose curve for reference and steady-state levels."""
    fig = go.Figure()
    _add_window(fig, window)
    t, ss = result.time_h, result.steady_state
    fig.add_trace(go.Scatter(
        x=t, y=np.round(result.first_dose_only, 4), mode="lines", name="First dose only",
        line=dict(color=_AXIS, width=1.6, dash="dot"), hovertemplate=_HOVER,
    ))
    fig.add_trace(go.Scatter(
        x=t, y=np.round(result.concentration, 4), mode="lines", name=f"{result.n_doses} doses, every {result.interval_h:g} h",
        line=dict(color=route_color, width=2.8), hovertemplate=_HOVER,
    ))
    for level, label, dash in ((ss.cmax, "Steady-state peak", "dash"), (ss.trough, "Steady-state trough", "dashdot")):
        fig.add_trace(go.Scatter(
            x=[float(t[0]), float(t[-1])], y=[level, level], mode="lines", name=f"{label} ({level:.3f})",
            line=dict(color=route_color, width=1.3, dash=dash), opacity=0.7, hoverinfo="skip",
        ))
    floor = float(min(result.concentration.min(), result.first_dose_only.min(), window.low))
    fig.add_trace(go.Scatter(
        x=result.dose_times_h, y=[floor] * len(result.dose_times_h), mode="markers", name="Dose given",
        marker=dict(symbol="triangle-up", size=10, color=route_color), hoverinfo="skip",
    ))
    fig.add_trace(_window_legend_entry(window))
    _base_layout(fig, height=470, title=f"{result.subject_label}: {ROUTE_LABELS[result.route]}", x_range=[0, float(t[-1])])
    fig.update_yaxes(title_text="Plasma Mg concentration (mmol/L)")
    return fig


def dose_plan_chart(plan: DosePlan, route_color: str, window: TherapeuticWindow = THERAPEUTIC_WINDOW) -> go.Figure:
    """Curve at the recommended dose, bracketed by the lowest and highest dose that still fit."""
    fig = go.Figure()
    _add_window(fig, window)
    fig.add_vrect(x0=plan.span_start_h, x1=plan.span_end_h, fillcolor="rgba(128,128,128,0.07)", line_width=0, layer="below")
    t = plan.time_h
    if plan.concentration_at_min is not None:
        fig.add_trace(go.Scatter(
            x=t, y=np.round(plan.concentration_at_min, 4), mode="lines", name=f"Lowest dose that fits ({plan.min_dose_mg:.0f} mg)",
            line=dict(color=route_color, width=1.4, dash="dot"), hovertemplate=_HOVER,
        ))
    if plan.concentration_at_max is not None:
        fig.add_trace(go.Scatter(
            x=t, y=np.round(plan.concentration_at_max, 4), mode="lines", name=f"Highest dose that fits ({plan.max_dose_mg:.0f} mg)",
            line=dict(color=route_color, width=1.4, dash="dash"), hovertemplate=_HOVER,
        ))
    fig.add_trace(go.Scatter(
        x=t, y=np.round(plan.concentration, 4), mode="lines", name=f"Recommended ({plan.recommended_mg:.0f} mg)",
        line=dict(color=route_color, width=2.8), hovertemplate=_HOVER,
    ))
    fig.add_trace(go.Scatter(
        x=[None], y=[None], mode="markers", hoverinfo="skip",
        name="Time that must stay inside" if plan.goal == "hold" else "One dosing interval",
        marker=dict(symbol="square", size=13, color="rgba(128,128,128,0.25)"),
    ))
    fig.add_trace(_window_legend_entry(window))
    _base_layout(fig, height=440, x_range=[0, float(t[-1])])
    fig.update_yaxes(title_text="Plasma Mg concentration (mmol/L)")
    return fig