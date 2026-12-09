"""The analyses of research/batches/run.py on the 20 flights (research/batches/extend20.py)
and the blueberry pallets by trucks on the 20 flights
(research/blueberries/real_flights_trucks_together_20.py), with the base heuristic, which
takes a fraction of a second.

F11 is calibration flight C4. Its trucks in the four truck sizes, a run with two trucks
per site and a run in blocks of two trucks have to come out as the runs stored for C4.
The search for the largest number of pallets has to give, for C4, the number of the full
grid of ``real_flights_trucks_together.py``.

Skipped when the inputs of the 20 flights or the stored runs are not there.
"""

import importlib.util
import json
import sys
from pathlib import Path

import pytest

PKG = Path(__file__).resolve().parents[1]
BATCHES = PKG / "research" / "batches"
BERRIES = PKG / "research" / "blueberries"
NEEDED = [PKG / "calibration" / "vuelos.csv", PKG / "calibration" / "cajas_por_guia.csv", PKG / "calibration" / "escenarios.json",
          BERRIES / "demanda_20_vuelos.csv", BERRIES / "vuelos_20.json", BATCHES / "resultados_final.json", PKG.parent / "data" / "flight_list.xlsx"]
pytestmark = pytest.mark.skipif(not all(p.exists() for p in NEEDED), reason="inputs of the 20 flights not found")
SAME = ["boxes", "loaded", "contours", "cg_outside", "extra_offered", "extra_loaded"]


def _load(monkeypatch, name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, name, module)
    spec.loader.exec_module(module)
    return module


def test_f11_runs_as_c4_with_two_trucks_per_site_with_capped_trucks_and_in_blocks(monkeypatch):
    stored = [BATCHES / "resultados_trucks.json", BATCHES / "resultados_blocks.json"]
    if not all(p.exists() for p in stored):
        pytest.skip("stored runs of the four calibration flights not found")
    monkeypatch.syspath_prepend(str(BATCHES))
    monkeypatch.delitem(sys.modules, "final20", raising=False)
    ext = _load(monkeypatch, "extend20_under_test", BATCHES / "extend20.py")
    bt, tk = ext.bt, ext.f20run.tk
    # trucks.py is shared with the other tests: put its scenarios back when the test ends.
    monkeypatch.setattr(tk, "scenarios", tk.scenarios)
    calibration = {sc: [{k.replace("C4_", "F11_"): n for k, n in b["boxes"].items()} for b in bt.batches("C4", sc)] for sc in ext.SCENARIOS}
    ext.f20run.use_20_flights(["F11"])
    ext.build_trucks(["F11"])
    for sc in ext.SCENARIOS:
        assert [b["boxes"] for b in ext._TRUCKS[("F11", sc)]] == calibration[sc], sc
    assert [len(ext._TRUCKS[("F11", sc)]) for sc in ext.SCENARIOS] == [11, 21, 17, 24]

    trucks = json.loads(stored[0].read_text(encoding="utf8"))
    for sc in ("two", "cap250"):
        r = ext.one(("F11", "trucks", sc, None, 0, "v0"))
        assert all(r[k] == trucks[f"C4|{sc}|0"]["v0"][k] for k in SAME), sc
        assert r["loaded"] == r["boxes"] and r["trucks"] == len(calibration[sc])
    blocks = json.loads(stored[1].read_text(encoding="utf8"))
    r = ext.one(("F11", "blocks", "one", 2, 0, "v0"))
    assert all(r[k] == blocks["C4|one|k2|0"]["v0"][k] for k in SAME)
    assert r["trucks"] == blocks["C4|one|k2|0"]["blocks"] == 6

    # 2,880 runs on the 16 flights that are not calibration flights, none of them twice.
    new = [f"F{i:02d}" for i in range(1, 21) if i not in (1, 2, 9, 11)]
    tasks = ext.tasks(new)
    assert len(tasks) == len(set(tasks)) == 2880
    assert sum(1 for t in tasks if t[5] == "v2m") == 160 and {t[2] for t in tasks if t[5] == "v2m"} == {"two"}


def test_the_search_for_the_largest_number_of_pallets_gives_the_full_grid_of_c4(monkeypatch):
    stored = [BERRIES / "resultados_camiones_juntos_v0.csv", BERRIES / "resultados_20_vuelos.json", BERRIES / "resultados_vuelos.json"]
    if not all(p.exists() for p in stored):
        pytest.skip("stored blueberry runs not found")
    monkeypatch.syspath_prepend(str(BERRIES))
    monkeypatch.syspath_prepend(str(BATCHES))
    for name in ("final20", "real_flights_trucks_together", "real_flights"):
        monkeypatch.delitem(sys.modules, name, raising=False)
    m = _load(monkeypatch, "trucks_together_20_under_test", BERRIES / "real_flights_trucks_together_20.py")
    monkeypatch.setattr(m.bt.tk, "scenarios", m.bt.tk.scenarios)
    monkeypatch.setattr(m.bt, "DEMAND", m.bt.DEMAND)
    grid = m.tt.grid_max()                      # C4, from the full grid
    sc = m.setup()
    assert sc["F11"]["calibration_id"] == "C4" and m.trucks("F11") == 11
    top = m.full_information_max()
    assert top["F11"] == 16 and top["F01"] == 5
    for seed, position in ((0, 0), (0, 5), (0, 11), (7, 3), (7, 11)):
        r = m.case_v0(("F11", seed, position, top["F11"] + 1))
        assert r["best"] == grid.get(("C4", seed, position), 0), (seed, position)
        assert r["best"] <= m.rf.CORE_MAX * r["empty_at_arrival"]
        assert r["tried"][0] == [1, r["tried"][0][1]] and all(not ok for n, ok in r["tried"] if n > r["best"])
    # Two cases per arrival order: the blueberry truck last, and the position drawn for the order.
    both = [m.positions("F11", seed, "both") for seed in range(m.ORDERS)]
    assert all(11 in p and 1 <= len(p) <= 2 and all(0 <= q <= 11 for q in p) for p in both)
    assert m.positions("F11", 0, "all") == list(range(12)) and m.positions("F11", 0, "last") == [11]
