"""Real box catalog and real flights with dimensions (19 November 2026).

NOT part of the package. Joins the sponsor's files and writes, next to this script:

* ``catalogo_real.csv``   one row per box size (cm) with boxes, FE and where the size comes from
* ``alias_a_medidas.csv`` the box each alias stands for and how it was resolved
* ``vuelos_cajas.csv``    boxes of every flight (date + flight number) by size
* ``vuelos.csv``          one row per flight: boxes, volume, billed weights, coverage

Where a line's dimensions come from, in this order:
  master        dry code of ``tipo_caja.xlsx`` (inches -> cm)
  alias_name    dimensions written in the alias (``uld_planner/outputs/box_catalog.csv``)
  alias_to_code the dry code that the same alias carries on at least 90% of its dry boxes
  alias_weak    as above with a share under 90% (low confidence)
  modular       no information: the Delivery 3 catalog for the denomination of the line
The codes whose master denomination is W (wet pack) are not used as dimensions: against the
billed volumetric weight they are off by a factor of 2.3, while the alias is right.

Run from anywhere:  python3 build.py
"""
from __future__ import annotations

import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
IN = 2.54
MODULAR = {"F": (100, 50, 21), "H": (100, 25, 21), "Q": (100, 25, 10.5), "T": (100, 33, 10.5), "O": (100, 12.5, 10.5)}
B = "PiezasDespachadas"


def key(s: pd.Series) -> pd.Series:
    return s.astype(str).str.strip().str.upper()


def load() -> pd.DataFrame:
    sd = pd.read_excel(ROOT / "data" / "shipment_detail.xlsx")
    tb = pd.read_excel(ROOT / "shipment_typebox.xlsx")
    ma = pd.read_excel(ROOT / "tipo_caja.xlsx")
    ma["code"] = key(ma["tipocajadetalle"])
    ma = ma.drop_duplicates("code").set_index("code")
    tb["code"] = key(tb["tipowet"])
    tb["known"] = tb["code"].isin(ma.index)
    tb = tb.sort_values("known", ascending=False).drop_duplicates(["numped", "item"])
    m = sd.merge(tb[["numped", "item", "code", "known"]], left_on=["Pedido", "Item"], right_on=["numped", "item"], how="left")
    assert len(m) == len(sd)
    m["known"] = m["known"].fillna(False).astype(bool)
    m["den"] = m["code"].map(ma["tipocaja"])
    m["dry"] = m["known"] & m["den"].ne("W")
    for c in ("Lenght", "Width", "Height"):
        m[c] = m["code"].map(ma[c]) * IN
    # dimensions written in the alias
    cat = pd.read_csv(ROOT / "uld_planner" / "outputs" / "box_catalog.csv")
    cat = cat[cat["dim_source"] == "alias"].copy()
    cat["alias_k"] = key(cat["alias"])
    cat = cat.drop_duplicates("alias_k").set_index("alias_k")
    m["alias_k"] = key(m["Alias"])
    # the dry code each alias carries
    d = m[m["dry"]].groupby(["alias_k", "code"])[B].sum().reset_index().sort_values(B, ascending=False)
    top = d.drop_duplicates("alias_k").set_index("alias_k")
    top["share"] = top[B] / d.groupby("alias_k")[B].sum()
    L, W, H, src = [], [], [], []
    for r in m.itertuples(index=False):
        if r.dry:
            v = (r.Lenght, r.Width, r.Height, "master")
        elif r.alias_k in cat.index:
            q = cat.loc[r.alias_k]
            v = (q.L, q.W, q.H, "alias_name")
        elif r.alias_k in top.index:
            q = ma.loc[top.at[r.alias_k, "code"]]
            v = (q.Lenght * IN, q.Width * IN, q.Height * IN, "alias_to_code" if top.at[r.alias_k, "share"] >= 0.9 else "alias_weak")
        elif str(r.TipoCaja).strip() in MODULAR:
            v = MODULAR[str(r.TipoCaja).strip()] + ("modular",)
        else:
            v = MODULAR["O"] + ("modular",)
        L.append(max(v[0], v[1])); W.append(min(v[0], v[1])); H.append(v[2]); src.append(v[3])
    m["L"], m["W"], m["H"], m["src"] = np.round(L, 1), np.round(W, 1), np.round(H, 1), src
    m["vol_l"] = m["L"] * m["W"] * m["H"] / 1000
    fl = pd.read_excel(ROOT / "data" / "flight_list.xlsx")
    fl["flight"] = fl["date"].astype(str).str[:10] + " " + fl["no_vuelo"].astype(str).str.strip()
    m["flight"] = m["AWB"].map(fl.drop_duplicates("awb").set_index("awb")["flight"])
    return m


