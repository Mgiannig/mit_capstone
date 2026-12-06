"""The 20 candidate flights of Delivery 3, prepared like the four calibration flights.

Delivery 3 calibrated four of its 20 candidate flights (C1 to C4). This script prepares
all 20 with the same formulas (``scripts/calibration.py``, function ``scenario``): boxes
by type from the dispatch records, heights and weights scaled by k_vol and k_weight to
the billed volume and weight of the flight, and 70.8% of the boxes on the 22 main deck
positions. It reads ``calibration/vuelos.csv`` (written by the calibration script).

Flights are named F01 to F20 from the fullest to the emptiest (chargeable weight). The
flight codes stay in ``calibration/vuelos.csv``.

Writes ``demanda_20_vuelos.csv`` (same layout as ``calibration/demanda_calibracion.csv``)
and ``vuelos_20.json``.

Usage (from uld_planner/):
    PYTHONPATH=src python research/blueberries/flights20.py
"""

from __future__ import annotations

import csv
import importlib.util
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
PKG = HERE.parents[1]
DEMAND20 = HERE / "demanda_20_vuelos.csv"
FLIGHTS20 = HERE / "vuelos_20.json"


def _calibration():
    spec = importlib.util.spec_from_file_location("calibration_script", PKG / "scripts" / "calibration.py")
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(PKG / "scripts"))
    spec.loader.exec_module(module)
    return module


def prepare() -> list:
    cal = _calibration()
    table = pd.read_csv(PKG / "calibration" / "vuelos.csv", dtype={"flight": str})
    cand = table[table["status"].isin(["candidate", "C1", "C2", "C3", "C4"])].sort_values("chw_kg", ascending=False).reset_index(drop=True)
    assert len(cand) == 20, len(cand)
    scenarios = []
    for i, f in cand.iterrows():
        s = cal.scenario(f"F{i + 1:02d}", f, "")
        s["calibration_id"] = f["status"] if f["status"] != "candidate" else None
        s["waybills_without_weights"] = int(f["waybills_without_weights"])
        del s["flight"]
        scenarios.append(s)
    cal.demand(scenarios).to_csv(DEMAND20, index=False)
    FLIGHTS20.write_text(json.dumps(scenarios, indent=1, default=float), encoding="utf8")
    # The four calibration flights come out exactly as in calibration/demanda_calibracion.csv.
    old = {(r["Corrida"], r["Item_ID"].split("_")[-1], r["Clase"]): r for r in csv.DictReader((PKG / "calibration" / "demanda_calibracion.csv").open(encoding="utf8"))}
    new = {(r["Corrida"], r["Item_ID"].split("_")[-1], r["Clase"]): r for r in csv.DictReader(DEMAND20.open(encoding="utf8"))}
    fields = 0
    for s in scenarios:
        if s["calibration_id"]:
            for run in ("R1", "R2"):
                for (rid, t, cls), r in new.items():
                    if rid == f"{s['id']}_{run}":
                        o = old[(f"{s['calibration_id']}_{run}", t, cls)]
                        for k in ("Cantidad", "Largo (cm)", "Ancho (cm)", "Alto (cm)", "Peso bruto (kg)", "Payload disponible 22 PAG (kg)"):
                            assert abs(float(r[k]) - float(o[k])) < 1e-9, (s["id"], rid, t, k)
                            fields += 1
    print(f"20 flights prepared; the four calibration flights equal calibration/demanda_calibracion.csv ({fields} fields, 0 differences)")
    return scenarios


if __name__ == "__main__":
    for s in prepare():
        print(s["id"], s["calibration_id"] or "  ", s["date"], f"share {s['share_of_aircraft_target']:.3f} k_vol {s['k_vol']:.3f} k_weight {s['k_weight']:.3f}",
              f"boxes22 {sum(s['boxes_22'].values())} vol22 {s['volume_22_m3']:.1f} m3 payload22 {s['payload_22_kg']:.0f} noW {s['waybills_without_weights']}")
