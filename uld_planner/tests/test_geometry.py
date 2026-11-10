import pytest

from uld_planner.config import uld_from_spec
from uld_planner.models import BoxType, PackingRules, Placement, ULDLoad, ULDType
from uld_planner.packing.validate import validate_uld

# Contour checks only: no support or center of gravity rule.
SHAPE_ONLY = PackingRules(min_support=0, enforce_cg=False)


def _load(u, *boxes):
    """One contour holding boxes given as (x, y, z, dx, dy, dz)."""
    ps = [Placement("b", x, y, z, dx, dy, dz, 1.0, "flower", i, i) for i, (x, y, z, dx, dy, dz) in enumerate(boxes)]
    return ULDLoad("U", u, ps)


def test_chamfered_contour_volume_matches_formula():
    spec = {"code": "T", "base_length": 300, "base_width": 200, "height": 200, "rim": 0,
            "chamfers": [{"side": "left", "from_z": 150, "inset": 40}, {"side": "right", "from_z": 150, "inset": 40}],
            "max_gross_kg": 1000}
    u = uld_from_spec(spec)
    expected = 300 * (200 * 200 - 2 * 0.5 * 40 * 50)
    assert u.usable_volume(step=0.5) == pytest.approx(expected, rel=2e-3)


def test_contour_rejects_box_in_chamfer_and_accepts_inside():
    spec = {"code": "T", "base_length": 300, "base_width": 200, "height": 200, "rim": 0,
            "chamfers": [{"side": "left", "from_z": 150, "inset": 40}], "max_gross_kg": 1000}
    u = uld_from_spec(spec)
    # A box touching the left wall at the top cuts the chamfer; one away from it does not.
    assert "box outside the contour" in validate_uld(_load(u, (0, 0, 180, 50, 50, 20)), SHAPE_ONLY)
    assert validate_uld(_load(u, (0, 45, 180, 50, 50, 20)), SHAPE_ONLY) == []
    assert validate_uld(_load(u, (0, 0, 0, 50, 50, 150)), SHAPE_ONLY) == []


def test_container_bevel_bottom(ulds):
    u = ulds["DPE_LD2"]
    # On the bevel side the floor is narrower than the top.
    assert "box outside the contour" in validate_uld(_load(u, (0, u.width - 20, 0, 20, 20, 20)), SHAPE_ONLY)
    assert validate_uld(_load(u, (0, u.width - 20, 140, 20, 20, 20)), SHAPE_ONLY) == []


def test_support_rule_blocks_overhang():
    u = ULDType("C", "cube", 100, 100, 100, 1000)
    rules = PackingRules(min_support=0.8, enforce_cg=False)
    # Only 25% of the big box would rest on the small one.
    assert validate_uld(_load(u, (0, 0, 0, 40, 40, 20), (0, 0, 20, 80, 80, 20)), rules) == ["1 boxes below the support threshold"]
    assert validate_uld(_load(u, (0, 0, 0, 40, 40, 20), (0, 0, 20, 40, 40, 20)), rules) == []


def test_orientations_policy():
    b = BoxType("x", 70, 50, 20, 1)
    assert len(b.orientations()) == 2
    assert len(BoxType("x", 70, 50, 20, 1, orientation="all").orientations()) == 6
    assert len(BoxType("x", 50, 50, 20, 1).orientations()) == 1
