"""Rebuilds the workbook 'Vuelos calibración-todos.xlsx' (35 flights) without its format
damage, from the sponsor's files.

The workbook of 4 December 2026 had 210 numbers divided by 1,000, 1,185 measures turned
into dates and 2,544 measures stored as text (``review_flights_workbook.py``). This
script keeps its layout and its texts and writes every number again, as a number, from
the sources:

* box lines of every flight (boxes, FE, commercial types, by physical type and box
  code): ``data/shipment_detail.xlsx`` joined with ``shipment_typebox.xlsx``, as
  ``research/real_catalog/build.py`` does;
* name and dimensions of a box code: ``tipo_caja.xlsx`` (inches to cm);
* waybills, chargeable and gross weight, share of the 767 target: ``calibration/vuelos.csv``
  (built from ``data/`` by ``scripts/calibration.py``).

The FE total of a flight is, as in the old workbook, the sum of its lines as they are
shown (two decimals); the data store thirds of a box as 0.333, so in a few flights it
is 0.1 away from the sum of the unrounded lines.

The two columns that say whether the gross weight exceeds the payload of the 767-300F
and the maximum of the 767-200 are copied as they are: the limits behind them are not
in the project files.

Before saving, every cell is compared with the old workbook: where the old cell was a
sound number the new one has to be the same number; where it was damaged, the new one
has to be the number the damage came from (a date read as day.month, a number times
1,000). The old workbook is not modified.

Usage (from uld_planner/):
    python research/batches/rebuild_flights_workbook.py [--root "folder with data/, tipo_caja.xlsx..."]
"""

from __future__ import annotations

import argparse
import csv
import datetime
import json
import re
import sys
import warnings
from collections import Counter
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
PKG = HERE.parents[1]
OLD = "Vuelos calibración-todos.xlsx"
NEW = "Vuelos calibración-todos-corregido.xlsx"
REPORT = HERE / "reconstruccion_excel_vuelos.json"
IN = 2.54
BOXES, FE = "PiezasDespachadas", "Full_Despachadas"
ORDER = ["Wet pack", "F seca", "H seca", "Q seca", "T seca", "O seca", "Otra / sin código"]
MONTH = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
EMPTY = (None, "", "—", "-")
TARGET_KG = 64707.0          # chargeable weight target of the 767 (scripts/calibration.py, PARAMS)


def key(s: pd.Series) -> pd.Series:
    return s.astype(str).str.strip().str.upper()


def sources(root: Path):
    """Dispatched lines with their box code and their flight (date|flight number), and the box master."""
    sd = pd.read_excel(root / "data" / "shipment_detail.xlsx")
    tb = pd.read_excel(root / "shipment_typebox.xlsx")
    ma = pd.read_excel(root / "tipo_caja.xlsx")
    fl = pd.read_excel(root / "data" / "flight_list.xlsx")
    ma["code"] = key(ma["tipocajadetalle"])
    ma = ma.drop_duplicates("code").set_index("code")
    tb["code"] = key(tb["tipowet"])
    tb["known"] = tb["code"].isin(ma.index)
    tb = tb.sort_values("known", ascending=False).drop_duplicates(["numped", "item"])
    m = sd.merge(tb[["numped", "item", "code"]], left_on=["Pedido", "Item"], right_on=["numped", "item"], how="left")
    assert len(m) == len(sd)
    fl["awb"] = fl["awb"].astype(str).str.strip()
    fl["fkey"] = fl["date"].astype(str).str[:10] + "|" + fl["no_vuelo"].astype(str).str.strip()
    m["fkey"] = m["AWB"].astype(str).str.strip().map(fl.drop_duplicates("awb").set_index("awb")["fkey"])
    return m, ma


