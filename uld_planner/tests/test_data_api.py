import pytest
from fastapi.testclient import TestClient

from uld_planner.api import app
from uld_planner.data.loader import normalize_flight

from .conftest import needs_data


def test_flight_normalization():
    assert normalize_flight("5Y072") == ("5Y72", True)
    assert normalize_flight("5Y0074")[0] == normalize_flight("5Y074")[0]
    assert normalize_flight("21 7796")[0] == normalize_flight("21-7796")[0] == "217796"
    assert normalize_flight("217755")[0] == "217755"
    assert normalize_flight("CSB7731")[0] == "CSB7731"
    assert normalize_flight("QT3020 Y QT3018")[1] is False
    assert normalize_flight("QT3018 1PARTE MEDIO")[1] is False


def test_alias_dimension_parser():
    from uld_planner.data.catalog import parse_dims

    assert parse_dims("ELITE 70X50X20 FB FLAT") == (70.0, 50.0, 20.0)
    assert parse_dims("(SJ) QK GL 970X240X105") == (97.0, 24.0, 10.5)
    assert parse_dims("EB DV 97x12x10,5") == (97.0, 12.0, 10.5)
    assert parse_dims("EIGHT DV VALLEY WAYUU SMALL 97*12*10.5") == (97.0, 12.0, 10.5)
    assert parse_dims("HALF ELITE WHITE") is None


@needs_data
def test_baseline_reproduces_the_data_findings(raw):
    from uld_planner.data.baseline import totals, waybill_baseline

    t = totals(waybill_baseline(raw))
    assert t["waybills"] == 264
    assert t["boxes"] == 243_446
    assert t["gross_kg"] == 1_829_396
    assert t["volumetric_kg"] == 2_218_790
    assert t["chargeable_kg"] == 2_220_556
    assert t["paid_air_kg"] == 391_160
    assert t["volume_limited_waybills"] == 254
    assert t["m3"] == pytest.approx(13_312.7, abs=0.1)
    assert t["density_kg_m3"] == pytest.approx(137.4, abs=0.05)
    assert t["flight_instances"] == 35
    assert t["dimensioned_box_share"] == pytest.approx(0.324, abs=0.001)


@needs_data
def test_shipment_lines_are_not_deduplicated(raw):
    assert len(raw.lines) == 84_082


@needs_data
def test_calibrated_instance_matches_billed_volume(raw):
    from uld_planner.data.instances import flight_instance

    inst = flight_instance(raw, "2026-01-26 CSB7731")
    assert inst.boxes == inst.meta["boxes_on_waybills"] == 5380
    assert inst.volume_m3 == pytest.approx(inst.meta["billed_m3"], rel=0.01)
    assert inst.weight_kg == pytest.approx(inst.meta["gross_kg"], rel=0.01)


def _request(**kw):
    body = {
        "boxes": [
            {"id": "F70x50x20", "length": 70, "width": 50, "height": 20, "weight": 9.6, "quantity": 200},
            {"id": "H70x50x13", "length": 70, "width": 50, "height": 13, "weight": 6.3, "quantity": 300, "fbe": 0.5},
            {"id": "BB", "length": 40, "width": 30, "height": 10, "weight": 2.3, "quantity": 500, "product": "blueberry"},
        ],
        "aircraft": None,
        "uld_counts": {"PAG_MD767": 4},
    }
    body.update(kw)
    return body


def test_api_plan_builds_contours_and_assigns_positions():
    c = TestClient(app)
    assert c.get("/health").json()["status"] == "ok"
    for body in (_request(), _request(aircraft="b767-300f", uld_counts=None)):
        r = c.post("/v1/plan", json=body)
        assert r.status_code == 200, r.text
        d = r.json()
        # Flowers come first and all fit; blueberries take what is left.
        assert d["summary"]["flower_boxes_loaded"] == 500
        assert d["summary"]["boxes_loaded"] + d["summary"]["unplaced_boxes"] == 1000
        # Version 0 does not steer the center of gravity; nothing else may be violated.
        assert {v for u in d["ulds"] for v in u["violations"]} <= {"center of gravity outside the tolerance"}
        assert all(u["build_instructions"] for u in d["ulds"])
    assert d["stage2"]["positions"]


def test_api_catalog_errors_and_economics():
    c = TestClient(app)
    assert "b767-300f" in c.get("/v1/catalog/aircraft").json()
    bad = _request()
    bad["boxes"][0]["length"] = -1
    assert c.post("/v1/plan", json=bad).status_code == 422
    r = c.post("/v1/economics/consolidation", json={"gross_kg": 1000, "volumetric_kg": 1200, "berry_kg": 100, "berry_density_kg_m3": 250})
    assert r.json()["saving_kg"] == pytest.approx(33.33, abs=0.01)
