"""Pictures of a built contour for the people who build it: a three dimensional view and
a top view of the columns with their box type and count, plus a self contained HTML
report of a plan."""

from __future__ import annotations

import base64
import html
import io
from pathlib import Path
from typing import Dict, List, Optional

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402

from .models import BLUEBERRY, Plan, ULDLoad  # noqa: E402

PALETTE = ["#4e79a7", "#f28e2b", "#59a14f", "#e15759", "#76b7b2", "#edc948", "#b07aa1", "#ff9da7", "#9c755f", "#bab0ac"]
BERRY = "#3b3b98"


def _colors(plan: Plan, loads: List[ULDLoad]) -> Dict[str, str]:
    counts: Dict[str, int] = {}
    for u in loads:
        for t, c in u.count_by_type().items():
            counts[t] = counts.get(t, 0) + c
    order = sorted(counts, key=lambda t: -counts[t])
    out, k = {}, 0
    for t in order:
        if plan.box_types[t].product == BLUEBERRY:
            out[t] = BERRY
        else:
            out[t] = PALETTE[k % len(PALETTE)]
            k += 1
    return out


def _cuboid(x, y, z, dx, dy, dz):
    v = np.array([[x, y, z], [x + dx, y, z], [x + dx, y + dy, z], [x, y + dy, z],
                  [x, y, z + dz], [x + dx, y, z + dz], [x + dx, y + dy, z + dz], [x, y + dy, z + dz]])
    f = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [0, 3, 7, 4]]
    return [[v[i] for i in face] for face in f]


def _contour_outline(load: ULDLoad):
    """Cross section of the contour (y, z) from its half spaces."""
    u = load.uld_type
    ys = np.linspace(0, u.width, 200)
    top = np.full_like(ys, u.height)
    bottom = np.zeros_like(ys)
    for h in u.halfspaces:
        if h.az > 0:
            top = np.minimum(top, (h.b - h.ay * ys) / h.az)
        elif h.az < 0:
            bottom = np.maximum(bottom, (h.b - h.ay * ys) / h.az)
    z_from = 0.0
    for z_to, bw in u.bands:  # stepped contour: above each band's base the side is at its width
        top = np.where(ys > bw, np.minimum(top, z_from), top)
        z_from = z_to
    return ys, np.clip(bottom, 0, u.height), np.clip(top, 0, u.height)


def plot_uld_3d(load: ULDLoad, plan: Plan, colors: Optional[Dict[str, str]] = None, ax=None):
    colors = colors or _colors(plan, [load])
    u = load.uld_type
    own = ax is None
    if own:
        fig = plt.figure(figsize=(7, 5.5))
        ax = fig.add_subplot(111, projection="3d")
    faces, fc = [], []
    for p in load.placements:
        for f in _cuboid(p.x, p.y, p.z, p.dx, p.dy, p.dz):
            faces.append(f)
            fc.append(colors.get(p.box_type, "#999999"))
    if faces:
        ax.add_collection3d(Poly3DCollection(faces, facecolors=fc, edgecolors="#222222", linewidths=0.2, alpha=0.95))
    ys, lo, hi = _contour_outline(load)
    for x in (0, u.length):
        ax.plot([x] * len(ys), ys, hi, color="#777777", lw=0.8)
        ax.plot([x] * len(ys), ys, lo, color="#777777", lw=0.8)
    ax.set_xlim(0, u.length)
    ax.set_ylim(0, u.width)
    ax.set_zlim(0, u.height)
    ax.set_box_aspect((u.length, u.width, u.height))
    ax.set_xlabel("length (cm)")
    ax.set_ylabel("width (cm)")
    ax.set_zlabel("height (cm)")
    ax.view_init(elev=22, azim=-58)
    ax.set_title(f"{load.uld_id} ({u.code}) {len(load.placements)} boxes")
    return ax


def plot_top_view(load: ULDLoad, plan: Plan, colors: Optional[Dict[str, str]] = None, ax=None):
    """Footprint of each floor column with its box count: the build sheet."""
    colors = colors or _colors(plan, [load])
    u = load.uld_type
    own = ax is None
    if own:
        fig, ax = plt.subplots(figsize=(7, 5.5))
    cols: Dict[int, list] = {}
    for p in load.placements:
        cols.setdefault(p.column, []).append(p)
    # Floor columns are filled and labeled with their box count; columns that start on
    # top of other boxes are dashed outlines labeled "+n" at their lower left corner.
    for c, ps in sorted(cols.items(), key=lambda kv: min(p.z for p in kv[1])):
        p0 = min(ps, key=lambda p: p.z)
        if p0.z <= 1e-6:
            ax.add_patch(plt.Rectangle((p0.x, p0.y), p0.dx, p0.dy, facecolor=colors.get(p0.box_type, "#999"),
                                       edgecolor="#222222", lw=0.6, alpha=0.9))
            ax.text(p0.x + p0.dx / 2, p0.y + p0.dy / 2, f"{len(ps)}", ha="center", va="center", fontsize=7, color="white")
        else:
            ax.add_patch(plt.Rectangle((p0.x, p0.y), p0.dx, p0.dy, fill=False, edgecolor=colors.get(p0.box_type, "#999"),
                                       lw=1.0, ls="--"))
            ax.text(p0.x + 2, p0.y + 2, f"+{len(ps)}", ha="left", va="bottom", fontsize=6, color=colors.get(p0.box_type, "#333"))
    ax.add_patch(plt.Rectangle((0, 0), u.length, u.width, fill=False, edgecolor="#333333", lw=1.2))
    ax.set_xlim(-5, u.length + 5)
    ax.set_ylim(-5, u.width + 5)
    ax.set_aspect("equal")
    ax.set_xlabel("length (cm)")
    ax.set_ylabel("width (cm)")
    ax.set_title(f"{load.uld_id} top view: boxes per floor column")
    return ax


