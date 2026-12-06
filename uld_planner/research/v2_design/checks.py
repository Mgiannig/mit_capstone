"""Checks behind the design of the stage one heuristic with improvement (29 November 2026).

NOT part of the package. It regenerates every number quoted in
``claude/heuristico-v2-diseno.md`` so that none of them is typed by hand.

Sections
  calibration  The eight calibration runs of Delivery 3 (C1_R1 ... C4_R2, read from
               ``calibration/demanda_calibracion.csv``): base heuristic against the heuristic with improvement
               prototype with its default rules and neighborhoods.
  rules        Same runs: what each rule and each neighborhood contributes, the orders
               that were tried and not kept, and the candidate rule that lowers the load.
  single       Same runs: one rule in every contour and no search.
  exploratory  NOT for the manuscript. The same four flights with the real box sizes of
               ``research/real_catalog/vuelos_cajas.csv`` (70.8% of every size, all
               mandatory, weight 14.3518 kg per full box equivalent), with full
               information and with synthetic truck-like batches. The batches are made
               up: there is no record of arrivals and the batch definition of the
               project is not agreed yet.
  single_real  NOT for the manuscript. One rule in every contour, real box sizes.
  report       Writes ``resultados.md`` from the JSON files of the other sections.

Usage (from uld_planner/):
    PYTHONPATH=src python research/v2_design/checks.py calibration rules single exploratory single_real report

Without arguments every section runs, in that order (30 to 40 minutes).
"""

from __future__ import annotations

import csv
import json
import math
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

from uld_planner.config import load_ulds
from uld_planner.models import BoxType, PackingRules, ULDSlot
from uld_planner.packing import columns
from uld_planner.packing import rebuild as rb
from uld_planner.packing.validate import validate_uld

HERE = Path(__file__).resolve().parent
PKG = HERE.parents[1]
DEMAND = PKG / "calibration" / "demanda_calibracion.csv"
SCENARIOS = PKG / "calibration" / "escenarios.json"
REAL = PKG / "research" / "real_catalog" / "vuelos_cajas.csv"
ULD = "PAG_MD767_ELITE"
POSITIONS = 22
VOLUME_M3 = 298.397      # 22 positions, as in scripts/calibration.py
DIVISOR = 6000.0
KG_PER_FE = 14.3518      # as in scripts/calibration.py
FBE = {"F": 1.0, "H": 0.5, "Q": 0.25, "T": 0.3333, "O": 0.125}
RUNS = [f"C{i}_R{j}" for i in (1, 2, 3, 4) for j in (1, 2)]
CG = "center of gravity outside the tolerance"
BATCHES, ALPHA, SEEDS = 8, 0.3, (0, 1)


def slots():
    uld = replace(load_ulds()[ULD], tare_kg=0.0)
    return [ULDSlot(f"PAG{i + 1:02d}", uld) for i in range(POSITIONS)]


def calibration_run(run_id: str):
    """As scripts/d3_calibration.py reads it: real boxes priority 0, extra boxes priority 1."""
    types, demand, payload = {}, {}, None
    with DEMAND.open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            if r["Corrida"] != run_id or int(r["Cantidad"]) <= 0:
                continue
            extra = r["Clase"] != "FLOR_REAL"
            tid = r["Item_ID"] + ("_X" if extra else "")
            types[tid] = BoxType(tid, float(r["Largo (cm)"]), float(r["Ancho (cm)"]), float(r["Alto (cm)"]),
                                 float(r["Peso bruto (kg)"]), priority=1 if extra else 0, fbe=FBE[r["Item_ID"].split("_")[-1]])
            demand[tid] = int(r["Cantidad"])
            payload = float(r["Payload disponible 22 PAG (kg)"])
    return types, demand, payload


