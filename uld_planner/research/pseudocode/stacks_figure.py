"""Figure of the stacking rules: one stack per column (r_0) and side-by-side stacks (r_1, r_2).

One column seen from the front (width to the right, height upwards), with one full box
(50 cm wide) and half boxes (25 cm wide), as in ``claude/auditoria-heuristicos.md``,
section 4.4. A schematic drawing: the boxes are to scale in width and height (21 cm),
nothing is computed.

Writes ``figura_pilas_en.png`` and ``figura_pilas_es.png`` next to this file.

Usage (from uld_planner/):
    python research/pseudocode/stacks_figure.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
INK, MUTED = "#1f2328", "#57606a"
FULL, HALF = "#c9d7e8", "#e7eef6"
H = 21.0     # box height, cm
TEXT = {
    "en": {"r0": "Rule $r_0$: one stack per column", "r1": "Rules $r_1$ and $r_2$: side-by-side stacks", "full": "full", "half": "half",
           "free": "free,\nnot used", "width": "width of the column (50 cm)", "height": "height"},
    "es": {"r0": "Regla $r_0$: una pila por columna", "r1": "Reglas $r_1$ y $r_2$: pilas lado a lado", "full": "full", "half": "half",
           "free": "libre,\nno se usa", "width": "ancho de la columna (50 cm)", "height": "altura"},
}


def box(ax, x, z, w, label, color):
    ax.add_patch(Rectangle((x, z), w, H, facecolor=color, edgecolor=INK, linewidth=1.2))
    ax.text(x + w / 2, z + H / 2, label, ha="center", va="center", fontsize=10, color=INK)


def panel(ax, title, side_by_side, t):
    box(ax, 0, 0, 50, t["full"], FULL)
    for level in (1, 2):
        box(ax, 0, level * H, 25, t["half"], HALF)
        if side_by_side:
            box(ax, 25, level * H, 25, t["half"], HALF)
    if not side_by_side:
        ax.plot([25, 50, 50], [3 * H, 3 * H, H], color=MUTED, linewidth=1.0, linestyle=(0, (4, 3)))     # the part of the surface left free
        ax.text(37.5, 2 * H, t["free"], ha="center", va="center", fontsize=9, color=MUTED)
    ax.plot([-4, 54], [0, 0], color=INK, linewidth=1.6)                      # floor of the contour
    ax.annotate("", xy=(50, -7), xytext=(0, -7), arrowprops={"arrowstyle": "<->", "color": MUTED, "linewidth": 0.9})
    ax.text(25, -12.5, t["width"], ha="center", va="center", fontsize=9, color=MUTED)
    ax.annotate("", xy=(-7, 3 * H), xytext=(-7, 0), arrowprops={"arrowstyle": "->", "color": MUTED, "linewidth": 0.9})
    ax.text(-10.5, 1.5 * H, t["height"], ha="center", va="center", fontsize=9, color=MUTED, rotation=90)
    ax.set_title(title, fontsize=11, color=INK, pad=10)
    ax.set_xlim(-16, 58)
    ax.set_ylim(-17, 3 * H + 5)
    ax.set_aspect("equal")
    ax.axis("off")


def main() -> int:
    for lang, t in TEXT.items():
        fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.9), dpi=200)
        panel(axes[0], t["r0"], False, t)
        panel(axes[1], t["r1"], True, t)
        fig.tight_layout(w_pad=3)
        out = HERE / f"figura_pilas_{lang}.png"
        fig.savefig(out, facecolor="white")
        plt.close(fig)
        print("written:", out.name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
