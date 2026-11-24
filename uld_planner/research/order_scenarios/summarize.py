"""Tables of the order scenarios (reads results/*.json)."""
import json
import statistics as st
import sys
from pathlib import Path

R = Path(__file__).resolve().parent / "results"
INST = [f"C{i}_R{r}" for r in (1, 2) for i in (1, 2, 3, 4)]
KEYS = ["G_VOL", "G_AREA", "G_LWH", "G_ALTO", "G_PESO", "C_VOL", "C_AREA", "M_G_C", "M_C_G", "M_DIST"]


def load(engine):
    return {i: json.loads((R / f"{engine}_{i}.json").read_text()) for i in INST if (R / f"{engine}_{i}.json").exists()}


def cell(m):
    return f"{100 * m['volume_share']:5.1f} {100 * m['real_loaded_share']:5.1f} {m['contours_used']:2d} {m['contours_cg_out']:2d} {m['contours_invalid']}"


def main():
    for engine in ("v0", "v1"):
        d = load(engine)
        print(f"\n===== {engine} =====  cell: volume% real_loaded% contours_used cg_out invalid")
        print("instance  sizes boxes real_vol%")
        for i, x in d.items():
            print(f"{i}   {x['sizes']:3d} {x['boxes']:5d} {100 * x['real_volume_share']:5.1f}")
        print("\nFIXED (prio)        " + "  ".join(f"{i:>16s}" for i in d))
        for k in KEYS:
            print(f"{k:18s}  " + "  ".join(f"{cell(x['fixed'][k]):>16s}" for x in d.values()))
        print("\nFIXED (mix), R2 only")
        for k in KEYS:
            print(f"{k:18s}  " + "  ".join(f"{cell(x['fixed_mix'][k]):>16s}" if x["fixed_mix"] else " " * 16 for x in d.values()))
        print("\nRANDOM orders (prio): volume% min / median / max ; real_loaded% min ; share of orders with all real boxes loaded ; contours used min/median/max")
        for i, x in d.items():
            v = [100 * r["volume_share"] for r in x["random"]]
            rl = [r["real_loaded_share"] for r in x["random"]]
            cu = [r["contours_used"] for r in x["random"]]
            print(f"{i}  {min(v):5.1f} / {st.median(v):5.1f} / {max(v):5.1f} ; {100 * min(rl):5.1f} ; {sum(1 for q in rl if q > 1 - 1e-9)}/{len(rl)} ; {min(cu)}/{st.median(cu)}/{max(cu)}")
        print("\nSEARCH: start rule -> result")
        for i, x in d.items():
            s, f0 = x["search"], x["fixed"][x["search"]["start"]]
            tr = s["trace"]
            last_gain = max((t[0] for a, t in zip(tr, tr[1:]) if t[1:] != a[1:]), default=0)
            print(f"{i}  start {s['start']:7s} {cell(f0)}  ->  {cell(s)}   gain {100 * (s['volume_share'] - f0['volume_share']):+.2f} pts, FE {s['fe_loaded'] - f0['fe_loaded']:+.1f}, boxes {s['boxes_loaded'] - f0['boxes_loaded']:+d}, last change at step {last_gain}/{s.get('n_ils', len(tr))}")


if __name__ == "__main__":
    main()
