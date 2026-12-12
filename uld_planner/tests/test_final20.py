"""The comparison of the final deliverable on the 20 candidate flights of Delivery 3
(research/batches/final20.py), with version 0, which takes a fraction of a second.

F11 is calibration flight C4: it has to come out with the trucks and the numbers of the
comparison of the four flights. F03 was eligible and not selected: by trucks it loads
every box that flew, and the run is the one stored with the results.

The last test is the calibration of Delivery 3 on the 20 flights
(research/batches/calibration20.py): for C1 to C4 it has to give table 5.3 of the
manuscript of Delivery 3 as printed.

Skipped when the inputs of the 20 flights are not there.
"""

import importlib.util
import json
import sys
from pathlib import Path

import pytest

PKG = Path(__file__).resolve().parents[1]
NEEDED = [PKG / "calibration" / "vuelos.csv", PKG / "calibration" / "cajas_por_guia.csv", PKG / "calibration" / "escenarios.json",
          PKG / "research" / "blueberries" / "demanda_20_vuelos.csv", PKG / "research" / "blueberries" / "vuelos_20.json",
          PKG / "research" / "batches" / "resultados_final.json", PKG.parent / "data" / "flight_list.xlsx"]
pytestmark = pytest.mark.skipif(not all(p.exists() for p in NEEDED), reason="inputs of the 20 flights not found")


@pytest.fixture
def final20(monkeypatch):
    spec = importlib.util.spec_from_file_location("final20_under_test", PKG / "research" / "batches" / "final20.py")
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "final20_under_test", module)
    spec.loader.exec_module(module)
    # trucks.py is shared with the other tests: put its scenarios back when the test ends.
    monkeypatch.setattr(module.tk, "scenarios", module.tk.scenarios)
    return module


def test_f11_is_calibration_flight_c4_with_the_same_trucks_and_results(final20):
    calibration = [{k.replace("C4_", "F11_"): n for k, n in b["boxes"].items()} for b in final20.bt.batches("C4", "one")]
    sc = final20.use_20_flights(["F11"])
    assert sc["F11"]["calibration_id"] == "C4"
    assert [b["boxes"] for b in final20._TRUCKS["F11"]] == calibration and len(calibration) == 11
    old = json.loads(final20.OLD.read_text(encoding="utf8"))["C4|one|0"]["v0"]
    r = final20.one(("F11", "trucks", 0, "v0"))
    assert all(r[k] == old[k] for k in final20.SAME)
    assert r["contours"] == 19 and r["loaded"] == r["boxes"]


def test_f03_was_not_a_calibration_flight_and_loads_every_box_by_trucks(final20):
    sc = final20.use_20_flights(["F03"])
    assert sc["F03"]["calibration_id"] is None and len(final20._TRUCKS["F03"]) == 12
    r = final20.one(("F03", "trucks", 0, "v0"))
    assert r["loaded"] == r["boxes"] == r["real_loaded_with_extra"] == sum(sc["F03"]["boxes_22"].values())
    assert r["contours"] == 21 and r["other_violations"] == []
    assert 0 < r["extra_loaded"] < r["extra_offered"]
    stored = final20.done().get(("F03", "trucks", 0, "v0"))
    if stored:
        assert all(r[k] == stored[k] for k in final20.SAME)


def test_the_calibration_on_the_20_flights_gives_table_5_3_of_delivery_3_for_c1_to_c4(monkeypatch):
    stored = [PKG / "research" / "batches" / "resultados_final_20.jsonl", PKG / "calibration" / "resultados_v0_completa.json"]
    if not all(p.exists() for p in stored):
        pytest.skip("stored runs of the 20 flights not found")
    spec = importlib.util.spec_from_file_location("calibration20_under_test", PKG / "research" / "batches" / "calibration20.py")
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "calibration20_under_test", module)
    spec.loader.exec_module(module)
    d = module.build()            # its own checks: C1 to C4 equal the stored calibration, R2 equals the runs of final20.py
    f = {**d["flights"], **d["left_out"]}            # the 20 candidate flights; the rule of minimum load leaves F20 out of the comparison
    assert len(d["flights"]) == 19 and list(d["left_out"]) == ["F20"] and d["groups"]["all"]["flights"] == 19
    four = ["F01", "F02", "F09", "F11"]
    assert [f[c]["calibration_id"] for c in four] == ["C1", "C2", "C3", "C4"]
    assert [round(f[c]["median_contour_chw_kg"]) for c in four] == [2063, 2115, 2063, 2086]
    assert [round(100 * f[c]["median_contour_share_of_target"], 1) for c in four] == [99.1, 101.6, 99.1, 100.2]
    assert [round(f[c]["actual_per_position_kg"]) for c in four] == [1932, 1916, 1777, 1703]
    assert len(f) == 20 and all(x["all_loaded_r1"] for x in f.values())
    assert all(x["median_contour_share_of_target"] > x["actual_share_of_target"] for x in f.values())
