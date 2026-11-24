"""Tables of the version 1 study from ``results/*.json``.
Usage (from ``uld_planner/``): python3 research/heuristic_v1/summarize.py"""
import glob
import json
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parent / "results"
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 60)


def load(pattern):
    return pd.concat([pd.DataFrame(json.load(open(f))) for f in sorted(glob.glob(str(R / pattern)))], ignore_index=True)


def main():
    base = load("baseline_real.json")
    base["K"] = base["K"].fillna(22)
    plan = load("PLAN_*.json")
    arr = load("ARR_*_C*.json")
    for d in (base, plan, arr):
        d["flight"], d["R"] = d["run"].str[:2], d["run"].str[3:]
    print("PLAN (with control). Version 0 sorted (package) against version 1 plan (order by base area)")
    a = base[base.rule == "v0_sorted"].pivot_table(index="R", columns="flight", values=["real_loaded_share", "volume_share"])
    b = plan[plan.rule == "area"].pivot_table(index="R", columns="flight", values=["real_loaded_share", "volume_share", "contours_used", "contours_cg_out", "contours_invalid"])
    print(a.round(3).to_string()); print(b.round(3).to_string())
    print("\nARRIVAL (no control), random order, volume share of the 22 contours, R2")
    rows = {"v0 arrival (package)": base[(base.rule == "v0_arrival") & (base.R == "R2")],
            "rows, skyline, K=4": base[(base.rule == "skyline") & (base.model == "random") & (base.K == 4) & (base.R == "R2")]}
    for name, d in rows.items():
        print(f"{name:28s}", d.groupby("flight").volume_share.mean().round(3).to_dict())
    x = arr[(arr.R == "R2") & (arr.model == "random")]
    print(x.pivot_table(index=["rule", "K", "B"], columns="flight", values="volume_share").round(3).to_string())
    print("\nARRIVAL, share of the boxes that really flew that gets loaded, R1, random")
    print("v0 arrival (package)        ", base[(base.rule == "v0_arrival") & (base.R == "R1")].groupby("flight").real_loaded_share.mean().round(3).to_dict())
    x = arr[(arr.R == "R1") & (arr.model == "random")]
    print(x.pivot_table(index=["rule", "K", "B"], columns="flight", values="real_loaded_share").round(3).to_string())
    print("\nTruck order against random order (careful, B=0), R2 volume share")
    x = arr[(arr.R == "R2") & (arr.rule == "careful") & (arr.B == 0)]
    print(x.pivot_table(index=["K"], columns=["model"], values="volume_share").round(3).to_string())
    print("\nValidator: contours with a hard violation:", int(arr.contours_invalid.sum() + plan.contours_invalid.sum()),
          "| contours out of the center of gravity tolerance (of 22), careful K=4 B=0:", round(arr[(arr.rule == "careful") & (arr.K == 4) & (arr.B == 0)].contours_cg_out.mean(), 1))
    bs = load("BASES_*.json")
    bs["rule"] = bs.rule + " K" + bs.K.astype(str) + " B" + bs.B.astype(str)
    print("\nBASES per flight (whole real catalog), volume share")
    print(bs.pivot_table(index=["n_bases", "sizes"], columns="rule", values="volume_share").round(3).to_string())


if __name__ == "__main__":
    main()
