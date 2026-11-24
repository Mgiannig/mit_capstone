"""Tables of the arrival order study from the JSON files in results/."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

RES = Path(__file__).resolve().parent / "results"


def load(exp: str) -> pd.DataFrame:
    rows = []
    for f in sorted(RES.glob(f"exp{exp}_*.json")):
        rows += json.loads(f.read_text(encoding="utf8"))
    d = pd.DataFrame(rows)
    d["flight"] = d["instance"].str.split("_").str[0]
    d["run"] = d["instance"].str.split("_").str[-1]
    return d


def rng(s, pct=True, nd=1):
    f = (lambda v: f"{100 * v:.{nd}f}") if pct else (lambda v: f"{v:.{nd}f}")
    lo, hi = s.min(), s.max()
    return f(lo) if abs(hi - lo) < 5e-4 else f"{f(lo)} to {f(hi)}"


def tables(exp: str):
    d = load(exp)
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 40)
    if exp == "A":
        for run, metric in (("R1", "real_loaded_share"), ("R2", "volume_share"), ("HET", "volume_share")):
            g = d[d["run"] == run]
            # median over the seeds of each flight, then the range across flights
            med = g.groupby(["order", "policy", "flight"])[metric].median().reset_index()
            t = med.groupby(["order", "policy"])[metric].agg(lambda s: rng(s)).unstack("policy")
            print(f"\n== {run}: {metric} (median over 10 arrival orders per flight; range across flights), K=22, B=0")
            print(t[["v0", "same", "split", "split_bf", "skyline"]].to_string())
            if run == "R1":
                cu = g.groupby(["order", "policy", "flight"])["contours_used"].median().reset_index()
                print("\n   contours used (median), by flight:")
                print(cu.pivot_table(index=["order", "policy"], columns="flight", values="contours_used").loc["random"].to_string())
        v = d.groupby(["run", "policy"])[["contours_invalid", "contours_cg_out"]].agg(["max", "mean"]).round(2)
        print("\n== validator: contours failing a hard check (max, mean per run) and outside the CG tolerance")
        print(v.to_string())
        s = d.groupby(["run", "policy"])["volume_share"].agg(lambda s: f"{100*(s.max()-s.min()):.1f}")
        print("\n== spread of the volume share over everything (points):"); print(s.unstack("policy").to_string())
    else:
        key = "K" if exp == "K" else "B"
        for run in ("R2", "HET"):
            g = d[d["run"] == run]
            idx = ["order", "policy"] + (["K"] if exp == "B" else [])
            med = g.groupby(idx + [key, "flight"])["volume_share"].median().reset_index()
            t = med.groupby(idx + [key])["volume_share"].agg(lambda s: rng(s)).unstack(key)
            print(f"\n== {run}: volume share by {key} (median over 5 arrival orders per flight; range across flights)")
            print(t.to_string())
            if exp == "K":
                po = g.groupby(["order", "policy", "K"])["peak_open"].max().unstack("K")
                print("   peak number of contours open:"); print(po.to_string())


def plan_tables():
    """Plan first (experiment P) beside the best rule without a plan (experiments K and B),
    and the manifest noise test (experiment N)."""
    p = load("P")
    k = load("K"); k = k[k["policy"] == "split_bf"]
    b = load("B"); b = b[(b["policy"] == "split_bf") & (b["B"] == 50)]
    for run in ("R2", "HET"):
        print(f"\n== {run}: volume share by contours open at once (median over 5 arrival orders per flight; range across flights)")
        rows = {}
        for label, d in (("plan, B=0", p[p["B"] == 0]), ("plan, B=50", p[p["B"] == 50]), ("split_bf, B=0", k), ("split_bf, B=50", b)):
            g = d[d["run"] == run]
            med = g.groupby(["order", "K", "flight"])["volume_share"].median().reset_index()
            t = med.groupby(["order", "K"])["volume_share"].agg(lambda s: rng(s)).unstack("K")
            for order in t.index:
                rows[(order, label)] = t.loc[order]
        print(pd.DataFrame(rows).T.sort_index().to_string())
    v = p[p["B"] == 0].groupby(["run", "K"])[["contours_invalid", "contours_cg_out"]].agg(["max", "mean"]).round(2)
    print("\n== plan first, validator (B=0):"); print(v.to_string())
    n = load("N")
    med = n.groupby(["policy", "K", "noise"])["volume_share"].agg(["median", "min", "max"]).round(4)
    print("\n== HET, boxes that arrive differ from the manifest (uniform noise per type), volume share:"); print(med.to_string())


if __name__ == "__main__":
    plan_tables() if sys.argv[1] == "P" else tables(sys.argv[1])
