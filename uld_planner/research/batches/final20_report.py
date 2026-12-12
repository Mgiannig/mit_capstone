"""Checks and tables of ``final20.py``: the comparison of the final deliverable on the 20
candidate flights of Delivery 3.

Reads ``resultados_final_20.jsonl`` (the 16 flights that were not calibration flights),
``resultados_final.json`` (the four calibration flights) and the scenarios of the 20
flights. Writes ``resultados_final_20.md`` (English), ``tablas_final_20_es.md``
(Spanish) and ``resumen_final_20.json`` (the numbers the text quotes).

The measures are those of ``report.py`` (``final_comparison``): contours used by what
flew, optional extra boxes that still fit, volume used in the 22 positions and gain over
the real flight in points of the aircraft target (criterion 4 of the calibration). Two
are added here: the payload left with the extra boxes on board and what stopped the
extra boxes (space or weight, with the rule of ``scripts/d3_calibration.py``).

Tables: N1 the 20 flights; N2 the comparison; N3 summary by group of flights; N4 the
criteria of the calibration of Delivery 3 on the 20 flights; N5 detail by flight and
alternative; N6 the same measures on the four calibration flights and on the other 16.

Checks made while building: the four calibration flights carry the numbers of the
comparison of the four flights; base heuristic with full information uses the contours and
the volume of the flowers-only runs of 3 December; no run has a violation other than
the center of gravity tolerance. Boxes that flew and were left out are counted, not
assumed to be zero.

Usage (from uld_planner/):
    PYTHONPATH=src python research/batches/final20_report.py            # needs the 30 orders of every flight
    PYTHONPATH=src python research/batches/final20_report.py --partial  # with the orders that are done in every flight
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import statistics as st
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parents[1]
spec = importlib.util.spec_from_file_location("final20", HERE / "final20.py")
f20 = importlib.util.module_from_spec(spec)
sys.modules["final20"] = f20
spec.loader.exec_module(f20)
spec = importlib.util.spec_from_file_location("flight_set", HERE / "flight_set.py")
fs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fs)

PAR = json.loads((PKG / "calibration" / "escenarios.json").read_text(encoding="utf8"))["parameters"]
ALGS = ("v0", "v2m")


def group_names(d) -> list:
    """Labels of the groups of flights, with the number of flights in each one."""
    n = {g: x["flights"] for g, x in d["groups"].items()}
    return [("all", f"Los {n['all']} vuelos", f"The {n['all']} flights"),
            ("criterion1", f"Los {n['criterion1']} dentro del criterio 1", f"The {n['criterion1']} within criterion 1"),
            ("calibration", f"Los {n['calibration']} de calibración", f"The {n['calibration']} calibration flights"),
            ("new", f"Los {n['new']} que no eran de calibración", f"The {n['new']} that were not calibration flights"),
            ("new_criterion1", f"De esos {n['new']}, los {n['new_criterion1']} dentro del criterio 1", f"Of those {n['new']}, the {n['new_criterion1']} within criterion 1")]


def es(x, nd: int = 1) -> str:
    return f"{x:,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def en(x, nd: int = 1) -> str:
    return f"{x:,.{nd}f}"


def pct(x, f, nd: int = 1) -> str:
    return f(100 * x, nd) + "%"


def stats(v) -> dict:
    v = list(v)
    return {"mean": st.mean(v), "median": st.median(v), "min": min(v), "max": max(v)}


def spearman(x, y) -> float:
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2 + 1
            i = j + 1
        return r
    rx, ry = ranks(x), ranks(y)
    mx, my = st.mean(rx), st.mean(ry)
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5


def build(partial: bool) -> dict:
    sc = f20.scenarios()
    rec = f20.records()
    orders = min(sum(1 for s in range(f20.ORDERS) if (c, "trucks", s, a) in rec) for c in sc for a in ALGS)
    if not partial:
        assert orders == f20.ORDERS, f"only {orders} orders are done in every flight"
    assert all(all((c, "trucks", s, a) in rec for s in range(orders)) for c in sc for a in ALGS), "the orders done are not the first ones in every flight"
    flights = {}
    for cid, s in sc.items():
        def gain(r, s=s):
            return ((r["chw_with_extra_kg"] + s["chw_rest_kg"]) / PAR["chw_aircraft_kg"] - s["share_of_aircraft_target"]) * 100

        types, demand, payload, xtypes, extra = f20.bt.flight(cid)
        gross_real = sum(types[t].weight * q for t, q in demand.items())

        def one(r, payload=payload, gross_real=gross_real, xtypes=xtypes, extra=extra):
            assert not r["other_violations"], (cid, r["algorithm"], r["seed"])
            by_type = {t.replace(s.get("calibration_id") or cid, cid, 1): q for t, q in r["extra_loaded_by_type"].items()}
            assert sum(by_type.values()) == r["extra_loaded"] and set(by_type) <= set(extra), (cid, r["algorithm"], r["seed"])
            left = payload_left = stopped = None
            if r["real_loaded_with_extra"] == r["boxes"]:          # the weight needs the boxes by type: known when every box that flew is on board
                payload_left = payload - gross_real - sum(xtypes[t].weight * q for t, q in by_type.items())
                left = [t for t, q in extra.items() if by_type.get(t, 0) < q]
                # The rule of the calibration of Delivery 3 (scripts/d3_calibration.py).
                stopped = "none left" if not left else "payload" if payload_left < min(xtypes[t].weight for t in left) else "space"
            return {"contours": r["contours"], "extra": r["extra_loaded"], "volume": r["volume_share_with_extra"], "gain": gain(r), "cg_outside": r["cg_outside"],
                    "left": r["boxes"] - r["loaded"], "left_with_extra": r["boxes"] - r["real_loaded_with_extra"], "seconds": r["seconds"],
                    "seconds_worst_truck": r["seconds_worst_truck"], "payload_left": payload_left, "stopped": stopped}
        boxes = sum(s["boxes_22"].values())
        assert rec[(cid, "full", None, "v0")]["boxes"] == boxes
        f = {"id": cid, "calibration_id": s.get("calibration_id"), "date": s["date"], "share": s["share_of_aircraft_target"], "boxes": boxes,
             "payload_22_kg": payload, "gross_22_kg": gross_real,
             "real_volume": s["volume_22_m3"] / PAR["volume_22_positions_m3"], "equivalent_positions": s["equivalent_positions"],
             "k_vol": s["k_vol"], "k_weight": s["k_weight"], "criterion1": all(0.90 <= s[k] <= 1.10 for k in ("k_vol", "k_weight")),
             "trucks": len(f20._TRUCKS[cid]), "truck_boxes": stats(sum(b["boxes"].values()) for b in f20._TRUCKS[cid]),
             "distinct_orders": len({tuple(f20.bt.arrival(len(f20._TRUCKS[cid]), seed)) for seed in range(orders)}), "extra_offered": rec[(cid, "full", None, "v0")]["extra_offered"],
             "full": {a: one(rec[(cid, "full", None, a)]) for a in ("v0", "v2")},
             "by_trucks": {a: [one(rec[(cid, "trucks", seed, a)]) for seed in range(orders)] for a in ALGS}}
        t = {}
        for a in ALGS:
            runs = f["by_trucks"][a]
            t[a] = {"contours": dict(sorted(Counter(r["contours"] for r in runs).items())), "extra": stats(r["extra"] for r in runs),
                    "volume": stats(r["volume"] for r in runs), "gain": stats(r["gain"] for r in runs),
                    "orders_with_boxes_left": sum(r["left"] > 0 for r in runs), "boxes_left_worst": max(r["left"] for r in runs),
                    "orders_with_boxes_left_with_extra": sum(r["left_with_extra"] > 0 for r in runs),
                    "cg_outside": stats(r["cg_outside"] for r in runs), "seconds": st.mean(r["seconds"] for r in runs),
                    "seconds_worst_truck": stats(r["seconds_worst_truck"] for r in runs),
                    "payload_left": stats(r["payload_left"] for r in runs) if all(r["payload_left"] is not None for r in runs) else None,
                    "stopped": dict(sorted(Counter(str(r["stopped"]) for r in runs).items())),
                    "criterion3_orders": sum(r["contours"] <= s["equivalent_positions"] + 1 for r in runs),
                    # against full information, same version (heuristic with improvement and manifest against the heuristic with improvement)
                    "orders_more_contours_than_full": sum(r["contours"] > f["full"]["v0" if a == "v0" else "v2"]["contours"] for r in runs),
                    "orders_fewer_contours_than_full": sum(r["contours"] < f["full"]["v0" if a == "v0" else "v2"]["contours"] for r in runs),
                    "gain_minus_full_same_version": st.mean(r["gain"] for r in runs) - f["full"]["v0" if a == "v0" else "v2"]["gain"],
                    "gain_minus_full_v0": st.mean(r["gain"] for r in runs) - f["full"]["v0"]["gain"],
                    "extra_minus_full_same_version": st.mean(r["extra"] for r in runs) - f["full"]["v0" if a == "v0" else "v2"]["extra"]}
        f["trucks_summary"] = t
        f["v2m_fewer_contours_orders"] = sum(b["contours"] < a["contours"] for a, b in zip(f["by_trucks"]["v0"], f["by_trucks"]["v2m"]))
        f["v2m_more_contours_orders"] = sum(b["contours"] > a["contours"] for a, b in zip(f["by_trucks"]["v0"], f["by_trucks"]["v2m"]))
        f["v2m_more_extra_orders"] = sum(b["extra"] > a["extra"] for a, b in zip(f["by_trucks"]["v0"], f["by_trucks"]["v2m"]))
        f["v2m_fewer_extra_orders"] = sum(b["extra"] < a["extra"] for a, b in zip(f["by_trucks"]["v0"], f["by_trucks"]["v2m"]))
        f["v2m_extra_difference"] = stats(b["extra"] - a["extra"] for a, b in zip(f["by_trucks"]["v0"], f["by_trucks"]["v2m"]))
        f["v2m_gain_difference"] = stats(b["gain"] - a["gain"] for a, b in zip(f["by_trucks"]["v0"], f["by_trucks"]["v2m"]))
        f["v2m_volume_difference"] = stats(b["volume"] - a["volume"] for a, b in zip(f["by_trucks"]["v0"], f["by_trucks"]["v2m"]))
        full = f["full"]["v0"]
        f["criteria_full_v0"] = {"c1": f["criterion1"], "c2": full["left"] == 0, "c3": full["contours"] <= s["equivalent_positions"] + 1,
                                 "c4": 0 <= full["gain"] <= 15}
        full2 = f["full"]["v2"]
        f["criteria_full_v2"] = {"c1": f["criterion1"], "c2": full2["left"] == 0, "c3": full2["contours"] <= s["equivalent_positions"] + 1,
                                 "c4": 0 <= full2["gain"] <= 15}
        f["v2m_contour_difference"] = stats(b["contours"] - a["contours"] for a, b in zip(f["by_trucks"]["v0"], f["by_trucks"]["v2m"]))
        flights[cid] = f
    flights, left_out = fs.split(flights)          # rule of minimum load (flight_set.py)
    ids = list(flights)
    member = {"all": ids, "criterion1": [c for c in ids if flights[c]["criterion1"]], "calibration": [c for c in ids if flights[c]["calibration_id"]],
              "new": [c for c in ids if not flights[c]["calibration_id"]],
              "new_criterion1": [c for c in ids if not flights[c]["calibration_id"] and flights[c]["criterion1"]]}
    groups = {}
    for g, cs in member.items():
        gv0 = [flights[c]["trucks_summary"]["v0"]["gain"]["mean"] for c in cs]
        gv2 = [flights[c]["trucks_summary"]["v2m"]["gain"]["mean"] for c in cs]
        groups[g] = {
            "flights": len(cs), "ids": cs, "orders": orders * len(cs),
            "real_volume": stats(flights[c]["real_volume"] for c in cs),
            "gain_v0": stats(gv0), "gain_v2m": stats(gv2), "gain_difference": stats(b - a for a, b in zip(gv0, gv2)),
            "volume_v0": stats(flights[c]["trucks_summary"]["v0"]["volume"]["mean"] for c in cs),
            "volume_v2m": stats(flights[c]["trucks_summary"]["v2m"]["volume"]["mean"] for c in cs),
            "extra_v0": stats(flights[c]["trucks_summary"]["v0"]["extra"]["mean"] for c in cs),
            "extra_v2m": stats(flights[c]["trucks_summary"]["v2m"]["extra"]["mean"] for c in cs),
            "extra_share_v0": stats(flights[c]["trucks_summary"]["v0"]["extra"]["mean"] / flights[c]["boxes"] for c in cs),
            "extra_share_v2m": stats(flights[c]["trucks_summary"]["v2m"]["extra"]["mean"] / flights[c]["boxes"] for c in cs),
            "flights_v2m_gains_more": sum(b > a for a, b in zip(gv0, gv2)), "flights_v2m_gains_less": sum(b < a for a, b in zip(gv0, gv2)),
            "orders_v2m_fewer_contours": sum(flights[c]["v2m_fewer_contours_orders"] for c in cs),
            "orders_v2m_more_contours": sum(flights[c]["v2m_more_contours_orders"] for c in cs),
            "orders_v2m_more_extra": sum(flights[c]["v2m_more_extra_orders"] for c in cs),
            "orders_v2m_fewer_extra": sum(flights[c]["v2m_fewer_extra_orders"] for c in cs),
            "orders_with_boxes_left": {a: sum(flights[c]["trucks_summary"][a]["orders_with_boxes_left"] for c in cs) for a in ALGS},
            "flights_with_boxes_left": {a: [c for c in cs if flights[c]["trucks_summary"][a]["orders_with_boxes_left"]] for a in ALGS},
            "stopped": {a: dict(sorted(sum((Counter(flights[c]["trucks_summary"][a]["stopped"]) for c in cs), Counter()).items())) for a in ALGS},
            "stopped_full": {a: dict(sorted(Counter(str(flights[c]["full"][a]["stopped"]) for c in cs).items())) for a in ("v0", "v2")},
            "flights_stopped_by_payload": {a: [c for c in cs if flights[c]["trucks_summary"][a]["stopped"].get("payload")] for a in ALGS},
            "orders_more_contours_than_full": {a: sum(flights[c]["trucks_summary"][a]["orders_more_contours_than_full"] for c in cs) for a in ALGS},
            "orders_fewer_contours_than_full": {a: sum(flights[c]["trucks_summary"][a]["orders_fewer_contours_than_full"] for c in cs) for a in ALGS},
            "flights_more_contours_than_full": {a: [c for c in cs if flights[c]["trucks_summary"][a]["orders_more_contours_than_full"]] for a in ALGS},
            "gain_minus_full_same_version": {a: stats(flights[c]["trucks_summary"][a]["gain_minus_full_same_version"] for c in cs) for a in ALGS},
            "gain_minus_full_v0": {a: stats(flights[c]["trucks_summary"][a]["gain_minus_full_v0"] for c in cs) for a in ALGS},
            "seconds": {a: stats(flights[c]["trucks_summary"][a]["seconds"] for c in cs) for a in ALGS},
            "seconds_worst_truck_max": {a: max(flights[c]["trucks_summary"][a]["seconds_worst_truck"]["max"] for c in cs) for a in ALGS},
            "v2m_extra_difference_orders": stats(b["extra"] - a["extra"] for c in cs for a, b in zip(flights[c]["by_trucks"]["v0"], flights[c]["by_trucks"]["v2m"])),
            "v2m_gain_difference_orders": stats(b["gain"] - a["gain"] for c in cs for a, b in zip(flights[c]["by_trucks"]["v0"], flights[c]["by_trucks"]["v2m"])),
            "v2m_volume_difference_orders": stats(b["volume"] - a["volume"] for c in cs for a, b in zip(flights[c]["by_trucks"]["v0"], flights[c]["by_trucks"]["v2m"])),
            "flights_v2m_fewer_contours_some_order": [c for c in cs if flights[c]["v2m_fewer_contours_orders"]],
            "flights_v2m_fewer_contours_every_order": [c for c in cs if flights[c]["v2m_fewer_contours_orders"] == orders],
            "criterion3_orders": {a: sum(flights[c]["trucks_summary"][a]["criterion3_orders"] for c in cs) for a in ALGS},
            "criterion3_flights_every_order": {a: sum(flights[c]["trucks_summary"][a]["criterion3_orders"] == orders for c in cs) for a in ALGS},
            "criteria_full_v0": {k: sum(flights[c]["criteria_full_v0"][k] for c in cs) for k in ("c1", "c2", "c3", "c4")},
            "criteria_full_v0_all_four": sum(all(flights[c]["criteria_full_v0"].values()) for c in cs),
            "criteria_full_v2": {k: sum(flights[c]["criteria_full_v2"][k] for c in cs) for k in ("c1", "c2", "c3", "c4")},
            "criteria_full_v2_all_four": sum(all(flights[c]["criteria_full_v2"].values()) for c in cs),
            "criterion3_fails_full": {a: [c for c in cs if not flights[c]["criteria_full_" + a]["c3"]] for a in ("v0", "v2")},
            "criterion4_fails_full": {a: [c for c in cs if not flights[c]["criteria_full_" + a]["c4"]] for a in ("v0", "v2")},
            "v2m_contour_difference_orders": stats(b["contours"] - a["contours"] for c in cs for a, b in zip(flights[c]["by_trucks"]["v0"], flights[c]["by_trucks"]["v2m"])),
            "payload_left_min": {a: min(flights[c]["trucks_summary"][a]["payload_left"]["min"] for c in cs) for a in ALGS},
            "payload_left_min_flight": {a: min(cs, key=lambda c: flights[c]["trucks_summary"][a]["payload_left"]["min"]) for a in ALGS},
            "extra_share_orders": {a: stats(r["extra"] / flights[c]["boxes"] for c in cs for r in flights[c]["by_trucks"][a]) for a in ALGS},
            "cg_outside": {a: stats(flights[c]["trucks_summary"][a]["cg_outside"]["mean"] for c in cs) for a in ALGS},
            "cg_outside_orders": {a: dict(sorted(Counter(r["cg_outside"] for c in cs for r in flights[c]["by_trucks"][a]).items())) for a in ALGS},
            "flights_v2m_more_cg_outside": [c for c in cs if flights[c]["trucks_summary"]["v2m"]["cg_outside"]["mean"] > flights[c]["trucks_summary"]["v0"]["cg_outside"]["mean"]],
            "flights_v2m_less_cg_outside": [c for c in cs if flights[c]["trucks_summary"]["v2m"]["cg_outside"]["mean"] < flights[c]["trucks_summary"]["v0"]["cg_outside"]["mean"]],
            "orders_v2m_more_cg_outside": sum(b["cg_outside"] > a["cg_outside"] for c in cs for a, b in zip(flights[c]["by_trucks"]["v0"], flights[c]["by_trucks"]["v2m"])),
            "orders_v2m_less_cg_outside": sum(b["cg_outside"] < a["cg_outside"] for c in cs for a, b in zip(flights[c]["by_trucks"]["v0"], flights[c]["by_trucks"]["v2m"])),
            "truck_boxes_min": min(flights[c]["truck_boxes"]["min"] for c in cs), "truck_boxes_max": max(flights[c]["truck_boxes"]["max"] for c in cs),
            "trucks_min": min(flights[c]["trucks"] for c in cs), "trucks_max": max(flights[c]["trucks"] for c in cs),
            "gain_full_v0": stats(flights[c]["full"]["v0"]["gain"] for c in cs), "gain_full_v2": stats(flights[c]["full"]["v2"]["gain"] for c in cs),
            "spearman_share_gain_v0": spearman([flights[c]["share"] for c in cs], gv0) if len(cs) > 2 else None,
            "spearman_share_gain_v2m": spearman([flights[c]["share"] for c in cs], gv2) if len(cs) > 2 else None,
        }
    runs = {"by_trucks_v0": orders * len(ids), "by_trucks_v2m": orders * len(ids), "full": 2 * len(ids), "left_out_by_trucks": 2 * orders * len(left_out),
            "new_flights_run_here": len(f20.done())}
    return {"orders": orders, "rule": {"min_share": fs.MIN_SHARE, "left_out": list(left_out)}, "flights": flights, "left_out": left_out, "groups": groups, "runs": runs}


def counts(c: dict, orders: int, lang: str) -> str:
    if len(c) == 1:
        k = next(iter(c))
        return f"{k} en las {orders}" if lang == "es" else f"{k} in the {orders}"
    return ", ".join(f"{k} {'en' if lang == 'es' else 'in'} {n}" for k, n in c.items())


def group_es(f) -> str:
    return f"Calibración {f['calibration_id']}" if f["calibration_id"] else "Elegible, no seleccionado"


def table_flights(d, lang):
    f_ = es if lang == "es" else en
    head = (["Vuelo", "Fecha", "Grupo en el D3", "Carga del avión sobre el objetivo (CHW)", "Cajas en las 22 posiciones", "Volumen que usó el vuelo real",
             "Posiciones equivalentes por peso", "k_vol", "k_weight", "Dentro del criterio 1", "Camiones", "Cajas por camión: mediana (mínimo a máximo)",
             "Órdenes de llegada distintos entre los sorteados"] if lang == "es" else
            ["Flight", "Date", "Group in Delivery 3", "Aircraft load over the target (CHW)", "Boxes in the 22 positions", "Volume used by the real flight",
             "Equivalent positions by weight", "k_vol", "k_weight", "Within criterion 1", "Trucks", "Boxes per truck: median (smallest to largest)",
             "Distinct arrival orders among those drawn"])
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for c, f in d["flights"].items():
        grp = group_es(f) if lang == "es" else (f"Calibration {f['calibration_id']}" if f["calibration_id"] else "Eligible, not selected")
        out.append("| " + " | ".join([c, f["date"], grp, pct(f["share"], f_), f_(f["boxes"], 0), pct(f["real_volume"], f_), f_(f["equivalent_positions"], 2),
                                      f_(f["k_vol"], 3), f_(f["k_weight"], 3), ("sí" if f["criterion1"] else "no") if lang == "es" else ("yes" if f["criterion1"] else "no"),
                                      str(f["trucks"]), f"{f_(f['truck_boxes']['median'], 0)} ({f_(f['truck_boxes']['min'], 0)} {'a' if lang == 'es' else 'to'} {f_(f['truck_boxes']['max'], 0)})",
                                      str(f["distinct_orders"])]) + " |")
    return "\n".join(out)


def table_comparison(d, lang):
    f_ = es if lang == "es" else en
    head = (["Vuelo", "Sin heurístico (vuelo real): volumen usado", "Heurístico base: PAG usadas para lo que voló", "Heurístico con mejora: PAG usadas para lo que voló",
             "Heurístico base: cajas extra que entran (media)", "Heurístico con mejora: cajas extra que entran (media)", "Heurístico base: volumen usado (media)",
             "Heurístico con mejora: volumen usado (media)", "Heurístico base: ganancia sobre el vuelo real (puntos, media)", "Heurístico con mejora: ganancia sobre el vuelo real (puntos, media)"]
            if lang == "es" else
            ["Flight", "No heuristic (real flight): volume used", "Base heuristic: contours used by what flew", "Heuristic with improvement: contours used by what flew",
             "Base heuristic: extra boxes that fit (mean)", "Heuristic with improvement: extra boxes that fit (mean)", "Base heuristic: volume used (mean)", "Heuristic with improvement: volume used (mean)",
             "Base heuristic: gain over the real flight (points, mean)", "Heuristic with improvement: gain over the real flight (points, mean)"])
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for c, f in d["flights"].items():
        t = f["trucks_summary"]
        name = c + (f" ({f['calibration_id']})" if f["calibration_id"] else "")
        out.append("| " + " | ".join([name, pct(f["real_volume"], f_), counts(t["v0"]["contours"], d["orders"], lang), counts(t["v2m"]["contours"], d["orders"], lang),
                                      f_(t["v0"]["extra"]["mean"], 0), f_(t["v2m"]["extra"]["mean"], 0), pct(t["v0"]["volume"]["mean"], f_),
                                      pct(t["v2m"]["volume"]["mean"], f_), f_(t["v0"]["gain"]["mean"]), f_(t["v2m"]["gain"]["mean"])]) + " |")
    return "\n".join(out)


def table_groups(d, lang):
    f_ = es if lang == "es" else en
    rng = (lambda s, nd=1: f"{f_(s['mean'], nd)} ({f_(s['min'], nd)} a {f_(s['max'], nd)})") if lang == "es" else (lambda s, nd=1: f"{f_(s['mean'], nd)} ({f_(s['min'], nd)} to {f_(s['max'], nd)})")
    head = (["Grupo", "Vuelos", "Volumen que usó el vuelo real (mínimo a máximo)", "Heurístico base: ganancia en puntos, media de los vuelos (mínimo a máximo)",
             "Heurístico con mejora: ganancia en puntos, media de los vuelos (mínimo a máximo)", "Vuelos en que el heurístico con mejora gana más que el heurístico base",
             "Órdenes en que el heurístico con mejora usa menos PAG", "Órdenes en que usa más PAG", "Órdenes en que deja entrar más cajas extra", "Órdenes en total"]
            if lang == "es" else
            ["Group", "Flights", "Volume used by the real flight (smallest to largest)", "Base heuristic: gain in points, mean of the flights (smallest to largest)",
             "Heuristic with improvement: gain in points, mean of the flights (smallest to largest)", "Flights in which the heuristic with improvement gains more than the base heuristic",
             "Orders in which the heuristic with improvement uses fewer contours", "Orders in which it uses more", "Orders in which it lets more extra boxes in", "Orders in all"])
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for g, name_es, name_en in group_names(d):
        x = d["groups"][g]
        vol = f"{pct(x['real_volume']['min'], f_)} {'a' if lang == 'es' else 'to'} {pct(x['real_volume']['max'], f_)}"
        out.append("| " + " | ".join([name_es if lang == "es" else name_en, str(x["flights"]), vol, rng(x["gain_v0"]), rng(x["gain_v2m"]),
                                      f"{x['flights_v2m_gains_more']} {'de' if lang == 'es' else 'of'} {x['flights']}", str(x["orders_v2m_fewer_contours"]),
                                      str(x["orders_v2m_more_contours"]), str(x["orders_v2m_more_extra"]), str(x["orders"])]) + " |")
    return "\n".join(out)


def table_criteria(d, lang):
    f_ = es if lang == "es" else en
    yes = (lambda b: "cumple" if b else "no cumple") if lang == "es" else (lambda b: "pass" if b else "does not pass")
    head = (["Vuelo", "Criterio 1: k_vol y k_weight entre 0,90 y 1,10", "Criterio 2: carga todo lo que voló", "PAG usadas (heurístico base, información completa)",
             "Posiciones equivalentes más una", "Criterio 3: no usa más PAG que eso", "Ganancia (puntos)", "Criterio 4: ganancia entre 0 y 15 puntos",
             "Heurístico con mejora con información completa: PAG usadas", "Ídem: ganancia (puntos)", "Por camiones, heurístico base: órdenes que cumplen el criterio 3",
             "Por camiones, heurístico con mejora: órdenes que cumplen el criterio 3"] if lang == "es" else
            ["Flight", "Criterion 1: k_vol and k_weight between 0.90 and 1.10", "Criterion 2: loads every box that flew", "Contours used (base heuristic, full information)",
             "Equivalent positions plus one", "Criterion 3: no more contours than that", "Gain (points)", "Criterion 4: gain between 0 and 15 points",
             "Heuristic with improvement with full information: contours used", "Same: gain (points)", "By trucks, base heuristic: orders that meet criterion 3",
             "By trucks, heuristic with improvement: orders that meet criterion 3"])
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for c, f in d["flights"].items():
        k, t = f["criteria_full_v0"], f["trucks_summary"]
        name = c + (f" ({f['calibration_id']})" if f["calibration_id"] else "")
        out.append("| " + " | ".join([name, yes(k["c1"]), yes(k["c2"]), str(f["full"]["v0"]["contours"]), f_(f["equivalent_positions"] + 1, 2), yes(k["c3"]),
                                      f_(f["full"]["v0"]["gain"]), yes(k["c4"]), str(f["full"]["v2"]["contours"]), f_(f["full"]["v2"]["gain"]),
                                      f"{t['v0']['criterion3_orders']} {'de' if lang == 'es' else 'of'} {d['orders']}",
                                      f"{t['v2m']['criterion3_orders']} {'de' if lang == 'es' else 'of'} {d['orders']}"]) + " |")
    return "\n".join(out)


def table_detail(d, lang):
    f_ = es if lang == "es" else en
    a_ = "a" if lang == "es" else "to"
    head = (["Vuelo", "Alternativa", "PAG usadas para lo que voló", "Cajas extra que entran: media (mínimo a máximo)", "Volumen usado: media (mínimo a máximo)",
             "Ganancia en puntos: media (mínimo a máximo)", "Payload que queda con las cajas extra, en kg: media (mínimo)", "Qué frenó las cajas extra", "PAG fuera de la tolerancia de centro de gravedad (media)",
             "Segundos por orden (media)"] if lang == "es" else
            ["Flight", "Alternative", "Contours used by what flew", "Extra boxes that fit: mean (smallest to largest)", "Volume used: mean (smallest to largest)",
             "Gain in points: mean (smallest to largest)", "Payload left with the extra boxes, kg: mean (smallest)", "What stopped the extra boxes", "Contours outside the center of gravity tolerance (mean)",
             "Seconds per order (mean)"])
    word = {"space": "el espacio", "payload": "el peso", "none left": "no quedaron cajas extra", "None": "sin dato"} if lang == "es" else \
           {"space": "space", "payload": "weight", "none left": "no extra boxes left", "None": "no data"}

    def stopped(c):
        if len(c) == 1:
            return word[next(iter(c))] + (f" en las {d['orders']}" if lang == "es" else f" in the {d['orders']}")
        return ", ".join(f"{word[k]} {'en' if lang == 'es' else 'in'} {n}" for k, n in c.items())
    names = {"v0": "Heurístico base, por camiones", "v2m": "Heurístico con mejora y manifiesto, por camiones"} if lang == "es" else {"v0": "Base heuristic, by trucks", "v2m": "Heuristic with improvement and manifest, by trucks"}
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for c, f in d["flights"].items():
        name = c + (f" ({f['calibration_id']})" if f["calibration_id"] else "")
        for a in ALGS:
            t = f["trucks_summary"][a]
            out.append("| " + " | ".join([name, names[a], counts(t["contours"], d["orders"], lang),
                                          f"{f_(t['extra']['mean'], 0)} ({f_(t['extra']['min'], 0)} {a_} {f_(t['extra']['max'], 0)})",
                                          f"{pct(t['volume']['mean'], f_)} ({pct(t['volume']['min'], f_)} {a_} {pct(t['volume']['max'], f_)})",
                                          f"{f_(t['gain']['mean'])} ({f_(t['gain']['min'])} {a_} {f_(t['gain']['max'])})",
                                          f"{f_(t['payload_left']['mean'], 0)} ({f_(t['payload_left']['min'], 0)})" if t["payload_left"] else ("sin dato" if lang == "es" else "no data"),
                                          stopped(t["stopped"]), f_(t["cg_outside"]["mean"], 2), f_(t["seconds"])]) + " |")
    return "\n".join(out)


def table_claims(d, lang):
    f_ = es if lang == "es" else en
    names = {g: (a, b) for g, a, b in group_names(d)}
    cols = [(g, *names[g]) for g in ("calibration", "new", "all", "criterion1")]
    of, to = ("de", "a") if lang == "es" else ("of", "to")
    G = d["groups"]

    def mm(x, nd=1, scale=1.0, unit=""):
        return f"{f_(scale * x['mean'], nd)}{unit} ({f_(scale * x['min'], nd)}{unit} {to} {f_(scale * x['max'], nd)}{unit})"

    def span(x, nd=1, scale=1.0, unit=""):
        return f"{f_(scale * x['min'], nd)}{unit} {to} {f_(scale * x['max'], nd)}{unit}"

    def stopped(c):
        word = {"space": "el espacio", "payload": "el peso", "none left": "no quedaron cajas extra", "None": "sin dato"} if lang == "es" else \
               {"space": "space", "payload": "weight", "none left": "no extra boxes left", "None": "no data"}
        return ", ".join(f"{word[k]} {'en' if lang == 'es' else 'in'} {n}" for k, n in c.items())
    rows = [
        (("Órdenes de llegada corridos, por heurístico", "Arrival orders run, per heuristic"), lambda x: str(x["orders"])),
        (("Órdenes en que el heurístico base carga todo lo que voló", "Orders in which the base heuristic loads every box that flew"),
         lambda x: f"{x['orders'] - x['orders_with_boxes_left']['v0']} {of} {x['orders']}"),
        (("Órdenes en que el heurístico con mejora carga todo lo que voló", "Orders in which the heuristic with improvement loads every box that flew"),
         lambda x: f"{x['orders'] - x['orders_with_boxes_left']['v2m']} {of} {x['orders']}"),
        (("Órdenes en que el heurístico con mejora usa más PAG que el heurístico base", "Orders in which the heuristic with improvement uses more contours than the base heuristic"),
         lambda x: f"{x['orders_v2m_more_contours']} {of} {x['orders']}"),
        (("Órdenes en que el heurístico con mejora usa menos PAG que el heurístico base", "Orders in which the heuristic with improvement uses fewer contours than the base heuristic"),
         lambda x: f"{x['orders_v2m_fewer_contours']} {of} {x['orders']}"),
        (("Vuelos en que eso pasa en algún orden", "Flights in which that happens in some order"),
         lambda x: f"{len(x['flights_v2m_fewer_contours_some_order'])} {of} {x['flights']}"),
        (("Órdenes en que el heurístico con mejora deja entrar más cajas extra que el heurístico base", "Orders in which the heuristic with improvement lets more extra boxes in than the base heuristic"),
         lambda x: f"{x['orders_v2m_more_extra']} {of} {x['orders']}"),
        (("Cajas extra de más con el heurístico con mejora, por orden: media (mínimo a máximo)", "More extra boxes with the heuristic with improvement, per order: mean (smallest to largest)"),
         lambda x: mm(x["v2m_extra_difference_orders"], 0)),
        (("Volumen usado con el heurístico base, por vuelo: mínimo a máximo", "Volume used with the base heuristic, per flight: smallest to largest"),
         lambda x: span(x["volume_v0"], 1, 100, "%")),
        (("Volumen usado con el heurístico con mejora, por vuelo: mínimo a máximo", "Volume used with the heuristic with improvement, per flight: smallest to largest"),
         lambda x: span(x["volume_v2m"], 1, 100, "%")),
        (("Ganancia del heurístico con mejora por encima del heurístico base, en puntos, por vuelo: media (mínimo a máximo)",
          "Gain of the heuristic with improvement above base heuristic, in points, per flight: mean (smallest to largest)"), lambda x: mm(x["gain_difference"], 2)),
        (("Vuelos en que el heurístico con mejora gana más que el heurístico base", "Flights in which the heuristic with improvement gains more than the base heuristic"),
         lambda x: f"{x['flights_v2m_gains_more']} {of} {x['flights']}"),
        (("Heurístico base por camiones contra heurístico base con información completa, en puntos, por vuelo: media (mínimo a máximo)",
          "Base heuristic by trucks against the base heuristic with full information, in points, per flight: mean (smallest to largest)"),
         lambda x: mm(x["gain_minus_full_same_version"]["v0"], 2)),
        (("Heurístico con mejora por camiones contra heurístico base con información completa, en puntos, por vuelo: media (mínimo a máximo)",
          "Heuristic with improvement by trucks against the base heuristic with full information, in points, per flight: mean (smallest to largest)"),
         lambda x: mm(x["gain_minus_full_v0"]["v2m"], 2)),
        (("Órdenes en que el heurístico base por camiones usa más PAG que con información completa", "Orders in which the base heuristic by trucks uses more contours than with full information"),
         lambda x: f"{x['orders_more_contours_than_full']['v0']} {of} {x['orders']}"),
        (("Órdenes en que el heurístico con mejora por camiones usa más PAG que el heurístico con mejora con información completa",
          "Orders in which the heuristic with improvement by trucks uses more contours than the heuristic with improvement with full information"),
         lambda x: f"{x['orders_more_contours_than_full']['v2m']} {of} {x['orders']}"),
        (("Qué frenó las cajas extra, heurístico base", "What stopped the extra boxes, base heuristic"), lambda x: stopped(x["stopped"]["v0"])),
        (("Qué frenó las cajas extra, heurístico con mejora", "What stopped the extra boxes, heuristic with improvement"), lambda x: stopped(x["stopped"]["v2m"])),
    ]
    head = [("Medida" if lang == "es" else "Measure")] + [c[1] if lang == "es" else c[2] for c in cols]
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for (name_es, name_en), fn in rows:
        out.append("| " + " | ".join([name_es if lang == "es" else name_en] + [fn(G[c[0]]) for c in cols]) + " |")
    return "\n".join(out)


def check(d) -> list:
    notes = []
    f20.use_20_flights()
    old = json.loads((HERE / "comparacion_final.json").read_text(encoding="utf8"))
    n = 0
    for c, f in d["flights"].items():
        if not f["calibration_id"]:
            continue
        o = old[f["calibration_id"]]
        assert abs(o["real"]["volume"] - f["real_volume"]) < 1e-12 and o["real"]["boxes"] == f["boxes"]
        for a in ALGS:
            for mine, theirs in zip(f["by_trucks"][a], o["trucks"][a]):
                assert all(abs(mine[k] - theirs[k]) < 1e-9 for k in ("contours", "extra", "volume", "gain", "cg_outside")), (c, a)
                n += 1
        for a in ("v0", "v2"):
            assert all(abs(f["full"][a][k] - o["full"][a][k]) < 1e-9 for k in ("contours", "extra", "volume", "gain")), (c, a)
    notes.append(f"The four calibration flights (F01, F02, F09, F11) carry the numbers of the comparison of the four flights (comparacion_final.json): {n} orders compared, "
                 "same contours, extra boxes, volume and gain. final20.py check also runs 17 of those runs again from the inputs of the 20 flights, with the same result.")
    # An independent run of 3 December (research/blueberries/real_flights_20.py, base heuristic, no pallets): same contours and same volume.
    rec = f20.records()
    alone = json.loads((PKG / "research" / "blueberries" / "resumen_20.json").read_text(encoding="utf8"))
    alone = {f["id"]: f for f in alone["flights"] + alone.get("left_out", [])}
    for c, f in d["flights"].items():
        assert f["full"]["v0"]["contours"] == alone[c]["flowers_alone_contours"], c
        assert rec[(c, "full", None, "v0")]["volume_share"] == alone[c]["flowers_alone_volume"] == round(f["real_volume"], 4), c
    notes.append("With full information, base heuristic uses in every one of the 20 flights the contours and the volume of the flowers-only runs of 3 December "
                 "(research/blueberries/resumen_20.json), made with another script.")
    notes.append("No run has a violation other than the center of gravity tolerance (asserted for every run).")
    g = d["groups"]["all"]
    notes.append(f"Runs by trucks: {d['runs']['by_trucks_v0']} of the base heuristic and {d['runs']['by_trucks_v2m']} of the heuristic with improvement and manifest ({d['orders']} arrival orders in each of "
                 f"the {g['flights']} flights in the comparison); with full information, {d['runs']['full']}. Orders in which boxes that flew were left out: base heuristic {g['orders_with_boxes_left']['v0']}, "
                 f"heuristic with improvement and manifest {g['orders_with_boxes_left']['v2m']}.")
    return notes


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--partial", action="store_true")
    a = ap.parse_args(argv)
    f20.use_20_flights()
    d = build(a.partial)
    notes = check({**d, "flights": {**d["flights"], **d["left_out"]}})       # the checks cover the 20 candidate flights
    d["checks"] = notes
    slim = {k: v for k, v in d.items() if k not in ("flights", "left_out")}
    for key in ("flights", "left_out"):
        slim[key] = {c: {k: v for k, v in f.items() if k != "by_trucks"} for c, f in d[key].items()}
    n, n_new, out = len(d["flights"]), d["groups"]["new"]["flights"], {**d, "flights": d["left_out"]}
    codes = ", ".join(d["left_out"])
    tag = "" if d["orders"] == f20.ORDERS else f"_parcial_{d['orders']}"
    (HERE / f"resumen_final_20{tag}.json").write_text(json.dumps(slim, indent=1, ensure_ascii=False), encoding="utf8")
    (HERE / f"tablas_final_20_es{tag}.md").write_text(
        f"# Tablas en castellano de la comparación de la entrega final en los {n} vuelos (generadas por final20_report.py; no editar a mano)\n\n"
        f"{fs.NOTE_ES} Queda fuera {codes}, que va aparte en la tabla N7. Los archivos conservan `_20` en el nombre: son los 20 candidatos del D3.\n\n"
        f"## N1. Los {n} vuelos\n\n" + table_flights(d, "es")
        + f"\n\n## N2. Comparación de la entrega final en los {n} vuelos\n\n" + table_comparison(d, "es")
        + "\n\n## N3. Resumen por grupo de vuelos\n\n" + table_groups(d, "es")
        + f"\n\n## N4. Los criterios de la calibración del D3 en los {n} vuelos\n\n" + table_criteria(d, "es")
        + "\n\n## N5. Detalle por vuelo y alternativa\n\n" + table_detail(d, "es")
        + f"\n\n## N6. Lo que se dijo con cuatro vuelos, en los otros {n_new}\n\n" + table_claims(d, "es")
        + f"\n\n## N7. Fuera de la comparación por la regla de carga mínima: {codes}\n\nNo entra en ningún resumen de las tablas N3 y N6. Sus corridas guardadas no cambiaron.\n\n"
        + table_flights(out, "es") + "\n\n" + table_comparison(out, "es") + "\n\n" + table_criteria(out, "es") + "\n", encoding="utf8")
    (HERE / f"resultados_final_20{tag}.md").write_text(
        f"# The comparison of the final deliverable on {n} of the 20 candidate flights of Delivery 3\n\nGenerated by `research/batches/final20_report.py`. {fs.NOTE_EN} "
        f"It leaves out {codes}, shown apart in section 7. One truck per "
        f"postharvest site, {d['orders']} arrival orders per flight. Heuristic with improvement is the heuristic with improvement and manifest. Preliminary results; the extra boxes measure room "
        "left under the assumptions of the model, not savings.\n\n## Checks\n\n" + "\n".join(f"- {n}" for n in notes)
        + f"\n\n## 1. The {n} flights\n\n" + table_flights(d, "en") + "\n\n## 2. Comparison\n\n" + table_comparison(d, "en")
        + "\n\n## 3. Summary by group of flights\n\n" + table_groups(d, "en") + f"\n\n## 4. The criteria of the calibration of Delivery 3 on the {n} flights\n\n"
        + table_criteria(d, "en") + "\n\n## 5. Detail by flight and alternative\n\n" + table_detail(d, "en")
        + f"\n\n## 6. What was said with four flights, on the other {n_new}\n\n" + table_claims(d, "en")
        + f"\n\n## 7. Left out of the comparison by the rule of minimum load: {codes}\n\nNot in any summary of sections 3 and 6. Its stored runs did not change.\n\n"
        + table_flights(out, "en") + "\n\n" + table_comparison(out, "en") + "\n\n" + table_criteria(out, "en") + "\n", encoding="utf8")
    print(f"orders in every flight: {d['orders']}")
    print("\n".join(n[:160] for n in notes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
