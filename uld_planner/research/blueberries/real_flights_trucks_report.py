"""Checks and tables of ``real_flights_trucks.py`` (blueberry pallets, flowers arriving by trucks).

Writes ``resultados_camiones.md`` (English), ``tablas_camiones_es.md`` (Spanish) and ``resumen_camiones.json``.

Usage (from uld_planner/):
    PYTHONPATH=src python research/blueberries/real_flights_trucks_report.py
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parents[1]
FLIGHTS = ["C1", "C2", "C3", "C4"]
NAME_ES = {"v0": "Heurístico base, camión por camión", "v2m": "Heurístico con mejora y manifiesto, camión por camión"}
NAME_EN = {"v0": "Base heuristic, truck by truck", "v2m": "Heuristic with improvement and manifest, truck by truck"}


def es(x, nd: int = 1) -> str:
    return f"{x:,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def en(x, nd: int = 1) -> str:
    return f"{x:,.{nd}f}"


def load():
    d = json.loads((HERE / "resultados_camiones.json").read_text(encoding="utf8"))
    G = defaultdict(list)
    for r in d["runs"]:
        G[(r["flight"], r["algorithm"], r["pallets"])].append(r)
    return d, G


def robust(G, cid, a):
    """Largest number of pallets that fits in every arrival order tried."""
    return max(n for (c, x, n), rows in G.items() if c == cid and x == a and n > 0 and all(r["feasible"] for r in rows))


def check(d, G):
    notes = []
    final = json.loads((PKG / "research" / "batches" / "resultados_final.json").read_text(encoding="utf8"))
    for cid in FLIGHTS:
        rows = G[(cid, "v0", 0)]
        assert len(rows) == d["orders_v0"] and all(r["feasible"] for r in rows), cid
        for r in rows:   # flowers alone by trucks: the runs of research/batches
            old = final[f"{cid}|one|{r['seed']}"]["v0"]
            assert (r["contours_used"], r["flower_boxes_loaded"]) == (old["contours"], old["loaded"]), (cid, r["seed"])
        for a, orders in (("v0", d["orders_v0"]), ("v2m", d["orders_v2"])):
            top = d["full_information_max"][f"{cid}|{'v2' if a == 'v2m' else 'v0'}"] + 1
            b = robust(G, cid, a)
            tried = sorted(n for (c, x, n) in G if c == cid and x == a and n > 0)
            assert tried == list(range(b, top + 1)) and all(len(G[(cid, a, n)]) == orders for n in tried), (cid, a, tried)
            assert not any(r["feasible"] for r in G[(cid, a, top)]), (cid, a, "one more than the full information maximum fits in some order")
    notes.append(f"Without pallets, base heuristic truck by truck is the run of research/batches in the {d['orders_v0']} arrival orders of each flight "
                 "(contours in use and boxes loaded equal resultados_final.json), and every flower box is loaded.")
    notes.append(f"For each flight and builder the run goes down from the full information maximum plus one until a number of pallets fits in every arrival order "
                 f"tried ({d['orders_v0']} orders for the base heuristic, {d['orders_v2']} for the heuristic with improvement and manifest). One pallet more than the full information maximum "
                 "fits in no arrival order.")
    for rows in G.values():
        for r in rows:
            assert r["flower_boxes_over_pallets"] == 0 and not r["other_violations"] and r["gross_kg"] <= r["payload_kg"] + 1e-6
            assert r["max_pallets_in_a_contour"] <= 2 and (r["min_pallet_margin_cm"] is None or r["min_pallet_margin_cm"] >= 25)
    notes.append(f"In the {sum(len(v) for v in G.values())} runs: no flower box stands on a pallet or above it; at most two pallets per contour; the gross weight stays "
                 "within the payload of the 22 positions; the only thing the validator flags is the center of gravity tolerance.")
    return notes


def table_main(d, G, lang):
    head = (["Vuelo", "Máximo con información completa, heurístico base", "Ídem, heurístico con mejora", "Por camiones, heurístico base: pallets que entran en todos los órdenes",
             "Por camiones, heurístico con mejora y manifiesto: pallets que entran en todos los órdenes"] if lang == "es" else
            ["Flight", "Maximum with full information, base heuristic", "Same, heuristic with improvement", "By trucks, base heuristic: pallets that fit in every arrival order",
             "By trucks, heuristic with improvement and manifest: pallets that fit in every arrival order"])
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for cid in FLIGHTS:
        out.append("| " + " | ".join([cid, str(d["full_information_max"][f"{cid}|v0"]), str(d["full_information_max"][f"{cid}|v2"]),
                                      str(robust(G, cid, "v0")), str(robust(G, cid, "v2m"))]) + " |")
    return "\n".join(out)


def table_detail(d, G, lang):
    f, name = (es, NAME_ES) if lang == "es" else (en, NAME_EN)
    head = (["Vuelo", "Heurístico", "Pallets", "Órdenes de llegada en los que entra", "Órdenes probados", "Cajas de flor sin cargar, peor orden",
             "PAG en uso (mínimo a máximo)", "Segundos por orden (media)"] if lang == "es" else
            ["Flight", "Builder", "Pallets", "Arrival orders in which it fits", "Orders tried", "Flower boxes left unloaded, worst order",
             "Contours in use (smallest to largest)", "Seconds per order (mean)"])
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for cid in FLIGHTS:
        for a in ("v0", "v2m"):
            for n in sorted((n for (c, x, n) in G if c == cid and x == a), reverse=True):
                rows = G[(cid, a, n)]
                used = sorted(r["contours_used"] for r in rows)
                out.append("| " + " | ".join([cid, name[a], str(n), str(sum(r["feasible"] for r in rows)), str(len(rows)), str(max(r["flower_boxes_left"] for r in rows)),
                                              str(used[0]) if used[0] == used[-1] else f"{used[0]} {'a' if lang == 'es' else 'to'} {used[-1]}",
                                              f(sum(r["seconds"] for r in rows) / len(rows))]) + " |")
    return "\n".join(out)


def summary(d, G):
    out = {"orders_v0": d["orders_v0"], "orders_v2": d["orders_v2"], "flights": {}}
    for cid in FLIGHTS:
        out["flights"][cid] = {
            "full": {a: d["full_information_max"][f"{cid}|{a}"] for a in ("v0", "v2")}, "trucks": {a: robust(G, cid, a) for a in ("v0", "v2m")},
            "levels": {a: {str(n): {"fits": sum(r["feasible"] for r in rows), "orders": len(rows), "worst_left": max(r["flower_boxes_left"] for r in rows),
                                    "limits": sorted({r["limit"] for r in rows if r["limit"]})}
                           for (c, x, n), rows in sorted(G.items()) if c == cid and x == a} for a in ("v0", "v2m")},
            "trucks_per_flight": G[(cid, "v0", 0)][0]["trucks"],
        }
    out["runs"] = {a: sum(len(v) for (c, x, n), v in G.items() if x == a) for a in ("v0", "v2m")}
    out["seconds_per_order"] = {a: round(sum(r["seconds"] for (c, x, n), v in G.items() if x == a for r in v) / max(1, sum(len(v) for (c, x, n), v in G.items() if x == a)), 1) for a in ("v0", "v2m")}
    return out


def main() -> int:
    d, G = load()
    notes = check(d, G)
    s = summary(d, G)
    s["checks"] = notes
    (HERE / "resumen_camiones.json").write_text(json.dumps(s, indent=1, ensure_ascii=False), encoding="utf8")
    (HERE / "tablas_camiones_es.md").write_text("# Tablas en castellano de los arándanos por camiones (generadas por real_flights_trucks_report.py; no editar a mano)\n\n"
                                                "## X1. Cuántos pallets entran por camiones\n\n" + table_main(d, G, "es") + "\n\n## X2. Detalle por número de pallets\n\n"
                                                + table_detail(d, G, "es") + "\n", encoding="utf8")
    (HERE / "resultados_camiones.md").write_text("# Blueberry pallets on the calibration flights, flowers arriving by trucks\n\nGenerated by "
                                                 "`research/blueberries/real_flights_trucks_report.py` from `resultados_camiones.json`. The pallets are at the airport before the "
                                                 "first truck of flowers; one truck per postharvest site, random arrival orders. Preliminary results.\n\n## Checks\n\n"
                                                 + "\n".join(f"- {n}" for n in notes) + "\n\n## 1. Pallets that fit by trucks\n\n" + table_main(d, G, "en")
                                                 + "\n\n## 2. Detail by number of pallets\n\n" + table_detail(d, G, "en") + "\n", encoding="utf8")
    print("\n".join(n[:110] for n in notes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
