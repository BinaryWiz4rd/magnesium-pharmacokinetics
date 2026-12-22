"""Matplotlib figure builders.

Every function returns a ``Figure``; none shows, saves, prints or touches pyplot's
global state.  Callers (Streamlit, CLI) decide what to do with the figure, and
figures are garbage-collected normally.
"""

from __future__ import annotations

from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.transforms import offset_copy

from ...application.results import ModelComparison, PopulationResult, RenalWastingResult
from ...domain.reference_data import THERAPEUTIC_WINDOW, TherapeuticWindow
from ...domain.routes import ModelType, RouteKind
from ..labels import ROUTE_LABELS
from .themes import PlotTheme

_ONE, _TWO = ModelType.ONE_COMPARTMENT, ModelType.TWO_COMPARTMENT
_DEFAULT_LINESTYLE = {
    RouteKind.IV_BOLUS: "--", RouteKind.IV_INFUSION: "-.",
    RouteKind.ORAL_CITRATE: "-", RouteKind.ORAL_OXIDE: "-",
}


def _linestyles(theme: PlotTheme) -> dict:
    return theme.route_linestyles or _DEFAULT_LINESTYLE


def _style_axes(ax: Axes, theme: PlotTheme, window: TherapeuticWindow, *, legend: bool = True) -> None:
    ax.set_facecolor(theme.axes_facecolor)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["bottom", "left"]].set_linewidth(theme.spine_width)
    ax.spines[["bottom", "left"]].set_color(theme.spine_color)
    ax.tick_params(colors=theme.text_color, width=theme.spine_width)
    label_style = dict(color=theme.text_color, fontweight=theme.font_weight,
                       fontsize=12 if not theme.legend_below else theme.font_size)
    ax.set_xlabel("Time (hours)", **label_style)
    ax.set_ylabel("Plasma Mg concentration (mmol/L)", **label_style)
    ax.axhspan(window.low, window.high, color=theme.window_color, alpha=theme.window_alpha,
               linewidth=0, label=f"Therapeutic window ({window.low:.2f}\u2013{window.high:.2f} mmol/L)")
    ax.grid(True, axis=theme.grid_axis, alpha=theme.grid_alpha, color=theme.grid_color,
            linestyle=theme.grid_style, linewidth=0.8)
    ax.set_axisbelow(True)
    if theme.legend_below:
        ax.margins(x=0)   # the simulation runs 0-48 h: no empty space after the last point
    if not legend:
        return
    if theme.legend_below:
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=3, frameon=False,
                  labelcolor=theme.text_color, handlelength=2.6, columnspacing=1.6)
    else:
        ax.legend(frameon=theme.legend_frame, facecolor="#FFFFFF", edgecolor=theme.spine_color,
                  labelcolor=theme.text_color, prop={"weight": theme.font_weight})


def _new_figure(theme: PlotTheme, figsize: tuple[float, float]) -> Figure:
    fig = Figure(figsize=figsize, layout="constrained" if theme.legend_below else None)
    if theme.figure_facecolor:
        fig.patch.set_facecolor(theme.figure_facecolor)
    elif theme.transparent_figure:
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
    styles = _linestyles(theme)
    for route in RouteKind:
        curve = comparison.curve(_ONE, route)
        ax.plot(curve.time_h, curve.concentration, label=labels[route],
                linestyle=styles[route], color=theme.colors_1c[route], linewidth=theme.line_width_single)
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
    styles = _linestyles(theme)
    panels = (
        ("IV routes: 1C vs 2C", (RouteKind.IV_BOLUS, RouteKind.IV_INFUSION)),
        ("Oral routes: 1C vs 2C", (RouteKind.ORAL_CITRATE, RouteKind.ORAL_OXIDE)),
    )
    for ax, (title, routes) in zip(axes, panels):
        ax.set_title(title, color=theme.text_color, fontweight="bold",
                     loc="left" if theme.legend_below else "center", fontsize=theme.font_size + 1)
        for route in routes:
            for model, colors, alpha, tag, width in (
                (_ONE, theme.colors_1c, theme.one_comp_alpha, "1-comp", theme.line_width_1c),
                (_TWO, theme.colors_2c, 1.0, "2-comp", theme.line_width_2c),
            ):
                color = (theme.model_colors[0 if model is _ONE else 1] if theme.model_colors
                         else colors[route])
                curve = comparison.curve(model, route)
                ax.plot(curve.time_h, curve.concentration, label=f"{ROUTE_LABELS[route]} {tag}",
                        linestyle=styles[route], color=color, linewidth=width, alpha=alpha)
        _style_axes(ax, theme, window, legend=not theme.legend_below)
        if theme.legend_below:
            # Two columns per panel: the 1-comp curves on the left, the 2-comp curves on the right.
            l1a, l2a, l1b, l2b = ax.lines
            ax.legend(handles=[l1a, l1b, l2a, l2b], loc="upper center", bbox_to_anchor=(0.5, -0.17),
                      ncol=2, frameon=False, labelcolor=theme.text_color,
                      handlelength=2.6, columnspacing=1.6, fontsize=theme.font_size - 1)
    if sharey:
        axes[1].set_ylabel("")
    if suptitle:
        fig.suptitle(suptitle, fontsize=15, fontweight="bold")
    if theme.legend_below:
        # The therapeutic window applies to both panels: name it once, centred below them.
        fig.legend(handles=[axes[0].patches[0]], loc="outside lower center", frameon=False,
                   labelcolor=theme.text_color)
    else:
        fig.tight_layout()
    return fig


