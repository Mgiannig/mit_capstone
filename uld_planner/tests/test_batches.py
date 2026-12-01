"""Flight C4 of the calibration arriving in trucks, one arrival order.

Version 0 builds every truck on top of what is there. Version 2 with the manifest judges
every rebuild by the projected end of the flight and ends with one contour less, the same
18 that version 2 uses with full information. Following the plan of the manifest ends in
that plan too. The last test is about the measure of the room left (research/batches/run.py):
with full information it is run R2 of the calibration of Delivery 3, on the four flights.

Skipped when the calibration inputs are not there. About half a minute.
"""

import csv
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from uld_planner.models import BoxType, PackingRules, ULDSlot
from uld_planner.packing import follow as fo
from uld_planner.packing import rebuild as rb
from uld_planner.packing.validate import validate_uld

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG / "scripts"))
import trucks as tk  # noqa: E402

DEMAND = PKG / "calibration" / "demanda_calibracion.csv"
pytestmark = pytest.mark.skipif(not (DEMAND.exists() and tk.CACHE.exists() and tk.SCENARIOS.exists() and tk.FLIGHT_LIST.exists()),
                                reason="calibration inputs or flight_list.xlsx not found")
CG = "center of gravity outside the tolerance"
# Arrival order number 0 of research/batches/run.py for C4, one truck per postharvest site.
ORDER = ["C4-05", "C4-07", "C4-08", "C4-03", "C4-01", "C4-04", "C4-06", "C4-11", "C4-10", "C4-09", "C4-02"]


def _flight(ulds):
    fbe = {"F": 1.0, "H": 0.5, "Q": 0.25, "T": 0.3333, "O": 0.125}
    types, demand, payload = {}, {}, None
    with DEMAND.open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            if r["Corrida"] == "C4_R1" and int(r["Cantidad"]) > 0:
                t = r["Item_ID"]
                types[t] = BoxType(t, float(r["Largo (cm)"]), float(r["Ancho (cm)"]), float(r["Alto (cm)"]),
                                   float(r["Peso bruto (kg)"]), fbe=fbe[t.split("_")[-1]])
                demand[t] = int(r["Cantidad"])
                payload = float(r["Payload disponible 22 PAG (kg)"])
    uld = replace(ulds["PAG_MD767_ELITE"], tare_kg=0.0)
    return types, demand, [ULDSlot(f"PAG{i + 1:02d}", uld) for i in range(22)], payload


def _trucks():
    by_id = {b["id"]: {f"C4_{t}": n for t, n in b["boxes"].items()} for b in tk.trucks("C4")}
    assert sorted(by_id) == sorted(ORDER)
    return [by_id[i] for i in ORDER]


def _run(ulds, **kw):
    types, demand, slots, payload = _flight(ulds)
    planner = rb.Planner(types, PackingRules(), slots, payload_kg=payload, **kw)
    seq = _trucks()
    for i, b in enumerate(seq):
        fixed = [[(p, p.x, p.y, p.z) for p in c.load.placements] for c in planner.contours]
        plan = planner.add_batch(dict(b), final=i == len(seq) - 1)
        for old, c in zip(fixed, planner.contours):      # boxes of earlier trucks never move
            assert all(now is p and (now.x, now.y, now.z) == (x, y, z) for (p, x, y, z), now in zip(old, c.load.placements))
    assert plan.loaded_counts() == demand and not plan.unplaced
    for u in plan.ulds:
        cap = u.weight_cap if u.weight_cap is not None else u.uld_type.payload_kg
        assert [v for v in validate_uld(u, plan.rules, cap) if v != CG] == []
    return planner, plan, demand


def test_c4_by_trucks_the_manifest_saves_a_contour(ulds):
    _, v0, demand = _run(ulds, improve=False)
    planner, v2m, _ = _run(ulds, manifest=demand)
    assert sum(1 for u in v0.ulds if u.placements) == 19
    assert sum(1 for u in v2m.ulds if u.placements) == 18
    assert all(f >= c for f, c in zip(planner.report.score_final, planner.report.score_constructive))
    assert all(n == 0 for n in planner.pending.values())


def test_c4_following_the_plan_ends_in_the_plan(ulds):
    types, demand, slots, payload = _flight(ulds)
    plan = rb.Planner(types, PackingRules(), slots, payload_kg=payload, improve=False).add_batch(dict(demand), final=True)
    r = fo.follow(plan, _trucks())
    assert r["complete"] and r["contours"] == 19 and r["waiting_at_end"] == 0


def test_room_left_with_full_information_is_run_r2_of_the_calibration():
    """The room left is measured by offering the optional boxes of run R2 after the last
    truck (research/batches/run.py). With one batch that has to be run R2 of the
    calibration of Delivery 3: same extra boxes, same volume, same chargeable weight."""
    import json

    stored = PKG / "calibration" / "resultados_v0_completa.json"
    if not stored.exists():
        pytest.skip("calibration results not found")
    sys.path.insert(0, str(PKG / "research" / "batches"))
    import run

    r2 = {r["run"]: r for r in json.loads(stored.read_text(encoding="utf8"))["runs"]}
    for cid in run.FLIGHTS:
        _, demand, _, _, _ = run.flight(cid)
        m, ref = run.run_sequence(cid, [demand], False), r2[f"{cid}_R2"]
        assert m["loaded"] == m["real_loaded_with_extra"] == ref["real_boxes_loaded"]
        assert m["extra_loaded"] == ref["extra_boxes_loaded"]
        assert m["volume_share_with_extra"] == ref["volume_used_share"]
        assert m["chw_with_extra_kg"] == ref["chw_md_kg"]