def uld_figure(load: ULDLoad, plan: Plan, colors: Optional[Dict[str, str]] = None):
    colors = colors or _colors(plan, [load])
    fig = plt.figure(figsize=(13, 5.2))
    ax1 = fig.add_subplot(1, 2, 1, projection="3d")
    ax2 = fig.add_subplot(1, 2, 2)
    plot_uld_3d(load, plan, colors, ax1)
    plot_top_view(load, plan, colors, ax2)
    used = sorted({p.box_type for p in load.placements}, key=lambda t: -load.count_by_type()[t])[:10]
    handles = [plt.Rectangle((0, 0), 1, 1, color=colors[t]) for t in used]
    labels = [f"{(plan.box_types[t].name or t)[:34]} ({load.count_by_type()[t]})" for t in used]
    fig.legend(handles, labels, loc="lower center", ncol=min(5, len(used)) or 1, fontsize=7, frameon=False)
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    return fig


def save_uld_png(load: ULDLoad, plan: Plan, path: Path, colors=None) -> Path:
    fig = uld_figure(load, plan, colors)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=110)
    plt.close(fig)
    return path


def _png_b64(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=95)
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode()


def html_report(plan: Plan, plan_dict: dict, title: str, path: Path, max_figures: int = 40) -> Path:
    """Self contained HTML page: summary, warnings, stage two and one figure per contour."""
    loads = [u for u in plan.ulds if u.placements]
    colors = _colors(plan, loads)
    s = plan_dict["summary"]
    rows = "".join(f"<tr><td>{html.escape(str(k))}</td><td>{html.escape(str(v))}</td></tr>" for k, v in s.items())
    warn = "".join(f"<li>{html.escape(w)}</li>" for w in plan_dict["warnings"]) or "<li>none</li>"
    head = ["uld_id", "position", "uld_type", "boxes", "blueberry_boxes", "fbe", "cargo_kg", "volume_utilization",
            "weight_utilization", "cg_offset_x_pct", "cg_offset_y_pct", "violations"]
    trs = "".join(
        "<tr>" + "".join(f"<td>{html.escape(str(u.get(h)))}</td>" for h in head) + "</tr>" for u in plan_dict["ulds"]
    )
    st2 = plan_dict.get("stage2") or {}
    st2_txt = html.escape(", ".join(f"{k}: {v}" for k, v in st2.items() if k != "positions")) if st2 else "not run"
    figs = []
    for u in loads[:max_figures]:
        figs.append(f'<h3>{html.escape(u.uld_id)} at {html.escape(str(u.position))}</h3>'
                    f'<img src="data:image/png;base64,{_png_b64(uld_figure(u, plan, colors))}" alt="{html.escape(u.uld_id)}">')
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{html.escape(title)}</title>
<style>
:root{{--bg:#ffffff;--fg:#1d1d1f;--muted:#666;--line:#ddd;--head:#f4f4f6}}
@media (prefers-color-scheme: dark){{:root{{--bg:#16161a;--fg:#ececf1;--muted:#a0a0aa;--line:#33333a;--head:#222228}}}}
body{{font-family:system-ui,Segoe UI,Arial,sans-serif;background:var(--bg);color:var(--fg);margin:0;padding:16px;max-width:1300px}}
table{{border-collapse:collapse;font-size:13px;margin:8px 0;display:block;overflow-x:auto}}
td,th{{border:1px solid var(--line);padding:4px 8px;text-align:left}} th{{background:var(--head)}}
img{{max-width:100%;height:auto;background:#fff;border:1px solid var(--line)}} .muted{{color:var(--muted)}}
</style></head><body>
<h1>{html.escape(title)}</h1>
<p class="muted">Generated by uld_planner. Contour shapes, ULD limits and the aircraft layout include assumptions listed below.</p>
<h2>Summary</h2><table>{rows}</table>
<h2>Warnings and assumptions</h2><ul>{warn}</ul>
<h2>Stage two (aircraft positions)</h2><p>{st2_txt}</p>
<h2>Contours</h2><table><tr>{''.join(f'<th>{h}</th>' for h in head)}</tr>{trs}</table>
{''.join(figs)}
</body></html>"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(doc, encoding="utf8")
    return path