def real_size_flight(cid: str):
    """The flight with the box sizes of the real catalog: the share of the 22 positions
    of every size, all mandatory; payload of the calibration scenario."""
    data = json.loads(SCENARIOS.read_text(encoding="utf8"))
    s = next(x for x in data["scenarios"] if x["id"] == cid)
    share = data["share_22_positions"]
    types, demand = {}, {}
    with REAL.open(encoding="utf8") as f:
        rows = [r for r in csv.DictReader(f) if r["flight"] == f"{s['date']} {s['flight']}"]
    if not rows:
        raise SystemExit(f"{cid}: flight not found in {REAL.name}")
    for i, r in enumerate(rows):
        n = int(math.floor(float(r["boxes"]) * share + 0.5))
        if n <= 0:
            continue
        fe = float(r["fe"]) / float(r["boxes"])
        tid = f"B{i:02d}_{float(r['L']):g}x{float(r['W']):g}x{float(r['H']):g}"
        types[tid] = BoxType(tid, float(r["L"]), float(r["W"]), float(r["H"]), fe * KG_PER_FE, fbe=fe)
        demand[tid] = n
    return types, demand, s["payload_22_kg"]


def measure(plan, types, demand) -> dict:
    loaded = plan.loaded_counts()
    used = [u for u in plan.ulds if u.placements]
    cm3 = sum(types[t].volume * q for t, q in loaded.items())
    viol = [v for u in used for v in validate_uld(u, plan.rules, u.weight_cap if u.weight_cap is not None else u.uld_type.payload_kg)]
    return {
        "real_demand": sum(q for t, q in demand.items() if types[t].priority == 0),
        "real_loaded": sum(q for t, q in loaded.items() if types[t].priority == 0),
        "extra_demand": sum(q for t, q in demand.items() if types[t].priority != 0),
        "extra_loaded": sum(q for t, q in loaded.items() if types[t].priority != 0),
        "contours_used": len(used),
        "volume_share": round(cm3 / 1e6 / VOLUME_M3, 4),
        "chw_kg": round(cm3 / DIVISOR, 1),
        "fbe": round(sum(types[t].fbe * q for t, q in loaded.items()), 1),
        "gross_kg": round(sum(types[t].weight * q for t, q in loaded.items()), 1),
        "last_contour_boxes": len(used[-1].placements) if used else 0,
        "cg_outside": sum(1 for v in viol if v == CG),
        "other_violations": sorted({v for v in viol if v != CG}),
    }


def same_boxes(a, b) -> bool:
    key = lambda plan: [(u.uld_id, p.box_type, round(p.x, 6), round(p.y, 6), round(p.z, 6), p.dx, p.dy, p.dz, p.column, p.seq)
                        for u in plan.ulds for p in u.placements]
    return key(a) == key(b)


def v2(types, demand, payload, rule_set=rb.DEFAULT_RULES, neighborhoods=rb.NEIGHBORHOODS, improve=True) -> dict:
    t0 = time.perf_counter()
    plan, rep = rb.build_v2(types, dict(demand), PackingRules(), slots(), payload_kg=payload, rule_set=rule_set,
                            neighborhoods=neighborhoods, improve=improve)
    m = measure(plan, types, demand)
    m.update({
        "accepted": {f"{h}:{r}": n for (h, r), n in sorted(rep.accepted().items())},
        "rule_shares": {k: round(v, 3) for k, v in sorted(rep.rule_shares().items())},
        "evaluations": rep.evaluations, "sweeps": rep.sweeps, "runtime_s": round(time.perf_counter() - t0, 1),
        "never_worse": rep.score_final[0] >= rep.score_constructive[0],
    })
    return m


def split(demand: dict, k: int, seed: int, alpha: float = ALPHA) -> list:
    """Synthetic truck-like batches: the boxes of every type are spread over ``k``
    batches with Dirichlet(alpha) weights (a small alpha puts most of a type in a few
    batches), and the batches arrive in a random order."""
    rng = np.random.default_rng(seed)
    batches = [dict() for _ in range(k)]
    for t, q in sorted(demand.items()):
        w = rng.dirichlet([alpha] * k)
        n = np.floor(w * q).astype(int)
        for j in rng.choice(k, size=q - int(n.sum()), p=w):
            n[j] += 1
        for j in range(k):
            if n[j] > 0:
                batches[j][t] = int(n[j])
    out = [batches[j] for j in rng.permutation(k) if batches[j]]
    assert sum(sum(b.values()) for b in out) == sum(demand.values())
    return out


