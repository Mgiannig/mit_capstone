"""Audit of 6 December 2026: the plans of the package against the independent implementation
(``indep.py``), contour by contour and box by box, on the calibration flights C1 to C4.

Usage (from uld_planner/):
    PYTHONPATH=src python research/audit/compare.py v0full C1,C2,C3,C4          # Algorithm 1, full information
    PYTHONPATH=src python research/audit/compare.py v0trucks C1,C2,C3,C4 0,1,2  # base heuristic truck by truck, arrival orders 0 to 2
    PYTHONPATH=src python research/audit/compare.py v2full C1                   # Algorithm 2, one truck with everything
    PYTHONPATH=src python research/audit/compare.py v2mtrucks C1 0              # Algorithm 2 truck by truck with the manifest
Every run prints one line and the lines are saved in ``resultados/``.
"""
import sys, time, json, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "batches"))
import indep as I
import run
from uld_planner.models import PackingRules
from uld_planner.packing import columns as v0, rebuild as rb

def inputs(cid):
    types, demand, payload, xtypes, extra = run.flight(cid)
    T = {t: I.T(t, b.length, b.width, b.height, b.weight, b.priority, b.fbe) for t, b in types.items()}
    u = run.slots()[0].uld_type
    contours = lambda: [I.Contour(u.length, u.width, list(u.bands), u.payload_kg) for _ in range(run.POSITIONS)]
    return types, demand, payload, T, contours

def key(b): return (b[0], round(b[3], 2), round(b[1], 2), round(b[2], 2))
def same(plan, S, tol=1e-3):
    """Contour by contour, box by box: type, position and orientation."""
    bad, worst = [], 0.0
    for i, (u, c) in enumerate(zip(plan.ulds, S.contours)):
        a = sorted(((p.box_type, p.x, p.y, p.z, p.dx, p.dy, p.dz) for p in u.placements), key=key)
        b = sorted((x[:7] for x in c.boxes), key=key)
        ok = len(a) == len(b)
        if ok:
            for p, q in zip(a, b):
                d = max(abs(m - n) for m, n in zip(p[1:], q[1:]))
                worst = max(worst, d)
                if p[0] != q[0] or d > tol: ok = False; break
        if not ok: bad.append(i + 1)
    return bad, worst

def seq(cid, seed):
    bs = run.batches(cid, "one")
    return [dict(bs[i]["boxes"]) for i in run.arrival(len(bs), seed)]

mode, flights = sys.argv[1], sys.argv[2].split(",")
seeds = [int(s) for s in sys.argv[3].split(",")] if len(sys.argv) > 3 else []
out = []
for cid in flights:
    types, demand, payload, T, contours = inputs(cid)
    if mode == "v0full":
        plan = v0.build(types, dict(demand), PackingRules(), run.slots(), payload_kg=payload)
        t0 = time.time(); S, left = I.algorithm1(T, demand, contours(), payload); dt = time.time() - t0
        bad, worst = same(plan, S)
        out.append(dict(mode=mode, flight=cid, boxes=sum(demand.values()), contours_code=sum(1 for u in plan.ulds if u.placements),
                        contours_indep=sum(1 for c in S.contours if c.boxes), mismatched=bad, worst_cm=round(worst, 6),
                        unplaced_code=plan.unplaced, unplaced_indep={t: n for t, n in left.items() if n}, sec_indep=round(dt, 2)))
    elif mode in ("v0trucks", "v2mtrucks", "v2full"):
        for seed in (seeds or [None]):
            trucks = [dict(demand)] if mode == "v2full" else seq(cid, seed)
            improve = mode != "v0trucks"
            pl = rb.Planner(types, PackingRules(), run.slots(), payload_kg=payload, improve=improve, manifest=dict(demand) if improve else None)
            t0 = time.time()
            for j, b in enumerate(trucks): plan = pl.add_batch(dict(b), final=j == len(trucks) - 1)
            tc = time.time() - t0
            t0 = time.time()
            S, left, moves, ncons = I.algorithm2(T, dict(demand), trucks, contours(), payload, rules=(I.R0, I.R1, I.R2) if improve else (I.R0,))
            dt = time.time() - t0
            bad, worst = same(plan, S)
            out.append(dict(mode=mode, flight=cid, seed=seed, trucks=len(trucks), contours_code=sum(1 for u in plan.ulds if u.placements),
                            contours_indep=sum(1 for c in S.contours if c.boxes), mismatched=bad, worst_cm=round(worst, 6),
                            unplaced_code=plan.unplaced, unplaced_indep=left, moves_code=len(pl.report.moves), moves_indep=sum(len(m) for m in moves),
                            evals_code=pl.report.evaluations, constructions_indep=ncons, sec_code=round(tc, 1), sec_indep=round(dt, 1)))
for r in out: print(json.dumps(r), flush=True)
(HERE / "resultados").mkdir(exist_ok=True)
with open(HERE / "resultados" / f"cmp_{mode}_{'_'.join(flights)}_{'_'.join(map(str, seeds))}.json", "w") as f: json.dump(out, f, indent=1)
