"""unit conversions"""

MG_MOLAR_MASS_G_PER_MOL = 24.305


def mg_to_mmol(mass_mg: float) -> float:
    """Convert a mass of elemental magnesium (mg) to amount of substance (mmol)."""
    return mass_mg / MG_MOLAR_MASS_G_PER_MOL