def by_batches(types, demand, payload, batches, improve: bool) -> dict:
    t0 = time.perf_counter()
    planner = rb.Planner(types, PackingRules(), slots(), payload_kg=payload, improve=improve)
    for i, b in enumerate(batches):
        before = [[(p, p.x, p.y, p.z) for p in c.load.placements] for c in planner.contours]
        plan = planner.add_batch(dict(b), final=i == len(batches) - 1)
        for old, c in zip(before, planner.contours):
            assert all(now is p and (now.x, now.y, now.z) == (x, y, z) for (p, x, y, z), now in zip(old, c.load.placements))
    m = measure(plan, types, demand)
    m.update({"moves": len(planner.report.moves), "evaluations": planner.report.evaluations,
              "runtime_s": round(time.perf_counter() - t0, 1)})
    return m


def section_calibration() -> dict:
    out = {}
    for rid in RUNS:
        types, demand, payload = calibration_run(rid)
        old = columns.build(types, dict(demand), PackingRules(), slots(), payload_kg=payload)
        base, _ = rb.build_v2(types, dict(demand), PackingRules(), slots(), payload_kg=payload, improve=False)
        out[rid] = {"v0": measure(old, types, demand), "v2_phase1_equals_v0": same_boxes(old, base), "v2": v2(types, demand, payload)}
        print(rid, out[rid]["v0"]["extra_loaded"], out[rid]["v0"]["contours_used"], "->", out[rid]["v2"]["extra_loaded"],
              out[rid]["v2"]["contours_used"], out[rid]["v2"]["accepted"], flush=True)
    return out


def section_rules() -> dict:
    R = rb.Rule
    configs = {
        "SPLIT, one": ((rb.V0, rb.SPLIT), ("one",)),
        "AREA, one": ((rb.V0, rb.AREA), ("one",)),
        "SPLIT+AREA, one": (rb.DEFAULT_RULES, ("one",)),
        "SPLIT+AREA, one+tail (default)": (rb.DEFAULT_RULES, rb.NEIGHBORHOODS),
        "default + HEIGHT": (rb.DEFAULT_RULES + (R("HEIGHT", "height", True),), rb.NEIGHBORHOODS),
        "default + WIDTH": (rb.DEFAULT_RULES + (R("WIDTH", "width", True),), rb.NEIGHBORHOODS),
        "default + STOCK": (rb.DEFAULT_RULES + (R("STOCK", "stock", True),), rb.NEIGHBORHOODS),
        "default + LOW157": (rb.DEFAULT_RULES + (R("LOW157", "area", True, 157.0),), rb.NEIGHBORHOODS),
    }
    out = {}
    for name, (rule_set, hoods) in configs.items():
        out[name] = {}
        for rid in RUNS:
            types, demand, payload = calibration_run(rid)
            out[name][rid] = v2(types, demand, payload, rule_set, hoods)
        print(name, [(m["extra_loaded"], m["contours_used"], m["cg_outside"]) for m in out[name].values()], flush=True)
    return out


def section_single() -> dict:
    """One rule in every contour and no search: is any rule alone as good as choosing?"""
    out = {}
    for name, rule in (("SPLIT in every contour, no search", rb.SPLIT), ("AREA in every contour, no search", rb.AREA)):
        out[name] = {}
        for rid in RUNS:
            types, demand, payload = calibration_run(rid)
            out[name][rid] = v2(types, demand, payload, (rule,), improve=False)
    return out


def section_single_real() -> dict:
    """Exploratory: one rule in every contour and no search, with the real box sizes."""
    out = {}
    for cid in ("C1", "C2", "C3", "C4"):
        types, demand, payload = real_size_flight(cid)
        out[cid] = {name: v2(types, demand, payload, (rule,), improve=False)
                    for name, rule in (("SPLIT in every contour", rb.SPLIT), ("AREA in every contour", rb.AREA))}
    return out


