"""Checks and tables of ``real_flights_choices.py`` (three choices of the mixed contours).

Reads ``resultados_elecciones.json`` and, for the base case, ``resultados_20_vuelos.json``
(base heuristic: pallets in the middle, nothing on them, pallets first). Writes
``resultados_elecciones.md`` (English), ``tablas_elecciones_es.md`` (Spanish) and
``resumen_elecciones.json``.

Usage (from uld_planner/):
    PYTHONPATH=src python research/blueberries/real_flights_choices_report.py
"""

from __future__ import annotations

import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

from uld_planner.models import BLUEBERRY

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import real_flights_choices as ch  # noqa: E402

rf = ch.rf
COLUMNS = ["v0", "side", "flowers_first", "top_v0", "base_split", "top_split"]
NAME_ES = {"v0": "Base: pallets en el centro, nada encima, pallets primero", "side": "Pallets contra un costado (sin la regla del centro)",
           "flowers_first": "Flor primero y pallets en las PAG que queden vacías", "top_v0": "Flor encima permitida, apilando como el heurístico base",
           "base_split": "Regla SPLIT, nada encima", "top_split": "Regla SPLIT, flor encima permitida"}
NAME_EN = {"v0": "Base: pallets in the middle, nothing on them, pallets first", "side": "Pallets against one side (no core rule)",
           "flowers_first": "Flowers first and pallets in the contours left empty", "top_v0": "Flowers allowed on the pallets, stacked as the base heuristic does",
           "base_split": "Rule SPLIT, nothing on the pallets", "top_split": "Rule SPLIT, flowers allowed on the pallets"}


import importlib.util  # noqa: E402

spec = importlib.util.spec_from_file_location("flight_set", HERE.parent / "batches" / "flight_set.py")
fs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fs)


def es(x, nd: int = 1) -> str:
    return f"{x:,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def en(x, nd: int = 1) -> str:
    return f"{x:,.{nd}f}"


def load():
    d = json.loads((HERE / "resultados_elecciones.json").read_text(encoding="utf8"))
    base = json.loads((HERE / "resultados_20_vuelos.json").read_text(encoding="utf8"))
    flights = json.loads((HERE / "vuelos_20.json").read_text(encoding="utf8"))
    rows = defaultdict(dict)                                   # (flight, variant) -> {n: row}
    for r in d["runs"]:
        rows[(r["flight"], r["variant"])][r["pallets"]] = r
    for r in base["runs"]:
        if r["algorithm"] in ("v0", "v0x"):
            rows[(r["flight"], r["algorithm"])][r["pallets"]] = r
    return flights, rows


def best(rows, f, v) -> int:
    return max(n for n, r in rows[(f, v)].items() if r["feasible"])


def above_cm3(u, p) -> float:
    """Volume of the contour above pallet ``p``: the bands are anchored at y = 0."""
    lo, vol = p.z + p.dz, 0.0
    for top, width in u.bands:
        if top > lo:
            vol += p.dx * max(0.0, min(p.y + p.dy, width) - p.y) * (top - lo)
            lo = top
    return vol


def plan_detail(f: str, n: int, v: str) -> dict:
    if v == "v0":
        plan = rf.build(f, n, "v0")[0]
    else:
        plan = ch.build(f, n, v)[0]
    pallets, on_top = [], []
    for u in plan.ulds:
        for q in (p for p in u.placements if p.product == BLUEBERRY):
            pallets.append(above_cm3(u.uld_type, q) / 1e6)
            on_top.append(sum(p.weight for p in u.placements if p.product != BLUEBERRY and p.z >= q.z + q.dz - 1e-6
                              and p.x < q.x + q.dx - 1e-6 and q.x < p.x + p.dx - 1e-6 and p.y < q.y + q.dy - 1e-6 and q.y < p.y + p.dy - 1e-6))
    return {"above_m3_per_pallet": round(statistics.mean(pallets), 3) if pallets else None,
            "on_top_kg_mean": round(statistics.mean(on_top), 1) if on_top else None, "on_top_kg_max": round(max(on_top), 1) if on_top else None}


