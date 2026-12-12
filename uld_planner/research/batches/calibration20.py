"""The calibration of Delivery 3 (base heuristic, full information, runs R1 and R2) on the 20
candidate flights.

Delivery 3 calibrated four flights (C1 to C4) and reported two tables: the calibration
results (table 5.2) and the chargeable weight of a contour packed by the heuristic
against the target of the sponsor and the actual average per position (table 5.3). This
script fills the same two tables for the 20 flights, with the same function
(``scripts/d3_calibration.py``, ``run``) and the inputs of
``research/blueberries/flights20.py``.

Checks: flights F01, F02, F09 and F11 give the stored calibration of C1 to C4
(``calibration/resultados_v0_completa.json``), and run R2 of every flight gives the
extra boxes, the volume and the chargeable weight of the full-information run of
base heuristic in ``final20.py``.

Writes ``calibracion_20_vuelos.json``, ``calibracion_20_vuelos.md`` (English) and
``tablas_calibracion_20_es.md`` (Spanish).

Usage (from uld_planner/):
    PYTHONPATH=src python research/batches/calibration20.py
"""

from __future__ import annotations

import importlib.util
import json
import statistics as st
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
PKG = HERE.parents[1]
sys.path.insert(0, str(PKG / "scripts"))
import importlib.util  # noqa: E402

spec = importlib.util.spec_from_file_location("flight_set", HERE / "flight_set.py")
fs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fs)


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


cal = _load("calibration_for_20", PKG / "scripts" / "calibration.py")
f20 = _load("final20_for_calibration", HERE / "final20.py")
from d3_calibration import run  # noqa: E402  (base heuristic, unchanged)

PAR = cal.PARAMS
SAME = ["real_boxes_demand", "real_boxes_loaded", "extra_boxes_demand", "extra_boxes_loaded", "contours_used", "volume_m3", "volume_used_share", "chw_md_kg",
        "gross_md_kg", "payload_md_kg", "payload_left_kg", "fbe_loaded", "stopped_by", "min_contour_fill", "contour_fills",
        "contour_chw_kg", "contour_boxes", "max_contour_gross_kg", "max_cg_offset_pct", "contours_with_violations", "violations"]


def es(x, nd: int = 1) -> str:
    return f"{x:,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def en(x, nd: int = 1) -> str:
    return f"{x:,.{nd}f}"