def section_exploratory() -> dict:
    out = {"real_sizes": {}, "batches_modular": {}, "batches_real_sizes": {}}
    for cid in ("C1", "C2", "C3", "C4"):
        types, demand, payload = real_size_flight(cid)
        old = columns.build(types, dict(demand), PackingRules(), slots(), payload_kg=payload)
        out["real_sizes"][cid] = {"sizes": len(types), "v0": measure(old, types, demand), "v2": v2(types, demand, payload)}
        print("real sizes", cid, out["real_sizes"][cid]["v0"]["real_loaded"], "->", out["real_sizes"][cid]["v2"]["real_loaded"], flush=True)
    for label, loader, key in (("batches_modular", lambda c: calibration_run(f"{c}_R1"), "v0_full_information"),
                               ("batches_real_sizes", real_size_flight, "v0_full_information")):
        for cid in ("C1", "C2", "C3", "C4"):
            types, demand, payload = loader(cid)
            old = columns.build(types, dict(demand), PackingRules(), slots(), payload_kg=payload)
            out[label][cid] = {key: measure(old, types, demand), "seeds": {}}
            for seed in SEEDS:
                bs = split(demand, BATCHES, seed)
                out[label][cid]["seeds"][str(seed)] = {
                    "batch_sizes": [sum(b.values()) for b in bs],
                    "v0_by_batches": by_batches(types, demand, payload, bs, improve=False),
                    "v2_by_batches": by_batches(types, demand, payload, bs, improve=True),
                }
                s = out[label][cid]["seeds"][str(seed)]
                print(label, cid, seed, s["v0_by_batches"]["real_loaded"], s["v0_by_batches"]["contours_used"], "->",
                      s["v2_by_batches"]["real_loaded"], s["v2_by_batches"]["contours_used"], flush=True)
    return out


