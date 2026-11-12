"""Figure for Delivery 3: share of the main deck chargeable weight target loaded by the
stage one heuristic, by blueberry share and build mode, against the real flights.

Reads the summary written by ``python -m uld_planner scenarios`` and saves the PNG next
to this file, in English (for the Delivery 3 draft) and in Spanish (for the summary). Run from the capstone folder with the uld_planner environment:

    uld_planner/.venv/bin/python deliverables/D3_analysis/figures/make_fig_share_of_target.py
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
SUMMARY = HERE.parents[2] / "uld_planner" / "outputs" / "scenarios" / "summary_size.json"

SURFACE, INK, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e3e2dd"
NEUTRAL, SEGREGATED, CORE = "#8a8983", "#2a78d6", "#eb6834"

TEXT = {
    "en": {"file": "fig_share_of_target.png", "median": "real flights, median", "best": "real flights, best",
           "groups": ["Flowers only", "10% blueberries", "20% blueberries", "30% blueberries"],
           "y": "Share of the main deck chargeable weight target",
           "legend": ["Flowers only", "Blueberry pallets segregated", "Blueberry pallets as a core, flowers around"]},
    "es": {"file": "fig_share_of_target_es.png", "median": "mediana real", "best": "mejor vuelo real",
           "groups": ["Solo flor", "10% arándano", "20% arándano", "30% arándano"],
           "y": "% de la meta de peso facturable de cubierta principal",
           "legend": ["Solo flor", "Arándano segregado", "Arándano en núcleo, flor alrededor"]},
}

rows = {r["scenario"]: r for r in json.loads(SUMMARY.read_text())}
share = lambda s: 100 * rows[s]["chw_vs_target"]
median, best = 100 * rows["E00_FLOR"]["real_median_fill"], 100 * rows["E00_FLOR"]["real_best_fill"]

for T in TEXT.values():
    fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=200)
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    w = 0.34
    bars = [(0, share("E00_FLOR"), NEUTRAL)]
    for i, pct in enumerate((10, 20, 30), start=1):
        bars.append((i - w / 2 - 0.01, share(f"E{pct}_SEG"), SEGREGATED))
        bars.append((i + w / 2 + 0.01, share(f"E{pct}_NUC"), CORE))
    for x, v, color in bars:
        ax.bar(x, v, width=w, color=color, zorder=3)
        # The surface colored box keeps a reference line from running through the value.
        ax.text(x, v + 1.8, f"{v:.0f}%", ha="center", va="bottom", fontsize=8.5, color=INK, zorder=4,
                bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1.2))

    # Real flights: reference lines, labeled at the right edge.
    for v, label in ((median, T["median"]), (best, T["best"])):
        ax.axhline(v, color=MUTED, lw=1, ls=(0, (4, 3)), zorder=2)
        ax.text(3.62, v, f"{label} {v:.0f}%", ha="left", va="center", fontsize=8, color=MUTED)

    ax.set_xticks(range(4), T["groups"], fontsize=9, color=INK)
    ax.set_xlim(-0.5, 3.55)
    ax.set_ylim(0, 112)
    ax.set_yticks(range(0, 101, 20), [f"{v}%" for v in range(0, 101, 20)], fontsize=8.5, color=MUTED)
    ax.set_ylabel(T["y"], fontsize=9, color=MUTED)
    ax.grid(axis="y", color=GRID, lw=0.8, zorder=0)
    ax.tick_params(length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (NEUTRAL, SEGREGATED, CORE)]
    ax.legend(handles, T["legend"],
              loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=3, frameon=False, fontsize=8.5, labelcolor=INK,
              handlelength=1.0, handleheight=1.0, columnspacing=1.4)
    fig.subplots_adjust(left=0.1, right=0.78, top=0.88, bottom=0.1)
    out = HERE / T["file"]
    fig.savefig(out, facecolor=SURFACE)
    print(out)
    plt.close(fig)
