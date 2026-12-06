"""Audit of 6 December 2026: which contours end outside the center of gravity tolerance with
the base heuristic, on the calibration flights C1 to C4 (full information and 30 arrival orders by trucks).

Usage (from uld_planner/):
    PYTHONPATH=src python research/audit/cg.py
"""
import sys, json, warnings, collections
from pathlib import Path
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "batches"))
import run
from uld_planner.models import PackingRules
from uld_planner.packing import columns as v0, rebuild as rb
from uld_planner.packing.validate import validate_uld
CG = "center of gravity outside the tolerance"
def look(plan, tag, rows):
    used = [u for u in plan.ulds if u.placements]
    for i, u in enumerate(used):
        errs = validate_uld(u, plan.rules, u.uld_type.payload_kg)
        other = [e for e in errs if e != CG]
        cx, cy, cz = u.center_of_gravity(); t = u.uld_type
        rows.append(dict(tag=tag, pos=i + 1, used=len(used), last=(i == len(used) - 1), boxes=len(u.placements),
                         vol=round(u.cargo_volume / 1e6 / 13.56, 3), kg=round(u.cargo_weight), offx=round((cx - t.length / 2) / t.length, 3),
                         offy=round((cy - t.width / 2) / t.width, 3), cg_out=CG in errs, other=other,
                         xmax=round(max(p.x + p.dx for p in u.placements), 1), ymax=round(max(p.y + p.dy for p in u.placements), 1)))
rows = []
for cid in run.FLIGHTS:
    types, demand, payload, xt, extra = run.flight(cid)
    plan = v0.build(types, dict(demand), PackingRules(), run.slots(), payload_kg=payload)
    look(plan, f"{cid}|v0|full", rows)
    bs = run.batches(cid, "one")
    for seed in range(30):
        pl = rb.Planner(types, PackingRules(), run.slots(), payload_kg=payload, improve=False)
        order = run.arrival(len(bs), seed)
        for j, k in enumerate(order): plan = pl.add_batch(dict(bs[k]["boxes"]), final=j == len(order) - 1)
        look(plan, f"{cid}|v0|trucks|{seed}", rows)
(HERE / "resultados").mkdir(exist_ok=True)
json.dump(rows, open(HERE / "resultados" / "cg_v0_todas.json", "w"))
def summ(sel, name):
    r = [x for x in rows if sel(x)]
    out = [x for x in r if x["cg_out"]]
    print(name, "| PAG usadas:", len(r), "| CG fuera:", len(out), "| de esas, es la ultima PAG usada:", sum(1 for x in out if x["last"]),
          "| otras violaciones:", sum(1 for x in r if x["other"]))
    return out
o = summ(lambda x: "|full" in x["tag"], "v0 info completa (4 vuelos)")
for x in o: print("   ", x)
o = summ(lambda x: "|trucks|" in x["tag"], "v0 por camiones (4 vuelos x 30 ordenes)")
c = collections.Counter((x["last"], abs(x["offx"]) > 0.1, abs(x["offy"]) > 0.1) for x in o)
print("    (ultima PAG, fuera en largo, fuera en ancho):", dict(c))
print("    volumen de las PAG con CG fuera (min/mediana/max):", sorted(x["vol"] for x in o)[0], sorted(x["vol"] for x in o)[len(o)//2], sorted(x["vol"] for x in o)[-1])
runs = collections.Counter(x["tag"] for x in o)
print("    corridas con al menos una PAG fuera:", len(runs), "de 120")
for x in o[:6]: print("   ", x)
out = [r for r in rows if r["cg_out"]]
json.dump({"flights": run.FLIGHTS, "arrival_orders_per_flight": 30,
           "full_information": {"contours_used": sum(1 for r in rows if "|full" in r["tag"]), "outside_tolerance": sum(1 for r in out if "|full" in r["tag"])},
           "trucks": {"runs": 120, "contours_used": sum(1 for r in rows if "|trucks|" in r["tag"]), "outside_tolerance": sum(1 for r in out if "|trucks|" in r["tag"]),
                      "runs_with_one_or_more": len({r["tag"] for r in out if "|trucks|" in r["tag"]}),
                      "outside_and_last_contour_in_use": sum(1 for r in out if "|trucks|" in r["tag"] and r["last"])},
           "outside_toward_inboard_side_along_width": sum(1 for r in out if r["offy"] < -0.1), "outside_also_along_length": sum(1 for r in out if abs(r["offx"]) > 0.1),
           "contours_outside_tolerance": out}, open(HERE / "resultados" / "cg_v0_resumen.json", "w"), indent=1)
