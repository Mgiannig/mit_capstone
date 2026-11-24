"""Summary figure of the report: volume loaded in R2, by step (reads results/*.json)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = Path(__file__).resolve().parent / "results"
F = ["C1", "C2", "C3", "C4"]
SURF, INK, QUIET, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
STEPS = [("Lo que voló", "#8a8983"), ("Versión 0, regla del D3 (grandes por volumen)", "#86b6ef"), ("Versión 0, más largas primero", "#3987e5"),
         ("Versión 1, grandes por área de base", "#1c5cab"), ("Versión 1 con búsqueda sobre órdenes (600 pasos)", "#0d366b")]


def L(engine, f, tag=""):
    return json.loads((R / f"{engine}_{f}_R2{tag}.json").read_text())


def main():
    rows = []
    for f in F:
        v0, v1 = L("v0", f), L("v1", f)
        d3 = v0["fixed"]["G_VOL"]
        rows.append((f, [v1["real_volume_share"], d3["volume_share"], v0["fixed"]["G_LWH"]["volume_share"], v1["fixed"]["G_AREA"]["volume_share"],
                         L("v1", f, "_ils600")["search"]["volume_share"]], d3["real_loaded_share"] > 1 - 1e-9))
    gains = [100 * (v[4] - v[0]) for _, v, _ in rows]
    fig, ax = plt.subplots(figsize=(11, 4.6), facecolor=SURF)
    ax.set_facecolor(SURF)
    for i, (f, v, ok) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.plot([100 * min(v), 100 * max(v)], [y, y], color=GRID, lw=2, zorder=1, solid_capstyle="round")
        for k, (name, c) in enumerate(STEPS):
            hollow = k == 1 and not ok
            ax.scatter(100 * v[k], y, s=120, color=SURF if hollow else c, edgecolor=c if hollow else SURF, linewidth=2, zorder=3 + k)
        ax.text(100 * v[4] + 0.35, y, f"{100 * v[4]:.1f}%".replace(".", ","), va="center", ha="left", fontsize=10, color=INK)
        lo = min(range(5), key=lambda k: v[k])
        ax.text(100 * v[0], y + 0.27, f"{100 * v[0]:.1f}%".replace(".", ","), va="bottom", ha="center", fontsize=9, color=QUIET)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f"Vuelo {f}" for f, _, _ in rows][::-1], fontsize=10, color=INK)
    ax.set_ylim(-0.6, len(rows) - 0.35)
    ax.set_xlim(76, 92.5)
    ax.set_xticks(range(76, 93, 2))
    ax.set_xticklabels([f"{t}%" for t in range(76, 93, 2)], fontsize=9, color=QUIET)
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    ax.set_xlabel("Volumen cargado sobre el volumen de las 22 PAG (escala recortada: empieza en 76%)", fontsize=9, color=QUIET)
    fig.suptitle(f"Con todas las cajas disponibles, el orden y el motor suman de {min(gains):.1f} a {max(gains):.1f} puntos sobre lo que voló".replace(".", ","),
                 x=0.012, ha="left", fontsize=12.5, color=INK, y=0.985)
    fig.text(0.012, 0.9, "Escenario R2 (lo que voló más flor extra de la misma mezcla), cajas reales. Círculo vacío: esa regla no carga todo lo que voló.", fontsize=9, color=QUIET, ha="left")
    handles = [plt.Line2D([], [], marker="o", ls="", markersize=9, color=c) for _, c in STEPS]
    fig.legend(handles, [n for n, _ in STEPS], loc="lower left", bbox_to_anchor=(0.012, 0.0), ncol=3, fontsize=8.5, frameon=False, labelcolor=INK, columnspacing=1.4, handletextpad=0.3)
    fig.tight_layout(rect=(0, 0.11, 1, 0.89))
    fig.savefig(R / "fig_resumen_R2.png", dpi=140)
    print([(f, [round(100 * x, 2) for x in v], ok) for f, v, ok in rows], [round(g, 2) for g in gains])


if __name__ == "__main__":
    main()
