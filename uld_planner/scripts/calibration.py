"""Calibration of the stage one heuristic against real flights, rebuilt from the raw records.

Replaces the hand built workbook ``calibracion_vuelos_reales_v1_1.xlsx`` of Delivery 3.
Every input is computed here from the sponsor's files in ``data/`` with the formulas of
that workbook (sheet Escenarios), so the calibration is regenerated with one command and
nothing is typed by hand.

What it does
1. Counts the boxes of every air waybill by postharvest site and box denomination
   (``shipment_detail.xlsx``; cached in ``calibration/cajas_por_guia.csv``).
2. Builds the table of flights (date + flight code of ``flight_list.xlsx``) with the
   billed weights of ``awb_detail.xlsx`` (``calibration/vuelos.csv``).
3. For the calibration flights C1 to C4: scales the catalog boxes to the volume and the
   gross weight of the flight (k_vol, k_weight), assigns the share of the 22 main deck
   positions and builds runs R1 (what flew) and R2 (what flew plus optional extra boxes).
4. Runs version 0 of the heuristic with full information (``order="size"``), reusing
   ``run`` of ``d3_calibration.py`` unchanged, and evaluates the five criteria.

There is no random arrival order here. Arrival by batches is a separate run mode to be
added on top of the same inputs (the cache keeps the postharvest site of every box).

Usage (from uld_planner/):
    PYTHONPATH=src python scripts/calibration.py              # inputs and runs
    PYTHONPATH=src python scripts/calibration.py --no-run     # inputs only
    PYTHONPATH=src python scripts/calibration.py --rebuild-cache
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                 # capstone folder
DATA = ROOT / "data"
OUT = HERE.parent / "calibration"      # tracked by git (outputs/ is ignored)
CACHE = OUT / "cajas_por_guia.csv"

# Parameters. Same values as the sheet Parametros of the Delivery 3 workbook.
PARAMS = {
    "chw_aircraft_kg": 64707.0,    # sponsor's 767.xlsx, sum of positions (via the team's test set)
    "chw_22_positions_kg": 45804.0,  # 22 x 2,082
    "chw_target_per_position_kg": 2082.0,
    "positions": 22,
    "volume_22_positions_m3": 298.397,  # test set v1.1, contour PAG_MD767_ELITE (13.56 m3 each)
    "divisor_cm3_per_kg": 6000.0,
    "payload_kg": 52480.0,         # Boeing, public figure cited in Delivery 3
    "extra_pool_slack": 0.05,      # assumption of the test set
}
SHARE_22 = PARAMS["chw_22_positions_kg"] / PARAMS["chw_aircraft_kg"]

# Catalog of the test set (sheet Items): assumed modular boxes, Table 4.1 of Delivery 3.
KG_PER_FE = 14.3518
CATALOG = {  # type: (full box equivalent, length, width, height in cm)
    "F": (1.0, 100.0, 50.0, 21.0),
    "H": (0.5, 100.0, 25.0, 21.0),
    "Q": (0.25, 100.0, 25.0, 10.5),
    "T": (0.3333, 100.0, 33.0, 10.5),
    "O": (0.125, 100.0, 12.5, 10.5),
}
TYPES = list(CATALOG)
FOLD = {"S": "O", "K": "O"}  # S and K are counted as O (0.1% of the boxes)

# Calibration flights, as chosen for Delivery 3 (sheet Todos_los_vuelos of the workbook).
FLIGHTS = [
    ("C1", "2026-01-30", "QT-4012", "Fullest flight not coded 5Y (Valentine's Day)"),
    ("C2", "2026-04-26", "M2-0252", "Second fullest (Mother's Day), different mix"),
    ("C3", "2026-04-30", "L72818", "LATAM, the carrier publicly reported to operate the 767 freighter"),
    ("C4", "2026-04-21", "21 7792", "Closest to the median"),
]
# Groupings set aside by hand in Delivery 3: combined code or load split between aircraft.
SPLIT_FLIGHTS = {("2026-01-28", "QT3020 Y QT3018"), ("2026-01-27", "QT3018 1PARTE MEDIO")}


def xl_round(x: float) -> int:
    """Excel ROUND(x, 0) for non negative values (half away from zero)."""
    return int(math.floor(x + 0.5))


def xl_roundup(x: float) -> int:
    """Excel ROUNDUP(x, 0) for non negative values."""
    return int(math.ceil(x - 1e-9))


def vol_cm3(t: str) -> float:
    _, length, width, height = CATALOG[t]
    return length * width * height


def weight_kg(t: str) -> float:
    return CATALOG[t][0] * KG_PER_FE


def build_cache() -> None:
    """Boxes shipped by waybill, postharvest site and denomination. Identical lines are
    kept: the repeated rows of shipment_detail are real packing lines."""
    import openpyxl

    wb = openpyxl.load_workbook(DATA / "shipment_detail.xlsx", read_only=True, data_only=True)
    rows = wb.worksheets[0].iter_rows(values_only=True)
    header = [str(h).strip() if h is not None else "" for h in next(rows)]
    ix = {h: i for i, h in enumerate(header)}
    agg: Counter = Counter()
    for r in rows:
        key = (str(r[ix["AWB"]]).strip(), str(r[ix["PC_Despacho"]]).strip(), str(r[ix["TipoCaja"]]).strip())
        agg[key] += int(r[ix["PiezasDespachadas"]] or 0)
    OUT.mkdir(parents=True, exist_ok=True)
    with CACHE.open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["awb", "pc_despacho", "tipo_caja", "cajas"])
        for key, q in sorted(agg.items()):
            w.writerow([*key, q])


def flights_table() -> pd.DataFrame:
    boxes = pd.read_csv(CACHE, dtype={"awb": str, "pc_despacho": str, "tipo_caja": str})
    boxes["tipo"] = boxes["tipo_caja"].replace(FOLD)
    by_awb = boxes.pivot_table(index="awb", columns="tipo", values="cajas", aggfunc="sum", fill_value=0)
    fl = pd.read_excel(DATA / "flight_list.xlsx", dtype=str)
    fl["awb"] = fl["awb"].str.strip()
    awb = pd.read_excel(DATA / "awb_detail.xlsx")
    awb["MAWB"] = awb["MAWB"].astype(str).str.strip()
    # The AWB_ columns repeat the waybill totals on every customer row: one row per waybill.
    one = awb.drop_duplicates("MAWB").set_index("MAWB")
    rows = []
    for (date, code), g in fl.groupby(["date", "no_vuelo"], sort=False):
        ids = list(dict.fromkeys(g["awb"]))
        w = one.reindex(ids)
        b = by_awb.reindex(ids).fillna(0)
        row = {
            "date": date, "flight": code, "waybills": len(ids),
            "chw_kg": float(w["AWB_Chargeable_Weight"].sum()),
            "gross_kg": float(w["AWB_Gross_Weight"].sum()),
            "volumetric_kg": float(w["AWB_Volume_Weight"].sum()),
            "waybills_without_weights": int(w["AWB_Chargeable_Weight"].isna().sum()),
            "arrival": ",".join(sorted(set(w["Arrival"].dropna().astype(str)))),
        }
        for t in TYPES:
            row[t] = int(b[t].sum()) if t in b else 0
        row["share_of_767_target"] = row["chw_kg"] / PARAMS["chw_aircraft_kg"]
        if row["chw_kg"] > PARAMS["chw_aircraft_kg"]:
            row["status"] = "excluded: chargeable weight above the 767 target"
        elif "MIA" not in row["arrival"]:
            row["status"] = "excluded: not bound for Miami"
        elif (date, code) in SPLIT_FLIGHTS:
            row["status"] = "excluded: combined code or split load"
        else:
            row["status"] = "candidate"
        rows.append(row)
    t = pd.DataFrame(rows)
    for cid, date, code, _ in FLIGHTS:
        m = (t["date"] == date) & (t["flight"] == code)
        if m.sum() != 1:
            raise SystemExit(f"{cid}: flight {date} {code} not found exactly once in flight_list.xlsx")
        if t.loc[m, "status"].iloc[0] != "candidate":
            raise SystemExit(f"{cid}: {date} {code} is not a candidate flight")
        t.loc[m, "status"] = cid
    return t.sort_values("chw_kg", ascending=False).reset_index(drop=True)


def scenario(cid: str, f: pd.Series, reason: str) -> dict:
    """Formulas of the sheet Escenarios of the Delivery 3 workbook, column by column."""
    n = {t: int(f[t]) for t in TYPES}
    div = PARAMS["divisor_cm3_per_kg"]
    vol_cat = sum(n[t] * vol_cm3(t) / div for t in TYPES)          # L
    gross_cat = sum(n[t] * weight_kg(t) for t in TYPES)            # M
    k_vol = f["volumetric_kg"] / vol_cat                           # N
    k_weight = f["gross_kg"] / gross_cat                           # O
    n22 = {t: xl_round(n[t] * SHARE_22) for t in TYPES}            # P to T
    chw22 = sum(n22[t] * vol_cm3(t) / div for t in TYPES) * k_vol  # U
    gross22 = sum(n22[t] * weight_kg(t) for t in TYPES) * k_weight  # V
    gross_rest = f["gross_kg"] - gross22                           # W
    chw_rest = f["chw_kg"] - chw22                                 # X
    payload22 = PARAMS["payload_kg"] - gross_rest                  # Y
    vol22_m3 = chw22 * div / 1e6                                   # AD
    free_m3 = PARAMS["volume_22_positions_m3"] - vol22_m3          # AE
    total = sum(n.values())
    mean_box_cm3 = sum(n[t] * vol_cm3(t) for t in TYPES) / total * k_vol
    pool = xl_roundup(max(0.0, free_m3) * (1 + PARAMS["extra_pool_slack"]) * 1e6 / mean_box_cm3)  # AF
    extra = {t: xl_roundup(pool * n[t] / total) for t in TYPES}    # AG to AK
    return {
        "id": cid, "date": f["date"], "flight": f["flight"], "reason": reason,
        "chw_kg": f["chw_kg"], "gross_kg": f["gross_kg"], "volumetric_kg": f["volumetric_kg"],
        "boxes": n, "k_vol": k_vol, "k_weight": k_weight, "boxes_22": n22,
        "chw_22_kg": chw22, "gross_22_kg": gross22, "gross_rest_kg": gross_rest, "chw_rest_kg": chw_rest,
        "payload_22_kg": payload22, "share_of_aircraft_target": f["chw_kg"] / PARAMS["chw_aircraft_kg"],
        "equivalent_positions": chw22 / PARAMS["chw_target_per_position_kg"],
        "chw_per_position_if_22_kg": chw22 / PARAMS["positions"],
        "volume_22_m3": vol22_m3, "free_volume_22_m3": free_m3, "extra_pool": pool, "extra": extra,
    }


DEMAND_COLUMNS = ["Corrida", "Escenario", "Item_ID", "Clase", "Prioridad", "Cantidad", "Obligatoria",
                  "Largo (cm)", "Ancho (cm)", "Alto (cm)", "Peso bruto (kg)", "CHW unitario (kg)",
                  "Payload disponible 22 PAG (kg)"]


def demand(scenarios: list) -> pd.DataFrame:
    """Same layout as the sheet Demanda_calibracion, so ``d3_calibration.run`` reads it as is."""
    rows = []
    for s in scenarios:
        for rid, with_extra in ((f"{s['id']}_R1", False), (f"{s['id']}_R2", True)):
            blocks = [("FLOR_REAL", 1, "Sí", s["boxes_22"])]
            if with_extra:
                blocks.append(("FLOR_EXTRA", 2, "No", s["extra"]))
            for cls, prio, mandatory, qty in blocks:
                for t in TYPES:
                    _, length, width, height = CATALOG[t]
                    h = height * s["k_vol"]
                    rows.append([rid, s["id"], f"{s['id']}_{t}", cls, prio, qty[t], mandatory, length, width, h,
                                 weight_kg(t) * s["k_weight"], length * width * h / PARAMS["divisor_cm3_per_kg"],
                                 s["payload_22_kg"]])
    return pd.DataFrame(rows, columns=DEMAND_COLUMNS)


def criteria(scenarios: list, results: dict) -> list:
    out = []
    ks = [s[k] for s in scenarios for k in ("k_vol", "k_weight")]
    out.append({"criterion": 1, "what": "k_vol and k_weight between 0.90 and 1.10",
                "pass": all(0.90 <= k <= 1.10 for k in ks), "detail": f"{min(ks):.3f} to {max(ks):.3f}"})
    r1 = {s["id"]: results[f"{s['id']}_R1"] for s in scenarios}
    r2 = {s["id"]: results[f"{s['id']}_R2"] for s in scenarios}
    out.append({"criterion": 2, "what": "R1 loads every box that flew",
                "pass": all(r["real_boxes_loaded"] == r["real_boxes_demand"] for r in r1.values()),
                "detail": {i: f"{r['real_boxes_loaded']}/{r['real_boxes_demand']}" for i, r in r1.items()}})
    c3 = {s["id"]: r1[s["id"]]["contours_used"] <= s["equivalent_positions"] + 1 for s in scenarios}
    out.append({"criterion": 3, "what": "R1 contours used no more than equivalent positions plus one",
                "pass": all(c3.values()),
                "detail": {s["id"]: f"{r1[s['id']]['contours_used']} against {s['equivalent_positions'] + 1:.2f}"
                           for s in scenarios}})
    gain = {s["id"]: ((r2[s["id"]]["chw_md_kg"] + s["chw_rest_kg"]) / PARAMS["chw_aircraft_kg"]
                      - s["share_of_aircraft_target"]) * 100 for s in scenarios}
    out.append({"criterion": 4, "what": "R2 gain between 0 and 15 points of the aircraft target",
                "pass": all(0 <= g <= 15 for g in gain.values()), "detail": {i: round(g, 2) for i, g in gain.items()}})
    out.append({"criterion": 5, "what": "More headroom on the emptier flights (C3 and C4 above C1 and C2)",
                "pass": min(gain["C3"], gain["C4"]) > max(gain["C1"], gain["C2"]),
                "detail": {i: round(g, 2) for i, g in gain.items()}})
    return out


def git_state() -> dict:
    try:
        head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        dirty = bool(subprocess.run(["git", "status", "--porcelain", "--", "uld_planner/src"], cwd=ROOT,
                                    capture_output=True, text=True).stdout.strip())
        return {"commit": head, "package_modified": dirty}
    except OSError:
        return {"commit": None, "package_modified": None}


def summary_md(scenarios: list, results: dict, crit: list) -> str:
    L = ["# Calibration against real flights: version 0, full information", "",
         "Generated by `uld_planner/scripts/calibration.py` from `data/`. Do not edit by hand.", "",
         "## Inputs per flight", "",
         "| Flight | Date and code | Actual CHW (kg) | Share of aircraft target | Boxes in the 22 positions | CHW of those boxes (kg) | k_vol | k_weight | Payload for the 22 positions (kg) |",
         "|---|---|---|---|---|---|---|---|---|"]
    for s in scenarios:
        L.append(f"| {s['id']} | {s['date']} {s['flight']} | {s['chw_kg']:,.0f} | {s['share_of_aircraft_target']:.1%} | "
                 f"{sum(s['boxes_22'].values()):,} | {s['chw_22_kg']:,.0f} | {s['k_vol']:.3f} | {s['k_weight']:.3f} | {s['payload_22_kg']:,.0f} |")
    L += ["", "## Results (order by size, flowers only, 22 positions)", "",
          "| Run | Real boxes loaded | Extra offered | Extra loaded | Contours used | Volume used | CHW loaded (kg) | Payload left (kg) | Stopped by | Contours with violations | Runtime (s) |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for rid, r in results.items():
        L.append(f"| {rid} | {r['real_boxes_loaded']:,} of {r['real_boxes_demand']:,} | {r['extra_boxes_demand']:,} | "
                 f"{r['extra_boxes_loaded']:,} | {r['contours_used']} | {r['volume_used_share']:.1%} | {r['chw_md_kg']:,.1f} | "
                 f"{r['payload_left_kg']:,.0f} | {r['stopped_by']} | {r['contours_with_violations']} | {r['runtime_s']} |")
    L += ["", "## Per position (R1)", "",
          "| Flight | Median fill of a contour | Median CHW of a contour (kg) | Share of the 2,082 kg target | Actual average per position (kg) | Share of the target |",
          "|---|---|---|---|---|---|"]
    tgt = PARAMS["chw_target_per_position_kg"]
    for s in scenarios:
        r = results[f"{s['id']}_R1"]
        chw = statistics.median(r["contour_chw_kg"])
        L.append(f"| {s['id']} | {statistics.median(r['contour_fills']):.1%} | {chw:,.1f} | {chw / tgt:.1%} | "
                 f"{s['chw_per_position_if_22_kg']:,.0f} | {s['chw_per_position_if_22_kg'] / tgt:.1%} |")
    L += ["", "The actual average is the chargeable weight assigned to the 22 positions divided by 22 under the even split; it is not a measured contour.",
          "", "## Criteria", "", "| # | Criterion | Result | Detail |", "|---|---|---|---|"]
    for c in crit:
        L.append(f"| {c['criterion']} | {c['what']} | {'pass' if c['pass'] else 'does not pass'} | {c['detail']} |")
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rebuild-cache", action="store_true", help="recount the boxes from shipment_detail.xlsx")
    ap.add_argument("--no-run", action="store_true", help="build the inputs only")
    a = ap.parse_args(argv)
    OUT.mkdir(parents=True, exist_ok=True)
    if a.rebuild_cache or not CACHE.exists():
        build_cache()
    table = flights_table()
    table.to_csv(OUT / "vuelos.csv", index=False)
    by_id = {r["status"]: r for _, r in table.iterrows()}
    scenarios = [scenario(cid, by_id[cid], reason) for cid, _, _, reason in FLIGHTS]
    (OUT / "escenarios.json").write_text(json.dumps({"parameters": PARAMS, "share_22_positions": SHARE_22,
                                                     "scenarios": scenarios}, indent=2, ensure_ascii=False), encoding="utf8")
    d = demand(scenarios)
    d.to_csv(OUT / "demanda_calibracion.csv", index=False)
    print(f"flights: {len(table)}; candidates including C1 to C4: {int(table['status'].isin(['candidate', 'C1', 'C2', 'C3', 'C4']).sum())}")
    for s in scenarios:
        print(s["id"], s["date"], s["flight"], "boxes", s["boxes"], "k_vol", round(s["k_vol"], 6),
              "k_weight", round(s["k_weight"], 6), "22 positions", sum(s["boxes_22"].values()), "extra", sum(s["extra"].values()))
    if a.no_run:
        return 0
    sys.path.insert(0, str(HERE))
    from d3_calibration import run  # version 0, unchanged

    fbe = {t: CATALOG[t][0] for t in TYPES}
    d = d[d["Cantidad"] > 0]
    results = {}
    for rid, g in d.groupby("Corrida", sort=False):
        _, m = run(str(rid), g, fbe, PARAMS["volume_22_positions_m3"], "size", 0)
        results[str(rid)] = m
    crit = criteria(scenarios, results)
    (OUT / "resultados_v0_completa.json").write_text(
        json.dumps({"heuristic": "version 0, greedy columns, order by size, full information", "git": git_state(),
                    "runs": list(results.values()), "criteria": crit}, indent=2, ensure_ascii=False), encoding="utf8")
    (OUT / "resumen.md").write_text(summary_md(scenarios, results, crit), encoding="utf8")
    for c in crit:
        print("criterion", c["criterion"], "pass" if c["pass"] else "DOES NOT PASS", c["detail"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
