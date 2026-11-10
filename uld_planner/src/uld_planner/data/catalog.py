"""Box catalog built from the packing lines.

Only 35 of 90 aliases carry their dimensions in the name (32.4% of boxes). For the
rest, three imputation modes exist, all reported as assumptions:
  * ``none``: boxes without dimensions are left out of the instance;
  * ``proxy``: they take the shape of the most shipped dimensioned alias of the same
    denomination (third and fifth boxes, which have no dimensioned alias, take the half
    box footprint with a height interpolated by full box equivalent);
  * ``proxy_calibrated``: as ``proxy``, with the height of imputed boxes scaled per
    waybill so that the waybill's box volume matches the volume implied by its billed
    volumetric weight (volumetric kg x divisor).
Weight per box is not recorded; each waybill's gross weight is spread over its boxes in
proportion to volume (uniform density inside a waybill; the density interquartile range
is 130 to 146 kg/m3 across waybills).
"""

from __future__ import annotations

import re
from typing import Dict, Optional, Tuple

import numpy as np
import pandas as pd

DIM_RE = re.compile(r"(\d+(?:[.,]\d+)?)\s*[xX\*]\s*(\d+(?:[.,]\d+)?)\s*[xX\*]\s*(\d+(?:[.,]\d+)?)")
EQ = {"F": 1.0, "H": 0.5, "Q": 0.25, "T": 1 / 3, "O": 0.125, "S": 1 / 6, "K": 0.2}


def parse_dims(alias: str) -> Optional[Tuple[float, float, float]]:
    """Dimensions in cm from an alias such as 'ELITE 70X50X20 FB FLAT'. One alias uses
    millimeters (970X240X105) and two use an asterisk as separator."""
    m = DIM_RE.search(str(alias))
    if not m:
        return None
    d = [float(v.replace(",", ".")) for v in m.groups()]
    if max(d) > 300:
        d = [v / 10 for v in d]
    return (d[0], d[1], d[2])


def build_catalog(lines: pd.DataFrame) -> pd.DataFrame:
    """One row per (alias, denomination) with parsed dimensions and boxes shipped."""
    g = (
        lines.groupby(["Alias", "TipoCaja"], as_index=False)
        .agg(boxes=("PiezasDespachadas", "sum"), fbe=("Full_Despachadas", "sum"), eq=("eqPorFull", "first"),
             lines=("PiezasDespachadas", "size"))
        .rename(columns={"Alias": "alias", "TipoCaja": "denomination"})
    )
    dims = g["alias"].map(parse_dims)
    g["L"] = dims.map(lambda d: d[0] if d else np.nan)
    g["W"] = dims.map(lambda d: d[1] if d else np.nan)
    g["H"] = dims.map(lambda d: d[2] if d else np.nan)
    g["dim_source"] = np.where(dims.notna(), "alias", "missing")
    g["volume_l"] = g["L"] * g["W"] * g["H"] / 1000
    return g.sort_values("boxes", ascending=False).reset_index(drop=True)


def proxy_shapes(catalog: pd.DataFrame) -> pd.DataFrame:
    """Proxy shape per denomination: the most shipped dimensioned alias of that
    denomination. Denominations with none (T, K) are interpolated by full box
    equivalent between the neighbouring denominations, on the half box footprint."""
    known = catalog[catalog["dim_source"] == "alias"]
    rows = {}
    for den, grp in known.groupby("denomination"):
        top = grp.sort_values("boxes", ascending=False).iloc[0]
        rows[den] = dict(denomination=den, L=top.L, W=top.W, H=top.H, volume_l=top.volume_l,
                         proxy_from=top.alias, method="most shipped dimensioned alias")
    by_eq = sorted(((EQ[d], d) for d in rows), key=lambda t: t[0])
    for den in sorted(set(catalog["denomination"]) - set(rows)):
        e = EQ.get(den)
        if e is None or len(by_eq) < 2:
            continue
        lower = max((t for t in by_eq if t[0] <= e), default=by_eq[0])
        upper = min((t for t in by_eq if t[0] >= e), default=by_eq[-1])
        vl, vu = rows[lower[1]]["volume_l"], rows[upper[1]]["volume_l"]
        vol = vl if upper[0] == lower[0] else vl + (e - lower[0]) / (upper[0] - lower[0]) * (vu - vl)
        base = rows.get("H") or rows[upper[1]]
        H = vol * 1000 / (base["L"] * base["W"])
        rows[den] = dict(denomination=den, L=base["L"], W=base["W"], H=round(H, 1), volume_l=vol,
                         proxy_from=f"interpolated between {lower[1]} and {upper[1]}", method="interpolated by full box equivalent")
    return pd.DataFrame(rows.values()).sort_values("denomination").reset_index(drop=True)


