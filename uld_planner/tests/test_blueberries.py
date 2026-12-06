"""Blueberry scenarios of Delivery 3 with version 2 and full information
(research/blueberries/run.py), on the 10% scenario with mixed contours: up to two
pallets in the middle of a contour, flowers around them.

Version 0 gives the numbers of section 5.4 of Delivery 3. Version 2 leaves the pallets
where version 0 put them, puts nothing on them, loads the same pallets and no fewer
flowers, and ends with no contour outside the center of gravity tolerance. With the
workbook's payload both stop at the payload, so they load the same flowers; without a
payload limit version 2 loads more.

Skipped when the team's workbook is not there. About half a minute.
"""

import importlib.util
from pathlib import Path

import pytest

from uld_planner.data.scenarios import SCENARIO_FILE

PKG = Path(__file__).resolve().parents[1]

pytestmark = pytest.mark.skipif(not SCENARIO_FILE.exists(), reason="scenario workbook not found")
CG = "center of gravity outside the tolerance"


@pytest.fixture(scope="module")
def br():
    # research/blueberries/run.py, loaded under its own name (research/batches has a run.py too).
    spec = importlib.util.spec_from_file_location("blueberries_run", PKG / "research" / "blueberries" / "run.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def mixed_10(br):
    return br.scenarios()["E10_NUC"]


def test_the_nine_scenarios_of_delivery_3(br):
    scs = br.scenarios()
    assert list(scs) == ["E00_FLOR", "E05_NUC", "E05_SEG", "E10_NUC", "E10_SEG", "E20_NUC", "E20_SEG", "E30_NUC", "E30_SEG"]
    pallets = {sid: sum(q for t, q in sc.demand.items() if t.startswith("P125")) for sid, sc in scs.items()}
    assert [pallets[f"E{k}_NUC"] for k in ("05", "10", "20", "30")] == [8, 15, 29, 43]   # table of section 5.4


def test_mixed_contours_with_the_payload_of_the_workbook(br, mixed_10):
    plan0, m0, _ = br.build(mixed_10, "v0", None)
    base, _, _ = br.build(mixed_10, "v2", None, improve=False)
    plan2, m2, rep = br.build(mixed_10, "v2", None)
    # Version 0: the row "10% mixed" of Delivery 3.
    assert (m0["blueberry_pallets_loaded"], m0["mixed_contours"], m0["fbe_loaded"], m0["chw_vs_target"]) == (15, 8, 2118.9, 0.951)
    assert br.placements(base) == br.placements(plan0)
    # Version 2: same pallets, in the same places, nothing on them.
    assert br.pallets(plan2) == br.pallets(plan0)
    d0, d2 = br.details(mixed_10, plan0, m0, None), br.details(mixed_10, plan2, m2, None)
    assert d0["flower_boxes_over_pallets"] == d2["flower_boxes_over_pallets"] == 0
    assert d2["max_pallets_in_a_contour"] == 2 and d2["min_pallet_margin_cm"] >= mixed_10.params["core_margin_cm"]
    assert m2["blueberry_pallets_left"] == 0 and m2["gross_aircraft_kg"] <= m2["payload_kg"]
    # Both stop at the payload: the flowers loaded are the same within one box.
    assert d0["limit"] == d2["limit"] == "weight"
    assert 0 <= m2["fbe_loaded"] - m0["fbe_loaded"] < 1.0
    # The improvement leaves no contour outside the center of gravity tolerance.
    assert list(d0["violations"].values()) == [[CG]] and d2["violations"] == {}
    assert rep.moves


def test_mixed_contours_without_a_payload_limit(br, mixed_10):
    plan0, m0, _ = br.build(mixed_10, "v0", br.PAYLOADS["space"])
    plan2, m2, _ = br.build(mixed_10, "v2", br.PAYLOADS["space"])
    assert br.details(mixed_10, plan0, m0, br.PAYLOADS["space"])["limit"] == "space"
    assert br.pallets(plan2) == br.pallets(plan0)
    assert m2["fbe_loaded"] > m0["fbe_loaded"] + 10


# Blueberry pallets on the calibration flights (research/blueberries/real_flights.py).

@pytest.fixture(scope="module")
def rf():
    spec = importlib.util.spec_from_file_location("blueberries_real_flights", PKG / "research" / "blueberries" / "real_flights.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_a_calibration_flight_without_pallets_is_run_r1(rf):
    r = rf.one("C1", 0, "v0")
    # calibration/resultados_v0_completa.json, run C1_R1
    assert (r["flower_boxes"], r["flower_boxes_loaded"], r["contours_used"], r["gross_kg"], r["volume_share"]) == (4255, 4255, 21, 34888.9, 0.8546)
    assert r["feasible"] and r["pallets_loaded"] == 0


def test_most_pallets_on_the_fullest_flight_with_version_0(rf):
    fits, one_more = rf.one("C1", 5, "v0"), rf.one("C1", 6, "v0")
    # Five pallets and every flower box of the flight are loaded; with six, flowers stay out for lack of space.
    assert fits["feasible"] and fits["pallets_loaded"] == 5 and fits["flower_boxes_left"] == 0 and fits["contours_used"] == 22
    assert fits["max_pallets_in_a_contour"] == 2 and fits["min_pallet_margin_cm"] >= rf.CORE_MARGIN and fits["flower_boxes_over_pallets"] == 0
    assert not one_more["feasible"] and one_more["pallets_loaded"] == 6 and one_more["flower_boxes_left"] == 61 and one_more["limit"] == "space"
    assert one_more["gross_kg"] <= one_more["payload_kg"]
    # Exclusive contours take fewer pallets: two.
    assert rf.one("C1", 2, "v0x")["feasible"] and not rf.one("C1", 3, "v0x")["feasible"]


# The 20 candidate flights and the trucks (research/blueberries/flights20.py, real_flights_trucks.py).

def _module(name):
    spec = importlib.util.spec_from_file_location("blueberries_" + name, PKG / "research" / "blueberries" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_20_candidate_flights_include_the_four_calibration_flights(tmp_path, monkeypatch):
    f20 = _module("flights20")
    monkeypatch.setattr(f20, "DEMAND20", tmp_path / "demanda.csv")
    monkeypatch.setattr(f20, "FLIGHTS20", tmp_path / "vuelos.json")
    flights = f20.prepare()          # asserts that C1 to C4 equal calibration/demanda_calibracion.csv
    assert [s["id"] for s in flights] == [f"F{i:02d}" for i in range(1, 21)]
    assert {s["calibration_id"]: s["id"] for s in flights if s["calibration_id"]} == {"C1": "F01", "C2": "F02", "C3": "F09", "C4": "F11"}
    assert all(a["chw_kg"] >= b["chw_kg"] for a, b in zip(flights, flights[1:]))


def test_pallets_first_then_trucks_of_flowers_with_version_0():
    tr = _module("real_flights_trucks")
    fits, one_more = tr.one(("C1", 4, 0, "v0")), tr.one(("C1", 5, 0, "v0"))
    # Truck by truck, version 0 fits four pallets on the fullest flight; with full information it fits five.
    assert fits["feasible"] and fits["pallets_loaded"] == 4 and fits["flower_boxes_left"] == 0 and fits["trucks"] == 13
    assert not one_more["feasible"] and one_more["pallets_loaded"] == 5 and one_more["flower_boxes_left"] > 0 and one_more["limit"] == "space"
    assert fits["max_pallets_in_a_contour"] == 2 and fits["flower_boxes_over_pallets"] == 0


# The three choices of the mixed contours and the blueberry truck among the flower trucks
# (research/blueberries/real_flights_choices.py, real_flights_trucks_together.py).

def test_the_three_choices_of_the_mixed_contours_on_the_fullest_flight(monkeypatch):
    ch = _module("real_flights_choices")
    monkeypatch.setattr(ch.rf.bt, "DEMAND", ch.flights20.DEMAND20)       # the 20 flights; F01 is C1
    ch.check_builder(ns=(0, 5))        # the builder of the script with the rule of version 0 is columns.build

    def fits(n, variant):
        return ch.one(("F01", n, variant))["feasible"]

    assert ch.rf.one("F01", 5, "v0")["feasible"] and not ch.rf.one("F01", 6, "v0")["feasible"]   # base: middle, nothing on top, pallets first
    assert fits(4, "side") and not fits(5, "side")                       # against one side: one pallet fewer
    assert fits(2, "flowers_first") and not fits(3, "flowers_first")     # flowers first: the pallets only get the contour left empty
    top = ch.one(("F01", 6, "top_v0"))                                   # flowers allowed on the pallets: one pallet more
    assert top["feasible"] and top["flower_boxes_over_pallets"] > 0 and not fits(7, "top_v0")


def test_the_blueberry_truck_among_the_flower_trucks_with_version_0():
    tg, tr = _module("real_flights_trucks_together"), _module("real_flights_trucks")
    first, old = tg.one(("C1", 4, 0, 0, "v0")), tr.one(("C1", 4, 0, "v0"))
    # Position 0 is the earlier assumption: the pallets before every truck of flowers.
    assert first["empty_at_arrival"] == 22 and all(first[k] == old[k] for k in old if k != "seconds")
    middle = tg.one(("C1", 4, 0, 6, "v0"))
    assert middle["feasible"] and middle["empty_at_arrival"] == 9
    # After the last of the 13 flower trucks one contour is empty: two pallets fit and the third finds no place.
    last2, last3 = tg.one(("C1", 2, 0, 13, "v0")), tg.one(("C1", 3, 0, 13, "v0"))
    assert last2["feasible"] and last2["empty_at_arrival"] == 1
    assert not last3["feasible"] and last3["limit"] == "pallets" and last3["pallets_loaded"] == 2 and last3["flower_boxes_left"] == 0