def build() -> dict:
    sc = f20.scenarios()
    d = pd.read_csv(f20.f20.DEMAND20)
    d = d[d["Cantidad"] > 0]
    fbe = {t: cal.CATALOG[t][0] for t in cal.TYPES}
    results = {}
    for rid, g in d.groupby("Corrida", sort=False):
        _, m = run(str(rid), g, fbe, PAR["volume_22_positions_m3"], "size", 0)
        results[str(rid)] = m
    # --- checks
    old = {r["run"]: r for r in json.loads((PKG / "calibration" / "resultados_v0_completa.json").read_text(encoding="utf8"))["runs"]}
    fields = 0
    for cid, s in sc.items():
        c = s.get("calibration_id")
        for r in ("R1", "R2"):
            if c:
                assert all(results[f"{cid}_{r}"][k] == old[f"{c}_{r}"][k] for k in SAME), (cid, r)
                # A mean stored with four decimals: the type names differ (F11_F against C4_F), the order of a sum too, and the last decimal can change.
                assert abs(results[f"{cid}_{r}"]["mean_fill_full_contours"] - old[f"{c}_{r}"]["mean_fill_full_contours"]) <= 1.0001e-4, (cid, r)
                fields += len(SAME)
    rec = f20.records()
    for cid in sc:
        r2, full = results[f"{cid}_R2"], rec[(cid, "full", None, "v0")]
        assert (r2["extra_boxes_loaded"], r2["volume_used_share"], r2["chw_md_kg"], r2["real_boxes_loaded"]) == \
               (full["extra_loaded"], full["volume_share_with_extra"], full["chw_with_extra_kg"], full["real_loaded_with_extra"]), cid
        assert results[f"{cid}_R1"]["contours_used"] == full["contours"], cid
    checks = [f"Flights F01, F02, F09 and F11 give the stored calibration of C1 to C4 (calibration/resultados_v0_completa.json): {fields} fields compared, no difference.",
              "Run R2 of each of the 20 flights gives the extra boxes, the volume and the chargeable weight of the full-information run of the base heuristic of final20.py, "
              "and run R1 the same contours."]
    tgt = PAR["chw_target_per_position_kg"]
    flights = {}
    for cid, s in sc.items():
        r1, r2 = results[f"{cid}_R1"], results[f"{cid}_R2"]
        chw = st.median(r1["contour_chw_kg"])
        gain = ((r2["chw_md_kg"] + s["chw_rest_kg"]) / PAR["chw_aircraft_kg"] - s["share_of_aircraft_target"]) * 100
        flights[cid] = {
            "id": cid, "calibration_id": s.get("calibration_id"), "criterion1": all(0.90 <= s[k] <= 1.10 for k in ("k_vol", "k_weight")),
            "share": s["share_of_aircraft_target"], "contours_r1": r1["contours_used"], "equivalent_positions": s["equivalent_positions"],
            "all_loaded_r1": r1["real_boxes_loaded"] == r1["real_boxes_demand"], "payload_left_r1_kg": r1["payload_left_kg"],
            "volume_r1": r1["volume_used_share"], "extra_offered": r2["extra_boxes_demand"], "extra_loaded": r2["extra_boxes_loaded"],
            "contours_r2": r2["contours_used"], "volume_r2": r2["volume_used_share"], "payload_left_r2_kg": r2["payload_left_kg"], "stopped_by_r2": r2["stopped_by"],
            "gain_points": gain, "median_contour_fill": st.median(r1["contour_fills"]), "median_contour_chw_kg": chw, "median_contour_share_of_target": chw / tgt,
            "actual_per_position_kg": s["chw_per_position_if_22_kg"], "actual_share_of_target": s["chw_per_position_if_22_kg"] / tgt,
            "violations_r1": r1["violations"], "contours_with_violations_r1": r1["contours_with_violations"],
            "violations_r2": r2["violations"], "contours_with_violations_r2": r2["contours_with_violations"],
        }

    def group(ids):
        f = [flights[c] for c in ids]
        rng = lambda k: {"min": min(x[k] for x in f), "median": st.median(x[k] for x in f), "max": max(x[k] for x in f)}
        return {"flights": len(f), "median_contour_share_of_target": rng("median_contour_share_of_target"), "median_contour_chw_kg": rng("median_contour_chw_kg"),
                "median_contour_fill": rng("median_contour_fill"), "actual_share_of_target": rng("actual_share_of_target"), "volume_r1": rng("volume_r1"),
                "volume_r2": rng("volume_r2"), "gain_points": rng("gain_points"), "contours_r2": rng("contours_r2"),
                "stopped_by_r2": sorted({x["stopped_by_r2"] for x in f}), "all_loaded_r1": sum(x["all_loaded_r1"] for x in f),
                "heuristic_above_actual": sum(x["median_contour_share_of_target"] > x["actual_share_of_target"] for x in f),
                "other_violations": sorted({v for x in f for v in x["violations_r1"] + x["violations_r2"]})}
    flights, left_out = fs.split(flights)          # rule of minimum load (flight_set.py)
    ids = list(flights)
    groups = {"all": group(ids), "criterion1": group([c for c in ids if flights[c]["criterion1"]]),
              "calibration": group([c for c in ids if flights[c]["calibration_id"]]), "new": group([c for c in ids if not flights[c]["calibration_id"]])}
    return {"target_per_position_kg": tgt, "rule": {"min_share": fs.MIN_SHARE, "left_out": list(left_out)}, "flights": flights, "left_out": left_out, "groups": groups, "checks": checks}


def table_per_position(d, lang):
    f_ = es if lang == "es" else en
    head = (["Vuelo", "PAG usadas para lo que voló (R1)", "Llenado mediano de una PAG", "CHW mediano de una PAG armada por el heurístico (kg)", "% del objetivo de 2.082 kg",
             "Promedio real por posición (kg)", "% del objetivo"] if lang == "es" else
            ["Flight", "Contours used by what flew (R1)", "Median fill of a contour", "Median CHW of a contour packed by the heuristic (kg)", "Share of the 2,082 kg target",
             "Actual average per position (kg)", "Share of the target"])
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for c, f in d["flights"].items():
        name = c + (f" ({f['calibration_id']})" if f["calibration_id"] else "") + ("" if f["criterion1"] else " *")
        out.append("| " + " | ".join([name, str(f["contours_r1"]), f_(100 * f["median_contour_fill"]) + "%", f_(f["median_contour_chw_kg"], 0),
                                      f_(100 * f["median_contour_share_of_target"]) + "%", f_(f["actual_per_position_kg"], 0), f_(100 * f["actual_share_of_target"]) + "%"]) + " |")
    return "\n".join(out)


