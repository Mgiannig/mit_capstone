"""Tables of ``real_flights_trucks_together_20.py``: blueberry pallets by trucks on the 20 flights.

For each flight:

* Base heuristic, every case (every position of the blueberry truck and the 30 arrival
  orders): the number of pallets that fits in every case, the number that fits when the
  blueberries arrive before every flower truck (in the 30 orders), and the share of the
  cases in which at least that number fits. These are the two numbers of the decision of
  6 December 2026 (what always fits, and what fits in most cases with its percentage).
* Heuristic with improvement and manifest, two cases per arrival order: the blueberry
  truck after every flower truck, and one position drawn for the order. The same
  numbers on those cases, next to the base heuristic on the same cases.

Writes ``resumen_camiones_juntos_20.json``, ``tablas_camiones_juntos_20_es.md`` and
``resultados_camiones_juntos_20.md``. The numbers of a flight whose runs are not complete
are marked.

Usage (from uld_planner/):
    PYTHONPATH=src python research/blueberries/real_flights_trucks_together_20_report.py
"""

from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import real_flights_trucks_together_20 as m  # noqa: E402
import importlib.util  # noqa: E402

spec = importlib.util.spec_from_file_location("flight_set", HERE.parent / "batches" / "flight_set.py")
fs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fs)

tt = m.tt
SUMMARY = HERE / "resumen_camiones_juntos_20.json"
TABLES = {"es": HERE / "tablas_camiones_juntos_20_es.md", "en": HERE / "resultados_camiones_juntos_20.md"}


def pct(x: float, lang: str) -> str:
    s = f"{100 * x:.0f}%"
    return s


def summary() -> dict:
    sc = m.setup()
    top = m.full_information_max()
    v0, v2 = m.done("v0"), m.done("v2m")
    out = {"orders": m.ORDERS, "flights": {}}
    for cid, s in sc.items():
        t = m.trucks(cid)
        cases = [(seed, p) for p in range(t + 1) for seed in range(m.ORDERS)]
        have = [k for k in cases if (cid, *k) in v0]
        f = {"calibration_id": s.get("calibration_id"), "trucks": t, "full_information": top[cid], "v0_cases": len(cases), "v0_cases_done": len(have)}
        if len(have) == len(cases):
            best = {k: v0[(cid, *k)]["best"] for k in cases}
            before = min(best[(seed, 0)] for seed in range(m.ORDERS))
            f["v0"] = {"always": min(best.values()), "median": statistics.median(best.values()), "max": max(best.values()), "before": before,
                       "share_before": sum(1 for b in best.values() if b >= before) / len(best),
                       "last": min(best[(seed, t)] for seed in range(m.ORDERS)),
                       "runs": sum(len(v0[(cid, *k)]["tried"]) for k in cases)}
            rows = {"last": [], "drawn": []}
            for seed in range(m.ORDERS):
                for kind, p in (("last", t), ("drawn", tt.drawn(cid, seed))):
                    r = v2.get((cid, seed, p))
                    if r is not None:
                        rows[kind].append({"seed": seed, "position": p, "v0": best[(seed, p)], "v2m": r["best"], "runs": len(r["tried"]), "seconds": r["seconds"]})
            both = {(r["seed"], r["position"]): r for kind in rows for r in rows[kind]}.values()
            f["v2m"] = {
                "last_orders": len(rows["last"]), "drawn_orders": len(rows["drawn"]),
                "last_all": min((r["v2m"] for r in rows["last"]), default=None), "last_all_v0": min((r["v0"] for r in rows["last"]), default=None),
                "drawn_before": sum(1 for r in rows["drawn"] if r["v2m"] >= before), "drawn_before_v0": sum(1 for r in rows["drawn"] if r["v0"] >= before),
                "more": sum(1 for r in both if r["v2m"] > r["v0"]), "same": sum(1 for r in both if r["v2m"] == r["v0"]),
                "fewer": sum(1 for r in both if r["v2m"] < r["v0"]), "cases": len(both),
                "largest_difference": max((r["v2m"] - r["v0"] for r in both), default=None),
                "seconds_per_run": round(sum(r["seconds"] for r in both) / max(1, sum(r["runs"] for r in both)), 1),
                "hours": round(sum(r["seconds"] for r in both) / 3600, 2)}
        out["flights"][cid] = f
    kept = [cid for cid, s in sc.items() if fs.in_comparison(s["share_of_aircraft_target"])]          # rule of minimum load (flight_set.py)
    out["left_out"] = {cid: f for cid, f in out["flights"].items() if cid not in kept}
    out["flights"] = {cid: f for cid, f in out["flights"].items() if cid in kept}
    out["rule"] = {"min_share": fs.MIN_SHARE, "left_out": list(out["left_out"])}
    done = [f for f in out["flights"].values() if "v2m" in f]
    out["totals"] = {"flights_with_v0": len(done), "v0_cases": sum(f["v0_cases"] for f in done), "v0_runs": sum(f["v0"]["runs"] for f in done),
                     "v2m_cases": sum(f["v2m"]["cases"] for f in done), "v2m_more": sum(f["v2m"]["more"] for f in done),
                     "v2m_same": sum(f["v2m"]["same"] for f in done), "v2m_fewer": sum(f["v2m"]["fewer"] for f in done),
                     "v2m_hours": round(sum(f["v2m"]["hours"] for f in done), 1)}
    return out


