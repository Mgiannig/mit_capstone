"""Checks and tables of ``real_flights_trucks_together.py`` (blueberry pallets by trucks,
the blueberries arriving together with the flowers).

Reads ``resultados_camiones_juntos_v0.csv`` (base heuristic, every position of the blueberry
truck), ``resultados_camiones_juntos_v2m.json`` and ``resultados_camiones_juntos_v2m_ultimo.json``
(heuristic with improvement and manifest: positions drawn, and the blueberry truck last). Writes
``resultados_camiones_juntos.md`` (English), ``tablas_camiones_juntos_es.md`` (Spanish)
and ``resumen_camiones_juntos.json``.

A case is one arrival order of the flower trucks and one position of the blueberry
truck. "Largest that fits" in a case is the largest number of pallets for which the
pallets and every flower box of the flight are loaded.

Usage (from uld_planner/):
    PYTHONPATH=src python research/blueberries/real_flights_trucks_together_report.py
"""

from __future__ import annotations

import csv
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parents[1]
sys.path.insert(0, str(HERE))
import real_flights_trucks_together as tg  # noqa: E402

FLIGHTS = tg.FLIGHTS


def es(x, nd: int = 1) -> str:
    return f"{x:,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def en(x, nd: int = 1) -> str:
    return f"{x:,.{nd}f}"


def num(x) -> str:
    return str(int(x)) if float(x) == int(x) else str(x)


def load_grid():
    cases = defaultdict(dict)        # (flight, seed, position) -> {n: row}
    alone = defaultdict(dict)        # flight -> {seed: row}
    with tg.GRID.open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            r["feasible"] = r["feasible"] == "True"
            for k in ("pallets", "seed", "trucks", "flower_boxes_left", "pallets_loaded", "contours_used", "contours_with_pallets", "cg_outside"):
                r[k] = int(r[k])
            if r["position"] == "":
                alone[r["flight"]][r["seed"]] = r
            else:
                r["position"], r["empty_at_arrival"] = int(r["position"]), int(r["empty_at_arrival"])
                cases[(r["flight"], r["seed"], r["position"])][r["pallets"]] = r
    return cases, alone


def largest(rows: dict) -> int:
    return max([n for n, r in rows.items() if r["feasible"]], default=0)


def load_v2m(case: str):
    p = tg.V2M[case]
    if not p.exists():
        return None
    out = defaultdict(dict)          # (flight, seed, position) -> {n: row}
    for r in json.loads(p.read_text(encoding="utf8"))["runs"]:
        if r["pallets"]:
            out[(r["flight"], r["seed"], r["position"])][r["pallets"]] = r
    return out


def complete(d) -> bool:
    """Every flight has its 10 cases and every search is closed (the run was not cut short)."""
    if d is None:
        return False
    for cid in FLIGHTS:
        mine = [rows for (c, s, p), rows in d.items() if c == cid]
        if len(mine) != tg.ORDERS_V2 or any(largest(rows) + 1 not in rows for rows in mine):
            return False
    return True


