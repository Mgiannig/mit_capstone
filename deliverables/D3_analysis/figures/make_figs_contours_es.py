"""Vistas de un pallet por modo de armado, con rótulos en español (para el video al sponsor).
Correr desde uld_planner/:  PYTHONPATH=src:scripts python ../deliverables/D3_analysis/figures/make_figs_contours_es.py
"""
from dataclasses import replace
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import openpyxl  # noqa: E402

import d3_scenario_5pct as s5  # noqa: E402
from uld_planner.data.scenarios import SCENARIO_FILE, load_scenarios  # noqa: E402
from uld_planner.models import BLUEBERRY  # noqa: E402
from uld_planner.scenarios import run_scenario  # noqa: E402
from uld_planner.viz import plot_top_view, plot_uld_3d, _colors  # noqa: E402

HERE = Path(__file__).resolve().parent
NAMES = {"F": "Caja full", "H": "Caja media", "Q": "Caja cuarto", "T": "Caja tercio", "O": "Caja octavo"}
wb = openpyxl.load_workbook(SCENARIO_FILE, data_only=True)
base = load_scenarios()
cases = {"flowers_only": base["E00_FLOR"], "exclusive": s5.scenario(0.05, "SEG", base["E10_SEG"], wb)[0], "mixed": s5.scenario(0.05, "NUC", base["E10_NUC"], wb)[0]}
for key, sc in cases.items():
    plan, _ = run_scenario(sc)
    plan.box_types = {t: replace(b, name=NAMES.get(t, "Tarima de arándano" if b.product == BLUEBERRY else b.name)) for t, b in plan.box_types.items()}
    load = next(u for u in plan.ulds if u.placements)
    colors = _colors(plan, [load])
    for view, fn, size in (("3d", plot_uld_3d, (7.2, 5.6)), ("top", plot_top_view, (7.2, 5.0))):
        fig = plt.figure(figsize=size)
        ax = fig.add_subplot(1, 1, 1, projection="3d") if view == "3d" else fig.add_subplot(1, 1, 1)
        fn(load, plan, colors, ax)
        ax.set_title("")
        ax.set_xlabel("largo (cm)"); ax.set_ylabel("ancho (cm)")
        if view == "3d":
            ax.set_zlabel("alto (cm)")
        fig.tight_layout()
        out = HERE / f"fig_contour_{key}_{view}_es.png"
        fig.savefig(out, dpi=200, facecolor="white")
        plt.close(fig)
        print(out.name, load.count_by_type())
