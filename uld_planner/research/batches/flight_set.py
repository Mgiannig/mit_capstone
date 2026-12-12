"""Flights that enter the comparison of the final deliverable.

Delivery 3 left 20 candidate flights (calibration/vuelos.csv, statuses "candidate" and C1 to
C4; F01 to F20 from the fullest to the emptiest). On 9 December 2026 a rule of minimum load
was added for the final deliverable (claude/DECISIONES.md, decision 75; analysis in
claude/revision-f20.md): a flight enters the comparison when its chargeable weight is at
least MIN_SHARE of the chargeable weight target of the aircraft. Below that, what the
comparison measures is the room the flight left empty, not the stowage.

The rule was added after the first run of the 20 flights, and the reports say so. It leaves
out F20 (28.3% of the target). The flights left out keep their code and their stored runs,
and the reports show them apart. The calibration of Delivery 3 (scripts/calibration.py) and
the stored runs are not changed.
"""
from __future__ import annotations

MIN_SHARE = 0.50

RULE_ES = f"carga registrada de al menos el {MIN_SHARE:.0%} del objetivo de CHW del avión"
RULE_EN = f"recorded load of at least {MIN_SHARE:.0%} of the chargeable weight target of the aircraft"
NOTE_ES = ("Regla de carga mínima, agregada el 9-dic-2026 después de la primera corrida de los 20 vuelos candidatos del D3 "
           f"(`claude/DECISIONES.md` 75; `claude/revision-f20.md`): entra a la comparación un vuelo con {RULE_ES}.")
NOTE_EN = ("Rule of minimum load, added on 9 December 2026 after the first run of the 20 candidate flights of Delivery 3: "
           f"a flight enters the comparison with a {RULE_EN}.")


def in_comparison(share: float) -> bool:
    """True when a flight with that share of the aircraft target enters the comparison."""
    return share >= MIN_SHARE


def split(flights: dict, share: str = "share") -> tuple:
    """(flights in the comparison, flights left out by the rule), keeping the order."""
    kept = {c: f for c, f in flights.items() if in_comparison(f[share])}
    return kept, {c: f for c, f in flights.items() if c not in kept}
