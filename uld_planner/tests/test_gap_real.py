"""Second version of the gap test (research/gap/gap_real.py and gap_flights.py): the
position model on one row of the real contour, and the ceiling of a flight."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
for sub in ("gap", "batches"):
    sys.path.insert(0, str(ROOT / "research" / sub))

gap = pytest.importorskip("gap")
gap_real = pytest.importorskip("gap_real")
gap_flights = pytest.importorskip("gap_flights")
CG = "center of gravity outside the tolerance"
CATALOG = {t: {"length": v[0], "width": v[1], "height": v[2], "flown": 0, "extra": 0} for t, v in gap.CATALOG.items()}


def test_row_is_the_real_contour_one_box_long():
    row = gap_real.row()
    assert (row.length, row.width, row.height) == (100.0, 210.0, 254.0)
    assert row.bands == [(119.0, 210.0), (157.0, 187.0), (210.0, 150.0), (254.0, 107.0)]


def test_small_sample_fits_whole_and_tight_sample_stays_within_the_optimum():
    types, row = gap.box_types(), gap_real.row()
    small = gap.sample(40, 0)
    h = gap_real.heuristics(types, small, row)
    o = gap_real.position_model(types, small, row, "highs", 60)
    assert o["status"] == "Optimal" and o["boxes"] == 40 and h["v0"]["boxes"] == 40 and h["v2"]["boxes"] == 40
    big = gap.sample(100, 0)
    h = gap_real.heuristics(types, big, row)
    for objective, key in (("volume", "liters"), ("fbe", "fbe")):
        o = gap_real.position_model(types, big, row, "highs", 120, objective)
        assert o["status"] == "Optimal" and o["validator"] == [] and o["boxes"] < 100
        for a in ("v0", "v2"):
            assert h[a][key] <= o[key] + 1e-4
            assert set(h[a]["validator"]) <= {CG}
    assert gap_real.certificate(types, o["loaded"], row)["supported"] in (True, False)


def test_optimum_of_one_row_is_the_module_plus_what_the_t_boxes_add():
    """With boxes to spare, the proven optimum of one row equals the ceiling worked out
    from the geometry: 4,226.25 liters from the 25 cm module plus 8.4 liters per T box."""
    types, row = gap.box_types(), gap_real.row()
    geo = gap_flights.geometry(CATALOG)
    module = 100.0 * geo["g"] * sum(b["module"] * b["layers"] for b in geo["bands"]) / 1e3
    assert module == pytest.approx(4226.25)
    for t_boxes in (0, 2):
        demand = {"F": 40, "H": 80, "Q": 60}
        if t_boxes:
            demand["T"] = t_boxes
        o = gap_real.position_model(types, demand, row, "highs", 120)
        assert o["status"] == "Optimal"
        assert o["liters"] == pytest.approx(module + 8.4 * t_boxes, abs=1e-3)
        assert o["liters"] == pytest.approx(100.0 * geo["g"] * (sum(b["module"] * b["layers"] for b in geo["bands"]) + gap_flights.spread_t(geo, 1, t_boxes)) / 1e3, abs=1e-3)


def test_ceiling_of_a_flight_is_never_below_what_was_loaded():
    if not gap_flights.DEMAND20.exists() or not gap_flights.SUMMARY20.exists():
        pytest.skip("the runs of the 20 flights are not here")
    out = gap_flights.bound()
    every = {**out["flights"], **out["left_out"]}          # the 20 candidate flights; the rule of minimum load leaves F20 out of the summaries
    assert len(every) == 20 and list(out["left_out"]) == ["F20"]
    for f, d in every.items():
        assert d["above_ceiling"] == [], f
        assert d["module_share"] <= d["ceiling_share"] <= 1.0
