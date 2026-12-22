"""Matplotlib figure builders.

Every function returns a ``Figure``; none shows, saves, prints or touches pyplot's
global state.  Callers (Streamlit, CLI) decide what to do with the figure, and
figures are garbage-collected normally.
"""

from __future__ import annotations

from matplotlib.axes import Axes
from matplotlib.figure import Figure

from ...application.results import ModelComparison, PopulationResult, RenalWastingResult
from ...domain.reference_data import THERAPEUTIC_WINDOW, TherapeuticWindow
from ...domain.routes import ModelType, RouteKind
from ..labels import ROUTE_LABELS
from .themes import PlotTheme

_ONE, _TWO = ModelType.ONE_COMPARTMENT, ModelType.TWO_COMPARTMENT
_LINESTYLE = {RouteKind.IV_BOLUS: "--", RouteKind.IV_INFUSION: "-.", RouteKind.ORAL_CITRATE: "-", RouteKind.ORAL_OXIDE: "-"}


def _style_axes(ax: Axes, theme: PlotTheme, window: TherapeuticWindow, *, legend: bool = True) -> None:
    ax.set_facecolor(theme.axes_facecolor)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["bottom", "left"]].set_linewidth(theme.spine_width)
    ax.spines[["bottom", "left"]].set_color(theme.spine_color)
    ax.tick_params(colors=theme.text_color, width=theme.spine_width)
    ax.set_xlabel("Time (hours)", fontsize=12, color=theme.text_color, fontweight=theme.font_weight)
    ax.set_ylabel("Plasma Mg concentration (mmol/L)", fontsize=12, color=theme.text_color, fontweight=theme.font_weight)
    ax.axhspan(window.low, window.high, color=theme.window_color, alpha=theme.window_alpha,
               label=f"Therapeutic window ({window.low}-{window.high} mmol/L)")
    ax.grid(True, alpha=theme.grid_alpha, color=theme.grid_color, linestyle=theme.grid_style)
    if legend:
        ax.legend(frameon=theme.legend_frame, facecolor="#FFFFFF", edgecolor=theme.spine_color,
                  labelcolor=theme.text_color, prop={"weight": theme.font_weight})


def _new_figure(theme: PlotTheme, figsize: tuple[float, float]) -> Figure:
    fig = Figure(figsize=figsize)
    if theme.transparent_figure:
        fig.patch.set_alpha(0.0)
    return fig


def one_compartment_figure(
    comparison: ModelComparison,
    labels: dict[RouteKind, str],
    theme: PlotTheme,
    window: TherapeuticWindow = THERAPEUTIC_WINDOW,
) -> Figure:
    fig = _new_figure(theme, (10, 4.5))
    ax = fig.subplots()
    for route in RouteKind:
        curve = comparison.curve(_ONE, route)
        ax.plot(curve.time_h, curve.concentration, label=labels[route],
                linestyle=_LINESTYLE[route], color=theme.colors_1c[route], linewidth=3.5)
    _style_axes(ax, theme, window)
    return fig


def model_comparison_figure(
    comparison: ModelComparison,
    theme: PlotTheme,
    window: TherapeuticWindow = THERAPEUTIC_WINDOW,
    *,
    sharey: bool = True,
    figsize: tuple[float, float] = (14, 5),
    suptitle: str | None = None,
) -> Figure:
    """Two panels (IV routes / oral routes), each overlaying 1C and 2C curves."""
    fig = _new_figure(theme, figsize)
    axes = fig.subplots(1, 2, sharey=sharey)
    panels = (
        ("IV routes: 1C vs 2C", (RouteKind.IV_BOLUS, RouteKind.IV_INFUSION)),
        ("Oral routes: 1C vs 2C", (RouteKind.ORAL_CITRATE, RouteKind.ORAL_OXIDE)),
    )
    for ax, (title, routes) in zip(axes, panels):
        ax.set_title(title, color=theme.text_color, fontweight="bold")
        for route in routes:
            for model, colors, alpha, tag in (
                (_ONE, theme.colors_1c, theme.one_comp_alpha, "1-comp"),
                (_TWO, theme.colors_2c, 1.0, "2-comp"),
            ):
                curve = comparison.curve(model, route)
                ax.plot(curve.time_h, curve.concentration, label=f"{ROUTE_LABELS[route]} {tag}",
                        linestyle=_LINESTYLE[route], color=colors[route], linewidth=2.5, alpha=alpha)
        _style_axes(ax, theme, window)
    if sharey:
        axes[1].set_ylabel("")
    if suptitle:
        fig.suptitle(suptitle, fontsize=15, fontweight="bold")
    fig.tight_layout()
    return fig


def population_figure(
    result: PopulationResult,
    title: str,
    theme: PlotTheme,
    window: TherapeuticWindow = THERAPEUTIC_WINDOW,
) -> Figure:
    fig = _new_figure(theme, (9, 4.5))
    ax = fig.subplots()
    for curve in result.curves[:: max(1, result.n_patients // 80)]:
        ax.plot(result.time_h, curve, color=theme.population_curve_color, linewidth=0.4, alpha=0.25)
    ax.fill_between(result.time_h, result.percentiles[5], result.percentiles[95],
                    color=theme.population_band_color, alpha=0.30, label="5th-95th percentile")
    ax.plot(result.time_h, result.percentiles[50], color=theme.population_median_color,
            linewidth=3.0, label="Median (p50)")
    _style_axes(ax, theme, window)
    ax.set_title(title, color=theme.text_color, fontweight="bold")
    return fig


def renal_wasting_figure(
    result: RenalWastingResult,
    title: str,
    theme: PlotTheme,
    window: TherapeuticWindow = THERAPEUTIC_WINDOW,
) -> Figure:
    fig = _new_figure(theme, (10, 5.5))
    ax = fig.subplots()
    for profile, color in zip(result.profiles, theme.condition_colors):
        healthy = profile.condition.clearance_factor == 1.0
        ax.plot(profile.curve.time_h, profile.curve.concentration, label=profile.condition.name,
                color=color, linewidth=2.0 if healthy else 3.0, linestyle="--" if healthy else "-")
    ax.set_title(title, fontsize=13, color=theme.text_color, fontweight="bold", pad=10)
    ax.set_xlim(0, 48)
    ax.set_xticks(range(0, 49, 4))
    _style_axes(ax, theme, window, legend=False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=3, frameon=False,
              labelcolor=theme.text_color, prop={"weight": theme.font_weight})
    fig.subplots_adjust(bottom=0.24)
    return fig