"""Tables of the blueberry runs (``run.py``) and their checks.

Checks:

* Base heuristic with the workbook's payload gives the table of section 5.4 of Delivery 3
  (pallets, contours with blueberries, flower full box equivalents) and the shares of the
  main deck target of its Figure 5.1.
* When the output files of Delivery 3 are in ``uld_planner/outputs/`` (they are not in
  git), every field of the base heuristic equals them.
* What ``run.py`` asserts in every run is recorded in the results and read back here.
* When the control run is there (``resultados_control.json``, two more payloads): with a
  payload above the weight of the plan built without a payload limit, the plan is that
  one and space stops the load; below it, weight stops the load.

Writes ``resultados.md`` (English), ``tablas_es.md`` (the same tables in Spanish, for
``claude/arandanos-version2-resultados.md``) and ``resumen.json`` (the numbers quoted in
the text of that document).

Usage (from uld_planner/):
    PYTHONPATH=src python research/blueberries/report.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Dict, List

HERE = Path(__file__).resolve().parent
PKG = HERE.parents[1]

SHARE = {"E00": "0%", "E05": "5%", "E10": "10%", "E20": "20%", "E30": "30%"}
# Section 5.4 of Delivery 3 (manuscript of 15-nov-2026): pallets, contours with
# blueberries, flower full box equivalents, limiting factor.
D3_TABLE = {
    "E05_SEG": (8, 4, 2165.6, "Space"), "E05_NUC": (8, 4, 2343.1, "Weight"),
    "E10_SEG": (15, 7, 1805.2, "Space"), "E10_NUC": (15, 8, 2118.9, "Weight"),
    "E20_SEG": (29, 14, 951.0, "Space"), "E20_NUC": (29, 15, 1668.6, "Weight"),
    "E30_SEG": (43, 22, 0.0, "Space"), "E30_NUC": (43, 22, 1218.2, "Weight"),
}
# Same section, text under Figure 5.1: share of the main deck target (45,804 kg).
D3_TARGET = {"E00_FLOR": 98.2, "E05_NUC": 96.6, "E30_NUC": 88.9, "E05_SEG": 89.8, "E30_SEG": 42.4}
D3_FLOWERS_53T = 99.6
LIMIT_D3 = {"weight": "Weight", "space": "Space", "pool": "Space"}  # Delivery 3 calls "Space" the two cases where the pool ran out
LIMIT_EN = {"weight": "weight", "space": "space", "pool": "flower pool ran out"}
LIMIT_ES = {"weight": "peso", "space": "espacio", "pool": "se acabó la flor ofrecida"}
PAYLOAD_KG = {"workbook": 52480, "53000": 53000, "53977": 53977, "54884": 54884}
CONTROL = ("53977", "54884")
NUC = ["E00_FLOR"] + [f"E{k}_NUC" for k in ("05", "10", "20", "30")]


def es(x, nd: int = 1) -> str:
    """Number in Spanish notation: decimal comma, dot for thousands."""
    s = f"{x:,.{nd}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def en(x, nd: int = 1) -> str:
    return f"{x:,.{nd}f}"


def load() -> Dict[tuple, dict]:
    d = json.loads((HERE / "resultados.json").read_text(encoding="utf8"))
    return {(r["scenario"], r["payload"], r["algorithm"]): r for r in d["runs"]}


def load_control():
    f = HERE / "resultados_control.json"
    if not f.exists():
        return None
    return {(r["scenario"], r["payload"], r["algorithm"]): r for r in json.loads(f.read_text(encoding="utf8"))["runs"]}


def check_control(R: Dict[tuple, dict], C: Dict[tuple, dict]) -> str:
    assert len(C) == len(NUC) * len(CONTROL) * 2, len(C)
    for sid in NUC:
        for a in ("v0", "v2"):
            free = R[(sid, "space", a)]["metrics"]
            for payload in CONTROL:
                c = C[(sid, payload, a)]
                m = c["metrics"]
                assert m["gross_aircraft_kg"] <= PAYLOAD_KG[payload] and m["blueberry_pallets_left"] == 0 and c["flower_boxes_over_pallets"] == 0
                if free["gross_aircraft_kg"] <= PAYLOAD_KG[payload]:
                    # The plan built without a payload limit fits in this payload: it is the plan, and space stops the load.
                    assert c["limit"] == "space" and m["fbe_loaded"] == free["fbe_loaded"] and m["flower_boxes_loaded"] == free["flower_boxes_loaded"], (sid, payload, a)
                else:
                    assert c["limit"] == "weight" and m["fbe_loaded"] < free["fbe_loaded"], (sid, payload, a)
    assert all(C[(sid, "54884", a)]["limit"] == "space" for sid in NUC for a in ("v0", "v2"))
    assert [C[(sid, "53977", "v0")]["limit"] for sid in NUC] == [C[(sid, "53977", "v2")]["limit"] for sid in NUC] == ["space"] * 3 + ["weight"] * 2
    return ("Control run with 53,977 kg and 54,884 kg (mixed contours and flowers only, 20 runs): where the plan built without a payload "
            "limit weighs less than the payload, the plan is that one and space stops the load (54,884 kg: the five scenarios; 53,977 kg: "
            "flowers only, 5% and 10%); otherwise weight stops it (53,977 kg: 20% and 30%).")


def table_control(R, C, lang: str) -> str:
    f, lim = (es, LIMIT_ES) if lang == "es" else (en, LIMIT_EN)
    head = (["Payload (kg)", "Arándano (% del CHW del avión)", "FE de flor, heurístico base", "FE de flor, heurístico con mejora", "Diferencia (FE)", "Qué frena la carga",
             "PAG fuera de la tolerancia de centro de gravedad, heurístico base", "Ídem, heurístico con mejora"] if lang == "es" else
            ["Payload (kg)", "Blueberries (% of aircraft CHW)", "Flower FE, base heuristic", "Flower FE, heuristic with improvement", "Difference (FE)", "What stops the load",
             "Contours outside the center of gravity tolerance, base heuristic", "Same, heuristic with improvement"])
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for payload in CONTROL:
        for sid in NUC:
            a, b = C[(sid, payload, "v0")], C[(sid, payload, "v2")]
            assert a["limit"] == b["limit"]
            share = SHARE[sid[:3]] + ((" (solo flor)" if lang == "es" else " (flowers only)") if sid == "E00_FLOR" else "")
            out.append("| " + " | ".join([f(PAYLOAD_KG[payload], 0), share, f(a["metrics"]["fbe_loaded"]), f(b["metrics"]["fbe_loaded"]),
                                          f(b["metrics"]["fbe_loaded"] - a["metrics"]["fbe_loaded"]), lim[a["limit"]], str(flagged(a)), str(flagged(b))]) + " |")
    return "\n".join(out)


def check(R: Dict[tuple, dict]) -> List[str]:
    notes = []
    ids = sorted({k[0] for k in R})
    assert len(R) == len(ids) * 3 * 2 == 54, len(R)
    for sid, (pallets, contours, fbe, limit) in D3_TABLE.items():
        r = R[(sid, "workbook", "v0")]
        m = r["metrics"]
        assert (m["blueberry_pallets_loaded"], r["contours_with_blueberries"], m["fbe_loaded"]) == (pallets, contours, fbe), sid
        assert m["blueberry_pallets_left"] == 0 and LIMIT_D3[r["limit"]] == limit, (sid, r["limit"])
    for sid, pct in D3_TARGET.items():
        assert round(100 * R[(sid, "workbook", "v0")]["metrics"]["chw_vs_target"], 1) == pct, sid
    assert round(100 * R[("E00_FLOR", "53000", "v0")]["metrics"]["chw_vs_target"], 1) == D3_FLOWERS_53T
    notes.append("Base heuristic with the workbook's payload reproduces the table of section 5.4 of Delivery 3 (8 scenarios: pallets, "
                 "contours with blueberries, flower FE, limiting factor) and the five shares of the main deck target quoted under its Figure 5.1.")
    # Output files of Delivery 3, when they are on this machine.
    fields = 0
    files = [PKG / "outputs" / "scenarios" / "summary_size.json", PKG / "outputs" / "d3_calibration" / "scenario_5pct.json"]
    if all(f.exists() for f in files):
        ref = {r["scenario"]: r for r in json.loads(files[0].read_text(encoding="utf8"))}
        for r in json.loads(files[1].read_text(encoding="utf8"))["rows"]:
            if r["label"] in ("E05_SEG", "E05_NUC") and r["payload_kg"] == 52480:
                ref[r["label"]] = r
        for sid in ids:
            m = R[(sid, "workbook", "v0")]["metrics"]
            for k, v in ref[sid].items():
                if k in m and k != "runtime_s":
                    assert m[k] == v, (sid, k, m[k], v)
                    fields += 1
        notes.append(f"Base heuristic equals the output files of Delivery 3 in uld_planner/outputs/ ({fields} fields in {len(ids)} scenarios, 0 differences).")
    else:
        notes.append("The output files of Delivery 3 (uld_planner/outputs/, not in git) are not on this machine: that comparison was skipped.")
    for (sid, payload, algorithm), r in R.items():
        m = r["metrics"]
        assert m["blueberry_pallets_left"] == 0 and r["flower_boxes_over_pallets"] == 0, (sid, payload, algorithm)
        if payload != "space":
            assert m["gross_aircraft_kg"] <= PAYLOAD_KG[payload], (sid, payload, algorithm)
        if sid.endswith("NUC"):
            assert r["max_pallets_in_a_contour"] <= 2 and r["min_pallet_margin_cm"] >= 25 and r["max_pallet_block_offset_cm"] == 0, sid
        kinds = {v for vs in r["violations"].values() for v in vs}
        assert kinds <= {"center of gravity outside the tolerance"}, (sid, payload, algorithm, kinds)
        if algorithm == "v2":
            v0 = R[(sid, payload, "v0")]["metrics"]
            assert r["improvement"]["baseline_equals_v0"] and r["improvement"]["pallets_as_v0"]
            assert m["blueberry_pallets_loaded"] == v0["blueberry_pallets_loaded"] and m["fbe_loaded"] >= v0["fbe_loaded"]
    notes.append("In the 54 runs: every blueberry pallet is loaded; no flower box stands on a pallet or above it; the gross weight of the "
                 "aircraft stays within the payload (runs with a payload); the only thing the validator flags is the center of gravity "
                 "tolerance. In the 27 runs of the heuristic with improvement: without the improvement it builds the plan of the base heuristic box by box; the pallets "
                 "stay where the base heuristic put them; it loads no fewer flower FE than the base heuristic.")
    notes.append("In the 24 runs with mixed contours: at most two pallets per contour, at least 25 cm from the edges of the base "
                 "(31.5 cm), the block of pallets centered on the base.")
    return notes


def rows_for(R, mode: str, payload: str):
    ids = ["E00_FLOR"] + [f"E{k}_{mode}" for k in ("05", "10", "20", "30")]
    return [(sid, R[(sid, payload, "v0")], R[(sid, payload, "v2")]) for sid in ids]


def flagged(r) -> int:
    return len(r["violations"])


def table_load(R, mode: str, payload: str, lang: str) -> str:
    f, lim = (es, LIMIT_ES) if lang == "es" else (en, LIMIT_EN)
    head = (["Arándano (% del CHW del avión)", "Pallets de arándano", "PAG con arándanos", "FE de flor, heurístico base", "FE de flor, heurístico con mejora",
             "Carga de cubierta principal, % de la meta CHW, heurístico base", "Ídem, heurístico con mejora", "PAG fuera de la tolerancia de centro de gravedad, heurístico base",
             "Ídem, heurístico con mejora", "Qué frena la carga"] if lang == "es" else
            ["Blueberries (% of aircraft CHW)", "Blueberry pallets", "Contours with blueberries", "Flower FE, base heuristic", "Flower FE, heuristic with improvement",
             "Main deck load, % of the CHW target, base heuristic", "Same, heuristic with improvement", "Contours outside the center of gravity tolerance, base heuristic",
             "Same, heuristic with improvement", "What stops the load"])
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for sid, a, b in rows_for(R, mode, payload):
        m0, m2 = a["metrics"], b["metrics"]
        assert a["limit"] == b["limit"], sid
        share = SHARE[sid[:3]] + ((" (solo flor)" if lang == "es" else " (flowers only)") if sid == "E00_FLOR" else "")
        stop = lim[a["limit"]]
        if m0["flower_boxes_loaded"] == 0 and m0["flower_boxes_left"] == 0:  # 30% exclusive: the pallets take the 22 contours
            stop = "el escenario no ofrece flor" if lang == "es" else "no flowers in the scenario"
        out.append("| " + " | ".join([share, str(m0["blueberry_pallets_loaded"]), str(a["contours_with_blueberries"]),
                                      f(m0["fbe_loaded"]), f(m2["fbe_loaded"]), f(100 * m0["chw_vs_target"]) + "%", f(100 * m2["chw_vs_target"]) + "%",
                                      str(flagged(a)), str(flagged(b)), stop]) + " |")
    return "\n".join(out)


def table_space(R, lang: str) -> str:
    f = es if lang == "es" else en
    head = (["Arándano (% del CHW del avión)", "FE de flor, heurístico base", "FE de flor, heurístico con mejora", "Diferencia (FE)", "Diferencia (%)",
             "Volumen usado, heurístico base", "Volumen usado, heurístico con mejora", "Peso bruto del avión (kg), heurístico base", "Ídem, heurístico con mejora",
             "Flor ofrecida que quedó sin cargar con el heurístico con mejora (cajas por tipo)"] if lang == "es" else
            ["Blueberries (% of aircraft CHW)", "Flower FE, base heuristic", "Flower FE, heuristic with improvement", "Difference (FE)", "Difference (%)",
             "Volume used, base heuristic", "Volume used, heuristic with improvement", "Aircraft gross weight (kg), base heuristic", "Same, heuristic with improvement",
             "Flower pool left unloaded by the heuristic with improvement (boxes by type)"])
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for sid, a, b in rows_for(R, "NUC", "space"):
        m0, m2 = a["metrics"], b["metrics"]
        assert a["limit"] == b["limit"] == "space", sid
        left = ", ".join(f"{t} {f(q, 0)}" for t, q in m2["left_by_type"].items() if q > 0)
        d = m2["fbe_loaded"] - m0["fbe_loaded"]
        share = SHARE[sid[:3]] + ((" (solo flor)" if lang == "es" else " (flowers only)") if sid == "E00_FLOR" else "")
        out.append("| " + " | ".join([share, f(m0["fbe_loaded"]), f(m2["fbe_loaded"]), f(d), f(100 * d / m0["fbe_loaded"], 2) + "%",
                                      f(100 * m0["volume_utilization"]) + "%", f(100 * m2["volume_utilization"]) + "%",
                                      f(m0["gross_aircraft_kg"], 0), f(m2["gross_aircraft_kg"], 0), left]) + " |")
    return "\n".join(out)


def table_time(R, lang: str) -> str:
    f = es if lang == "es" else en
    head = (["Escenario", "Segundos, heurístico base", "Segundos, heurístico con mejora", "Reconstrucciones probadas", "Cambios aceptados",
             "PAG con cada regla al final (r_0 / r_1 / r_2)"] if lang == "es" else
            ["Scenario", "Seconds, base heuristic", "Seconds, heuristic with improvement", "Rebuilds tried", "Moves accepted", "Contours by final rule (r_0 / r_1 / r_2)"])
    name = {"NUC": "combinadas" if lang == "es" else "mixed", "SEG": "exclusivas" if lang == "es" else "exclusive"}
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for sid in ["E00_FLOR"] + [f"E{k}_{mode}" for mode in ("NUC", "SEG") for k in ("05", "10", "20", "30")]:
        a, b = R[(sid, "workbook", "v0")], R[(sid, "workbook", "v2")]
        imp = b["improvement"]
        rules = list(imp["rules"].values())
        label = (SHARE[sid[:3]] + (" solo flor" if lang == "es" else " flowers only")) if sid == "E00_FLOR" else f"{SHARE[sid[:3]]} {name[sid[4:]]}"
        out.append("| " + " | ".join([label, f(a["seconds"]), f(b["seconds"]), str(imp["evaluations"]), str(imp["moves"]),
                                      " / ".join(str(rules.count(k)) for k in ("V0", "SPLIT", "AREA"))]) + " |")
    return "\n".join(out)


def table_last(R, lang: str) -> str:
    f = es if lang == "es" else en
    head = (["Arándano (% del CHW del avión)", "PAG en uso", "Última PAG en uso", "Cajas en la última PAG, heurístico base", "Carga de la última PAG (m³), heurístico base",
             "Cajas en la última PAG, heurístico con mejora", "Carga de la última PAG (m³), heurístico con mejora", "Carga mediana de una PAG (m³), heurístico base"] if lang == "es" else
            ["Blueberries (% of aircraft CHW)", "Contours in use", "Last contour in use", "Boxes in the last contour, base heuristic", "Cargo in the last contour (m3), base heuristic",
             "Boxes in the last contour, heuristic with improvement", "Cargo in the last contour (m3), heuristic with improvement", "Median cargo of a contour (m3), base heuristic"])
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for sid, a, b in rows_for(R, "NUC", "workbook"):
        la, lb = a["last_contour"], b["last_contour"]
        assert la["id"] == lb["id"] and a["metrics"]["contours_used"] == b["metrics"]["contours_used"], sid
        share = SHARE[sid[:3]] + ((" (solo flor)" if lang == "es" else " (flowers only)") if sid == "E00_FLOR" else "")
        out.append("| " + " | ".join([share, str(a["metrics"]["contours_used"]), la["id"], str(la["boxes"]), f(la["cargo_m3"], 2),
                                      str(lb["boxes"]), f(lb["cargo_m3"], 2), f(a["median_contour_m3"], 2)]) + " |")
    return "\n".join(out)


def summary(R) -> dict:
    def diff(mode, payload):
        return {sid: round(b["metrics"]["fbe_loaded"] - a["metrics"]["fbe_loaded"], 1) for sid, a, b in rows_for(R, mode, payload)}

    def boxes(mode, payload):
        return {sid: b["metrics"]["flower_boxes_loaded"] - a["metrics"]["flower_boxes_loaded"] for sid, a, b in rows_for(R, mode, payload)}

    nuc = [f"E{k}_NUC" for k in ("05", "10", "20", "30")]
    out = {
        "fe_difference_v2_minus_v0": {f"{mode}_{payload}": diff(mode, payload) for mode in ("NUC", "SEG") for payload in ("workbook", "53000", "space")},
        "box_difference_v2_minus_v0_NUC_workbook": boxes("NUC", "workbook"),
        "payload_left_kg_NUC_workbook": {a: {sid: R[(sid, "workbook", a)]["payload_left_kg"] for sid in ["E00_FLOR"] + nuc} for a in ("v0", "v2")},
        "payload_left_kg_NUC_53000": {a: {sid: R[(sid, "53000", a)]["payload_left_kg"] for sid in ["E00_FLOR"] + nuc} for a in ("v0", "v2")},
        "lightest_flower_box_kg": min(R[(sid, "workbook", "v0")]["lightest_flower_left_kg"] for sid in nuc),
        "flagged_contours": {f"{sid}|{payload}|{a}": sorted(R[(sid, payload, a)]["violations"]) for (sid, payload, a) in R if R[(sid, payload, a)]["violations"]},
        "flower_boxes_in_blueberry_contours_NUC_workbook": {a: {sid: R[(sid, "workbook", a)]["flower_boxes_in_blueberry_contours"] for sid in nuc} for a in ("v0", "v2")},
        "left_by_type_NUC_workbook_v0": {sid: R[(sid, "workbook", "v0")]["metrics"]["left_by_type"] for sid in ["E00_FLOR"] + nuc},
        "seconds_v2": {"min": min(r["seconds"] for k, r in R.items() if k[2] == "v2" and k[0] != "E30_SEG"),
                       "max": max(r["seconds"] for k, r in R.items() if k[2] == "v2")},
        "seconds_v0_max": max(r["seconds"] for k, r in R.items() if k[2] == "v0"),
        "min_pallet_margin_cm_NUC": min(r["min_pallet_margin_cm"] for k, r in R.items() if k[0].endswith("NUC")),
        "max_pallets_in_a_contour": {mode: max(r["max_pallets_in_a_contour"] for k, r in R.items() if k[0].endswith(mode)) for mode in ("NUC", "SEG")},
        "volume_used_NUC_workbook": {a: {sid: R[(sid, "workbook", a)]["metrics"]["volume_utilization"] for sid in ["E00_FLOR"] + nuc} for a in ("v0", "v2")},
        "last_contour_NUC_workbook": {a: {sid: dict(R[(sid, "workbook", a)]["last_contour"], median_m3=R[(sid, "workbook", a)]["median_contour_m3"],
                                                    contours_used=R[(sid, "workbook", a)]["metrics"]["contours_used"])
                                          for sid in ["E00_FLOR"] + nuc} for a in ("v0", "v2")},
    }
    # Gross weight of the rest of the aircraft (full of flowers at its chargeable weight target) and payload left for the main deck.
    p = json.loads((HERE / "resultados.json").read_text(encoding="utf8"))["params"]
    rest = p["chw_rest_kg"] * p["flower_density_kg_m3"] * p["divisor"] / 1e6
    out["rest_of_aircraft_gross_kg"] = round(rest, 1)
    out["main_deck_payload_kg"] = {k: round(v - rest, 1) for k, v in PAYLOAD_KG.items()}
    return out


def main() -> int:
    R = load()
    notes = check(R)
    C = load_control()
    if C is None:
        notes.append("The control run (resultados_control.json) is not there: its check and its table were skipped.")
    else:
        notes.append(check_control(R, C))
    s = summary(R)
    if C is not None:
        s["control"] = {payload: {sid: {"fe_v0": C[(sid, payload, "v0")]["metrics"]["fbe_loaded"], "fe_v2": C[(sid, payload, "v2")]["metrics"]["fbe_loaded"],
                                         "limit": C[(sid, payload, "v0")]["limit"],
                                         "flagged": [sorted(C[(sid, payload, a)]["violations"]) for a in ("v0", "v2")],
                                         "gross_aircraft_kg": [C[(sid, payload, a)]["metrics"]["gross_aircraft_kg"] for a in ("v0", "v2")]}
                                   for sid in NUC} for payload in CONTROL}
    s["checks"] = notes
    (HERE / "resumen.json").write_text(json.dumps(s, indent=1, ensure_ascii=False), encoding="utf8")
    control_es = "(sin la corrida de control)" if C is None else table_control(R, C, "es")
    control_en = "(control run not there)" if C is None else table_control(R, C, "en")
    es_md = ["# Tablas en castellano de las corridas de arándanos (generadas por report.py; no editar a mano)", "",
             "## T1. PAG combinadas, payload del D3 (52.480 kg)", "", table_load(R, "NUC", "workbook", "es"), "",
             "## T2. PAG combinadas, payload de 53.000 kg", "", table_load(R, "NUC", "53000", "es"), "",
             "## T3. PAG combinadas, payload del D3: la última PAG en uso", "", table_last(R, "es"), "",
             "## T4. PAG combinadas, sin tope de peso (diagnóstico)", "", table_space(R, "es"), "",
             "## T5. PAG combinadas, corrida de control con otros dos payloads", "", control_es, "",
             "## T6. PAG exclusivas, payload del D3 (52.480 kg)", "", table_load(R, "SEG", "workbook", "es"), "",
             "## T7. Tiempos y fase de mejora, payload del D3", "", table_time(R, "es"), ""]
    (HERE / "tablas_es.md").write_text("\n".join(es_md), encoding="utf8")
    en_md = ["# Blueberry scenarios of Delivery 3: base heuristic and heuristic with improvement with full information", "",
             "Generated by `research/blueberries/report.py` from `resultados.json` (`run.py`). FE = full box equivalents. "
             "CHW target of the main deck: 45,804 kg. Preliminary results on the assumed box dimensions of the team's workbook.", "",
             "## Checks", ""] + [f"- {n}" for n in notes] + ["",
             "## 1. Mixed contours, payload of Delivery 3 (52,480 kg)", "", table_load(R, "NUC", "workbook", "en"), "",
             "## 2. Mixed contours, payload of 53,000 kg", "", table_load(R, "NUC", "53000", "en"), "",
             "## 3. Mixed contours, payload of Delivery 3: the last contour in use", "", table_last(R, "en"), "",
             "## 4. Mixed contours, no payload limit (diagnostic, not a loading plan)", "", table_space(R, "en"), "",
             "## 5. Mixed contours, control run with two more payloads", "", control_en, "",
             "## 6. Exclusive contours, payload of Delivery 3 (52,480 kg)", "", table_load(R, "SEG", "workbook", "en"), "",
             "The exclusive contours give the same result with 53,000 kg and with no payload limit: the payload is never reached.", "",
             "## 7. Run times and improvement phase, payload of Delivery 3", "", table_time(R, "en"), ""]
    for sid, a, b in rows_for(R, "SEG", "workbook")[1:]:  # the sentence above, checked (the first row is flowers only)
        for payload in ("53000", "space"):
            assert R[(sid, payload, "v0")]["metrics"]["fbe_loaded"] == a["metrics"]["fbe_loaded"]
            assert R[(sid, payload, "v2")]["metrics"]["fbe_loaded"] == b["metrics"]["fbe_loaded"]
    (HERE / "resultados.md").write_text("\n".join(en_md), encoding="utf8")
    print("\n".join(notes))
    print("written: resultados.md, tablas_es.md, resumen.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
