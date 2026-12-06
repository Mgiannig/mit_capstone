"""Review of the workbook 'Vuelos calibración-todos.xlsx' (35 flights, added on 4 December
2026) against the tables the pipeline builds from ``data/``.

What it checks:

* Sheet 'Lista de Vuelos': boxes, actual chargeable weight, actual gross weight and
  waybills of every flight against ``calibration/vuelos.csv``; the wet pack share
  against ``research/real_catalog/vuelos_cajas.csv``; the group of every flight against
  the status of the calibration; and that the 20 flights of the groups 'Calibración' and
  'Elegible' are flights F01 to F20 of ``research/blueberries/vuelos_20.json``.
* Sheet 'Todos los vuelos' (one block per flight, one line per box code): cells that a
  spreadsheet turned into dates, numbers stored as text, numbers divided by 1,000, lines
  without dimensions, length x width x height against the catalog volume, the total of
  every block, and the catalog volume of the boxes against the billed volumetric weight.

The workbook is read as it is and nothing is written to it. Writes
``revision_excel_vuelos.json`` next to this script.

Usage (from uld_planner/):
    python research/batches/review_flights_workbook.py ["path to the workbook"]
"""

from __future__ import annotations

import csv
import datetime
import json
import re
import statistics as st
import sys
from collections import Counter
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
PKG = HERE.parents[1]
DEFAULT = PKG.parent / "Vuelos calibración-todos.xlsx"
OUT = HERE / "revision_excel_vuelos.json"
MONTH = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
EMPTY = (None, "", "—", "-")


def day(v) -> str:
    if isinstance(v, datetime.datetime):
        return v.strftime("%Y-%m-%d")
    d, m, y = re.match(r"(\d+)-(\w+)-(\d+)", str(v)).groups()
    return f"{2000 + int(y) % 100:04d}-{MONTH[m]:02d}-{int(d):02d}"


def code(v) -> str:
    return str(int(v)) if isinstance(v, float) else str(v).strip()


def number(v) -> float:
    """A cell back to the number that was typed: a date is day.month; a text is a number
    written with a decimal point."""
    if isinstance(v, datetime.datetime):
        return float(f"{v.day}.{v.month}")
    if isinstance(v, (int, float)):
        return float(v)
    return float(str(v).replace(",", ""))