def check(cases, alone, full, v2):
    notes = []
    final = json.loads((PKG / "research" / "batches" / "resultados_final.json").read_text(encoding="utf8"))
    before = defaultdict(dict)       # the earlier run: pallets before the flowers
    for r in json.loads((HERE / "resultados_camiones.json").read_text(encoding="utf8"))["runs"]:
        before[r["algorithm"]][(r["flight"], r["seed"], r["pallets"])] = r
    same = 0
    gaps = 0
    for cid in FLIGHTS:
        trucks = alone[cid][0]["trucks"]
        assert sorted(alone[cid]) == list(range(tg.ORDERS_V0)) and all(r["feasible"] for r in alone[cid].values()), cid
        for s, r in alone[cid].items():      # flowers alone by trucks: the runs of research/batches
            old = final[f"{cid}|one|{s}"]["v0"]
            assert r["contours_used"] == old["contours"] and r["flower_boxes_left"] == 0, (cid, s)
        top = full[(cid, "v0")] + 1
        for p in range(trucks + 1):
            for s in range(tg.ORDERS_V0):
                rows = cases[(cid, s, p)]
                assert sorted(rows) == list(range(1, top + 1)), (cid, s, p)
                fits = sorted(n for n, r in rows.items() if r["feasible"])
                gaps += fits != list(range(1, len(fits) + 1))
                assert not rows[top]["feasible"], (cid, s, p, "one more than the full information maximum fits")
                if p == 0:
                    for n, r in rows.items():
                        o = before["v0"].get((cid, s, n))
                        if o is not None:
                            assert (r["feasible"], r["flower_boxes_left"], r["contours_used"], r["pallets_loaded"]) == \
                                   (o["feasible"], o["flower_boxes_left"], o["contours_used"], o["pallets_loaded"]), (cid, s, n)
                            same += 1
    n_cases = len(cases)
    n_runs = sum(len(v) for v in cases.values()) + sum(len(v) for v in alone.values())
    assert gaps == 0, f"{gaps} cases in which the numbers that fit have gaps"
    notes.append(f"Base heuristic: {n_runs} runs ({n_cases} cases: every position of the blueberry truck and {tg.ORDERS_V0} arrival orders of the flower trucks, with 1 to the "
                 "full information maximum plus one pallets; and the flowers alone). In every case the numbers of pallets that fit run from 1 to the largest, with no "
                 "gaps, and one pallet more than the full information maximum does not fit.")
    notes.append("Without pallets, base heuristic truck by truck is the run of research/batches (contours in use equal resultados_final.json; every flower box loaded).")
    notes.append(f"With the blueberry truck before every flower truck (position 0) the runs equal those of real_flights_trucks.py ({same} runs compared with "
                 "resultados_camiones.json: same result, same flower boxes left, same contours in use).")
    notes.append("In every run: no flower box stands on a pallet or above it; at most two pallets per contour, at least 25 cm from the edges of the base; the gross "
                 "weight stays within the payload of the 22 positions; the pallets loaded never exceed two per contour that was empty when the blueberry truck "
                 "arrived (asserted in the runs).")
    for case, d in v2.items():
        if d is None:
            continue
        for (cid, s, p), rows in d.items():
            best = largest(rows)
            assert best + 1 in rows and not rows[best + 1]["feasible"], (case, cid, s, p, "the search did not close above")
            assert all(rows[n]["feasible"] for n in rows if n <= best), (case, cid, s, p, "gap below the largest")
            if case == "drawn":
                assert p == tg.drawn(cid, s), (cid, s, p)
        n2 = sum(len(v) for v in d.values())
        notes.append(f"Heuristic with improvement and manifest, {'positions drawn' if case == 'drawn' else 'blueberry truck last'}: {n2} runs, {tg.ORDERS_V2} cases per flight. In every "
                     "case the largest number that fits was found by going up or down from the largest of the base heuristic: it fits, one more does not, and every "
                     "smaller number that was run fits. The number that fits in the 10 cases was run in the 10 cases.")
    return notes


def by_position(cases, cid, trucks):
    out = []
    for p in range(trucks + 1):
        best = [largest(cases[(cid, s, p)]) for s in range(tg.ORDERS_V0)]
        empty = [cases[(cid, s, p)][1]["empty_at_arrival"] for s in range(tg.ORDERS_V0)]
        out.append({"position": p, "all": min(best), "median": statistics.median(best), "max": max(best), "empty_min": min(empty), "empty_max": max(empty)})
    return out


