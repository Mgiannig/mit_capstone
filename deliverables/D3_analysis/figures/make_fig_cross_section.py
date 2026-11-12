"""Corte de un PAG visto de frente, con el contorno escalonado y las torres de cajas que
arma el heurístico en una fila. Guarda la figura en español (para el resumen) y en
inglés (para el borrador del D3).

Arma un PAG con el heurístico (cajas F y H del set de prueba) y dibuja su primera fila.
Correr desde la carpeta del capstone con el entorno de uld_planner:

    uld_planner/.venv/bin/python deliverables/D3_analysis/figures/make_fig_cross_section.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from uld_planner.config import load_ulds  # noqa: E402
from uld_planner.data.scenarios import load_scenarios  # noqa: E402
from uld_planner.models import PackingRules, ULDSlot  # noqa: E402
from uld_planner.packing.columns import build  # noqa: E402

HERE = Path(__file__).resolve().parent
SURFACE, INK, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e3e2dd"
COLORS = {"F": "#2a78d6", "H": "#eb6834"}
TEXT = {
    "es": {"file": "fig_cross_section.png", "F": "Caja F (100 x 50 x 21 cm)", "H": "Caja H (100 x 25 x 21 cm)",
           "width": "{w:.0f} cm de ancho útil", "x": "ancho del PAG (cm)", "y": "alto (cm)",
           "in": "borde interior\n(centro del avión)", "out": "borde exterior\n(pared del avión)"},
    "en": {"file": "fig_cross_section_en.png", "F": "Full box (100 x 50 x 21 cm)", "H": "Half box (100 x 25 x 21 cm)",
           "width": "{w:.0f} cm usable width", "x": "width of the contour (cm)", "y": "height (cm)",
           "in": "inboard edge\n(center of the aircraft)", "out": "outboard edge\n(aircraft wall)"},
}

pag = load_ulds()["PAG_MD767_ELITE"]
types = {t: b for t, b in load_scenarios()["E00_FLOR"].types.items() if t in COLORS}
plan = build(types, {t: 500 for t in types}, PackingRules(), [ULDSlot("PAG", pag)])
row = [p for p in plan.ulds[0].placements if p.x == min(q.x for q in plan.ulds[0].placements)]

for T in TEXT.values():
    fig, ax = plt.subplots(figsize=(7.2, 5.6), dpi=200)
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    for p in row:
        ax.add_patch(plt.Rectangle((p.y, p.z), p.dy, p.dz, facecolor=COLORS[p.box_type], edgecolor=SURFACE, lw=1.2, zorder=3))

    # Contorno escalonado: hasta dónde se puede cargar a cada altura.
    pts = [(0.0, pag.height)]
    bases = [0.0] + [z for z, _ in pag.bands[:-1]]
    for (z_to, width), z_base in zip(reversed(pag.bands), reversed(bases)):
        pts += [(width, z_to), (width, z_base)]
    pts += [(0.0, 0.0), (0.0, pag.height)]
    ax.plot([q[0] for q in pts], [q[1] for q in pts], color=INK, lw=1.8, zorder=4)

    # Ancho útil de cada escalón, a la derecha de su pared.
    for (z_to, width), z_base in zip(pag.bands, bases):
        ax.text(width + 5, (z_to + z_base) / 2, T["width"].format(w=width), fontsize=8, color=MUTED, ha="left", va="center")

    # Qué lleva cada torre, debajo de ella.
    towers = {}
    for q in row:
        towers.setdefault(next(y for y in sorted({r.y for r in row if r.z == 0}, reverse=True) if q.y >= y), []).append(q.box_type)
    for y, boxes in towers.items():
        width = next(r.dy for r in row if r.y == y and r.z == 0)
        parts = [f"{boxes.count(t)} {t}" for t in COLORS if boxes.count(t)]
        ax.text(y + width / 2, -6, " + ".join(parts), ha="center", va="top", fontsize=9.5, color=INK)
    for x in range(0, 211, 50):
        ax.text(x, -24, f"{x}", ha="center", va="top", fontsize=8, color=MUTED)
    ax.text(105, -38, T["x"], ha="center", va="top", fontsize=8.5, color=MUTED)
    ax.text(0, -54, T["in"], fontsize=8, color=MUTED, ha="left", va="top")
    ax.text(pag.width, -54, T["out"], fontsize=8, color=MUTED, ha="right", va="top")

    ax.set_xlim(-8, 300)
    ax.set_ylim(-80, 268)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([0] + [int(z) for z, _ in pag.bands])
    ax.tick_params(length=0, labelsize=8.5, labelcolor=MUTED)
    ax.set_ylabel(T["y"], fontsize=9, color=MUTED)
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    handles = [plt.Rectangle((0, 0), 1, 1, color=COLORS[t]) for t in COLORS]
    ax.legend(handles, [T[t] for t in COLORS], loc="upper right", bbox_to_anchor=(1.0, 0.99), frameon=False, fontsize=8.5, labelcolor=INK,
              handlelength=1.0, handleheight=1.0)
    fig.subplots_adjust(left=0.1, right=0.98, top=0.98, bottom=0.02)
    out = HERE / T["file"]
    fig.savefig(out, facecolor=SURFACE)
    print(out)
    plt.close(fig)