def check(flights, rows):
    notes = []
    ids = [s["id"] for s in flights]
    for f in ids:
        for v in COLUMNS + ["v0x"]:
            ns = sorted(n for n, r in rows[(f, v)].items() if r["feasible"])
            assert ns == list(range(ns[-1] + 1)), (f, v, "the numbers that fit have gaps")
            assert len(rows[(f, v)]) == rf.MAX_PALLETS + 1, (f, v)
        for v in ("side", "flowers_first", "base_split"):
            assert all(r["flower_boxes_over_pallets"] == 0 for r in rows[(f, v)].values()), (f, v)
        assert best(rows, f, "flowers_first") == best(rows, f, "v0x"), f
        for v in ("flowers_first", "top_v0", "base_split", "top_split"):
            assert all(r["min_pallet_margin_cm"] is None or r["min_pallet_margin_cm"] >= rf.CORE_MARGIN for r in rows[(f, v)].values()), (f, v)
    ch.check_builder()
    notes.append("The builder written for the runs with flowers on the pallets, used with the rule of the base heuristic and nothing on the pallets, gives the plan of "
                 "columns.build box by box (checked on F01 with 0, 3, 5 and 6 pallets).")
    notes.append(f"In the {sum(len(rows[(f, v)]) for f in ids for v in ch.VARIANTS)} runs: at most two pallets per contour; the gross weight stays within the payload of "
                 "the 22 positions; the only thing the validator flags is the center of gravity tolerance; no flower box stands on a pallet except in the two "
                 "alternatives that allow it. For every flight and alternative the numbers of pallets that fit run from 0 to the maximum, with no gaps.")
    notes.append("Flowers first gives, in the 20 flights, the maximum of the exclusive contours of resultados_20_vuelos.json: the pallets only get the contours "
                 "the flowers leave empty.")
    return notes


def table_20(flights, rows, lang):
    name = NAME_ES if lang == "es" else NAME_EN
    head = [("Vuelo" if lang == "es" else "Flight")] + [name[v] for v in COLUMNS]
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for s in flights:
        f = s["id"]
        out.append("| " + " | ".join([f + (f" ({s['calibration_id']})" if s.get("calibration_id") else "")] + [str(best(rows, f, v)) for v in COLUMNS]) + " |")
    return "\n".join(out)


def table_detail(flights, rows, lang, details):
    f_, name = (es, NAME_ES) if lang == "es" else (en, NAME_EN)
    head = (["Vuelo", "Alternativa", "Máximo de pallets", "PAG con pallets", "PAG fuera de la tolerancia de centro de gravedad", "Cajas de flor sobre los pallets",
             "Kg de flor sobre un pallet (media)", "Ídem, el pallet más cargado", "Volumen del contorno que queda encima de cada pallet (m³, media)"] if lang == "es" else
            ["Flight", "Alternative", "Most pallets", "Contours with pallets", "Contours outside the center of gravity tolerance", "Flower boxes on the pallets",
             "Kg of flowers on a pallet (mean)", "Same, the most loaded pallet", "Volume of the contour above each pallet (m3, mean)"])
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for s in flights:
        if not s.get("calibration_id"):
            continue
        f = s["id"]
        for v in COLUMNS:
            n = best(rows, f, v)
            r, d = rows[(f, v)][n], details[(f, v)]
            out.append("| " + " | ".join([s["calibration_id"], name[v], str(n), str(r["contours_with_pallets"]), str(r["cg_outside"]), str(r["flower_boxes_over_pallets"]),
                                          f_(d["on_top_kg_mean"]), f_(d["on_top_kg_max"]), f_(d["above_m3_per_pallet"], 2)]) + " |")
    return "\n".join(out)