def summary(cases, alone, full, v2):
    out = {"orders_v0": tg.ORDERS_V0, "orders_v2": tg.ORDERS_V2, "flights": {}}
    for cid in FLIGHTS:
        trucks = alone[cid][0]["trucks"]
        pos = by_position(cases, cid, trucks)
        every = [largest(cases[(cid, s, p)]) for p in range(trucks + 1) for s in range(tg.ORDERS_V0)]
        first = pos[0]["all"]
        keeps = [p["position"] for p in pos if p["all"] >= first]
        # Cases in which fewer pallets fit than when the blueberries come first: what stops the next pallet.
        below = [rows for (c, sd, p), rows in cases.items() if c == cid and largest(rows) < first]
        stops = [rows[largest(rows) + 1]["limit"] for rows in below]
        f = {"trucks": trucks, "full": {a: full[(cid, a)] for a in ("v0", "v2")}, "by_position": pos,
             "v0": {"cases": len(every), "all": min(every), "median": statistics.median(every), "max": max(every),
                    "cases_at_least_first": sum(b >= first for b in every), "first": first, "last": pos[-1]["all"], "last_median": pos[-1]["median"],
                    "last_position_that_keeps_first": max(k for k in keeps if all(q in keeps for q in range(k + 1))),
                    "below_first": {"cases": len(below), "no_empty_contour_for_the_next_pallet": stops.count("pallets"), "space": stops.count("space"),
                                    "two_per_empty_contour": sum(largest(rows) == 2 * rows[1]["empty_at_arrival"] for rows in below)},
                    "empty_when_last": [pos[-1]["empty_min"], pos[-1]["empty_max"]]}}
        for case, d in v2.items():
            if d is None:
                continue
            rows = []
            for (c, s, p), runs in sorted(d.items()):
                if c == cid:
                    rows.append({"seed": s, "position": p, "v0": largest(cases[(cid, s, p)]), "v2m": largest(runs),
                                 "empty_v2m": runs[largest(runs) or min(runs)]["empty_at_arrival"], "empty_v0": cases[(cid, s, p)][1]["empty_at_arrival"]})
            f[f"v2m_{case}"] = {"cases": rows, "all_v0": min(r["v0"] for r in rows), "all_v2m": min(r["v2m"] for r in rows),
                                "median_v0": statistics.median(r["v0"] for r in rows), "median_v2m": statistics.median(r["v2m"] for r in rows),
                                "v2m_more_in": sum(r["v2m"] > r["v0"] for r in rows), "v2m_less_in": sum(r["v2m"] < r["v0"] for r in rows),
                                "runs": sum(len(runs) for (c, s, p), runs in d.items() if c == cid),
                                "seconds_per_run": round(statistics.mean(r["seconds"] for (c, s, p), runs in d.items() if c == cid for r in runs.values()), 1)}
        out["flights"][cid] = f
    out["runs"] = {"v0": sum(len(v) for v in cases.values()) + sum(len(v) for v in alone.values()),
                   **{f"v2m_{case}": sum(len(v) for v in d.values()) for case, d in v2.items() if d is not None}}
    return out


def table_main(s, lang):
    head = (["Vuelo", "Camiones de flor", "Máximo con información completa, heurístico base", "Arándano antes que toda la flor: pallets que entran en los 30 órdenes",
             "Arándano en cualquier momento: pallets que entran en todos los casos", "Ídem: mediana de los casos", "Ídem: casos en los que entra lo mismo que llegando antes",
             "Arándano después de toda la flor: pallets que entran en los 30 órdenes"] if lang == "es" else
            ["Flight", "Flower trucks", "Maximum with full information, base heuristic", "Blueberries before every flower truck: pallets that fit in the 30 orders",
             "Blueberries at any moment: pallets that fit in every case", "Same: median of the cases", "Same: cases in which as many fit as when they arrive first",
             "Blueberries after every flower truck: pallets that fit in the 30 orders"])
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for cid in FLIGHTS:
        f = s["flights"][cid]
        v = f["v0"]
        out.append("| " + " | ".join([cid, str(f["trucks"]), str(f["full"]["v0"]), str(v["first"]), str(v["all"]), num(v["median"]).replace(".", "," if lang == "es" else "."),
                                      f"{v['cases_at_least_first']} {'de' if lang == 'es' else 'of'} {v['cases']}", str(v["last"])]) + " |")
    return "\n".join(out)


def table_position(s, lang):
    most = max(s["flights"][c]["trucks"] for c in FLIGHTS)
    head = [("Vuelo" if lang == "es" else "Flight")] + [str(p) for p in range(most + 1)]
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for cid in FLIGHTS:
        pos = s["flights"][cid]["by_position"]
        med = lambda x: num(x).replace(".", ",") if lang == "es" else num(x)
        out.append("| " + " | ".join([cid] + [f"{p['all']} ({med(p['median'])})" for p in pos] + [""] * (most + 1 - len(pos))) + " |")
    return "\n".join(out)


def table_empty(s, lang):
    most = max(s["flights"][c]["trucks"] for c in FLIGHTS)
    head = [("Vuelo" if lang == "es" else "Flight")] + [str(p) for p in range(most + 1)]
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for cid in FLIGHTS:
        pos = s["flights"][cid]["by_position"]
        cell = lambda p: str(p["empty_min"]) if p["empty_min"] == p["empty_max"] else f"{p['empty_min']} {'a' if lang == 'es' else 'to'} {p['empty_max']}"
        out.append("| " + " | ".join([cid] + [cell(p) for p in pos] + [""] * (most + 1 - len(pos))) + " |")
    return "\n".join(out)


