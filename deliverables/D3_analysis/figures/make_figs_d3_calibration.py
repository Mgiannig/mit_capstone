"""Figures added on 13 November 2026 for the Delivery 3 draft, in English:

  fig_calibration_en.png          real flights against the heuristic (runs R2 of the calibration)
  fig_share_of_target_v2_en.png   blueberry scenarios with the 5% case and the mode names asked by the advisors
  fig_contour_*_en.png            one contour per build mode, with English labels

Run from uld_planner/ after the three commands that write the JSON files:
    PYTHONPATH=src python -m uld_planner scenarios --no-html
    PYTHONPATH=src python scripts/d3_calibration.py --out outputs/d3_calibration/calibration_size.json
    PYTHONPATH=src python scripts/d3_scenario_5pct.py --out outputs/d3_calibration/scenario_5pct.json
    PYTHONPATH=src:scripts python ../deliverables/D3_analysis/figures/make_figs_d3_calibration.py
"""

import json
from dataclasses import replace
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "uld_planner" / "outputs"
SURFACE, INK, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e3e2dd"
NEUTRAL, BLUE, ORANGE = "#8a8983", "#2a78d6", "#eb6834"
CHW_AIRCRAFT = 64707.0

# ---------------------------------------------------------------- calibration
cal = {m["run"]: m for m in json.loads((OUT / "d3_calibration" / "calibration_size.json").read_text(encoding="utf8"))}
import openpyxl  # noqa: E402

E = openpyxl.load_workbook(HERE.parents[2] / "calibracion_vuelos_reales_v1_1.xlsx", data_only=True)["Escenarios"]
flights = []
for r in range(5, 9):
    sid, real, rest = E.cell(r, 1).value, E.cell(r, 26).value, E.cell(r, 24).value
    heur = (cal[f"{sid}_R2"]["chw_md_kg"] + rest) / CHW_AIRCRAFT
    flights.append((sid, 100 * real, 100 * heur))
fig, ax = plt.subplots(figsize=(7.2, 3.3), dpi=200)
fig.patch.set_facecolor(SURFACE)
ax.set_facecolor(SURFACE)
for i, (sid, real, heur) in enumerate(flights):
    y = len(flights) - 1 - i
    ax.plot([real, heur], [y, y], color=NEUTRAL, lw=2.5, zorder=2, solid_capstyle="round")
    ax.scatter([real], [y], s=60, color=NEUTRAL, zorder=3)
    ax.scatter([heur], [y], s=75, color=BLUE, zorder=3)
    ax.text(real, y + 0.22, f"{real:.1f}%", ha="center", va="bottom", fontsize=8.5, color=MUTED)
    ax.text(heur, y + 0.22, f"{heur:.1f}%", ha="center", va="bottom", fontsize=8.5, color=INK, fontweight="bold")
    ax.text((real + heur) / 2, y - 0.2, f"+{heur - real:.1f} points", ha="center", va="top", fontsize=8.5, color=BLUE)
ax.axvline(100, color=MUTED, lw=1, zorder=1)
ax.text(100.3, len(flights) - 0.45, "target", ha="left", va="center", fontsize=8, color=MUTED)
ax.set_yticks(range(len(flights)), [f"Flight {s}" for s, _, _ in reversed(flights)], fontsize=9, color=INK)
ax.set_ylim(-0.6, len(flights) - 0.3)
ax.set_xlim(75, 102.5)
ax.set_xticks(range(75, 101, 5), [f"{v}%" for v in range(75, 101, 5)], fontsize=8.5, color=MUTED)
ax.set_xlabel("Share of the aircraft chargeable weight target", fontsize=9, color=MUTED)
ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
ax.tick_params(length=0)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color(GRID)
handles = [plt.Line2D([], [], marker="o", ls="", color=NEUTRAL, markersize=7), plt.Line2D([], [], marker="o", ls="", color=BLUE, markersize=7)]
ax.legend(handles, ["Real flight", "Heuristic, same boxes plus extra boxes of the same mix"], loc="upper center",
          bbox_to_anchor=(0.45, 1.16), ncol=2, frameon=False, fontsize=8.5, labelcolor=INK, handletextpad=0.3, columnspacing=1.6)
fig.subplots_adjust(left=0.12, right=0.97, top=0.88, bottom=0.16)
fig.savefig(HERE / "fig_calibration_en.png", facecolor=SURFACE)
plt.close(fig)
print(HERE / "fig_calibration_en.png", flights)