def summary(flights, rows, details):
    ids = [s["id"] for s in flights]
    cal = {s["calibration_id"]: s["id"] for s in flights if s.get("calibration_id")}
    mx = {f: {v: best(rows, f, v) for v in COLUMNS + ["v0x"]} for f in ids}

    def versus(a, b):
        diff = [mx[f][a] - mx[f][b] for f in ids]
        return {"more_in": sum(d > 0 for d in diff), "equal_in": sum(d == 0 for d in diff), "less_in": sum(d < 0 for d in diff),
                "difference_min": min(diff), "difference_median": statistics.median(diff), "difference_max": max(diff),
                "equal_flights": [f for f, d in zip(ids, diff) if d == 0]}

    return {"max": mx, "calibration": {c: mx[f] for c, f in sorted(cal.items())},
            "center_vs_side": versus("v0", "side"), "pallets_first_vs_flowers_first": versus("v0", "flowers_first"),
            "flowers_first_vs_exclusive": versus("flowers_first", "v0x"), "top_v0_vs_base": versus("top_v0", "v0"),
            "top_split_vs_base_split": versus("top_split", "base_split"),
            "details": {f"{c}|{v}": details[(f, v)] for c, f in sorted(cal.items()) for v in COLUMNS},
            "runs": sum(len(rows[(f, v)]) for f in ids for v in ch.VARIANTS)}


def main() -> int:
    ch.use_20_flights()
    flights, rows = load()
    notes = check(flights, rows)                # the checks cover the 20 candidate flights
    flights, left_out = ([x for x in flights if fs.in_comparison(x["share_of_aircraft_target"]) == keep] for keep in (True, False))   # rule of minimum load (flight_set.py)
    n, codes = len(flights), ", ".join(x["id"] for x in left_out)
    details = {(s["id"], v): plan_detail(s["id"], best(rows, s["id"], v), v) for s in flights if s.get("calibration_id") for v in COLUMNS}
    s = summary(flights, rows, details)
    s["rule"] = {"min_share": fs.MIN_SHARE, "left_out": [x["id"] for x in left_out]}
    s["checks"] = notes
    (HERE / "resumen_elecciones.json").write_text(json.dumps(s, indent=1, ensure_ascii=False), encoding="utf8")
    (HERE / "tablas_elecciones_es.md").write_text(
        "# Tablas en castellano de las tres elecciones de las PAG combinadas (generadas por real_flights_choices_report.py; no editar a mano)\n\n"
        f"{fs.NOTE_ES} Queda fuera {codes}, que va aparte en la tabla Z3.\n\n"
        f"## Z1. Máximo de pallets con cada alternativa, en los {n} vuelos\n\n" + table_20(flights, rows, "es")
        + "\n\n## Z2. Los cuatro vuelos de calibración: el plan con el máximo de cada alternativa\n\n" + table_detail(flights, rows, "es", details)
        + f"\n\n## Z3. Fuera de la comparación por la regla de carga mínima: {codes}\n\n" + table_20(left_out, rows, "es") + "\n", encoding="utf8")
    (HERE / "resultados_elecciones.md").write_text(
        "# Three choices of the mixed contours, each one against its alternative\n\nGenerated by `research/blueberries/real_flights_choices_report.py` from "
        "`resultados_elecciones.json` and `resultados_20_vuelos.json`. Base heuristic engine, full information, every flower box of the flight on board. "
        "Preliminary results.\n\n## Checks\n\n" + "\n".join(f"- {n}" for n in notes) + f"\n\n{fs.NOTE_EN} It leaves out {codes}, shown apart in section 3.\n\n## 1. Most pallets with each alternative, {n} flights\n\n"
        + table_20(flights, rows, "en") + "\n\n## 2. The four calibration flights: the plan with the most pallets of each alternative\n\n"
        + table_detail(flights, rows, "en", details)
        + f"\n\n## 3. Left out of the comparison by the rule of minimum load: {codes}\n\n" + table_20(left_out, rows, "en") + "\n", encoding="utf8")
    print("\n".join(n[:120] for n in notes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
