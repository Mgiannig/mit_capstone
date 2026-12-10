"""Gap test of Section 3.6 (research/gap/gap.py): the two exact models agree on a small
sample, and no heuristic loads more than the optimum or leaves the contour."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
for sub in ("gap", "batches"):
    sys.path.insert(0, str(ROOT / "research" / sub))

gap = pytest.importorskip("gap")
CG = "center of gravity outside the tolerance"


def _instance(n, seed):
    types = gap.box_types()
    demand = gap.sample(n, seed)
    return types, demand, gap.container(types, demand)


def test_position_model_and_big_m_model_find_the_same_optimum():
    types, demand, uld = _instance(10, 0)
    a = gap.exact_grid(types, demand, uld, "highs", 60, False)
    b = gap.exact(types, demand, uld, "highs", 150)
    assert a["status"] == "Optimal" and b["status"] == "Optimal"
    assert a["liters"] == pytest.approx(b["liters"], abs=1e-6)
    assert a["validator"] == [] and b["validator"] == []


@pytest.mark.parametrize("n, seed", [(15, 0), (50, 0)])
def test_heuristics_stay_within_the_optimum_and_inside_the_contour(n, seed):
    types, demand, uld = _instance(n, seed)
    h = gap.heuristics(types, demand, uld)
    free = gap.exact_grid(types, demand, uld, "highs", 60, False)
    held = gap.exact_grid(types, demand, uld, "highs", 60, True)
    assert free["status"] == "Optimal" and free["validator"] == [] and held["validator"] == []
    assert held["liters"] <= free["liters"] + 1e-6 <= uld.usable_volume() / 1e3 + 1e-6
    for a in ("v0", "v2"):
        assert h[a]["liters"] <= free["liters"] + 1e-6
        assert set(h[a]["validator"]) <= {CG}
