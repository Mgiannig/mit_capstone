"""Baseline per waybill and per flight (Step 2 of the methodology).

Reproduces the team's data findings (16 September 2026): 264 waybills, 243,446 boxes,
gross 1,829,396 kg, volumetric 2,218,790 kg, chargeable 2,220,556 kg, volumetric above
gross on 254 waybills. Volume is derived as volumetric weight times the divisor, which
is an assumption confirmed only on seven fully dimensioned waybills.
"""

from __future__ import annotations

from typing import Dict

import numpy as np
import pandas as pd

from ..economics import berry_kg_to_absorb_air, break_even_density
from .loader import RawData


def waybill_baseline(raw: RawData, divisor: float = 6000.0) -> pd.DataFrame:
    ln = raw.lines
    boxes = ln.groupby("AWB")["PiezasDespachadas"].sum().rename("boxes")
    fbe = ln.groupby("AWB")["Full_Despachadas"].sum().rename("fbe")
    has_dims = ln["Alias"].str.contains(r"\d+(?:[.,]\d+)?\s*[xX\*]\s*\d", regex=True)
    dim_boxes = ln.loc[has_dims, "PiezasDespachadas"].groupby(ln["AWB"]).sum().rename("dimensioned_boxes")
    variants = ln.groupby("AWB")["Alias"].nunique().rename("box_variants")
    wb = raw.awb.set_index("awb").join([boxes, fbe, dim_boxes, variants]).fillna({"dimensioned_boxes": 0})
    fl = raw.flights.set_index("awb")[["date", "no_vuelo", "flight", "flight_key", "flight_resolvable"]]
    wb = wb.join(fl)
    wb["m3"] = wb["volumetric_kg"] * divisor / 1e6
    wb["density_kg_m3"] = wb["gross_kg"] / wb["m3"]
    wb["paid_air_kg"] = (wb["chargeable_kg"] - wb["gross_kg"]).clip(lower=0)
    wb["pct_chargeable_air"] = 100 * wb["paid_air_kg"] / wb["chargeable_kg"]
    wb["volume_limited"] = wb["volumetric_kg"] > wb["gross_kg"]
    wb["dimensioned_share"] = wb["dimensioned_boxes"] / wb["boxes"]
    wb["break_even_kg_m3"] = break_even_density(divisor)
    return wb.reset_index().rename(columns={"index": "awb"})


def flight_baseline(wb: pd.DataFrame) -> pd.DataFrame:
    g = wb.groupby("flight_key", as_index=False).agg(
        date=("date", "first"),
        flight=("flight", "first"),
        recorded_as=("no_vuelo", lambda s: " | ".join(sorted(set(s)))),
        resolvable=("flight_resolvable", "all"),
        awbs=("awb", "count"),
        boxes=("boxes", "sum"),
        fbe=("fbe", "sum"),
        gross_kg=("gross_kg", "sum"),
        volumetric_kg=("volumetric_kg", "sum"),
        chargeable_kg=("chargeable_kg", "sum"),
        m3=("m3", "sum"),
        dimensioned_boxes=("dimensioned_boxes", "sum"),
    )
    g["density_kg_m3"] = g["gross_kg"] / g["m3"]
    g["pct_chargeable_air"] = 100 * (g["chargeable_kg"] - g["gross_kg"]) / g["chargeable_kg"]
    g["dimensioned_share"] = g["dimensioned_boxes"] / g["boxes"]
    return g.sort_values(["date", "flight"]).reset_index(drop=True)


def totals(wb: pd.DataFrame) -> Dict[str, float]:
    return {
        "waybills": int(len(wb)),
        "boxes": int(wb["boxes"].sum()),
        "fbe": float(wb["fbe"].sum()),
        "gross_kg": float(wb["gross_kg"].sum()),
        "volumetric_kg": float(wb["volumetric_kg"].sum()),
        "chargeable_kg": float(wb["chargeable_kg"].sum()),
        "paid_air_kg": float((wb["chargeable_kg"] - wb["gross_kg"]).sum()),
        "volume_limited_waybills": int(wb["volume_limited"].sum()),
        "m3": float(wb["m3"].sum()),
        "density_kg_m3": float(wb["gross_kg"].sum() / wb["m3"].sum()),
        "density_iqr": [float(wb["density_kg_m3"].quantile(0.25)), float(wb["density_kg_m3"].quantile(0.75))],
        "flight_instances": int(wb["flight_key"].nunique()),
        "dimensioned_box_share": float(wb["dimensioned_boxes"].sum() / wb["boxes"].sum()),
    }


def ballast_table(wb: pd.DataFrame, berry_densities=(150.0, 200.0, 250.0, 300.0), divisor: float = 6000.0) -> pd.DataFrame:
    """For each assumed blueberry density: blueberry weight that would absorb all paid
    air of the period if consolidated on the flower waybills, and the saving per kg."""
    rows = []
    be = break_even_density(divisor)
    air = float((wb["volumetric_kg"] - wb["gross_kg"]).clip(lower=0).sum())
    for rho in berry_densities:
        k = be / rho
        need = sum(berry_kg_to_absorb_air(g, v, rho, divisor) for g, v in zip(wb["gross_kg"], wb["volumetric_kg"]))
        rows.append({
            "berry_density_kg_m3": rho,
            "chargeable_saved_per_berry_kg": max(0.0, 1 - k),
            "paid_air_kg_period": air,
            "berry_kg_to_absorb_all_air": need if k < 1 else np.nan,
        })
    return pd.DataFrame(rows)