def table_results(d, lang):
    f_ = es if lang == "es" else en
    head = (["Vuelo", "PAG usadas (R1)", "Posiciones equivalentes al objetivo", "Payload que queda en R1 (kg)", "Cajas extra ofrecidas", "Cajas extra cargadas (R2)",
             "Volumen usado (R2)", "Payload que queda en R2 (kg)", "Ganancia (puntos)"] if lang == "es" else
            ["Flight", "Contours used (R1)", "Positions equivalent to the target", "Payload left in R1 (kg)", "Extra boxes offered", "Extra boxes loaded (R2)",
             "Volume used (R2)", "Payload left in R2 (kg)", "Gain (points)"])
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for c, f in d["flights"].items():
        name = c + (f" ({f['calibration_id']})" if f["calibration_id"] else "") + ("" if f["criterion1"] else " *")
        out.append("| " + " | ".join([name, str(f["contours_r1"]), f_(f["equivalent_positions"]), f_(f["payload_left_r1_kg"], 0), f_(f["extra_offered"], 0),
                                      f_(f["extra_loaded"], 0), f_(100 * f["volume_r2"]) + "%", f_(f["payload_left_r2_kg"], 0), f_(f["gain_points"])]) + " |")
    return "\n".join(out)


def main() -> int:
    d = build()
    n, out, codes = len(d["flights"]), {**d, "flights": d["left_out"]}, ", ".join(d["left_out"])
    (HERE / "calibracion_20_vuelos.json").write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf8")
    note_es = "\n\n\\* Fuera del criterio 1 de la calibración del D3 (`k_vol` o `k_weight` fuera de 0,90 a 1,10)."
    note_en = "\n\n\\* Outside criterion 1 of the calibration of Delivery 3 (k_vol or k_weight outside 0.90 to 1.10)."
    (HERE / "tablas_calibracion_20_es.md").write_text(
        f"# Tablas en castellano de la calibración del D3 en los {n} vuelos (generadas por calibration20.py; no editar a mano)\n\n"
        f"{fs.NOTE_ES} Queda fuera {codes}, que va aparte en la tabla K3.\n\n"
        f"## K1. Resultados de la calibración (tabla 5.2 del D3) en los {n} vuelos\n\n" + table_results(d, "es") + note_es
        + f"\n\n## K2. CHW por PAG (tabla 5.3 del D3) en los {n} vuelos\n\n" + table_per_position(d, "es") + note_es
        + f"\n\n## K3. Fuera de la comparación por la regla de carga mínima: {codes}\n\n" + table_results(out, "es") + "\n\n" + table_per_position(out, "es") + note_es + "\n", encoding="utf8")
    (HERE / "calibracion_20_vuelos.md").write_text(
        f"# The calibration of Delivery 3 on {n} of the 20 candidate flights\n\nGenerated by `research/batches/calibration20.py`. {fs.NOTE_EN} It leaves out {codes}, shown apart in section 3. Base heuristic, full information, order by size. "
        "R1 is what flew; R2 adds the optional extra boxes. Preliminary results; the extra boxes measure room under the assumptions of the model, not savings.\n\n"
        "## Checks\n\n" + "\n".join(f"- {c}" for c in d["checks"])
        + "\n\n## 1. Calibration results (table 5.2 of Delivery 3)\n\n" + table_results(d, "en") + note_en
        + "\n\n## 2. Chargeable weight per contour (table 5.3 of Delivery 3)\n\n" + table_per_position(d, "en") + note_en
        + f"\n\n## 3. Left out of the comparison by the rule of minimum load: {codes}\n\n" + table_results(out, "en") + "\n\n" + table_per_position(out, "en") + note_en
        + "\n\nThe actual average is the chargeable weight assigned to the 22 positions divided by 22 under the even split; it is not a measured contour.\n", encoding="utf8")
    for c in d["checks"]:
        print(c)
    g = d["groups"]["all"]
    print({k: g[k] for k in ("median_contour_share_of_target", "actual_share_of_target", "volume_r2", "heuristic_above_actual", "stopped_by_r2", "all_loaded_r1", "other_violations")})
    return 0


if __name__ == "__main__":
    sys.exit(main())
