"""Truck batches of the calibration flights (``scripts/trucks.py``).

Skipped when the inputs are not there (``calibration/`` and ``data/flight_list.xlsx``).
"""

import math
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import trucks as tk  # noqa: E402

pytestmark = pytest.mark.skipif(not (tk.CACHE.exists() and tk.SCENARIOS.exists() and tk.FLIGHT_LIST.exists()),
                                reason="calibration inputs or flight_list.xlsx not found")
FLIGHTS = ["C1", "C2", "C3", "C4"]


def _total(batches):
    return {t: sum(b["boxes"].get(t, 0) for b in batches) for t in tk.TYPES}


@pytest.mark.parametrize("cid", FLIGHTS)
def test_sites_add_up_to_the_flight_and_to_the_22_positions(cid):
    s = tk.scenarios()[cid]
    full, share = tk.site_boxes(cid), tk.site_boxes_22(cid)
    assert {t: sum(b[t] for b in full.values()) for t in tk.TYPES} == {t: int(s["boxes"][t]) for t in tk.TYPES}
    assert {t: sum(b[t] for b in share.values()) for t in tk.TYPES} == {t: int(s["boxes_22"][t]) for t in tk.TYPES}
    for site, b in share.items():
        for t in tk.TYPES:   # largest remainder: never a whole box away from the exact share
            exact = full[site][t] * s["boxes_22"][t] / s["boxes"][t] if s["boxes"][t] else 0.0
            assert abs(b[t] - exact) < 1.0


@pytest.mark.parametrize("cid", FLIGHTS)
@pytest.mark.parametrize("kw", [{"per_site": 1}, {"per_site": 2}, {"cap": 500}, {"cap": 250}])
def test_trucks_add_up_whatever_the_split(cid, kw):
    s = tk.scenarios()[cid]
    assert _total(tk.trucks(cid, **kw)) == {t: int(s["boxes_22"][t]) for t in tk.TYPES}


@pytest.mark.parametrize("cid", FLIGHTS)
def test_one_truck_per_site(cid):
    tr = tk.trucks(cid)
    assert [b["site"] for b in tr] == list(tk.site_boxes_22(cid))
    assert all(b["of"] == 1 for b in tr)


@pytest.mark.parametrize("cid", FLIGHTS)
def test_two_trucks_per_site_carry_the_same_mix(cid):
    by_site = {}
    for b in tk.trucks(cid, per_site=2):
        by_site.setdefault(b["site"], []).append(b["boxes"])
    for site, parts in by_site.items():
        total = sum(sum(p.values()) for p in parts)
        assert len(parts) == min(2, total)
        sizes = [sum(p.values()) for p in parts]
        assert max(sizes) - min(sizes) <= 1
        for t in tk.TYPES:
            assert max(p.get(t, 0) for p in parts) - min(p.get(t, 0) for p in parts) <= 1


@pytest.mark.parametrize("cid", FLIGHTS)
@pytest.mark.parametrize("cap", [250, 500])
def test_no_truck_above_the_cap(cid, cap):
    share = tk.site_boxes_22(cid)
    count = {}
    for b in tk.trucks(cid, cap=cap):
        assert sum(b["boxes"].values()) <= cap
        count[b["site"]] = count.get(b["site"], 0) + 1
    for site, b in share.items():
        assert count[site] == math.ceil(sum(b.values()) / cap)


def test_nothing_is_random():
    assert tk.trucks("C3", per_site=2) == tk.trucks("C3", per_site=2)
