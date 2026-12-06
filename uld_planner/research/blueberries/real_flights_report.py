"""Checks and tables of ``real_flights.py``.

Writes ``resultados_vuelos.md`` (English), ``tablas_vuelos_es.md`` (the same tables in
Spanish, for ``claude/arandanos-vuelos-reales.md``) and ``resumen_vuelos.json``.

Usage (from uld_planner/):
    PYTHONPATH=src python research/blueberries/real_flights.py --report
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Dict, List

HERE = Path(__file__).resolve().parent
PKG = HERE.parents[1]
FLIGHTS = ["C1", "C2", "C3", "C4"]
BOXES_PER_PALLET = 240      # Delivery 3, section 5.4
LIMIT_ES = {"space": "espacio", "weight": "peso", "pallets": "no entra el pallet"}
LIMIT_EN = {"space": "space", "weight": "weight", "pallets": "the pallet does not fit"}
SHORT = {"es": {"v0": "base", "v2": "con mejora"}, "en": {"v0": "base", "v2": "with improvement"}}   # column "Heuristic"


def es(x, nd: int = 1) -> str:
    return f"{x:,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def en(x, nd: int = 1) -> str:
    return f"{x:,.{nd}f}"


def load():
    d = json.loads((HERE / "resultados_vuelos.json").read_text(encoding="utf8"))
    return d, {(r["flight"], r["algorithm"], r["pallets"]): r for r in d["runs"]}


def best(R, cid: str, a: str) -> int:
    return max(n for (c, x, n), r in R.items() if c == cid and x == a and r["feasible"])


def check(d, R) -> List[str]:
    notes = []
    cal = {r["run"]: r for r in json.loads((PKG / "calibration" / "resultados_v0_completa.json").read_text(encoding="utf8"))["runs"]}
    for cid in FLIGHTS:
        r, c = R[(cid, "v0", 0)], cal[f"{cid}_R1"]
        assert (r["flower_boxes"], r["flower_boxes_loaded"], r["contours_used"], r["gross_kg"], r["volume_share"], r["payload_kg"]) == \
               (c["real_boxes_demand"], c["real_boxes_loaded"], c["contours_used"], c["gross_md_kg"], c["volume_used_share"], c["payload_md_kg"]), cid
    notes.append("Base heuristic without pallets is run R1 of the calibration in the four flights (boxes, contours in use, gross weight, "
                 "volume used and payload equal calibration/resultados_v0_completa.json).")
    for cid in FLIGHTS:
        v0 = sorted(n for (c, a, n), r in R.items() if c == cid and a == "v0" and r["feasible"])
        assert len([1 for (c, a, n) in R if c == cid and a == "v0"]) == 45 and v0 == list(range(v0[-1] + 1)), cid
        b0, b2 = best(R, cid, "v0"), best(R, cid, "v2")
        assert R[(cid, "v2", 0)]["feasible"] and R[(cid, "v2", b0)]["feasible"] and b2 >= b0
        tried = sorted(n for (c, a, n) in R if c == cid and a == "v2" and n > b2)
        assert tried[:3] == [b2 + 1, b2 + 2, b2 + 3] and not any(R[(cid, "v2", n)]["feasible"] for n in tried), (cid, tried)
        assert all(R[(cid, "v2", n)]["feasible"] for n in range(b0, b2 + 1))
    notes.append("Base heuristic: 45 runs per flight (0 to 44 pallets); the feasible numbers are 0 to the maximum, without gaps. Heuristic with improvement: "
                 "feasible from the maximum of the base heuristic to its own maximum, and the three numbers after its maximum are not feasible.")
    for cid in FLIGHTS:
        vx = sorted(n for (c, a, n), r in R.items() if c == cid and a == "v0x" and r["feasible"])
        assert len([1 for (c, a, n) in R if c == cid and a == "v0x"]) == 45 and vx == list(range(vx[-1] + 1)), cid
        assert all(r["flower_boxes_in_pallet_contours"] == 0 for (c, a, n), r in R.items() if c == cid and a == "v0x")
    notes.append("Reference with exclusive contours (base heuristic, 45 runs per flight): the feasible numbers are 0 to the maximum, without gaps, "
                 "and no contour with pallets holds flowers.")
    for key, r in R.items():
        assert r["flower_boxes_over_pallets"] == 0 and not r["other_violations"] and r["gross_kg"] <= r["payload_kg"], key
        if key[1] != "v0x":
            assert r["max_pallets_in_a_contour"] <= d["core_max"] and (r["min_pallet_margin_cm"] is None or r["min_pallet_margin_cm"] >= d["core_margin_cm"]), key
        if r["feasible"]:
            assert r["pallets_loaded"] == r["pallets"] and r["flower_boxes_loaded"] == r["flower_boxes"] and r["flower_boxes_left"] == 0
    notes.append(f"In the {len(R)} runs: no flower box stands on a pallet or above it; with mixed contours, at most two pallets per contour, at least 25 cm from the "
                 "edges of the base; the gross weight stays within the payload of the 22 positions; the only thing the validator flags is "
                 "the center of gravity tolerance. A number of pallets counts as feasible only when every pallet and every flower box of "
                 "the flight is loaded.")
    return notes


def share(d, n: int) -> float:
    return 100 * n * d["pallet"]["weight"] / d["chw_aircraft_kg"]


def table_main(d, R, lang: str) -> str:
    f, lim = (es, LIMIT_ES) if lang == "es" else (en, LIMIT_EN)
    head = (["Vuelo", "Cajas de flor del vuelo", "Volumen que usa la flor sola", "PAG que usa la flor sola, heurístico base", "Ídem, heurístico con mejora",
             "Máximo de pallets de arándano, heurístico base", "Ídem, heurístico con mejora", "Arándano con el máximo del heurístico con mejora (kg)",
             "Ídem, en % del CHW del avión", "Qué frena el pallet siguiente", "Referencia: máximo con PAG exclusivas, heurístico base"] if lang == "es" else
            ["Flight", "Flower boxes of the flight", "Volume used by the flowers alone", "Contours used by the flowers alone, base heuristic", "Same, heuristic with improvement",
             "Most blueberry pallets, base heuristic", "Same, heuristic with improvement", "Blueberries at the maximum of the heuristic with improvement (kg)",
             "Same, as % of the aircraft CHW", "What stops the next pallet", "Reference: most pallets with exclusive contours, base heuristic"])
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for cid in FLIGHTS:
        b0, b2 = best(R, cid, "v0"), best(R, cid, "v2")
        stops = {R[(cid, a, b + 1)]["limit"] for a, b in (("v0", b0), ("v2", b2))}
        assert len(stops) == 1, (cid, stops)
        out.append("| " + " | ".join([cid, f(R[(cid, "v0", 0)]["flower_boxes"], 0), f(100 * R[(cid, "v0", 0)]["volume_share"]) + "%",
                                      str(R[(cid, "v0", 0)]["contours_used"]), str(R[(cid, "v2", 0)]["contours_used"]), str(b0), str(b2),
                                      f(b2 * d["pallet"]["weight"], 0), f(share(d, b2)) + "%", lim[stops.pop()], str(best(R, cid, "v0x"))]) + " |")
    return "\n".join(out)


def table_detail(d, R, lang: str) -> str:
    f = es if lang == "es" else en
    head = (["Vuelo", "Heurístico", "Pallets", "PAG con arándanos", "PAG en uso", "Volumen usado", "Payload sin usar (kg)",
             "PAG fuera de la tolerancia de centro de gravedad", "Cajas en la última PAG"] if lang == "es" else
            ["Flight", "Heuristic", "Pallets", "Contours with blueberries", "Contours in use", "Volume used", "Payload left (kg)",
             "Contours outside the center of gravity tolerance", "Boxes in the last contour"])
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for cid in FLIGHTS:
        for a in ("v0", "v2"):
            n = best(R, cid, a)
            r = R[(cid, a, n)]
            out.append("| " + " | ".join([cid, SHORT[lang][a], str(n), str(r["contours_with_pallets"]), str(r["contours_used"]), f(100 * r["volume_share"]) + "%",
                                          f(r["payload_left_kg"], 0), str(r["cg_outside"]), str(r["last_contour_boxes"])]) + " |")
    return "\n".join(out)


def table_next(d, R, lang: str) -> str:
    f, lim = (es, LIMIT_ES) if lang == "es" else (en, LIMIT_EN)
    head = (["Vuelo", "Heurístico", "Pallets", "Cajas de flor del vuelo que quedan sin cargar", "En % de las cajas del vuelo", "Qué frena", "Payload sin usar (kg)"]
            if lang == "es" else
            ["Flight", "Heuristic", "Pallets", "Flower boxes of the flight left unloaded", "As % of the boxes of the flight", "What stops the load", "Payload left (kg)"])
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for cid in FLIGHTS:
        for a in ("v0", "v2"):
            n = best(R, cid, a) + 1
            r = R[(cid, a, n)]
            out.append("| " + " | ".join([cid, SHORT[lang][a], str(n), str(r["flower_boxes_left"]), f(100 * r["flower_boxes_left"] / r["flower_boxes"], 2) + "%",
                                          lim[r["limit"]], f(r["payload_left_kg"], 0)]) + " |")
    return "\n".join(out)


def table_time(d, R, lang: str) -> str:
    f = es if lang == "es" else en
    head = (["Vuelo", "Corridas del heurístico base", "Segundos por corrida, heurístico base (máximo)", "Corridas del heurístico con mejora",
             "Segundos por corrida, heurístico con mejora (mínimo a máximo)"] if lang == "es" else
            ["Flight", "Runs of the base heuristic", "Seconds per run, base heuristic (largest)", "Runs of the heuristic with improvement", "Seconds per run, heuristic with improvement (smallest to largest)"])
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for cid in FLIGHTS:
        s0 = [r["seconds"] for (c, a, n), r in R.items() if c == cid and a == "v0"]
        s2 = [r["seconds"] for (c, a, n), r in R.items() if c == cid and a == "v2"]
        out.append("| " + " | ".join([cid, str(len(s0)), f(max(s0)), str(len(s2)), f"{f(min(s2))} {'a' if lang == 'es' else 'to'} {f(max(s2))}"]) + " |")
    return "\n".join(out)


def summary(d, R) -> dict:
    out = {"pallet": d["pallet"], "boxes_per_pallet": BOXES_PER_PALLET, "chw_aircraft_kg": d["chw_aircraft_kg"], "flights": {}}
    for cid in FLIGHTS:
        b0, b2 = best(R, cid, "v0"), best(R, cid, "v2")
        out["flights"][cid] = {
            "max_pallets": {"v0": b0, "v2": b2, "v0x": best(R, cid, "v0x")},
            "exclusive_at_max": {k: R[(cid, "v0x", best(R, cid, "v0x"))][k] for k in ("contours_with_pallets", "max_pallets_in_a_contour", "contours_used")},
            "exclusive_next": {k: R[(cid, "v0x", best(R, cid, "v0x") + 1)][k] for k in ("flower_boxes_left", "limit")}, "kg": {"v0": b0 * d["pallet"]["weight"], "v2": b2 * d["pallet"]["weight"]},
            "share_pct": {"v0": round(share(d, b0), 1), "v2": round(share(d, b2), 1)},
            "boxes": {"v0": b0 * BOXES_PER_PALLET, "v2": b2 * BOXES_PER_PALLET},
            "flowers_alone": {a: {k: R[(cid, a, 0)][k] for k in ("contours_used", "volume_share", "gross_kg", "payload_left_kg", "cg_outside")} for a in ("v0", "v2")},
            "at_max": {a: R[(cid, a, b)] for a, b in (("v0", b0), ("v2", b2))},
            "next": {a: {k: R[(cid, a, b + 1)][k] for k in ("flower_boxes_left", "limit", "payload_left_kg")} for a, b in (("v0", b0), ("v2", b2))},
            "v2_runs": sorted(n for (c, a, n) in R if c == cid and a == "v2"),
        }
    out["runs"] = {a: sum(1 for k in R if k[1] == a) for a in ("v0", "v2", "v0x")}
    return out


def main() -> int:
    d, R = load()
    notes = check(d, R)
    s = summary(d, R)
    s["checks"] = notes
    (HERE / "resumen_vuelos.json").write_text(json.dumps(s, indent=1, ensure_ascii=False), encoding="utf8")
    es_md = ["# Tablas en castellano de los arándanos sobre los vuelos de calibración (generadas por real_flights_report.py; no editar a mano)", "",
             "## V1. Cuántos pallets de arándano entran con toda la flor del vuelo a bordo", "", table_main(d, R, "es"), "",
             "## V2. El plan con el máximo de pallets", "", table_detail(d, R, "es"), "",
             "## V3. Un pallet más que el máximo", "", table_next(d, R, "es"), "",
             "## V4. Corridas y tiempos", "", table_time(d, R, "es"), ""]
    (HERE / "tablas_vuelos_es.md").write_text("\n".join(es_md), encoding="utf8")
    en_md = ["# Blueberry pallets on the calibration flights: base heuristic and heuristic with improvement with full information", "",
             "Generated by `research/blueberries/real_flights_report.py` from `resultados_vuelos.json` (`real_flights.py`). The flowers of each "
             "flight (run R1 of the calibration) are mandatory; a number of pallets is feasible when all of them and every flower box are loaded. "
             f"Pallet: {d['pallet']['length']:.0f} x {d['pallet']['width']:.0f} x {d['pallet']['height']} cm, {d['pallet']['weight']:.0f} kg, nothing on top; "
             "mixed contours (up to two pallets in the middle of a contour). Preliminary results.", "", "## Checks", ""] + [f"- {n}" for n in notes] + ["",
             "## 1. Most blueberry pallets with all the flowers of the flight on board", "", table_main(d, R, "en"), "",
             "## 2. The plan with the most pallets", "", table_detail(d, R, "en"), "",
             "## 3. One pallet more than the maximum", "", table_next(d, R, "en"), "",
             "## 4. Runs and run times", "", table_time(d, R, "en"), ""]
    (HERE / "resultados_vuelos.md").write_text("\n".join(en_md), encoding="utf8")
    print("\n".join(notes))
    print("written: resultados_vuelos.md, tablas_vuelos_es.md, resumen_vuelos.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