def review(path: Path) -> dict:
    wb = openpyxl.load_workbook(path, data_only=True)
    pipe = {(r["date"], r["flight"]): r for r in csv.DictReader((PKG / "calibration" / "vuelos.csv").open(encoding="utf8"))}
    f20 = json.loads((PKG / "research" / "blueberries" / "vuelos_20.json").read_text(encoding="utf8"))
    ids = {}
    for s in f20:
        k = [k for k, r in pipe.items() if k[0] == s["date"] and abs(float(r["chw_kg"]) - s["chw_kg"]) < 0.5]
        assert len(k) == 1, s["id"]
        ids[k[0]] = s
    wet_tot, wet_wet = Counter(), Counter()
    for r in csv.DictReader((PKG / "research" / "real_catalog" / "vuelos_cajas.csv").open(encoding="utf8")):
        wet_tot[r["flight"]] += int(r["boxes"])
        wet_wet[r["flight"]] += int(r["wetpack_boxes"])

    # --- sheet Lista de Vuelos
    lst = []
    for r in list(wb["Lista de Vuelos"].iter_rows(values_only=True))[1:]:
        if r[0] is not None:
            lst.append({"flight": code(r[0]), "date": day(r[1]), "group": r[2], "waybills": int(r[4]), "boxes": r[5], "chw": r[6], "gross": r[7], "wet": r[8]})
    out = {"workbook": path.name, "flights": len(lst), "groups": dict(Counter(re.sub(r" C\d$", "", x["group"]) for x in lst))}
    differences, wet_differences, rows = [], [], []
    for x in lst:
        k = (x["date"], x["flight"])
        r = pipe[k]
        boxes = sum(int(r[t]) for t in "FHQTO")
        # The three numbers of the sheet are the real ones divided by 1,000.
        same = (round(x["boxes"] * 1000) == boxes, round(x["chw"] * 1000) == round(float(r["chw_kg"])),
                round(x["gross"] * 1000) == round(float(r["gross_kg"])), x["waybills"] == int(r["waybills"]))
        if not all(same):
            differences.append([list(k), same])
        w = f"{x['date']} {x['flight']}"
        if wet_tot[w] != boxes or abs(round(100 * wet_wet[w] / wet_tot[w], 1) - float(x["wet"].rstrip("%"))) > 0.05:
            wet_differences.append(w)
        s = ids.get(k)
        rows.append({"date": x["date"], "group": x["group"], "id": s["id"] if s else None, "calibration_id": s.get("calibration_id") if s else None,
                     "status": r["status"], "boxes": boxes, "chw_kg": float(r["chw_kg"]), "volumetric_kg": float(r["volumetric_kg"]), "wet_share": x["wet"]})
    eligible = [r for r in rows if r["group"].startswith(("Calibración", "Elegible"))]
    out["list_against_pipeline"] = {"flights_compared": len(lst), "differences": differences}
    out["wet_pack_share_against_real_catalog"] = {"flights_compared": len(lst), "differences": wet_differences}
    out["eligible_in_workbook"] = len(eligible)
    out["eligible_are_f01_to_f20"] = sorted(r["id"] for r in eligible if r["id"]) == sorted(s["id"] for s in f20) and all(r["id"] for r in eligible)
    out["calibration_labels_match"] = all(r["group"][-2:] == r["calibration_id"] for r in eligible if r["group"].startswith("Calibración")) \
        and all(r["calibration_id"] is None for r in eligible if r["group"].startswith("Elegible"))
    out["excluded_match"] = all(r["status"].startswith("excluded") for r in rows if r["group"].startswith("Excluido")) \
        and not any(r["status"].startswith("excluded") for r in eligible)

    # --- sheet Todos los vuelos
    grid = [[c.value for c in r] for r in wb["Todos los vuelos"].iter_rows()]
    starts = [i for i, r in enumerate(grid) if isinstance(r[1], str) and "·" in r[1]]
    dates, text, without, without_boxes = Counter(), Counter(), Counter(), Counter()
    lines = volume_ok = volume_bad = 0
    totals_bad, ratio = [], {}
    names = ((4, "length"), (5, "width"), (6, "height"), (7, "volume"), (10, "fe"))
    for b, i in enumerate(starts):
        end = starts[b + 1] if b + 1 < len(starts) else len(grid)
        total, liters = 0, 0.0
        for r in grid[i + 4:end]:
            if r[1] == "Total":
                if round(r[8] * 1000) != total:
                    totals_bad.append(grid[i][1])
                break
            if r[1] is None and r[2] is None:
                continue
            lines += 1
            total += int(r[8])
            for j, name in names:
                if isinstance(r[j], datetime.datetime):
                    dates[name] += 1
                elif isinstance(r[j], str) and r[j] not in EMPTY:
                    text[name] += 1
            if any(r[j] in EMPTY for j in (4, 5, 6, 7)):
                without[str(r[1])] += 1
                without_boxes[str(r[1])] += int(r[8])
                continue
            length, width, height, volume = (number(r[j]) for j in (4, 5, 6, 7))
            if abs(length * width * height / 1000 - volume) <= 0.06 + 0.001 * volume:
                volume_ok += 1
            else:
                volume_bad += 1
            liters += volume * int(r[8])
        chw = grid[i + 1][2] * 1000                       # the header of the block, also divided by 1,000
        match = [r for r in rows if abs(r["chw_kg"] - chw) < 0.6]
        assert len(match) == 1, grid[i][1]
        # Catalog volume of the boxes with dimensions, as volumetric weight (6,000 cm3 per kg), over the billed volumetric weight.
        ratio[match[0]["id"] or f"excluded {b}"] = liters / 6 / match[0]["volumetric_kg"]
    r20 = [v for k, v in ratio.items() if not k.startswith("excluded")]
    out["box_sheet"] = {
        "blocks": len(starts), "box_lines": lines,
        "cells_turned_into_dates": dict(dates), "cells_turned_into_dates_total": sum(dates.values()),
        "numbers_stored_as_text": dict(text), "numbers_stored_as_text_total": sum(text.values()),
        "lines_with_dimensions_where_l_w_h_give_the_volume": volume_ok, "lines_where_they_do_not": volume_bad,
        "block_totals_not_matching": totals_bad,
        "lines_without_dimensions": dict(without), "boxes_without_dimensions": dict(without_boxes),
        "catalog_volume_over_billed_volumetric_weight": {
            "all_flights": {"flights": len(ratio), "min": min(ratio.values()), "median": st.median(ratio.values()), "max": max(ratio.values())},
            "the_20_eligible": {"flights": len(r20), "min": min(r20), "median": st.median(r20), "max": max(r20),
                                "above_1_10": sum(v > 1.10 for v in r20)},
            "by_flight": {k: round(v, 3) for k, v in sorted(ratio.items()) if not k.startswith("excluded")}},
    }
    out["numbers_divided_by_1000"] = {"list_sheet": 3 * len(lst), "block_headers": 2 * len(starts), "block_totals": len(starts),
                                      "total": 3 * len(lst) + 3 * len(starts)}
    out["examples"] = {"Lista de Vuelos!F2": wb["Lista de Vuelos"]["F2"].value, "Lista de Vuelos!G2": wb["Lista de Vuelos"]["G2"].value,
                       "Todos los vuelos!F8": str(wb["Todos los vuelos"]["F8"].value), "Todos los vuelos!G14": str(wb["Todos los vuelos"]["G14"].value),
                       "Todos los vuelos!F6": repr(wb["Todos los vuelos"]["F6"].value)}
    out["rows"] = [{k: v for k, v in r.items() if k not in ("volumetric_kg",)} for r in rows]
    return out


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    out = review(Path(argv[0]) if argv else DEFAULT)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf8")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