def report() -> str:
    cal = json.loads((HERE / "resultados_calibration.json").read_text(encoding="utf8"))
    rul = {**json.loads((HERE / "resultados_single.json").read_text(encoding="utf8")), **json.loads((HERE / "resultados_rules.json").read_text(encoding="utf8"))}
    exp = json.loads((HERE / "resultados_exploratory.json").read_text(encoding="utf8"))
    sre = json.loads((HERE / "resultados_single_real.json").read_text(encoding="utf8"))
    L = ["# Heuristic with improvement prototype: checks behind the design", "",
         "Generated by `uld_planner/research/v2_design/checks.py`. Do not edit by hand.", "",
         "## 1. Calibration runs of Delivery 3: base heuristic against the heuristic with improvement", "",
         "Inputs: `calibration/demanda_calibracion.csv`. Default rules (V0, SPLIT, AREA) and neighborhoods (one, tail).", "",
         "| Run | Real boxes loaded (v0 / v2) | Extra boxes loaded (v0 / v2) | Contours used (v0 / v2) | Volume used (v0 / v2) | CHW kg (v0 / v2) | Contours outside CG (v0 / v2) | Other violations | Accepted rebuilds | Share of contours by rule | Evaluations | Seconds | Phase 1 equals v0 |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for rid, r in cal.items():
        a, b = r["v0"], r["v2"]
        L.append(f"| {rid} | {a['real_loaded']:,} / {b['real_loaded']:,} of {a['real_demand']:,} | {a['extra_loaded']:,} / {b['extra_loaded']:,} of {a['extra_demand']:,} | "
                 f"{a['contours_used']} / {b['contours_used']} | {a['volume_share']:.2%} / {b['volume_share']:.2%} | {a['chw_kg']:,.0f} / {b['chw_kg']:,.0f} | "
                 f"{a['cg_outside']} / {b['cg_outside']} | {len(a['other_violations'])} / {len(b['other_violations'])} | {b['accepted'] or 'none'} | "
                 f"{b['rule_shares']} | {b['evaluations']} | {b['runtime_s']} | {'yes' if r['v2_phase1_equals_v0'] else 'NO'} |")
    L += ["", "## 2. What each rule and each neighborhood contributes", "",
          "Each cell: extra boxes loaded, volume used, contours used, contours outside the center of gravity tolerance. "
          "Real boxes are all loaded unless the row says otherwise.", "",
          "| Rules and neighborhoods | " + " | ".join(RUNS) + " |", "|---|" + "---|" * len(RUNS),
          "| base heuristic | " + " | ".join(f"{cal[r]['v0']['extra_loaded']}, {cal[r]['v0']['volume_share']:.2%}, {cal[r]['v0']['contours_used']}, {cal[r]['v0']['cg_outside']}" for r in RUNS) + " |"]
    for name, runs in rul.items():
        assert all(not m["other_violations"] and m["never_worse"] for m in runs.values())
        if any(m["real_loaded"] != m["real_demand"] for m in runs.values()):
            name += " (real boxes left: " + ", ".join(f"{r} {m['real_demand'] - m['real_loaded']}" for r, m in runs.items()
                                                      if m["real_loaded"] != m["real_demand"]) + ")"
        L.append(f"| {name} | " + " | ".join(f"{runs[r]['extra_loaded']}, {runs[r]['volume_share']:.2%}, {runs[r]['contours_used']}, {runs[r]['cg_outside']}" for r in RUNS) + " |")
    L += ["", "## 3. Exploratory, not for the manuscript", "",
          "### 3.1 Real box sizes, full information", "",
          "Same four flights with the sizes of `research/real_catalog/vuelos_cajas.csv`; 70.8% of every size, all mandatory.", "",
          "| Flight | Box sizes | Boxes loaded (v0 / v2) | Contours used (v0 / v2) | Volume used (v0 / v2) | Contours outside CG (v0 / v2) | Other violations | Share of contours by rule |",
          "|---|---|---|---|---|---|---|---|"]
    for cid, r in exp["real_sizes"].items():
        a, b = r["v0"], r["v2"]
        L.append(f"| {cid} | {r['sizes']} | {a['real_loaded']:,} / {b['real_loaded']:,} of {a['real_demand']:,} | {a['contours_used']} / {b['contours_used']} | "
                 f"{a['volume_share']:.2%} / {b['volume_share']:.2%} | {a['cg_outside']} / {b['cg_outside']} | {len(a['other_violations'])} / {len(b['other_violations'])} | {b['rule_shares']} |")
    L += ["", "One rule in every contour and no search, same flights:", "",
          "| Flight | Boxes loaded: SPLIT / AREA | Contours used: SPLIT / AREA | Contours outside CG: SPLIT / AREA |", "|---|---|---|---|"]
    for cid, r in sre.items():
        a, b = r["SPLIT in every contour"], r["AREA in every contour"]
        assert not a["other_violations"] and not b["other_violations"]
        L.append(f"| {cid} | {a['real_loaded']:,} / {b['real_loaded']:,} of {a['real_demand']:,} | {a['contours_used']} / {b['contours_used']} | {a['cg_outside']} / {b['cg_outside']} |")
    for label, title in (("batches_modular", "### 3.2 Synthetic batches, catalog of Delivery 3 (runs R1)"),
                         ("batches_real_sizes", "### 3.3 Synthetic batches, real box sizes")):
        L += ["", title, "",
              f"{BATCHES} batches per flight, Dirichlet({ALPHA}) weights per box type, random arrival order, seeds {list(SEEDS)}. "
              "Base heuristic by batches is the heuristic with improvement prototype with the improvement phase switched off.", "",
              "| Flight | Seed | Boxes per batch | Boxes loaded: v0 full information / v0 by batches / v2 by batches | Contours used: same three | Contours outside CG: same three | Other violations |",
              "|---|---|---|---|---|---|---|"]
        for cid, r in exp[label].items():
            a = r["v0_full_information"]
            for seed, s in r["seeds"].items():
                b, c = s["v0_by_batches"], s["v2_by_batches"]
                L.append(f"| {cid} | {seed} | {s['batch_sizes']} | {a['real_loaded']:,} / {b['real_loaded']:,} / {c['real_loaded']:,} of {a['real_demand']:,} | "
                         f"{a['contours_used']} / {b['contours_used']} / {c['contours_used']} | {a['cg_outside']} / {b['cg_outside']} / {c['cg_outside']} | "
                         f"{len(a['other_violations']) + len(b['other_violations']) + len(c['other_violations'])} |")
    return "\n".join(L) + "\n"


def main(argv) -> int:
    for name in argv or ["calibration", "rules", "single", "exploratory", "single_real", "report"]:
        if name == "report":
            (HERE / "resultados.md").write_text(report(), encoding="utf8")
            continue
        section = {"calibration": section_calibration, "rules": section_rules, "single": section_single,
                   "exploratory": section_exploratory, "single_real": section_single_real}[name]
        (HERE / f"resultados_{name}.json").write_text(json.dumps(section(), indent=2, ensure_ascii=False), encoding="utf8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
