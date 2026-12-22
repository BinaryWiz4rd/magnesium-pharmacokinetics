"""text report for the CLI"""

from __future__ import annotations

from ...application.results import ModelComparison
from ...domain.metrics import time_to_threshold
from ...domain.reference_data import THERAPEUTIC_WINDOW, TherapeuticWindow
from ...domain.routes import ModelType, RouteKind
from ..labels import ROUTE_LABELS

_RULE = "-" * 60


def _section(title: str) -> list[str]:
    return ["", _RULE, f"  {title}", _RULE]


def _metrics_block(comparison: ModelComparison, model: ModelType, window: TherapeuticWindow) -> list[str]:
    lines: list[str] = []
    for route in RouteKind:
        curve = comparison.curve(model, route)
        m = curve.metrics
        reached = time_to_threshold(curve.time_h, curve.concentration, window.low)
        reached_txt = f"{reached:.2f} h" if reached is not None else "Never reached"
        lines += [
            "",
            f"  {ROUTE_LABELS[route]} ({model.value}):",
            f"    Cmax : {m.cmax:.4f} mmol/L",
            f"    Tmax : {m.tmax:.2f} h",
            f"    AUC  : {m.auc:.2f} mmol*h/L",
            f"    Time to >={window.low} mmol/L : {reached_txt}",
        ]
    return lines


def _position(cmax: float, window: TherapeuticWindow) -> str:
    if cmax > window.high:
        return "above"
    return "within" if cmax >= window.low else "below"


def _findings(comparison: ModelComparison, window: TherapeuticWindow) -> list[str]:
    """Statements derived from the computed numbers (never hard-coded conclusions)."""
    one, two = ModelType.ONE_COMPARTMENT, ModelType.TWO_COMPARTMENT
    bolus_1c = comparison.curve(one, RouteKind.IV_BOLUS).metrics.cmax
    bolus_2c = comparison.curve(two, RouteKind.IV_BOLUS).metrics.cmax
    inf_1c = comparison.curve(one, RouteKind.IV_INFUSION).metrics.cmax
    inf_2c = comparison.curve(two, RouteKind.IV_INFUSION).metrics.cmax
    lines = [
        "The two-compartment model shows a biphasic decline: a rapid alpha phase",
        "(redistribution into peripheral tissue) followed by a slower beta phase",
        f"(terminal half-life {comparison.beta_half_life_h:.1f} h).",
        "",
        f"IV bolus Cmax: {bolus_1c:.3f} mmol/L (1C) vs {bolus_2c:.3f} mmol/L (2C); the dose first",
        "occupies the smaller central volume, so the 2C peak is "
        + ("higher." if bolus_2c > bolus_1c else "not higher."),
        f"IV infusion Cmax: {inf_1c:.3f} (1C) / {inf_2c:.3f} (2C) mmol/L, "
        f"{_position(max(inf_1c, inf_2c), window)} the therapeutic window "
        f"({window.low}-{window.high} mmol/L).",
    ]
    for route in (RouteKind.ORAL_CITRATE, RouteKind.ORAL_OXIDE):
        c1 = comparison.curve(one, route).metrics.cmax
        c2 = comparison.curve(two, route).metrics.cmax
        lines.append(
            f"{ROUTE_LABELS[route]} Cmax: {c1:.3f} (1C) / {c2:.3f} (2C) mmol/L, "
            f"{_position(max(c1, c2), window)} the therapeutic window."
        )
    return lines


def format_report(comparison: ModelComparison, window: TherapeuticWindow = THERAPEUTIC_WINDOW) -> str:
    lines = ["MAGNESIUM PHARMACOKINETICS SIMULATION", "1-Compartment  vs  2-Compartment models"]
    lines += _section("1C metrics") + _metrics_block(comparison, ModelType.ONE_COMPARTMENT, window)
    lines += _section("2C metrics") + _metrics_block(comparison, ModelType.TWO_COMPARTMENT, window)
    lines += _section("Analysis:") + [""] + [f"  {ln}" if ln else "" for ln in _findings(comparison, window)]
    lines += ["", "  Educational model only; not for clinical decision-making."]
    return "\n".join(lines)