def main():
    m = load()
    tot = m[B].sum()
    print("boxes", int(tot), "| by source %:", (m.groupby("src")[B].sum() / tot * 100).round(1).to_dict())
    m["wetpack"] = np.where(m["Tipo_Empaque"].eq("WetPack"), m[B], 0)
    g = m.groupby(["L", "W", "H"])
    cat = g.agg(boxes=(B, "sum"), fe=("Full_Despachadas", "sum"), wetpack_boxes=("wetpack", "sum"),
                denominations=("TipoCaja", lambda s: "/".join(sorted(set(map(str, s))))),
                sources=("src", lambda s: "/".join(sorted(set(s))))).reset_index()
    cat["vol_l"] = (cat["L"] * cat["W"] * cat["H"] / 1000).round(2)
    cat["share_boxes"] = (cat["boxes"] / tot).round(4)
    cat.sort_values("boxes", ascending=False).to_csv(HERE / "catalogo_real.csv", index=False)
    al = m.groupby(["alias_k", "L", "W", "H", "src"])[B].sum().reset_index().sort_values(B, ascending=False)
    al.to_csv(HERE / "alias_a_medidas.csv", index=False)
    a = pd.read_excel(ROOT / "data" / "awb_detail.xlsx").drop_duplicates("MAWB").set_index("MAWB")
    m["vol_w"] = m[B] * m["vol_l"]
    m["weak"] = np.where(m["src"].isin(["alias_weak", "modular"]), m[B], 0)
    fb = m.groupby(["flight", "L", "W", "H"]).agg(boxes=(B, "sum"), fe=("Full_Despachadas", "sum"), wetpack_boxes=("wetpack", "sum")).reset_index()
    fb.to_csv(HERE / "vuelos_cajas.csv", index=False)
    awb = m.groupby(["flight", "AWB"]).size().reset_index()[["flight", "AWB"]]
    awb["gross_kg"] = awb["AWB"].map(a["AWB_Gross_Weight"]); awb["vol_kg"] = awb["AWB"].map(a["AWB_Volume_Weight"]); awb["chw_kg"] = awb["AWB"].map(a["AWB_Chargeable_Weight"])
    f = m.groupby("flight").agg(boxes=(B, "sum"), fe=("Full_Despachadas", "sum"), vol_m3=("vol_w", lambda s: s.sum() / 1000),
                                weak_boxes=("weak", "sum"), wetpack_boxes=("wetpack", "sum")).join(awb.groupby("flight")[["gross_kg", "vol_kg", "chw_kg"]].sum())
    f["awbs"] = awb.groupby("flight").size()
    f["vol_kg_from_boxes"] = f["vol_m3"] * 1000 / 6
    f["ratio_boxes_to_billed"] = f["vol_kg_from_boxes"] / f["vol_kg"]
    f["sizes"] = fb.groupby("flight").size()
    f.round(3).to_csv(HERE / "vuelos.csv")
    print("sizes", len(cat), "| flights", len(f), "| boxes to billed volumetric weight: total", round(f.vol_kg_from_boxes.sum() / f.vol_kg.sum(), 3),
          "median", round(f.ratio_boxes_to_billed.median(), 3), "min", round(f.ratio_boxes_to_billed.min(), 3), "max", round(f.ratio_boxes_to_billed.max(), 3))


if __name__ == "__main__":
    main()
