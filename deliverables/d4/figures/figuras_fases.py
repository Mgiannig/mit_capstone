"""Figures 5.1, 5.2 and 5.3 of the D4 manuscript with the names of 12-Dec-2026:
one heuristic with two phases ("construction phase only" and "both phases").

It draws the same figures as ``uld_planner/research/batches/final20_figure.py`` and
``uld_planner/research/gap/gap_real_report.py`` from the same stored results; only the
texts change. Those two scripts and their figures are not modified. Nothing is recomputed.

Usage (from the project folder):
    python deliverables/d4/figures/figuras_fases.py
Writes fig_5_1_volume_used.png, fig_5_2_gap_row.png and fig_5_3_ceiling.png next to this file.
"""
from __future__ import annotations

import json
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[2] / "uld_planner" / "research"
sys.path.insert(0, str(RESEARCH / "batches"))
sys.path.insert(0, str(RESEARCH / "gap"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import final20_figure as f20  # noqa: E402
import gap_real_report as gr  # noqa: E402

CONSTRUCTION, BOTH = "Construction phase only", "Both phases"


def figure_5_1() -> None:
    d = json.loads((RESEARCH / "batches" / "resumen_final_20.json").read_text(encoding="utf8"))
    f20.TEXT["en"].update({
        "subtitle": "The {m} flights of the comparison. With the heuristic: what flew plus the extra boxes that fit,\n"
                    "mean of {n} truck arrival orders. Capacity under the assumptions of the model; not savings.",
        "real": "Real flight", "v0": "Heuristic, construction phase only", "v2": "Heuristic, both phases",
        "note": "* Flight flagged: k_vol or k_weight outside 0.90 to 1.10."})
    f20.draw(d, "en", HERE / "fig_5_1_volume_used.png")


def figure_5_2(ds: list) -> None:
    BLUE, ORANGE, INK, MUTED, GRID = gr.BLUE, gr.ORANGE, gr.INK, gr.MUTED, gr.GRID
    t = {"x": "Boxes in the sample", "y": "Gap to the optimum (%)", "v0": CONSTRUCTION, "v2": BOTH,
         "title": "Gap to the optimum on one row of the real contour",
         "sub": "Line: mean of 30 samples. Dots: each sample. With 10 to 60 boxes everything fits and the gap is zero."}
    sizes = [n for n in sorted({d["n"] for d in ds}) if n >= 60]
    fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=200)
    rng = np.random.default_rng(0)
    for a, color, dx in (("v0", BLUE, -0.12), ("v2", ORANGE, 0.12)):
        means = []
        for i, n in enumerate(sizes):
            g = [gr.gap(d, a) for d in ds if d["n"] == n]
            ax.scatter(i + dx + rng.uniform(-0.07, 0.07, len(g)), g, s=9, color=color, alpha=0.28, linewidths=0, zorder=2)
            means.append(st.mean(g))
        ax.plot([i + dx for i in range(len(sizes))], means, color=color, lw=2, marker="o", ms=5.5, mec="white", mew=1.2, zorder=3)
        ax.annotate(f"{t[a]}", (len(sizes) - 1 + dx, means[-1]), xytext=(10, 6 if a == "v0" else -3), textcoords="offset points", color=INK, fontsize=9.5, va="center")
        ax.scatter([len(sizes) - 1 + dx + 0.33], [means[-1] + (0.42 if a == "v0" else -0.2)], s=0)
    ax.set_xticks(range(len(sizes)), [str(n) for n in sizes])
    ax.set_xlim(-0.5, len(sizes) + 1.45)
    ax.set_ylim(-0.3, None)
    ax.set_xlabel(t["x"]); ax.set_ylabel(t["y"])
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.suptitle(t["title"], x=0.01, ha="left", fontsize=12, color=INK, fontweight="bold")
    ax.set_title(t["sub"], loc="left", fontsize=8.5, color=MUTED, pad=8)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(HERE / "fig_5_2_gap_row.png")
    plt.close(fig)


def figure_5_3(flights: dict) -> None:
    BLUE, ORANGE, INK, MUTED, GRID = gr.BLUE, gr.ORANGE, gr.INK, gr.MUTED, gr.GRID
    t = {"fy": "Volume used in the 22 positions (%)", "fx": "Flight (fullest to emptiest)", "ceil": "Ceiling: no row arrangement loads more",
         "v0": CONSTRUCTION, "v2m": BOTH, "ft": "Volume used by trucks and ceiling of each flight", "fs": "Mean of 30 arrival orders, with the extra boxes."}
    fl = flights["flights"]
    names = list(fl)
    fig, ax = plt.subplots(figsize=(7.6, 4.3), dpi=200)
    x = np.arange(len(names))
    ceil = [100 * fl[f]["ceiling_share"] for f in names]
    ax.hlines(ceil, x - 0.36, x + 0.36, color=INK, lw=2, zorder=3, label=t["ceil"])
    ax.scatter(x - 0.13, [100 * fl[f]["runs"]["base_trucks_mean"] for f in names], s=34, color=BLUE, edgecolor="white", linewidths=1, zorder=4, label=t["v0"])
    ax.scatter(x + 0.13, [100 * fl[f]["runs"]["improvement_manifest_trucks_mean"] for f in names], s=34, color=ORANGE, edgecolor="white", linewidths=1, marker="D", zorder=4, label=t["v2m"])
    ax.set_xticks(x, names, rotation=90, fontsize=8)
    ax.set_ylim(88.5, 96.2)
    ax.set_xlabel(t["fx"]); ax.set_ylabel(t["fy"])
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.legend(loc="upper left", frameon=False, fontsize=8.5, ncol=1, labelcolor=INK)
    fig.suptitle(t["ft"], x=0.01, ha="left", fontsize=12, color=INK, fontweight="bold")
    ax.set_title(t["fs"], loc="left", fontsize=8.5, color=MUTED, pad=8)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(HERE / "fig_5_3_ceiling.png")
    plt.close(fig)


def main() -> int:
    plt.rcParams.update({"font.family": "DejaVu Sans"})
    figure_5_1()
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": gr.MUTED, "axes.labelcolor": gr.INK, "xtick.color": gr.MUTED, "ytick.color": gr.MUTED})
    figure_5_2(gr.rows())
    figure_5_3(json.loads((RESEARCH / "gap" / "cota_vuelos.json").read_text(encoding="utf8")))
    for name in ("fig_5_1_volume_used.png", "fig_5_2_gap_row.png", "fig_5_3_ceiling.png"):
        print("written", name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
