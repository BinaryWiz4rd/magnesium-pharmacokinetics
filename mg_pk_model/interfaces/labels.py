from __future__ import annotations

from ..domain.routes import ModelType, RouteKind

ROUTE_LABELS: dict[RouteKind, str] = {
    RouteKind.IV_BOLUS: "IV bolus",
    RouteKind.IV_INFUSION: "IV infusion",
    RouteKind.ORAL_CITRATE: "Oral citrate",
    RouteKind.ORAL_OXIDE: "Oral oxide",
}

MODEL_LABELS: dict[ModelType, str] = {
    ModelType.ONE_COMPARTMENT: "1-comp",
    ModelType.TWO_COMPARTMENT: "2-comp",
}


def scenario_label(model: ModelType, route: RouteKind) -> str:
    return f"{ROUTE_LABELS[route]} ({MODEL_LABELS[model]})"