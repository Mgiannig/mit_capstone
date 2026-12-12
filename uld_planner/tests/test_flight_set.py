"""The rule of minimum load of the final deliverable (research/batches/flight_set.py):
a flight enters the comparison with at least half of the chargeable weight target of the
aircraft. It leaves F20 out of the 20 candidate flights of Delivery 3; the summaries cover
the other 19 and keep F20 apart.

Skipped when the stored summaries are not there.
"""
import importlib.util
import json
from pathlib import Path

import pytest

PKG = Path(__file__).resolve().parents[1]
BATCHES = PKG / "research" / "batches"
SUMMARIES = [BATCHES / "resumen_final_20.json", BATCHES / "resumen_extra_20.json", BATCHES / "calibracion_20_vuelos.json",
             PKG / "research" / "blueberries" / "resumen_20.json", PKG / "research" / "blueberries" / "resumen_camiones_juntos_20.json"]


def rule():
    spec = importlib.util.spec_from_file_location("flight_set_under_test", BATCHES / "flight_set.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_rule_is_half_of_the_aircraft_target():
    fs = rule()
    assert fs.MIN_SHARE == 0.50
    assert fs.in_comparison(0.50) and fs.in_comparison(0.552) and not fs.in_comparison(0.4999) and not fs.in_comparison(0.283)
    kept, out = fs.split({"A": {"share": 0.9}, "B": {"share": 0.28}, "C": {"share": 0.55}})
    assert list(kept) == ["A", "C"] and list(out) == ["B"]


@pytest.mark.skipif(not all(p.exists() for p in SUMMARIES), reason="stored summaries of the 20 flights not found")
def test_every_summary_has_19_flights_and_keeps_f20_apart():
    for path in SUMMARIES:
        d = json.loads(path.read_text(encoding="utf8"))
        ids = [f["id"] for f in d["flights"]] if isinstance(d["flights"], list) else list(d["flights"])
        out = [f["id"] for f in d["left_out"]] if isinstance(d["left_out"], list) else list(d["left_out"])
        assert ids == [f"F{i:02d}" for i in range(1, 20)], path.name
        assert out == ["F20"] and d["rule"] == {"min_share": 0.5, "left_out": ["F20"]}, path.name
    final = json.loads(SUMMARIES[0].read_text(encoding="utf8"))
    assert final["groups"]["all"]["flights"] == 19 and final["groups"]["all"]["orders"] == 570
    assert all(f["share"] >= 0.5 for f in final["flights"].values()) and final["left_out"]["F20"]["share"] < 0.5
