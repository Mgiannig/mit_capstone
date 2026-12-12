"""Checks and tables of ``real_flights_20.py`` (blueberry pallets on the 20 candidate flights).

Writes ``resultados_20_vuelos.md`` (English), ``tablas_20_es.md`` (Spanish) and ``resumen_20.json``.

Usage (from uld_planner/):
    PYTHONPATH=src python research/blueberries/real_flights_20_report.py
"""

from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
import importlib.util  # noqa: E402

spec = importlib.util.spec_from_file_location("flight_set", HERE.parent / "batches" / "flight_set.py")
fs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fs)
ALGS = ("v0", "v2", "v0c1", "v0x")
MONTH_ES = {1: "ene", 2: "feb", 3: "mar", 4: "abr"}
MONTH_EN = {1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr"}


def es(x, nd: int = 1) -> str:
    return f"{x:,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def en(x, nd: int = 1) -> str:
    return f"{x:,.{nd}f}"


def load():
    d = json.loads((HERE / "resultados_20_vuelos.json").read_text(encoding="utf8"))
    R = {(r["flight"], r["algorithm"], r["pallets"]): r for r in d["runs"]}
    F = json.loads((HERE / "vuelos_20.json").read_text(encoding="utf8"))
    return d, R, F


def best(R, cid, a):
    return max((n for (c, x, n), r in R.items() if c == cid and x == a and r["feasible"]), default=None)


def in_range(s) -> bool:
    """Criterion 1 of the calibration of Delivery 3: k_vol and k_weight between 0.90 and 1.10."""
    return 0.90 <= s["k_vol"] <= 1.10 and 0.90 <= s["k_weight"] <= 1.10


def check(d, R, F):
    notes = []
    four = json.loads((HERE / "resultados_vuelos.json").read_text(encoding="utf8"))["runs"]
    for s in F:
        cid = s["id"]
        for a in ("v0", "v0c1", "v0x"):
            ok = sorted(n for (c, x, n), r in R.items() if c == cid and x == a and r["feasible"])
            assert ok and ok == list(range(ok[-1] + 1)), (cid, a)
        b0, b2 = best(R, cid, "v0"), best(R, cid, "v2")
        assert b2 >= b0 and all(R[(cid, "v2", n)]["feasible"] for n in range(max(b0, 1), b2 + 1))
        after = sorted(n for (c, x, n) in R if c == cid and x == "v2" and n > b2)
        assert (after[:3] == [b2 + 1, b2 + 2, b2 + 3] or b2 + len(after) == 44) and not any(R[(cid, "v2", n)]["feasible"] for n in after), (cid, after)
        if s["calibration_id"]:
            for a in ("v0", "v2", "v0x"):
                old = max(r["pallets"] for r in four if r["flight"] == s["calibration_id"] and r["algorithm"] == a and r["feasible"])
                assert old == best(R, cid, a), (cid, a)
    notes.append("In the 20 flights the flowers alone fit with the base heuristic. For base heuristic (two pallets per contour, one per contour and exclusive contours) "
                 "the numbers of pallets that fit run from 0 to the maximum without gaps. Heuristic with improvement fits at least as many pallets as the base heuristic, and the "
                 "three numbers after its maximum do not fit (or the limit of 44 pallets is reached).")
    notes.append("The four calibration flights give the same maxima as research/blueberries/resultados_vuelos.json (base heuristic, heuristic with improvement and exclusive contours).")
    for key, r in R.items():
        assert r["flower_boxes_over_pallets"] == 0 and not r["other_violations"] and r["gross_kg"] <= r["payload_kg"] + 1e-6, key
    notes.append(f"In the {len(R)} runs: no flower box stands on a pallet or above it; the gross weight stays within the payload of the 22 positions; "
                 "the only thing the validator flags is the center of gravity tolerance.")
    return notes


def stop(R, cid, lang):
    b2 = best(R, cid, "v2")
    if (cid, "v2", b2 + 1) not in R:
        return "tope de 44 pallets" if lang == "es" else "limit of 44 pallets"
    lim = R[(cid, "v2", b2 + 1)]["limit"]
    return {"space": "espacio", "weight": "peso", "pallets": "no entra el pallet"}[lim] if lang == "es" else {"space": "space", "weight": "weight", "pallets": "the pallet does not fit"}[lim]


def table(d, R, F, lang):
    f, month = (es, MONTH_ES) if lang == "es" else (en, MONTH_EN)
    head = (["Vuelo", "Fecha", "CHW del vuelo, % de la meta del avión", "k_vol", "k_weight", "Dentro del criterio 1 de la calibración", "Cajas de flor en las 22 posiciones",
             "PAG que usa la flor sola, heurístico base", "Máximo de pallets, heurístico base", "Ídem, heurístico con mejora", "Arándano con el máximo del heurístico con mejora (kg)", "Ídem, en % del CHW del avión",
             "Qué frena el pallet siguiente", "Máximo con un pallet por PAG, heurístico base", "Máximo con PAG exclusivas, heurístico base"] if lang == "es" else
            ["Flight", "Date", "CHW of the flight, % of the aircraft target", "k_vol", "k_weight", "Within criterion 1 of the calibration", "Flower boxes on the 22 positions",
             "Contours used by the flowers alone, base heuristic", "Most pallets, base heuristic", "Same, heuristic with improvement", "Blueberries at the maximum of the heuristic with improvement (kg)", "Same, as % of the aircraft CHW",
             "What stops the next pallet", "Most with one pallet per contour, base heuristic", "Most with exclusive contours, base heuristic"])
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for s in F:
        cid = s["id"]
        y, m, day = s["date"].split("-")
        b = {a: best(R, cid, a) for a in ALGS}
        name = cid + (f" ({s['calibration_id']})" if s["calibration_id"] else "")
        yes = ("sí" if in_range(s) else "no") if lang == "es" else ("yes" if in_range(s) else "no")
        out.append("| " + " | ".join([name, f"{int(day)}-{month[int(m)]}" if lang == "es" else f"{month[int(m)]} {int(day)}", f(100 * s["share_of_aircraft_target"]) + "%",
                                      f(s["k_vol"], 3), f(s["k_weight"], 3), yes, f(R[(cid, "v0", 0)]["flower_boxes"], 0), str(R[(cid, "v0", 0)]["contours_used"]),
                                      str(b["v0"]), str(b["v2"]), f(b["v2"] * d["pallet"]["weight"], 0), f(100 * b["v2"] * d["pallet"]["weight"] / d["chw_aircraft_kg"]) + "%",
                                      stop(R, cid, lang), str(b["v0c1"]), str(b["v0x"])]) + " |")
    return "\n".join(out)


def summary(d, R, F):
    rows = []
    for s in F:
        cid = s["id"]
        b = {a: best(R, cid, a) for a in ALGS}
        rows.append({"id": cid, "calibration_id": s["calibration_id"], "date": s["date"], "share": s["share_of_aircraft_target"], "k_vol": s["k_vol"], "k_weight": s["k_weight"],
                     "in_range": in_range(s), "max": b, "stop": stop(R, cid, "en"), "flowers_alone_contours": R[(cid, "v0", 0)]["contours_used"],
                     "flowers_alone_volume": R[(cid, "v0", 0)]["volume_share"],
                     "payload_left_at_max_v2": R[(cid, "v2", b["v2"])]["payload_left_kg"], "kg_v2": b["v2"] * d["pallet"]["weight"],
                     "share_pct_v2": round(100 * b["v2"] * d["pallet"]["weight"] / d["chw_aircraft_kg"], 1)})

    def stats(sel, a):
        v = sorted(r["max"][a] for r in rows if sel(r))
        if not v:
            return {"n": 0, "values": []}
        return {"n": len(v), "min": v[0], "median": statistics.median(v), "max": v[-1], "at_least_8": sum(1 for x in v if x >= 8), "values": v}

    return {"flights": rows,
            "all": {a: stats(lambda r: True, a) for a in ALGS}, "in_range": {a: stats(lambda r: r["in_range"], a) for a in ALGS},
            "v2_more_than_v0": [r["id"] for r in rows if r["max"]["v2"] > r["max"]["v0"]],
            "two_vs_one": {"two_more_in": sum(1 for r in rows if r["max"]["v0"] > r["max"]["v0c1"]), "equal_in": sum(1 for r in rows if r["max"]["v0"] == r["max"]["v0c1"]),
                           "one_more_in": sum(1 for r in rows if r["max"]["v0"] < r["max"]["v0c1"])},
            "mixed_vs_exclusive": {"mixed_more_in": sum(1 for r in rows if r["max"]["v0"] > r["max"]["v0x"])},
            "stops": {k: sum(1 for r in rows if r["stop"] == k) for k in sorted({r["stop"] for r in rows})},
            "out_of_range": [r["id"] for r in rows if not r["in_range"]],
            "runs": {a: sum(1 for k in R if k[1] == a) for a in ALGS}, "seconds_v2_max": max(r["seconds"] for k, r in R.items() if k[1] == "v2")}


def main() -> int:
    d, R, F = load()
    notes = check(d, R, F)                    # the checks cover the 20 candidate flights
    F, left_out = ([x for x in F if fs.in_comparison(x["share_of_aircraft_target"]) == keep] for keep in (True, False))   # rule of minimum load (flight_set.py)
    s = summary(d, R, F)
    s["left_out"] = summary(d, R, left_out)["flights"]
    s["rule"] = {"min_share": fs.MIN_SHARE, "left_out": [x["id"] for x in left_out]}
    s["checks"] = notes
    n, codes = len(F), ", ".join(x["id"] for x in left_out)
    (HERE / "resumen_20.json").write_text(json.dumps(s, indent=1, ensure_ascii=False), encoding="utf8")
    (HERE / "tablas_20_es.md").write_text(f"# Tabla en castellano de los arándanos sobre los {n} vuelos de la comparación (generada por real_flights_20_report.py; no editar a mano)\n\n"
                                           f"{fs.NOTE_ES} Queda fuera {codes}, que va aparte en la tabla W2.\n\n"
                                           f"## W1. Cuántos pallets de arándano entran en cada uno de los {n} vuelos\n\n" + table(d, R, F, "es")
                                           + f"\n\n## W2. Fuera de la comparación por la regla de carga mínima: {codes}\n\n" + table(d, R, left_out, "es") + "\n", encoding="utf8")
    (HERE / "resultados_20_vuelos.md").write_text(f"# Blueberry pallets on {n} of the 20 candidate flights of Delivery 3: full information\n\n"
                                                  f"{fs.NOTE_EN} It leaves out {codes}, shown apart at the end. "
                                                  "Generated by `research/blueberries/real_flights_20_report.py` from `resultados_20_vuelos.json`. Every flower box of the flight is mandatory; "
                                                  "full pallets; mixed contours with up to two pallets unless stated. Preliminary results.\n\n## Checks\n\n"
                                                  + "\n".join(f"- {x}" for x in notes) + "\n\n## Most blueberry pallets per flight\n\n" + table(d, R, F, "en")
                                                  + f"\n\n## Left out of the comparison by the rule of minimum load: {codes}\n\n" + table(d, R, left_out, "en") + "\n", encoding="utf8")
    print("\n".join(notes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