# ---------------------------------------------------------------- scenarios with 5%
rows = {r["scenario"]: r for r in json.loads((OUT / "scenarios" / "summary_size.json").read_text(encoding="utf8"))}
for r in json.loads((OUT / "d3_calibration" / "scenario_5pct.json").read_text(encoding="utf8"))["rows"]:
    if r["payload_kg"] == 52480 and r["label"] in ("E05_SEG", "E05_NUC"):
        rows[r["label"]] = r
share = lambda s: 100 * rows[s]["chw_vs_target"]
fig, ax = plt.subplots(figsize=(7.2, 3.9), dpi=200)
fig.patch.set_facecolor(SURFACE)
ax.set_facecolor(SURFACE)
w = 0.34
bars = [(0, share("E00_FLOR"), NEUTRAL)]
for i, pct in enumerate(("05", "10", "20", "30"), start=1):
    bars.append((i - w / 2 - 0.01, share(f"E{pct}_SEG"), BLUE))
    bars.append((i + w / 2 + 0.01, share(f"E{pct}_NUC"), ORANGE))
for x, v, color in bars:
    ax.bar(x, v, width=w, color=color, zorder=3)
    ax.text(x, v + 1.5, f"{v:.1f}%", ha="center", va="bottom", fontsize=8, color=INK, zorder=4)
ax.set_xticks(range(5), ["Flowers only", "5% blueberries", "10% blueberries", "20% blueberries", "30% blueberries"], fontsize=8.5, color=INK)
ax.set_xlim(-0.5, 4.5)
ax.set_ylim(0, 112)
ax.set_yticks(range(0, 101, 20), [f"{v}%" for v in range(0, 101, 20)], fontsize=8.5, color=MUTED)
ax.set_ylabel("Share of the main deck\nchargeable weight target", fontsize=9, color=MUTED)
ax.grid(axis="y", color=GRID, lw=0.8, zorder=0)
ax.tick_params(length=0)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color(GRID)
handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (NEUTRAL, BLUE, ORANGE)]
ax.legend(handles, ["Flowers only", "Exclusive contours (one product per contour)", "Mixed contours (blueberry pallets with flowers around)"],
          loc="upper center", bbox_to_anchor=(0.47, 1.17), ncol=3, frameon=False, fontsize=7.6, labelcolor=INK,
          handlelength=1.0, handleheight=1.0, columnspacing=1.0)
fig.subplots_adjust(left=0.11, right=0.98, top=0.88, bottom=0.09)
fig.savefig(HERE / "fig_share_of_target_v2_en.png", facecolor=SURFACE)
plt.close(fig)
print(HERE / "fig_share_of_target_v2_en.png", {k: round(share(k), 1) for k in rows if k[:3] in ("E00", "E05", "E10", "E20", "E30")})

# ---------------------------------------------------------------- one contour per build mode
import openpyxl as _ox  # noqa: E402,F401
import d3_scenario_5pct as s5  # noqa: E402
from uld_planner.data.scenarios import SCENARIO_FILE, load_scenarios  # noqa: E402
from uld_planner.models import BLUEBERRY  # noqa: E402
from uld_planner.scenarios import run_scenario  # noqa: E402
from uld_planner.viz import uld_figure  # noqa: E402

NAMES = {"F": "Full box", "H": "Half box", "Q": "Quarter box", "T": "Third box", "O": "Eighth box"}
wb = openpyxl.load_workbook(SCENARIO_FILE, data_only=True)
base = load_scenarios()
cases = {"flowers_only": (base["E00_FLOR"], "Flowers only contour"),
         "exclusive": (s5.scenario(0.05, "SEG", base["E10_SEG"], wb)[0], "Exclusive contour: blueberry pallets only"),
         "mixed": (s5.scenario(0.05, "NUC", base["E10_NUC"], wb)[0], "Mixed contour: two blueberry pallets and flowers around")}
for key, (sc, title) in cases.items():
    plan, _ = run_scenario(sc)
    plan.box_types = {t: replace(b, name=NAMES.get(t, "Blueberry pallet" if b.product == BLUEBERRY else b.name)) for t, b in plan.box_types.items()}
    load = next(u for u in plan.ulds if u.placements)
    fig = uld_figure(load, plan)
    n_f = sum(1 for p in load.placements if p.product != BLUEBERRY)
    n_b = len(load.placements) - n_f
    fig.axes[0].set_title(f"{title}\n{n_f} flower boxes" + (f", {n_b} blueberry pallets" if n_b else ""), fontsize=9)
    fig.axes[1].set_title("Top view: boxes per floor column", fontsize=9)
    out = HERE / f"fig_contour_{key}_en.png"
    fig.savefig(out, dpi=200, facecolor="white")
    plt.close(fig)
    print(out, load.uld_id, load.count_by_type())
