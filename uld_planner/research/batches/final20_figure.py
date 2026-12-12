"""Figure of the comparison of the final deliverable on the 20 flights: volume used in the
22 positions by the real flight, by the base heuristic and by the heuristic with improvement and manifest.

Reads ``resumen_final_20.json`` (written by ``final20_report.py``) and writes
``figura_final_20_es.png`` and ``figura_final_20_en.png``. The numbers are those of
table N2 of ``tablas_final_20_es.md``.

Usage (from uld_planner/):
    python research/batches/final20_figure.py [summary.json]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
INK, INK2, GRID, AXIS, CONTEXT = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#9c9c9c"
DODGE = 0.17
V0, V2 = "#257de0", "#f47230"          # two categorical hues, checked for color blindness; the shape repeats the identity

TEXT = {
    "es": {"title": "Volumen usado en las 22 posiciones de la cubierta principal",
           "subtitle": "Los {m} vuelos de la comparación. Con el heurístico: lo que voló más las cajas extra que entran,\nmedia de {n} órdenes de llegada por camiones. Resultados preliminares; no son ahorros.",
           "real": "Vuelo real (sin heurístico)", "v0": "Heurístico base", "v2": "Heurístico con mejora y manifiesto",
           "x": "Volumen de las cajas sobre el volumen de las 22 posiciones", "note": "* Fuera del criterio 1 de la calibración del D3 (k_vol o k_weight fuera de 0,90 a 1,10).",
           "out": "{codes} no entra: voló con menos del {share} del objetivo de CHW del avión (regla de carga mínima).",
           "dec": ","},
    "en": {"title": "Volume used in the 22 main deck positions",
           "subtitle": "The {m} flights of the comparison. With the heuristic: what flew plus the extra boxes that fit,\nmean of {n} truck arrival orders. Preliminary results; not savings.",
           "real": "Real flight (no heuristic)", "v0": "Base heuristic", "v2": "Heuristic with improvement and manifest",
           "x": "Volume of the boxes over the volume of the 22 positions", "note": "* Outside criterion 1 of the calibration of Delivery 3 (k_vol or k_weight outside 0.90 to 1.10).",
           "out": "{codes} is left out: it flew with less than {share} of the chargeable weight target of the aircraft (rule of minimum load).",
           "dec": "."},
}


def draw(d: dict, lang: str, out: Path) -> None:
    t = TEXT[lang]
    flights = list(d["flights"].values())
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
    fig, ax = plt.subplots(figsize=(7.4, 7.6), dpi=200)
    fig.patch.set_facecolor("white")
    y = list(range(len(flights)))[::-1]
    for yi, f in zip(y, flights):
        real = 100 * f["real_volume"]
        v0 = 100 * f["trucks_summary"]["v0"]["volume"]["mean"]
        v2 = 100 * f["trucks_summary"]["v2m"]["volume"]["mean"]
        ax.plot([real, max(v0, v2)], [yi, yi], color=AXIS, lw=1.2, zorder=1, solid_capstyle="round")
        ax.scatter([real], [yi], s=42, facecolor="white", edgecolor=CONTEXT, linewidth=1.6, zorder=3)
        # The two heuristics are one or two points apart: base heuristic a little above the line and heuristic with improvement a little below, so both show.
        ax.scatter([v0], [yi + DODGE], s=46, facecolor=V0, edgecolor="white", linewidth=1.0, zorder=4)
        ax.scatter([v2], [yi - DODGE], s=42, marker="D", facecolor=V2, edgecolor="white", linewidth=1.0, zorder=5)
    ax.set_yticks(y)
    ax.set_yticklabels([f["id"] + (f" ({f['calibration_id']})" if f["calibration_id"] else "") + ("" if f["criterion1"] else " *") for f in flights], color=INK)
    lo = 10 * int((100 * min(f["real_volume"] for f in flights) - 5) // 10)
    ax.set_xlim(lo, 100)
    ax.set_xticks(range(lo, 101, 10))
    ax.set_xticklabels([f"{v}%" for v in range(lo, 101, 10)], color=INK2)
    ax.set_ylim(-0.8, len(flights) - 0.2)
    ax.set_xlabel(t["x"], color=INK2, labelpad=8)
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)
    ax.tick_params(axis="both", length=0)
    handles = [Line2D([], [], marker="o", ls="", markersize=6.5, markerfacecolor="white", markeredgecolor=CONTEXT, markeredgewidth=1.6, label=t["real"]),
               Line2D([], [], marker="o", ls="", markersize=7.5, markerfacecolor=V0, markeredgecolor="white", label=t["v0"]),
               Line2D([], [], marker="D", ls="", markersize=6.5, markerfacecolor=V2, markeredgecolor="white", label=t["v2"])]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.085, 0.905), ncol=3, frameon=False, labelcolor=INK, handletextpad=0.3, columnspacing=1.6, fontsize=9)
    fig.text(0.1, 0.975, t["title"], fontsize=12.5, fontweight="bold", color=INK, va="top")
    fig.text(0.1, 0.947, t["subtitle"].format(n=d["orders"], m=len(flights)), fontsize=8.6, color=INK2, va="top", linespacing=1.35)
    left_out = d.get("rule", {}).get("left_out", [])
    note = t["note"] + ("\n" + t["out"].format(codes=", ".join(left_out), share=f"{d['rule']['min_share']:.0%}") if left_out else "")
    fig.text(0.1, 0.012, note, fontsize=8, color=INK2, va="bottom", linespacing=1.35)
    fig.subplots_adjust(left=0.135, right=0.965, top=0.865, bottom=0.12 if left_out else 0.1)
    fig.savefig(out, facecolor="white")
    plt.close(fig)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    src = Path(argv[0]) if argv else HERE / "resumen_final_20.json"
    d = json.loads(src.read_text(encoding="utf8"))
    tag = "" if d["orders"] == 30 else f"_parcial_{d['orders']}"
    for lang in ("es", "en"):
        out = HERE / f"figura_final_20_{lang}{tag}.png"
        draw(d, lang, out)
        print("written", out.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
