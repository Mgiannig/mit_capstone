"""Chargeable weight and the blueberry consolidation ("ballast") effect.

Air freight bills max(gross weight, volumetric weight), with volumetric weight equal to
volume divided by the divisor (6,000 cm3 per kg). The sponsor's flowers are volume
limited: average density 137.4 kg/m3 against a break even of 166.7 kg/m3.

If blueberries of density rho travel on the same waybill as flowers whose volumetric
weight Vw exceeds their gross weight G, then for m kg of blueberries

    separate  = max(G, Vw) + max(m, k m)          with k = 1e6 / (rho * divisor)
    combined  = max(G + m, Vw + k m)

and the saving separate minus combined equals min(Vw - G, m (1 - k)) when rho is
above break even (k < 1). Each kilogram of blueberries consolidated saves (1 - k) kg
of chargeable weight until the flowers' paid air (Vw - G) is used up.
"""

from __future__ import annotations

from dataclasses import dataclass


def break_even_density(divisor: float = 6000.0) -> float:
    """Density (kg/m3) at which gross and volumetric weight are equal."""
    return 1e6 / divisor


def volumetric_kg(volume_cm3: float, divisor: float = 6000.0) -> float:
    return volume_cm3 / divisor


def chargeable_kg(gross_kg: float, volume_cm3: float, divisor: float = 6000.0) -> float:
    return max(gross_kg, volumetric_kg(volume_cm3, divisor))


@dataclass
class Consolidation:
    berry_kg: float
    separate_chargeable_kg: float
    combined_chargeable_kg: float

    @property
    def saving_kg(self) -> float:
        return self.separate_chargeable_kg - self.combined_chargeable_kg


def consolidate(gross_kg: float, vol_kg: float, berry_kg: float, berry_density: float, divisor: float = 6000.0) -> Consolidation:
    k = break_even_density(divisor) / berry_density
    separate = max(gross_kg, vol_kg) + max(berry_kg, k * berry_kg)
    combined = max(gross_kg + berry_kg, vol_kg + k * berry_kg)
    return Consolidation(berry_kg, separate, combined)


def berry_kg_to_absorb_air(gross_kg: float, vol_kg: float, berry_density: float, divisor: float = 6000.0) -> float:
    """Blueberry weight that brings the combined waybill to break even (no paid air)."""
    k = break_even_density(divisor) / berry_density
    if vol_kg <= gross_kg or k >= 1:
        return 0.0
    return (vol_kg - gross_kg) / (1 - k)
