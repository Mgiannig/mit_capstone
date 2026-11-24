"""Where the small boxes end up and when a contour is left (question of 19 November).

  PYTHONPATH=src:research/arrival_order:research/heuristic_v1:research/order_scenarios \
      python3 research/order_scenarios/explain.py            # tables
      python3 research/order_scenarios/explain.py figures    # tables and PNG figures

Size classes: the box sizes of the flight sorted by volume and cut in three groups with the
same number of sizes (large, medium, small), the same cut as the "medium first" orders.
"""
from __future__ import annotations

import json
import statistics as st
import sys
from pathlib import Path

from instances import real_flight_run
import orders as O

HERE = Path(__file__).resolve().parent
PAG_M3 = O.VOLUME_22_M3 / 22
CASES = [("v0", "G_VOL", "Versión 0, grandes primero por volumen (regla del D3)"),
         ("v0", "G_LWH", "Versión 0, más largas primero"),
         ("v1", "G_AREA", "Versión 1, grandes primero por área de base")]


def classes(run):
    by = O.fixed_orders(run)["G_VOL"]
    n = len(by)
    a, b = round(n / 3), round(2 * n / 3)
    return {**{s: "grande" for s in by[:a]}, **{s: "mediana" for s in by[a:b]}, **{s: "chica" for s in by[b:]}}


def describe(run, loads, cls):
    T = run["types"]
    rows = []
    for i, l in enumerate(loads):
        P = l.placements
        vol = {"grande": 0.0, "mediana": 0.0, "chica": 0.0}
        small_floor = small_on_other = small_on_same = 0
        for p in P:
            c = cls[O.size_of(p.box_type)]
            vol[c] += p.dx * p.dy * p.dz
            if c != "chica":
                continue
            if p.z < 1e-6:
                small_floor += 1
                continue
            below = [q for q in P if abs(q.z + q.dz - p.z) < 1e-3 and q.x < p.x + p.dx - 1e-6 and q.x + q.dx > p.x + 1e-6
                     and q.y < p.y + p.dy - 1e-6 and q.y + q.dy > p.y + 1e-6]
            if any(O.size_of(q.box_type) != O.size_of(p.box_type) for q in below):
                small_on_other += 1
            else:
                small_on_same += 1
        rows.append(dict(pag=i + 1, boxes=len(P), fill=sum(vol.values()) / 1e6 / PAG_M3, kg=l.cargo_weight,
                         vol_large=vol["grande"] / 1e6, vol_mid=vol["mediana"] / 1e6, vol_small=vol["chica"] / 1e6,
                         small_floor=small_floor, small_on_other=small_on_other, small_on_same=small_on_same,
                         sizes=len({O.size_of(p.box_type) for p in P})))
    return rows


def main():
    figs = len(sys.argv) > 1 and sys.argv[1] == "figures"
    out = {}
    for flight in ("C1", "C2", "C3", "C4"):
        run = real_flight_run(flight, False)
        cls = classes(run)
        T, d = run["types"], run["demand"]
        n_small = sum(q for t, q in d.items() if cls[t] == "chica")
        v_small = sum(T[t].volume * q for t, q in d.items() if cls[t] == "chica") / 1e6
        print(f"\n=== {flight} R1: {len(cls)} sizes, {sum(d.values())} boxes; small class: {sum(1 for c in cls.values() if c == 'chica')} sizes, "
              f"{n_small} boxes ({n_small / sum(d.values()):.1%} of the boxes, {v_small / run['real_volume_m3']:.1%} of the volume)")
        for engine, key, label in CASES:
            m = O.evaluate(engine, run, O.fixed_orders(run)[key], keep=True)
            rows = describe(run, m["loads"], cls)
            sf, so, ss = (sum(r[k] for r in rows) for k in ("small_floor", "small_on_other", "small_on_same"))
            tot = sf + so + ss
            first_floor = next((r["pag"] for r in rows if r["small_floor"]), None)
            first_any = next((r["pag"] for r in rows if r["small_floor"] + r["small_on_other"] + r["small_on_same"]), None)
            third = lambda a, b: sum(r["vol_small"] for r in rows if a <= r["pag"] <= b)
            vs = sum(r["vol_small"] for r in rows) or 1
            fills = [r["fill"] for r in rows]
            closed = fills[:-1] if len(fills) > 1 else fills
            print(f"{engine} {key:6s} loaded {100 * m['real_loaded_share']:.1f}% PAG used {len(rows)} | small loaded {tot}/{n_small}: floor {sf} ({sf / max(tot, 1):.0%}), on a different size {so} ({so / max(tot, 1):.0%}), "
                  f"on its own size {ss} ({ss / max(tot, 1):.0%}) | first PAG with a small box {first_any}, first with one on the floor {first_floor} | small volume in PAG 1-7 {third(1, 7) / vs:.0%}, 8-15 {third(8, 15) / vs:.0%}, 16-22 {third(16, 22) / vs:.0%}"
                  f" | fill of the PAG left behind: min {min(closed):.1%} median {st.median(closed):.1%} max {max(closed):.1%}; last PAG {fills[-1]:.1%}; sizes per PAG median {st.median(r['sizes'] for r in rows)} max {max(r['sizes'] for r in rows)}")
            out[f"{flight}_{engine}_{key}"] = rows
            if figs and flight == "C1":
                draw(run, m["loads"], cls, engine, key, label)
    (HERE / "results" / "explain_R1.json").write_text(json.dumps(out))