def box_lines(m: pd.DataFrame, ma: pd.DataFrame) -> dict:
    """The lines of every flight as the workbook lists them: wet pack lines by code; dry
    lines by code under the denomination the master gives to the code (F, H, Q, T, O);
    any other dry line under 'Otra / sin código'. Within a group, most boxes first."""
    m = m.copy()
    m["den"] = m["code"].map(ma["tipocaja"])
    wet = m["Tipo_Empaque"].eq("WetPack")
    m["group"] = np.where(wet, "Wet pack", np.where(m["den"].isin(list("FHQTO")), m["den"].astype(str) + " seca", "Otra / sin código"))
    m["code_s"] = m["code"].fillna("(sin código)")           # the line has no code in shipment_typebox
    out = {}
    for fk, f in m.groupby("fkey"):
        g = f.groupby(["group", "code_s"]).agg(boxes=(BOXES, "sum"), fe=(FE, "sum"),
                                               types=("TipoCaja", lambda s: "/".join(sorted(set(map(str, s)))))).reset_index()
        rows = []
        for r in g.itertuples(index=False):
            q = ma.loc[r.code_s] if r.code_s in ma.index else None
            dims = tuple(round(float(q[c]) * IN, 1) for c in ("Lenght", "Width", "Height")) if q is not None and pd.notna(q["Lenght"]) else None
            rows.append({"group": r.group, "code": r.code_s, "name": str(q["nomdetalle"]).strip() if q is not None else None, "dims": dims,
                         "volume": round(dims[0] * dims[1] * dims[2] / 1000, 1) if dims else None, "boxes": int(r.boxes), "fe": float(r.fe), "types": r.types})
        rows.sort(key=lambda x: (ORDER.index(x["group"]), -x["boxes"]))
        out[fk] = {"lines": rows, "boxes": int(f[BOXES].sum()), "fe": float(f[FE].sum()), "wet_boxes": int(f.loc[f["Tipo_Empaque"].eq("WetPack"), BOXES].sum())}
    return out


def old_number(v):
    """What an old cell says, and whether it was damaged: a date is the number day.month."""
    if isinstance(v, datetime.datetime):
        return float(f"{v.day}.{v.month}"), "date"
    if isinstance(v, (int, float)):
        return float(v), "number"
    s = str(v).strip()
    if s.endswith("%"):
        return float(s[:-1]) / 100, "text"
    return float(s.replace(",", "")), "text"


def block_key(title: str) -> str:
    code, d = [x.strip() for x in title.split("·")[:2]]
    dd, mm, yy = re.match(r"(\d+)-(\w+)-(\d+)", d).groups()
    return f"{int(yy):04d}-{MONTH[mm]:02d}-{int(dd):02d}|{code}"


