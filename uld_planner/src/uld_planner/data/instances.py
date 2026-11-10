"""Model instances: historical flights (backtest) and synthetic test instances.

Synthetic instances follow Step 2 of the methodology: the dimensioned aliases form the
box catalog and a typical waybill has a median of nine box variants.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

from ..models import FLOWER, BoxType
from .catalog import build_catalog, dimension_lines
from .loader import RawData


@dataclass
class Instance:
    name: str
    types: Dict[str, BoxType]
    demand: Dict[str, int]
    meta: dict = field(default_factory=dict)

    @property
    def boxes(self) -> int:
        return int(sum(self.demand.values()))

    @property
    def volume_m3(self) -> float:
        return sum(self.types[t].volume * q for t, q in self.demand.items()) / 1e6

    @property
    def weight_kg(self) -> float:
        return sum(self.types[t].weight * q for t, q in self.demand.items())


def instance_from_lines(name: str, ln: pd.DataFrame, orientation: str = "upright") -> Instance:
    """Group dimensioned packing lines into box types by alias, denomination and height
    (imputed heights differ by calibration group); weight is the average per box."""
    ln = ln[ln["box_cm3"].notna() & (ln["PiezasDespachadas"] > 0)].copy()
    ln["tkey"] = ln["Alias"] + "|" + ln["TipoCaja"]
    imp = ln["dim_source"] == "proxy"
    ln.loc[imp, "tkey"] = ln.loc[imp, "tkey"] + "|h" + ln.loc[imp, "H"].round(1).astype(str)
    types: Dict[str, BoxType] = {}
    demand: Dict[str, int] = {}
    for key, g in ln.groupby("tkey"):
        q = int(g["PiezasDespachadas"].sum())
        w = float(np.average(g["box_kg"], weights=g["PiezasDespachadas"]))
        r = g.iloc[0]
        types[key] = BoxType(
            id=key, length=float(r.L), width=float(r.W), height=float(round(r.H, 2)), weight=w, product=FLOWER,
            priority=0, fbe=float(r.eqPorFull), orientation=orientation, name=str(r.Alias), group=str(r.dim_source),
        )
        demand[key] = q
    meta = {
        "boxes_in_instance": int(sum(demand.values())),
        "imputed_boxes": int(ln.loc[imp, "PiezasDespachadas"].sum()),
        "types": len(types),
    }
    return Instance(name, types, demand, meta)


def flight_instance(
    raw: RawData,
    flight_key: str,
    impute: str = "proxy_calibrated",
    divisor: float = 6000.0,
    catalog: Optional[pd.DataFrame] = None,
    calibrate: str = "flight",
) -> Instance:
    """Every box on the waybills of one flight instance ('YYYY-MM-DD FLIGHT').
    ``calibrate`` is "flight" (one calibration factor per flight) or "waybill"."""
    awbs = raw.flights.loc[raw.flights["flight_key"] == flight_key, "awb"].tolist()
    if not awbs:
        raise KeyError(f"unknown flight {flight_key!r}")
    catalog = catalog if catalog is not None else build_catalog(raw.lines)
    sub = raw.lines[raw.lines["AWB"].isin(awbs)].assign(_flight=flight_key)
    ln = dimension_lines(sub, raw.awb, catalog, impute, divisor, "_flight" if calibrate == "flight" else "AWB")
    inst = instance_from_lines(flight_key, ln)
    tot = raw.awb[raw.awb["awb"].isin(awbs)]
    inst.meta.update({
        "awbs": awbs,
        "boxes_on_waybills": int(ln["PiezasDespachadas"].sum()),
        "gross_kg": float(tot["gross_kg"].sum()),
        "volumetric_kg": float(tot["volumetric_kg"].sum()),
        "billed_m3": float(tot["volumetric_kg"].sum() * divisor / 1e6),
        "impute": impute,
    })
    return inst


def synthetic_instance(
    catalog: pd.DataFrame,
    n_boxes: int,
    n_variants: int = 9,
    density_kg_m3: float = 137.4,
    seed: int = 0,
    orientation: str = "upright",
) -> Instance:
    """Random instance drawn from the dimensioned aliases, weighted by boxes shipped."""
    rng = np.random.default_rng(seed)
    known = catalog[catalog["dim_source"] == "alias"].reset_index(drop=True)
    k = min(n_variants, len(known), n_boxes)
    p = known["boxes"] / known["boxes"].sum()
    pick = rng.choice(len(known), size=k, replace=False, p=p)
    share = rng.dirichlet(np.ones(k))
    counts = np.maximum(1, np.floor(share * (n_boxes - k)).astype(int) + 1)
    while counts.sum() > n_boxes:
        counts[np.argmax(counts)] -= 1
    while counts.sum() < n_boxes:
        counts[rng.integers(k)] += 1
    types, demand = {}, {}
    for i, c in zip(pick, counts):
        r = known.iloc[i]
        tid = f"{r.alias}|{r.denomination}"
        vol = r.L * r.W * r.H
        types[tid] = BoxType(tid, float(r.L), float(r.W), float(r.H), density_kg_m3 * vol / 1e6, FLOWER, 0,
                             float(r["eq"]), orientation=orientation, name=str(r.alias))
        demand[tid] = int(c)
    return Instance(f"synthetic_n{n_boxes}_s{seed}", types, demand, {"seed": seed, "density_kg_m3": density_kg_m3})


def flight_keys(raw: RawData, resolvable_only: bool = True) -> List[str]:
    f = raw.flights
    if resolvable_only:
        f = f[f["flight_resolvable"]]
    return sorted(f["flight_key"].unique())