def population_figure(
    result: PopulationResult,
    title: str,
    theme: PlotTheme,
    window: TherapeuticWindow = THERAPEUTIC_WINDOW,
) -> Figure:
    fig = _new_figure(theme, (9, 4.5) if not theme.legend_below else (7.5, 4.4))
    ax = fig.subplots()
    for curve in result.curves[:: max(1, result.n_patients // 80)]:
        ax.plot(result.time_h, curve, color=theme.population_curve_color, linewidth=0.4, alpha=0.25)
    ax.fill_between(result.time_h, result.percentiles[5], result.percentiles[95],
                    color=theme.population_band_color, alpha=0.30, linewidth=0, label="5th\u201395th percentile")
    ax.plot(result.time_h, result.percentiles[50], color=theme.population_median_color,
            linewidth=theme.line_width_median, label="Median (p50)")
    _style_axes(ax, theme, window)
    ax.set_title(title, color=theme.text_color, fontweight="bold",
                 loc="left" if theme.legend_below else "center", fontsize=theme.font_size + 1)
    return fig


def _spread(values: list[float], min_gap: float) -> list[float]:
    order = sorted(range(len(values)), key=values.__getitem__)
    pos = [values[i] for i in order]
    for k in range(1, len(pos)):
        pos[k] = max(pos[k], pos[k - 1] + min_gap)
    drift = (sum(values) - sum(pos)) / len(pos)   # keep the group centred on the true ends
    out = [0.0] * len(values)
    for k, i in enumerate(order):
        out[i] = pos[k] + drift
    return out


def renal_wasting_figure(
    result: RenalWastingResult,
    title: str,
    theme: PlotTheme,
    window: TherapeuticWindow = THERAPEUTIC_WINDOW,
) -> Figure:
    fig = _new_figure(theme, (10, 5.5 if not theme.direct_labels else 4.8))
    ax = fig.subplots()
    ends = []
    for profile, color in zip(result.profiles, theme.condition_colors):
        healthy = profile.condition.clearance_factor == 1.0
        ax.plot(profile.curve.time_h, profile.curve.concentration, label=profile.condition.name,
                color=color, linewidth=2.0 if healthy else (2.4 if theme.direct_labels else 3.0),
                linestyle="--" if healthy else "-")
        ends.append((profile.curve.concentration[-1], profile.condition.name, color))
    ax.set_title(title, fontsize=13 if not theme.direct_labels else theme.font_size + 1,
                 color=theme.text_color, fontweight="bold", pad=10,
                 loc="left" if theme.direct_labels else "center")
    ax.set_xlim(0, 48)
    ax.set_xticks(range(0, 49, 4))
    _style_axes(ax, theme, window, legend=False)

    if theme.direct_labels:
        # Label each curve where it ends instead of sending the eye to a legend.
        y0, y1 = ax.get_ylim()
        ys = _spread([e[0] for e in ends], (y1 - y0) * 0.05)
        trans = offset_copy(ax.transData, fig=fig, x=10, units="points")
        for (y_end, name, color), y_label in zip(ends, ys):
            ax.plot([48], [y_end], marker="o", markersize=4, color=color, clip_on=False)
            ax.text(48, y_label, name, transform=trans, va="center", ha="left",
                    fontsize=theme.font_size - 1, color=color if color != "#9A9A9A" else "#6B6B6B")
        # one entry for the shaded band, which direct labels cannot name
        ax.legend(handles=[ax.patches[0]], loc="upper center", bbox_to_anchor=(0.5, -0.16),
                  frameon=False, labelcolor=theme.text_color)
    else:
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=3, frameon=False,
                  labelcolor=theme.text_color, prop={"weight": theme.font_weight})
        fig.subplots_adjust(bottom=0.24)
    return fig