HEAD = {
    "es": ["Vuelo", "Camiones de flor", "Máximo con información completa (heurístico base)", "Heurístico base: entra en todos los casos",
           "Heurístico base: entra si el arándano llega antes que toda la flor (N)", "Heurístico base: casos en los que entran N o más",
           "Con mejora y manifiesto, arándano después de toda la flor: entra en todos los órdenes probados (heurístico base en los mismos órdenes)",
           "Con mejora y manifiesto, posición sorteada: órdenes en los que entran N o más (heurístico base en los mismos casos)",
           "Casos en los que con mejora entra más / igual / menos que con el heurístico base", "Mayor diferencia (pallets)"],
    "en": ["Flight", "Flower trucks", "Maximum with full information (base heuristic)", "Base heuristic: fits in every case",
           "Base heuristic: fits when the blueberries arrive before every flower truck (N)", "Base heuristic: cases in which N or more fit",
           "With improvement and manifest, blueberries after every flower truck: fits in every order tried (base heuristic in the same orders)",
           "With improvement and manifest, drawn position: orders in which N or more fit (base heuristic in the same cases)",
           "Cases in which improvement fits more / the same / fewer than the base heuristic", "Largest difference (pallets)"],
}


def table(s: dict, lang: str) -> str:
    out = ["| " + " | ".join(HEAD[lang]) + " |", "|" + "---|" * len(HEAD[lang])]
    of = " de " if lang == "es" else " of "
    for cid, f in s["flights"].items():
        name = cid + (f" ({f['calibration_id']})" if f["calibration_id"] else "")
        if "v0" not in f:
            out.append(f"| {name} | {f['trucks']} | {f['full_information']} | " + " | ".join(["…"] * 7) + " |")
            continue
        a, b = f["v0"], f["v2m"]
        last = f"{b['last_all']} ({b['last_all_v0']}); {'órdenes' if lang == 'es' else 'orders'}: {b['last_orders']}" if b["last_orders"] else "…"
        drawn = f"{b['drawn_before']}{of}{b['drawn_orders']} ({b['drawn_before_v0']}{of}{b['drawn_orders']})" if b["drawn_orders"] else "…"
        cmp_ = f"{b['more']} / {b['same']} / {b['fewer']}" if b["cases"] else "…"
        out.append(f"| {name} | {f['trucks']} | {f['full_information']} | {a['always']} | {a['before']} | {pct(a['share_before'], lang)}{of}{f['v0_cases']} | "
                   f"{last} | {drawn} | {cmp_} | {b['largest_difference'] if b['cases'] else '…'} |")
    return "\n".join(out)


def main() -> int:
    s = summary()
    SUMMARY.write_text(json.dumps(s, indent=1), encoding="utf8")
    t = s["totals"]
    n, codes, out = len(s["flights"]), ", ".join(s["left_out"]), {**s, "flights": s["left_out"]}
    notes = {
        "es": (f"Arándanos por camiones en los {n} vuelos de la comparación, con el arándano llegando en un camión más. Heurístico base: todos los casos de {t['flights_with_v0']} vuelos "
               f"({t['v0_cases']} casos, {t['v0_runs']} corridas). Heurístico con mejora y manifiesto: dos casos por orden de llegada ({t['v2m_cases']} casos, "
               f"{t['v2m_hours']} horas de cálculo); entra más que con el heurístico base en {t['v2m_more']}, lo mismo en {t['v2m_same']} y menos en {t['v2m_fewer']}. "
               f"Un caso es un orden de llegada de los camiones de flor y una posición del camión de arándano. {fs.NOTE_ES} Queda fuera {codes}, que va aparte al final. Resultados preliminares.\n\n"),
        "en": (f"Blueberry pallets by trucks on {n} of the 20 candidate flights, the blueberries arriving in one more truck. Base heuristic: every case of {t['flights_with_v0']} flights "
               f"({t['v0_cases']} cases, {t['v0_runs']} runs). Heuristic with improvement and manifest: two cases per arrival order ({t['v2m_cases']} cases, "
               f"{t['v2m_hours']} hours of computing); it fits more than the base heuristic in {t['v2m_more']}, the same in {t['v2m_same']} and fewer in {t['v2m_fewer']}. "
               f"A case is an arrival order of the flower trucks and a position of the blueberry truck. {fs.NOTE_EN} It leaves out {codes}, shown apart at the end. Preliminary results.\n\n"),
    }
    for lang, path in TABLES.items():
        apart = {"es": f"\n\nFuera de la comparación por la regla de carga mínima: {codes}.\n\n", "en": f"\n\nLeft out of the comparison by the rule of minimum load: {codes}.\n\n"}
        path.write_text(notes[lang] + table(s, lang) + apart[lang] + table(out, lang) + "\n", encoding="utf8")
    print(f"written: {SUMMARY.name}, {TABLES['es'].name}, {TABLES['en'].name}; flights complete with the base heuristic: {t['flights_with_v0']}; "
          f"cases with improvement: {t['v2m_cases']} (more {t['v2m_more']}, same {t['v2m_same']}, fewer {t['v2m_fewer']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
