"""Calibration of the stage one heuristic against real flights (Delivery 3).

Reads the runs of ``calibracion_vuelos_reales_v1_1.xlsx`` (sheet Demanda_calibracion:
C1_R1 ... C4_R2) and builds the 22 side by side main deck contours for each one with
version 0 of the heuristic (greedy columns), flowers only, exactly as the scenario
runner does (contour PAG_MD767_ELITE, no tare, payload of the run).

Real boxes get priority 0 and the optional extra boxes priority 1, so the builder
looks at every real box type before any extra box. Nothing in the package is changed.

Usage (from uld_planner/):
    PYTHONPATH=src python scripts/d3_calibration.py [workbook] [--out results.json] [--png DIR]
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import replace
from pathlib import Path

import pandas as pd

from uld_planner.config import load_ulds
from uld_planner.metrics import uld_metrics
from uld_planner.models import FLOWER, BoxType, PackingRules, ULDSlot
from uld_planner.service import build_contours

ROOT = Path(__file__).resolve().parents[2]
WORKBOOK = ROOT / "calibracion_vuelos_reales_v1_1.xlsx"
ULD = "PAG_MD767_ELITE"
POSITIONS = 22
DIVISOR = 6000.0


def sheet(path: Path, name: str, first_header: str) -> pd.DataFrame:
    raw = pd.read_excel(path, sheet_name=name, header=None)
    i = raw.index[raw[0] == first_header][0]
    d = raw.iloc[i + 1:].copy()
    d.columns = raw.iloc[i].tolist()
    return d[d[first_header].notna()].reset_index(drop=True)


def run(run_id: str, rows: pd.DataFrame, fbe: dict, volume_md_m3: float, order: str = "size", seed: int = 0):
    types, demand, kind = {}, {}, {}
    payload = float(rows["Payload disponible 22 PAG (kg)"].iloc[0])
    for r in rows.itertuples(index=False):
        item, cls, qty = str(r[2]), str(r[3]), int(r[5])
        extra = cls != "FLOR_REAL"
        tid = item + ("_X" if extra else "")
        letter = item.split("_")[-1]
        types[tid] = BoxType(id=tid, product=FLOWER, priority=1 if extra else 0, fbe=float(fbe[letter]),
                             orientation="upright", name=f"{letter} ({'extra' if extra else 'real'})",
                             length=float(r[7]), width=float(r[8]), height=float(r[9]), weight=float(r[10]))
        demand[tid] = qty
        kind[tid] = "extra" if extra else "real"
    uld = replace(load_ulds()[ULD], tare_kg=0.0)
    slots = [ULDSlot(f"PAG{i + 1:02d}", uld) for i in range(POSITIONS)]
    plan = build_contours(types, demand, PackingRules(), slots, [], None, payload, None, None, order=order, seed=seed)
    loaded = plan.loaded_counts()
    used = [u for u in plan.ulds if u.placements]
    per = [uld_metrics(u, plan) for u in used]
    cm3 = sum(types[t].volume * q for t, q in loaded.items())
    kg = sum(types[t].weight * q for t, q in loaded.items())
    real_dem = sum(q for t, q in demand.items() if kind[t] == "real")
    real_load = sum(q for t, q in loaded.items() if kind[t] == "real")
    extra_dem = sum(q for t, q in demand.items() if kind[t] == "extra")
    extra_load = sum(q for t, q in loaded.items() if kind[t] == "extra")
    left = {t: q for t, q in plan.unplaced.items() if q > 0}
    if not left:
        stop = "demand exhausted (every box loaded)"
    elif payload - kg < min(types[t].weight for t in left):
        stop = "payload"
    else:
        stop = "space (no box left fits in the contours)"
    # Fill of each used contour, to see whether the last one is partial.
    fills = [m["volume_utilization"] for m in per]
    return plan, {
        "run": run_id,
        "scenario": run_id.split("_")[0],
        "order": order,
        "seed": seed if order == "arrival" else None,
        "real_boxes_demand": int(real_dem),
        "real_boxes_loaded": int(real_load),
        "extra_boxes_demand": int(extra_dem),
        "extra_boxes_loaded": int(extra_load),
        "contours_used": len(used),
        "volume_m3": round(cm3 / 1e6, 3),
        "volume_used_share": round(cm3 / 1e6 / volume_md_m3, 4),
        "chw_md_kg": round(cm3 / DIVISOR, 1),
        "gross_md_kg": round(kg, 1),
        "payload_md_kg": round(payload, 1),
        "payload_left_kg": round(payload - kg, 1),
        "fbe_loaded": round(sum(types[t].fbe * q for t, q in loaded.items()), 1),
        "stopped_by": stop,
        "min_contour_fill": round(min(fills), 4) if fills else None,
        "mean_fill_full_contours": round(sum(sorted(fills, reverse=True)[:max(1, len(fills) - 1)]) / max(1, len(fills) - 1), 4) if fills else None,
        "contour_fills": [round(f, 3) for f in fills],
        "contour_chw_kg": [round(u.cargo_volume / DIVISOR, 1) for u in used],
        "contour_boxes": [len(u.placements) for u in used],
        "max_contour_gross_kg": round(max((u.gross_weight for u in used), default=0.0), 1),
        "max_cg_offset_pct": round(max((max(abs(m["cg_offset_x_pct"]), abs(m["cg_offset_y_pct"])) for m in per), default=0.0), 1),
        "contours_with_violations": sum(1 for m in per if m["violations"]),
        "violations": sorted({v for m in per for v in m["violations"]}),
        "loaded_by_type": dict(sorted(loaded.items())),
        "left_by_type": dict(sorted(left.items())),
        "runtime_s": round(plan.runtime_s, 3),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workbook", nargs="?", default=str(WORKBOOK))
    ap.add_argument("--out", default=None)
    ap.add_argument("--order", choices=["size", "arrival"], default="size")
    ap.add_argument("--seeds", type=int, default=1)
    ap.add_argument("--payload-add", type=float, default=0.0, help="kg added to the payload of every run (sensitivity)")
    ap.add_argument("--png", default=None, help="folder for one image per contour")
    a = ap.parse_args(argv)
    wb = Path(a.workbook)
    fbe = sheet(wb, "Catalogo", "Tipo").set_index("Tipo")["Factor FE"].to_dict()
    par = sheet(wb, "Parametros", "Parámetro").set_index("Parámetro")["Valor"]
    vol = float(par["Volumen geométrico 22 PAG"])
    d = sheet(wb, "Demanda_calibracion", "Corrida")
    d = d[d["Cantidad"] > 0]
    if a.payload_add:
        d = d.copy()
        d["Payload disponible 22 PAG (kg)"] = d["Payload disponible 22 PAG (kg)"].astype(float) + a.payload_add
    out = []
    for rid, g in d.groupby("Corrida", sort=False):
        for seed in range(a.seeds if a.order == "arrival" else 1):
            plan, m = run(str(rid), g, fbe, vol, a.order, seed)
            out.append(m)
            if a.png:
                from uld_planner.viz import save_uld_png
                for u in plan.ulds:
                    if u.placements:
                        save_uld_png(u, plan, Path(a.png) / str(rid) / f"{u.uld_id}.png")
    text = json.dumps(out, indent=2, ensure_ascii=False)
    if a.out:
        Path(a.out).write_text(text, encoding="utf8")
    keys = ["run", "real_boxes_demand", "real_boxes_loaded", "extra_boxes_loaded", "contours_used", "volume_used_share",
            "chw_md_kg", "gross_md_kg", "payload_left_kg", "stopped_by", "max_cg_offset_pct", "contours_with_violations"]
    print(" | ".join(keys))
    for m in out:
        print(" | ".join(str(m[k]) for k in keys))
    return out


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
