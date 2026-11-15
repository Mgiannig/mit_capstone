"""Scenario with 5% of blueberries (Delivery 3), built with the same rule as the team's
test set ``sets_prueba_heuristico_v1.xlsx`` (sheets Escenarios and Demanda), which only
has 0%, 10%, 20% and 30%.

The 5% share is the maximum the sponsor expects on a flight (reported by the team from
its meetings with the sponsor). Every number is derived from the workbook with its own
formulas: cartons rounded to full layers, full pallets plus one partial pallet, and a
flower pool equal to the usable volume plus the workbook's slack, split by the box mix.
Nothing in the workbook or in the package is changed.

Usage (from uld_planner/):
    PYTHONPATH=src python scripts/d3_scenario_5pct.py [--share 0.05] [--out results.json] [--png DIR]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import replace
from pathlib import Path

import openpyxl

from uld_planner.data.scenarios import SCENARIO_FILE, Scenario, load_scenarios
from uld_planner.models import BLUEBERRY, FLOWER, BoxType
from uld_planner.scenarios import run_scenario

PALLET = "P125_ALTO"


def excel_round(x: float) -> int:
    return int(math.floor(x + 0.5))


def roundup(x: float) -> int:
    return int(math.ceil(x - 1e-9))


def derive(share: float, mode: str, wb) -> dict:
    """Blueberry pallets and flower pool of one scenario, as the workbook computes them
    (sheet Escenarios, columns I to AD)."""
    P, I, PA = wb["Parametros"], wb["Items"], wb["Pallets_arandano"]
    par = {P.cell(r, 1).value: P.cell(r, 2).value for r in range(4, P.max_row + 1) if P.cell(r, 1).value}
    items = {I.cell(r, 1).value: r for r in range(5, 12)}
    pal = {PA.cell(r, 1).value: r for r in range(5, 9)}[PALLET]
    box = PA.cell(pal, 2).value
    per_level, levels, per_pallet = PA.cell(pal, 3).value, PA.cell(pal, 7).value, PA.cell(pal, 8).value
    height_full, env_l, env_w, kg_full = PA.cell(pal, 9).value, PA.cell(pal, 10).value, PA.cell(pal, 11).value, PA.cell(pal, 12).value
    m3_full, kg_per_box = PA.cell(pal, 13).value, PA.cell(pal, 15).value
    box_h, box_kg = I.cell(items[box], 8).value, I.cell(items[box], 10).value
    chw_aircraft = par["Capacidad CHW avión completo (767-300F, CAO)"]
    vol_md = par["Volumen geométrico cubierta principal"]
    slack = par["Holgura del pool de flor"]
    skid_h, skid_kg = par["Altura de la tarima"], par["Peso de la tarima"]
    positions = par["Número de posiciones PAG en cubierta principal"]
    core_max = par["Máx. pallets de arándano por PAG (modo núcleo)"]
    contour_h = par["Altura máxima del contorno PAG"]
    target_kg = share * chw_aircraft                                   # I
    cartons = excel_round(target_kg / kg_per_box / per_level) * per_level  # L
    full = cartons // per_pallet                                       # N
    part_levels = (cartons - full * per_pallet) // per_level           # O
    pallets = full + (1 if part_levels else 0)                         # P
    gross = cartons * box_kg + pallets * skid_kg                       # Q
    part_h = skid_h + part_levels * box_h if part_levels else 0.0
    part_kg = part_levels * per_level * box_kg + skid_kg if part_levels else 0.0
    berry_m3 = full * m3_full + (env_l * env_w * part_h / 1e6 if part_levels else 0.0)  # T
    free = vol_md - berry_m3                                           # U
    seg_contours = roundup(pallets / core_max) if mode == "SEG" else 0  # V
    lost = pallets * env_l * env_w * max(0.0, contour_h - height_full) / 1e6 if mode == "NUC" else 0.0  # W
    usable = max(0.0, (positions - seg_contours) * vol_md / positions if mode == "SEG" else free - lost)  # X
    mean_box_cm3 = I.cell(13, 6).value
    pool = roundup(usable * (1 + slack) * 1e6 / mean_box_cm3)          # Y
    mix = {t: I.cell(items[t], 5).value for t in ("F", "H", "Q", "T", "O")}
    return {
        "share_target": share, "target_kg": target_kg, "cartons": cartons, "full_pallets": full,
        "partial_levels": part_levels, "pallets": pallets, "blueberry_gross_kg": gross,
        "share_real_aircraft": gross / chw_aircraft, "partial_height_cm": part_h, "partial_kg": part_kg,
        "per_level": per_level, "levels_full": levels, "per_pallet": per_pallet,
        "pallet_dims": (env_l, env_w, height_full, kg_full), "flower_pool": {t: roundup(pool * m) for t, m in mix.items()},
        "pool_boxes": pool, "usable_flower_m3": usable,
    }


def scenario(share: float, mode: str, template: Scenario, wb) -> tuple:
    d = derive(share, mode, wb)
    sid = f"E{round(share * 100):02d}_{mode}"
    types = {t: b for t, b in template.types.items() if b.product == FLOWER}
    demand = dict(d["flower_pool"])
    l, w, h, kg = d["pallet_dims"]
    if d["full_pallets"]:
        types[PALLET] = BoxType(id=PALLET, product=BLUEBERRY, priority=1, fbe=0.0, orientation="fixed",
                                name=f"Blueberry pallet {PALLET} ({d['per_pallet']} cartons)", max_load_on_top=0.0,
                                length=float(l), width=float(w), height=float(h), weight=float(kg))
        demand[PALLET] = int(d["full_pallets"])
    if d["partial_levels"]:
        pid = PALLET + "_PARCIAL"
        types[pid] = BoxType(id=pid, product=BLUEBERRY, priority=1, fbe=0.0, orientation="fixed",
                             name=f"Blueberry pallet {pid} ({d['partial_levels'] * d['per_level']} cartons)", max_load_on_top=0.0,
                             length=float(l), width=float(w), height=float(d["partial_height_cm"]), weight=float(d["partial_kg"]))
        demand[pid] = 1
    return Scenario(sid, mode, types, demand, False, template.params), d


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--share", type=float, default=0.05)
    ap.add_argument("--out", default=None)
    ap.add_argument("--png", default=None)
    a = ap.parse_args(argv)
    wb = openpyxl.load_workbook(SCENARIO_FILE, data_only=True)
    base = load_scenarios()
    rows, derived = [], {}
    # Check of the derivation: rebuilt from the formulas, the 10% scenarios must equal the workbook's.
    for mode in ("SEG", "NUC"):
        chk, _ = scenario(0.10, mode, base[f"E10_{mode}"], wb)
        ref = base[f"E10_{mode}"]
        assert chk.demand == ref.demand, (mode, chk.demand, ref.demand)
        assert all(abs(getattr(chk.types[t], k) - getattr(ref.types[t], k)) < 1e-6 for t in ref.types for k in ("length", "width", "height", "weight")), mode
    print("derivation check: the 10% scenarios rebuilt from the formulas equal the workbook's")
    runs = [("E00_FLOR", base["E00_FLOR"], None, None)]
    for mode in ("SEG", "NUC"):
        sc, d = scenario(a.share, mode, base[f"E10_{mode}"], wb)
        derived[sc.id] = {k: v for k, v in d.items()}
        runs.append((sc.id, sc, None, None))
        if mode == "NUC":
            runs.append((sc.id + "_1", sc, None, 1))
    runs += [("E10_SEG", base["E10_SEG"], None, None), ("E10_NUC", base["E10_NUC"], None, None)]
    for payload in (None, 53000.0):
        for label, sc, _, core in runs:
            plan, m = run_scenario(sc, payload_kg=payload, core_pallets=core)
            m["label"] = label
            m["core_pallets_per_contour"] = core if core else (int(sc.params["core_max_pallets"]) if sc.mode == "NUC" else None)
            rows.append(m)
            if a.png and payload is None:
                from uld_planner.viz import save_uld_png
                for u in plan.ulds:
                    if u.placements:
                        save_uld_png(u, plan, Path(a.png) / label / f"{u.uld_id}.png")
    if a.out:
        Path(a.out).write_text(json.dumps({"derived": derived, "rows": rows}, indent=2, default=str, ensure_ascii=False), encoding="utf8")
    for k, v in derived.items():
        print(k, {x: (round(y, 4) if isinstance(y, float) else y) for x, y in v.items()})
    keys = ["label", "payload_kg", "flower_boxes_loaded", "flower_boxes_left", "fbe_loaded", "blueberry_pallets_loaded", "blueberry_pallets_left",
            "contours_used", "blueberry_contours", "mixed_contours", "volume_utilization", "chw_md_kg", "chw_vs_target",
            "chw_aircraft_kg", "gross_aircraft_kg", "max_cg_offset_pct", "contours_with_violations"]
    print(" | ".join(keys))
    for m in rows:
        print(" | ".join(str(m[k]) for k in keys))
    return rows


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