def dimension_lines(
    lines: pd.DataFrame,
    awb: pd.DataFrame,
    catalog: pd.DataFrame,
    impute: str = "proxy_calibrated",
    divisor: float = 6000.0,
    calibrate_by: str = "AWB",
) -> pd.DataFrame:
    """Attach L, W, H, volume and an estimated weight per box to every packing line.

    Returns the lines with columns L, W, H, box_cm3, box_kg, dim_source and a
    calibration factor (1.0 when not calibrated). ``calibrate_by`` names the column whose
    groups are calibrated together: "AWB" (per waybill) or a flight label, which keeps
    one height per alias on a flight and so fewer box types."""
    if impute not in ("none", "proxy", "proxy_calibrated"):
        raise ValueError("impute must be none, proxy or proxy_calibrated")
    cat = catalog.set_index(["alias", "denomination"])
    ln = lines.copy()
    key = list(zip(ln["Alias"], ln["TipoCaja"]))
    ln["L"] = [cat.at[k, "L"] for k in key]
    ln["W"] = [cat.at[k, "W"] for k in key]
    ln["H"] = [cat.at[k, "H"] for k in key]
    ln["dim_source"] = np.where(ln["L"].notna(), "alias", "missing")
    if impute != "none":
        px = proxy_shapes(catalog).set_index("denomination")
        miss = ln["L"].isna() & ln["TipoCaja"].isin(px.index)
        for c in ("L", "W", "H"):
            ln.loc[miss, c] = ln.loc[miss, "TipoCaja"].map(px[c])
        ln.loc[miss, "dim_source"] = "proxy"
    ln["box_cm3"] = ln["L"] * ln["W"] * ln["H"]
    ln["calibration"] = 1.0
    tot = awb.set_index("awb")
    if impute == "proxy_calibrated":
        imp = ln["dim_source"] == "proxy"
        vol = ln["box_cm3"] * ln["PiezasDespachadas"]
        grp = ln[calibrate_by]
        known = vol.where(~imp, 0).groupby(grp).sum()
        proxy = vol.where(imp, 0).groupby(grp).sum()
        awb_of = ln.groupby(grp)["AWB"].unique()
        target = pd.Series({g: tot["volumetric_kg"].reindex(a).sum() * divisor for g, a in awb_of.items()})
        factor = ((target - known) / proxy.replace(0, np.nan)).clip(0.5, 2.0).fillna(1.0)
        ln["calibration"] = np.where(imp, grp.map(factor), 1.0)
        ln.loc[imp, "H"] = ln.loc[imp, "H"] * ln.loc[imp, "calibration"]
        ln["box_cm3"] = ln["L"] * ln["W"] * ln["H"]
    gross = ln["AWB"].map(tot["gross_kg"])
    if impute == "none":
        # Boxes without dimensions are dropped, so weight comes from the waybill density.
        density = gross / (ln["AWB"].map(tot["volumetric_kg"]) * divisor)
        ln["box_kg"] = density * ln["box_cm3"]
        return ln
    vol = ln["box_cm3"] * ln["PiezasDespachadas"]
    vsum = vol.groupby(ln["AWB"]).transform("sum")
    ln["box_kg"] = np.where(vsum > 0, gross * ln["box_cm3"] / vsum, np.nan)
    return ln


def calibration_report(ln: pd.DataFrame, awb: pd.DataFrame, divisor: float = 6000.0) -> pd.DataFrame:
    """Per waybill: box volume from dimensions (known plus imputed) against the volume
    implied by the billed volumetric weight."""
    vol = (ln["box_cm3"] * ln["PiezasDespachadas"]).groupby(ln["AWB"]).sum() / 1e6
    known_boxes = ln.loc[ln["dim_source"] == "alias", "PiezasDespachadas"].groupby(ln["AWB"]).sum()
    boxes = ln["PiezasDespachadas"].groupby(ln["AWB"]).sum()
    out = pd.DataFrame({"model_m3": vol, "boxes": boxes, "dimensioned_share": (known_boxes / boxes).fillna(0.0)})
    out["billed_m3"] = awb.set_index("awb")["volumetric_kg"].reindex(out.index) * divisor / 1e6
    out["ratio"] = out["model_m3"] / out["billed_m3"]
    return out.reset_index().rename(columns={"AWB": "awb"})
