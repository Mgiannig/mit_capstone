"""Real flights with real box dimensions as runs for the simulators (19 November 2026).

Same logic as the calibration of Delivery 3 (``calibracion_vuelos_reales_v1_1.xlsx``), with
the boxes of ``research/real_catalog`` instead of the modular catalog:

* the 22 contours of the main deck get 70.8% of every box size of the flight (assumption of
  Delivery 3: the flight was filled evenly); the rest of the aircraft only counts as weight;
* R1 = what flew, every box mandatory; R2 = R1 plus optional boxes of the same mix until the
  pool holds the volume of the 22 contours plus 5% of the free volume;
* the weight of a box is its full box equivalent times the gross kg per FE of the flight.
Length and width are rounded to the centimeter (the grid of the new simulator), height to
the millimeter. Nothing is rescaled to the billed volume: the sizes are the real ones.
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Dict

import pandas as pd

from uld_planner.models import FLOWER, BoxType

HERE = Path(__file__).resolve().parent
CAT = HERE.parent / "real_catalog"
SHARE_22 = 45804 / 64707          # 22 contours over the whole aircraft (chargeable weight target)
PAYLOAD = 52480.0
VOLUME_22_M3 = 298.397
SLACK = 0.05
FLIGHTS = {"C1": "2026-01-30 QT-4012", "C2": "2026-04-26 M2-0252", "C3": "2026-04-30 L72818", "C4": "2026-04-21 21 7792"}


def flights() -> pd.DataFrame:
    return pd.read_csv(CAT / "vuelos.csv").set_index("flight")


def real_flight_run(flight: str, extra: bool = False, share: float = SHARE_22) -> dict:
    flight = FLIGHTS.get(flight, flight)
    fb = pd.read_csv(CAT / "vuelos_cajas.csv")
    fb = fb[fb["flight"] == flight].copy()
    f = flights().loc[flight]
    kg_fe = f["gross_kg"] / f["fe"]
    fb["Lr"], fb["Wr"], fb["Hr"] = fb["L"].round(0), fb["W"].round(0), fb["H"].round(1)
    g = fb.groupby(["Lr", "Wr", "Hr"]).agg(boxes=("boxes", "sum"), fe=("fe", "sum")).reset_index()
    types: Dict[str, BoxType] = {}
    demand: Dict[str, int] = {}
    real = set()
    for r in g.itertuples(index=False):
        q = int(round(r.boxes * share))
        if q <= 0:
            continue
        tid = f"B{int(r.Lr)}x{int(r.Wr)}x{r.Hr:g}"
        types[tid] = BoxType(id=tid, product=FLOWER, priority=0, fbe=r.fe / r.boxes, orientation="upright", name=tid,
                             length=float(r.Lr), width=float(r.Wr), height=float(r.Hr), weight=kg_fe * r.fe / r.boxes)
        demand[tid] = q
        real.add(tid)
    vol_real = sum(types[t].volume * q for t, q in demand.items()) / 1e6
    kg_real = sum(types[t].weight * q for t, q in demand.items())
    payload = PAYLOAD - (f["gross_kg"] - kg_real)
    if extra:
        k = max(0.0, (VOLUME_22_M3 - vol_real) * (1 + SLACK) / vol_real)
        for t in list(real):
            q = int(round(demand[t] * k))
            if q > 0:
                b = types[t]
                types[t + "_X"] = BoxType(id=t + "_X", product=FLOWER, priority=1, fbe=b.fbe, orientation="upright", name=b.name,
                                          length=b.length, width=b.width, height=b.height, weight=b.weight)
                demand[t + "_X"] = q
    return dict(types=types, demand=demand, real=real, payload=payload, volume_m3=VOLUME_22_M3,
                flight=flight, real_volume_m3=vol_real, real_kg=kg_real, real_boxes=sum(demand[t] for t in real))


if __name__ == "__main__":
    for c in FLIGHTS:
        r = real_flight_run(c)
        r2 = real_flight_run(c, extra=True)
        bases = {(b.length, b.width) for b in r["types"].values()}
        print(c, r["flight"], "| sizes", len(r["types"]), "bases", len(bases), "| boxes", r["real_boxes"], "| volume m3", round(r["real_volume_m3"], 1),
              f"({r['real_volume_m3'] / VOLUME_22_M3:.1%} of the 22 contours)", "| kg", round(r["real_kg"]), "payload", round(r["payload"]),
              "| R2 boxes", sum(r2["demand"].values()))


def catalog_run(n_bases=None, seed: int = 0, n_fill: float = 1.05) -> dict:
    """A flight drawn from the whole real catalog, in proportion to the boxes shipped, with
    only the ``n_bases`` bases (length by width, cm) that ship the most volume; the pool holds
    ``n_fill`` times the volume of the 22 contours. Geometry only: no payload limit, and the
    weight of a box is its volume times 137 kg per m3 (gross weight over volume of the data)."""
    import random
    cat = pd.read_csv(CAT / "catalogo_real.csv")
    cat["Lr"], cat["Wr"], cat["Hr"] = cat["L"].round(0), cat["W"].round(0), cat["H"].round(1)
    g = cat.groupby(["Lr", "Wr", "Hr"], as_index=False)["boxes"].sum()
    g["vol"] = g["Lr"] * g["Wr"] * g["Hr"]
    if n_bases is not None:
        top = (g["vol"] * g["boxes"]).groupby([g["Lr"], g["Wr"]]).sum().sort_values(ascending=False).index[:n_bases]
        g = g[[b in set(top) for b in zip(g["Lr"], g["Wr"])]].reset_index(drop=True)
    target = n_fill * VOLUME_22_M3 * 1e6
    n = int(round(target / ((g["vol"] * g["boxes"]).sum() / g["boxes"].sum())))
    rng = random.Random(seed)
    types: Dict[str, BoxType] = {}
    demand: Dict[str, int] = {}
    for i in rng.choices(range(len(g)), weights=g["boxes"].tolist(), k=n):
        r = g.iloc[i]
        tid = f"B{int(r.Lr)}x{int(r.Wr)}x{r.Hr:g}"
        if tid not in types:
            types[tid] = BoxType(id=tid, product=FLOWER, priority=0, fbe=1.0, orientation="upright", name=tid,
                                 length=float(r.Lr), width=float(r.Wr), height=float(r.Hr), weight=float(r.vol) * 137e-6)
        demand[tid] = demand.get(tid, 0) + 1
    return dict(types=types, demand=demand, real=set(types), payload=math.inf, volume_m3=VOLUME_22_M3,
                bases=len({(b.length, b.width) for b in types.values()}), sizes=len(types))