def draw(run, loads, cls, engine, key, label):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    from uld_planner.viz import _contour_outline, _cuboid
    col = {"grande": "#104281", "mediana": "#2a78d6", "chica": "#86b6ef"}
    ink, quiet = "#0b0b0b", "#52514e"
    pick = [0, len(loads) // 2, len(loads) - 1]
    fig = plt.figure(figsize=(13.5, 5.0), facecolor="#fcfcfb")
    for k, i in enumerate(pick):
        l = loads[i]
        u = l.uld_type
        ax = fig.add_subplot(1, 3, k + 1, projection="3d", facecolor="#fcfcfb")
        faces, fc = [], []
        for p in l.placements:
            for f in _cuboid(p.x, p.y, p.z, p.dx, p.dy, p.dz):
                faces.append(f)
                fc.append(col[cls[O.size_of(p.box_type)]])
        ax.add_collection3d(Poly3DCollection(faces, facecolors=fc, edgecolors="#fcfcfb", linewidths=0.35, alpha=1.0))
        ys, lo, hi = _contour_outline(l)
        for x in (0, u.length):
            ax.plot([x] * len(ys), ys, hi, color="#8a8983", lw=0.9)
        ax.set_xlim(0, u.length); ax.set_ylim(0, u.width); ax.set_zlim(0, u.height)
        ax.set_box_aspect((u.length, u.width, u.height))
        ax.view_init(elev=20, azim=-56)
        ax.set_xlabel("largo (cm)", fontsize=8, color=quiet); ax.set_ylabel("ancho (cm)", fontsize=8, color=quiet); ax.set_zlabel("alto (cm)", fontsize=8, color=quiet)
        ax.tick_params(labelsize=7, colors=quiet)
        n = {c: sum(1 for p in l.placements if cls[O.size_of(p.box_type)] == c) for c in col}
        fill = l.cargo_volume / 1e6 / PAG_M3
        ax.set_title(f"PAG {i + 1} de {len(loads)}: {len(l.placements)} cajas, {fill:.0%} del volumen\n{n['grande']} grandes, {n['mediana']} medianas, {n['chica']} chicas", fontsize=9.5, color=ink)
    handles = [plt.Rectangle((0, 0), 1, 1, color=col[c]) for c in ("grande", "mediana", "chica")]
    fig.legend(handles, ["Caja grande (tercio de tamaños de mayor volumen)", "Caja mediana", "Caja chica (tercio de menor volumen)"], loc="lower center", ncol=3, fontsize=9, frameon=False)
    fig.suptitle(f"{label}. Vuelo C1, lo que voló (R1)", fontsize=12, color=ink, x=0.02, ha="left")
    fig.tight_layout(rect=(0, 0.06, 1, 0.95))
    fig.savefig(HERE / "results" / f"fig_pag_C1_{engine}_{key}.png", dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    main()