def table_v2m(s, lang, case):
    head = (["Vuelo", "Camiones de flor que llegaron antes que el arándano, en cada uno de los 10 casos", "Heurístico base: lo que entra en cada caso",
             "Heurístico con mejora y manifiesto: lo que entra en cada caso", "Heurístico base: entra en los 10 casos", "Heurístico con mejora y manifiesto: entra en los 10 casos",
             "Casos en los que el heurístico con mejora entra más", "Casos en los que entra menos", "Segundos por corrida, heurístico con mejora (media)"] if lang == "es" else
            ["Flight", "Flower trucks that arrived before the blueberries, in each of the 10 cases", "Base heuristic: what fits in each case",
             "Heuristic with improvement and manifest: what fits in each case", "Base heuristic: fits in the 10 cases", "Heuristic with improvement and manifest: fits in the 10 cases",
             "Cases in which the heuristic with improvement fits more", "Cases in which it fits fewer", "Seconds per run, heuristic with improvement (mean)"])
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for cid in FLIGHTS:
        v = s["flights"][cid][f"v2m_{case}"]
        rows = v["cases"]
        out.append("| " + " | ".join([cid, ", ".join(str(r["position"]) for r in rows), ", ".join(str(r["v0"]) for r in rows), ", ".join(str(r["v2m"]) for r in rows),
                                      str(v["all_v0"]), str(v["all_v2m"]), str(v["v2m_more_in"]), str(v["v2m_less_in"]),
                                      (es if lang == "es" else en)(v["seconds_per_run"])]) + " |")
    return "\n".join(out)


def main() -> int:
    cases, alone = load_grid()
    full = tg.full_information_max()
    v2 = {case: load_v2m(case) for case in ("drawn", "last")}
    for case in v2:
        if v2[case] is not None and not complete(v2[case]):
            print(f"heuristic with improvement, case '{case}': the run is not complete; left out")
            v2[case] = None
    notes = check(cases, alone, full, v2)
    s = summary(cases, alone, full, v2)
    s["checks"] = notes
    (HERE / "resumen_camiones_juntos.json").write_text(json.dumps(s, indent=1, ensure_ascii=False), encoding="utf8")
    es_parts = ["# Tablas en castellano de los arándanos por camiones, con el arándano llegando junto con la flor (generadas por "
                "real_flights_trucks_together_report.py; no editar a mano)",
                "## Y1. Heurístico base: cuántos pallets entran según cuándo llega el camión de arándanos\n\n" + table_main(s, "es"),
                "## Y2. Heurístico base, por posición del camión de arándanos: pallets que entran en los 30 órdenes (entre paréntesis, la mediana)\n\n" + table_position(s, "es"),
                "## Y3. PAG vacías cuando llega el camión de arándanos, heurístico base (mínimo a máximo de los 30 órdenes)\n\n" + table_empty(s, "es")]
    en_parts = ["## 1. Base heuristic: pallets that fit depending on when the blueberry truck arrives\n\n" + table_main(s, "en"),
                "## 2. Base heuristic, by position of the blueberry truck: pallets that fit in the 30 orders (median in brackets)\n\n" + table_position(s, "en"),
                "## 3. Contours empty when the blueberry truck arrives, base heuristic (smallest to largest of the 30 orders)\n\n" + table_empty(s, "en")]
    if v2["drawn"] is not None:
        es_parts.append("## Y4. Heurístico con mejora y manifiesto contra heurístico base, en los mismos 10 casos (posición sorteada)\n\n" + table_v2m(s, "es", "drawn"))
        en_parts.append("## 4. Heuristic with improvement and manifest against the base heuristic, on the same 10 cases (position drawn)\n\n" + table_v2m(s, "en", "drawn"))
    if v2["last"] is not None:
        es_parts.append("## Y5. Heurístico con mejora y manifiesto contra heurístico base, con el camión de arándanos después de toda la flor (10 órdenes)\n\n" + table_v2m(s, "es", "last"))
        en_parts.append("## 5. Heuristic with improvement and manifest against the base heuristic, the blueberry truck after every flower truck (10 orders)\n\n" + table_v2m(s, "en", "last"))
    (HERE / "tablas_camiones_juntos_es.md").write_text("\n\n".join(es_parts) + "\n", encoding="utf8")
    (HERE / "resultados_camiones_juntos.md").write_text(
        "# Blueberry pallets by trucks, the blueberries arriving together with the flowers\n\nGenerated by "
        "`research/blueberries/real_flights_trucks_together_report.py`. The blueberries come in one more truck, at any moment of the window in which the flower "
        "trucks arrive; the column headers of the tables by position are the number of flower trucks that arrived before it. Preliminary results.\n\n## Checks\n\n"
        + "\n".join(f"- {n}" for n in notes) + "\n\n" + "\n\n".join(en_parts) + "\n", encoding="utf8")
    print("\n".join(n[:130] for n in notes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
