"""small guard clause helpers shared by domain value objects"""

from __future__ import annotations


def require_positive(name: str, value: float) -> None:
    if not value > 0:
        raise ValueError(f"{name} must be > 0, got {value!r}")