def rebuild(root: Path, old_path: Path, new_path: Path) -> dict:
    m, ma = sources(root)
    src = box_lines(m, ma)
    pipe = {f"{r['date']}|{r['flight']}": r for r in csv.DictReader((PKG / "calibration" / "vuelos.csv").open(encoding="utf8"))}
    assert set(src) == set(pipe) and len(pipe) == 35
    for fk, r in pipe.items():            # the two ways of counting boxes from data/ agree
        assert src[fk]["boxes"] == sum(int(r[t]) for t in "FHQTO"), fk
    wb = openpyxl.load_workbook(old_path)
    stats = Counter()

    def put(cell, value, fmt, tol, scale=1.0, text=None):
        """Write a number. It has to be what the old cell said (times ``scale`` where the old one was divided)."""
        if cell.value in EMPTY:
            raise AssertionError(f"{cell.coordinate}: the old cell is empty")
        old, kind = old_number(cell.value)
        if abs(old * scale - value) > tol:
            raise AssertionError(f"{cell.coordinate}: old {cell.value!r}, new {value!r}")
        if text is not None and kind == "text":      # the old text is what the new number shows
            assert str(cell.value).strip() == text, (cell.coordinate, cell.value, text)
        stats["was a date" if kind == "date" else "was divided by 1,000" if scale != 1.0 else "was text" if kind == "text" else "was a sound number"] += 1
        cell.value = value
        cell.number_format = fmt

    # ---- sheet with one block per flight
    ws = wb["Todos los vuelos"]
    rows = list(ws.iter_rows())
    starts = [i for i, r in enumerate(rows) if isinstance(r[1].value, str) and "·" in r[1].value]
    assert len(starts) == 35
    seen = []
    for b, i in enumerate(starts):
        fk = block_key(rows[i][1].value)
        s, p = src[fk], pipe[fk]
        seen.append(fk)
        chw, gross = float(p["chw_kg"]), float(p["gross_kg"])
        put(rows[i + 1][2], chw, "#,##0", 0.6, scale=1000)
        put(rows[i + 1][4], gross, "#,##0", 0.6, scale=1000)
        put(rows[i + 1][6], chw / TARGET_KG, "0.0%", 0.00051, text=f"{100 * chw / TARGET_KG:.1f}%")
        k = i + 4
        for line in s["lines"]:
            r = rows[k]
            assert r[1].value == line["group"] and r[11].value == line["types"], (fk, k)
            old_code = str(int(r[2].value)) if isinstance(r[2].value, float) else str(r[2].value).strip()
            assert old_code.upper() == line["code"].upper() or (old_code == "(blank)" and line["code"] == "(BLANK)"), (fk, old_code, line["code"])
            stats["codes that were numbers"] += isinstance(r[2].value, float)
            r[2].value = "(blank)" if line["code"] == "(BLANK)" else line["code"]      # text, as the master writes it
            r[2].number_format = "@"
            assert (r[3].value in EMPTY and line["name"] is None) or str(r[3].value).strip() == line["name"], (fk, k)
            if line["dims"]:
                for j in range(3):
                    put(r[4 + j], line["dims"][j], "0.0", 0.051)
                put(r[7], line["volume"], "#,##0.0", 0.051)
            else:
                assert all(r[j].value in EMPTY for j in (4, 5, 6, 7)), (fk, k)
                stats["lines without dimensions"] += 1
            put(r[8], line["boxes"], "#,##0", 0)
            put(r[9], line["boxes"] / s["boxes"], "0.0%", 0.00051, text=f"{100 * line['boxes'] / s['boxes']:.1f}%")
            put(r[10], round(line["fe"], 2), "General", 0.0051)
            stats["box lines"] += 1
            k += 1
        r = rows[k]
        assert r[1].value == "Total", (fk, k)
        put(r[8], s["boxes"], "#,##0", 0.6, scale=1000)
        put(r[9], 1.0, "0.0%", 0, text="100.0%")
        # As in the old workbook, the FE total is the sum of the lines as they are shown (two decimals). The old cell
        # showed it with one decimal; here it keeps the two, and the format shows one.
        shown = round(sum(round(line["fe"], 2) for line in s["lines"]), 2)
        put(r[10], shown, "#,##0.0", 0.0501)
        stats["FE totals that differ from the unrounded sum in the decimal shown"] += f"{shown:.1f}" != f"{s['fe']:.1f}"
        k += 1
        assert rows[k][1].value == "Resumen físico:", (fk, k)
        by_group = Counter()
        for line in s["lines"]:
            by_group[line["group"]] += line["boxes"]
        while k < len(rows) and rows[k][2].value in ORDER:        # share of the boxes by physical type
            share = by_group[rows[k][2].value] / s["boxes"]
            put(rows[k][3], share, "0.0%", 0.00051, text=f"{100 * share:.1f}%")
            k += 1
        assert abs(s["wet_boxes"] - by_group["Wet pack"]) == 0
    assert sorted(seen) == sorted(src)

    # ---- sheet with one row per flight
    ws = wb["Lista de Vuelos"]
    listed = []
    for r in ws.iter_rows(min_row=2):
        if r[0].value is None:
            continue
        code = str(int(r[0].value)) if isinstance(r[0].value, float) else str(r[0].value).strip()
        if isinstance(r[1].value, datetime.datetime):
            day = r[1].value.date()
            stats["dates that were dates"] += 1
        else:
            dd, mm, yy = re.match(r"(\d+)-(\w+)-(\d+)", str(r[1].value)).groups()
            day = datetime.date(2000 + int(yy) % 100, MONTH[mm], int(dd))
            stats["dates that were text"] += 1
        fk = f"{day.isoformat()}|{code}"
        s, p = src[fk], pipe[fk]
        listed.append(fk)
        stats["flight codes that were numbers"] += isinstance(r[0].value, float)
        r[0].value, r[0].number_format = code, "@"
        r[1].value, r[1].number_format = datetime.datetime(day.year, day.month, day.day), "dd-mmm-yy"
        assert r[3].value == p["arrival"], fk
        put(r[4], int(p["waybills"]), "0", 0)
        put(r[5], s["boxes"], "#,##0", 0.6, scale=1000)
        put(r[6], float(p["chw_kg"]), "#,##0", 0.6, scale=1000)
        put(r[7], float(p["gross_kg"]), "#,##0", 0.6, scale=1000)
        put(r[8], s["wet_boxes"] / s["boxes"], "0.0%", 0.00051, text=f"{100 * s['wet_boxes'] / s['boxes']:.1f}%")
        assert r[9].value == ("SÍ" if float(p["chw_kg"]) > TARGET_KG else "No"), fk          # the one flag whose limit is in the project
    assert sorted(listed) == sorted(src)
    last = [r for r in ws.iter_rows(min_row=2) if r[0].value is None and r[8].value is not None]
    assert len(last) == 1 and str(last[0][8].value).startswith("Vuelos que exceden")
    for j in (9, 10, 11):                  # counts of the flags above them
        count = sum(1 for r in ws.iter_rows(min_row=2) if r[0].value is not None and r[j].value == "SÍ")
        put(last[0][j], count, "0", 0)
    new_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(new_path)
    return dict(stats)


