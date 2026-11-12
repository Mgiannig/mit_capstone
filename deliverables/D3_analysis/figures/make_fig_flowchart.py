"""Diagrama de flujo del heurístico de la etapa 1 (versión 0, torres de cajas iguales).
Guarda la figura en español (para el resumen) y en inglés (para el borrador del D3).

Correr desde la carpeta del capstone con el entorno de uld_planner:

    uld_planner/.venv/bin/python deliverables/D3_analysis/figures/make_fig_flowchart.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Polygon  # noqa: E402

HERE = Path(__file__).resolve().parent
SURFACE, INK, MUTED, TINT = "#fcfcfb", "#0b0b0b", "#52514e", "#e8f0fb"

TEXT = {
    "es": {
        "file": "fig_flowchart.png", "yes": "Sí", "no": "No",
        "start": "Inicio: lista de cajas y PAG vacíos",
        "sort": "Ordenar las cajas: primero el producto con\nprioridad, después de la más grande a la más chica",
        "take": "Tomar el siguiente PAG vacío",
        "fits": "¿Entra alguna caja\nen el piso del PAG?",
        "choose": "Elegir la primera caja de la lista que entra",
        "stack": "Armar una torre: apilar esa misma caja hasta el\ncontorno, un tope de peso o el fin del stock",
        "top": "Rematar la torre con la primera caja\nde la lista que entre arriba",
        "close": "Cerrar el PAG: correr la carga\ncomo un bloque hacia el centro",
        "left": "¿Quedan PAG,\ncajas y payload?",
        "end": "Fin: validar cada PAG\ny reportar los resultados",
    },
    "en": {
        "file": "fig_flowchart_en.png", "yes": "Yes", "no": "No",
        "start": "Start: list of boxes and empty contours",
        "sort": "Sort the boxes: the product with priority first,\nthen from the largest to the smallest",
        "take": "Take the next empty contour",
        "fits": "Does any box fit on\nthe floor of the contour?",
        "choose": "Choose the first box in the list that fits",
        "stack": "Build a column: stack that same box up to the\ncontour, a weight limit or the end of the stock",
        "top": "Top up the column with the first box\nin the list that fits on it",
        "close": "Close the contour: move the load\nas one block toward the center",
        "left": "Are contours, boxes\nand payload left?",
        "end": "End: validate every contour\nand report the results",
    },
}

# Centro (x, y), ancho y alto de cada nodo, en unidades del lienzo.
MAIN, SIDE = 34, 84
NODES = {
    "start": (MAIN, 122, 50, 8, "pill"),
    "sort": (MAIN, 107, 58, 11, "box"),
    "take": (MAIN, 92, 44, 8, "box"),
    "fits": (MAIN, 73, 44, 18, "diamond"),
    "choose": (MAIN, 53, 52, 8, "box"),
    "stack": (MAIN, 38, 58, 11, "box"),
    "top": (MAIN, 22, 50, 11, "box"),
    "close": (SIDE, 73, 40, 11, "box"),
    "left": (SIDE, 50, 36, 18, "diamond"),
    "end": (SIDE, 26, 38, 11, "pill"),
}


def edge(ax, points, label=None, label_at=None):
    """Flecha por los puntos dados; solo el último tramo lleva punta."""
    xs, ys = [p[0] for p in points[:-1]], [p[1] for p in points[:-1]]
    ax.plot(xs, ys, color=MUTED, lw=1.1, solid_capstyle="round", zorder=2)
    ax.annotate("", xy=points[-1], xytext=points[-2], arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.1, mutation_scale=11), zorder=2)
    if label:
        ax.text(*label_at, label, fontsize=8.5, color=INK, ha="center", va="center",
                bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1.5), zorder=5)


for T in TEXT.values():
    fig, ax = plt.subplots(figsize=(7.2, 8.6), dpi=200)
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    for key, (x, y, w, h, kind) in NODES.items():
        if kind == "diamond":
            ax.add_patch(Polygon([(x - w / 2, y), (x, y + h / 2), (x + w / 2, y), (x, y - h / 2)], closed=True,
                                 facecolor=TINT, edgecolor=INK, lw=1.2, zorder=3))
        else:
            rounding = h / 2 if kind == "pill" else 1.2
            ax.add_patch(FancyBboxPatch((x - w / 2 + rounding, y - h / 2 + rounding), w - 2 * rounding, h - 2 * rounding,
                                        boxstyle=f"round,pad={rounding}", facecolor=INK if kind == "pill" else SURFACE,
                                        edgecolor=INK, lw=1.2, zorder=3))
        ax.text(x, y, T[key], fontsize=8.5, ha="center", va="center", zorder=4, color=SURFACE if kind == "pill" else INK,
                linespacing=1.35)

    top = lambda k: (NODES[k][0], NODES[k][1] + NODES[k][3] / 2)
    bottom = lambda k: (NODES[k][0], NODES[k][1] - NODES[k][3] / 2)
    left = lambda k: (NODES[k][0] - NODES[k][2] / 2, NODES[k][1])
    right = lambda k: (NODES[k][0] + NODES[k][2] / 2, NODES[k][1])

    for a, b in (("start", "sort"), ("sort", "take"), ("take", "fits"), ("choose", "stack"), ("stack", "top"), ("close", "left")):
        edge(ax, [bottom(a), top(b)])
    edge(ax, [bottom("fits"), top("choose")], T["yes"], (MAIN, 60.5))
    edge(ax, [right("fits"), left("close")], T["no"], (60, 73))
    edge(ax, [bottom("left"), top("end")], T["no"], (SIDE, 36.5))
    # Vuelta de la torre terminada a la pregunta: por la izquierda.
    edge(ax, [left("top"), (3, NODES["top"][1]), (3, NODES["fits"][1]), left("fits")])
    # Vuelta al siguiente PAG: por la derecha, hacia arriba.
    edge(ax, [right("left"), (107, NODES["left"][1]), (107, NODES["take"][1]), right("take")], T["yes"], (107, 62))

    ax.set_xlim(0, 110)
    ax.set_ylim(14, 128)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    out = HERE / T["file"]
    fig.savefig(out, facecolor=SURFACE)
    plt.close(fig)
    print(out)