def check_saved(new_path: Path) -> dict:
    """The saved workbook, read again: no measure is a date or a text any more, and the flights match calibration/vuelos.csv exactly."""
    wb = openpyxl.load_workbook(new_path)
    pipe = {(r["date"], r["flight"]): r for r in csv.DictReader((PKG / "calibration" / "vuelos.csv").open(encoding="utf8"))}
    ws = wb["Lista de Vuelos"]
    flights = 0
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            continue
        p = pipe[(r[1].strftime("%Y-%m-%d"), r[0])]
        assert (r[4], r[5], r[6], r[7]) == (int(p["waybills"]), sum(int(p[t]) for t in "FHQTO"), float(p["chw_kg"]), float(p["gross_kg"])), r[0]
        flights += 1
    ws = wb["Todos los vuelos"]
    dates = text = numbers = lines = 0
    volume_ok = 0
    grid = [[c.value for c in r] for r in ws.iter_rows()]
    starts = [i for i, r in enumerate(grid) if isinstance(r[1], str) and "·" in r[1]]
    for b, i in enumerate(starts):
        end = starts[b + 1] if b + 1 < len(starts) else len(grid)
        total = 0
        for r in grid[i + 4:end]:
            if r[1] == "Total":
                assert r[8] == total, grid[i][1]
                break
            lines += 1
            total += r[8]
            assert isinstance(r[2], str)
            for j in (4, 5, 6, 7, 8, 9, 10):
                v = r[j]
                dates += isinstance(v, datetime.datetime)
                text += isinstance(v, str) and v not in EMPTY
                numbers += isinstance(v, (int, float))
            if r[4] not in EMPTY:
                assert abs(r[4] * r[5] * r[6] / 1000 - r[7]) <= 0.051
                volume_ok += 1
    assert dates == 0 and text == 0 and flights == 35 and len(starts) == 35
    return {"flights_equal_to_calibration_vuelos_csv": flights, "box_lines": lines, "measures_that_are_numbers": numbers, "measures_that_are_dates": dates,
            "measures_that_are_text": text, "lines_where_length_width_height_give_the_volume": volume_ok}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(PKG.parent), help="folder with data/, shipment_typebox.xlsx, tipo_caja.xlsx and the old workbook")
    ap.add_argument("--out", default=None, help="where to write the new workbook (default: next to the old one)")
    a = ap.parse_args(argv)
    root = Path(a.root)
    new_path = Path(a.out) if a.out else root / NEW
    stats = rebuild(root, root / OLD, new_path)
    saved = check_saved(new_path)
    report = {"old_workbook": OLD, "new_workbook": new_path.name, "cells_written_and_what_the_old_cell_was": stats, "saved_workbook_read_again": saved}
    REPORT.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf8")
    print(json.dumps(report, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
