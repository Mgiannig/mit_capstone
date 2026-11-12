"""Command line entry point: ``python -m uld_planner <command>``.

Commands
  baseline    baseline tables from the sponsor records (Step 2)
  flights     list the historical flight instances
  plan        build plan for one historical flight
  scenarios   run the team's test scenarios through stage one and compare them
  request     run a JSON request file through the same logic as the API
  serve       start the HTTP API
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "outputs"


def _out(args) -> Path:
    p = Path(args.out) if getattr(args, "out", None) else OUT
    p.mkdir(parents=True, exist_ok=True)
    return p


def cmd_baseline(args):
    from .data.baseline import ballast_table, flight_baseline, totals, waybill_baseline
    from .data.catalog import build_catalog, calibration_report, dimension_lines, proxy_shapes
    from .data.loader import load_raw

    out = _out(args)
    raw = load_raw()
    wb = waybill_baseline(raw, args.divisor)
    fb = flight_baseline(wb)
    cat = build_catalog(raw.lines)
    px = proxy_shapes(cat)
    cal = calibration_report(dimension_lines(raw.lines, raw.awb, cat, "proxy_calibrated", args.divisor), raw.awb, args.divisor)
    unc = calibration_report(dimension_lines(raw.lines, raw.awb, cat, "proxy", args.divisor), raw.awb, args.divisor)
    cal = cal.merge(unc[["awb", "model_m3", "ratio"]].rename(columns={"model_m3": "model_m3_uncalibrated", "ratio": "ratio_uncalibrated"}), on="awb")
    bal = ballast_table(wb, divisor=args.divisor)
    wb.to_csv(out / "waybill_baseline.csv", index=False)
    fb.to_csv(out / "flight_baseline.csv", index=False)
    cat.to_csv(out / "box_catalog.csv", index=False)
    px.to_csv(out / "proxy_shapes.csv", index=False)
    cal.to_csv(out / "calibration_by_waybill.csv", index=False)
    bal.to_csv(out / "ballast_by_berry_density.csv", index=False)
    t = totals(wb)
    (out / "baseline_totals.json").write_text(json.dumps(t, indent=2))
    print(json.dumps(t, indent=2))
    print(f"\nproxy shapes:\n{px.to_string(index=False)}")
    print(f"\nballast:\n{bal.to_string(index=False)}")
    print(f"\nfiles written to {out}")


def cmd_flights(args):
    from .data.baseline import flight_baseline, waybill_baseline
    from .data.loader import load_raw

    fb = flight_baseline(waybill_baseline(load_raw()))
    print(fb[["flight_key", "recorded_as", "awbs", "boxes", "m3", "density_kg_m3", "dimensioned_share", "resolvable"]].to_string(index=False))


def _rules(args):
    from .models import PackingRules

    return PackingRules(mode=args.mode, berry_policy=args.policy, berry_reserved_kg=args.reserved_kg,
                        berry_share_max=args.share_max, min_support=args.min_support)


def cmd_plan(args):
    from .config import load_blueberry_types
    from .data.instances import flight_instance
    from .data.loader import load_raw
    from .service import plan_to_dict, run_plan
    from .viz import html_report, save_uld_png

    out = _out(args) / "plans"
    out.mkdir(parents=True, exist_ok=True)
    raw = load_raw()
    inst = flight_instance(raw, args.flight, args.impute)
    types, demand = dict(inst.types), dict(inst.demand)
    if args.berries:
        bb = load_blueberry_types()
        if args.berry_type not in bb:
            sys.exit(f"unknown blueberry box {args.berry_type}; options: {sorted(bb)}")
        types[args.berry_type] = bb[args.berry_type]
        demand[args.berry_type] = args.berries
    try:
        plan = run_plan(types, demand, _rules(args), aircraft=args.aircraft, stage2=not args.no_stage2,
                        uld_codes=args.uld or None)
    except NotImplementedError as exc:
        sys.exit(str(exc))
    d = plan_to_dict(plan, demand, include_placements=args.placements)
    d["instance"] = {k: v for k, v in inst.meta.items() if k != "awbs"} | {"awbs": inst.meta.get("awbs")}
    stem = args.flight.replace(" ", "_")
    (out / f"{stem}.json").write_text(json.dumps(d, indent=2, default=str))
    if not args.no_html:
        html_report(plan, d, f"Build plan {args.flight}", out / f"{stem}.html")
    if args.png:
        for u in plan.ulds:
            if u.placements:
                save_uld_png(u, plan, out / stem / f"{u.uld_id}.png")
    print(json.dumps(d["summary"], indent=2))
    print("valid:", d["valid"])
    if d["stage2"]:
        print("stage two:", {k: v for k, v in d["stage2"].items() if k != "positions"})
    for w in d["warnings"]:
        print("warning:", w)
    print(f"written: {out / (stem + '.json')}" + ("" if args.no_html else f" and {out / (stem + '.html')}"))


def cmd_scenarios(args):
    from .data.scenarios import load_scenarios
    from .scenarios import run_scenario, scenario_table
    from .service import plan_to_dict
    from .viz import html_report, save_uld_png

    out = _out(args) / "scenarios"
    out.mkdir(parents=True, exist_ok=True)
    scenarios = load_scenarios()
    ids = args.ids or [k for k, v in scenarios.items() if v.supported]
    rows = []
    for sid in ids:
        if sid not in scenarios:
            sys.exit(f"unknown scenario {sid}; options: {sorted(scenarios)}")
        for seed in range(args.seed, args.seed + (args.seeds if args.order == "arrival" else 1)):
            try:
                plan, m = run_scenario(scenarios[sid], args.order, seed, payload_kg=args.payload, core_pallets=args.core)
            except NotImplementedError as exc:
                sys.exit(str(exc))
            rows.append(m)
            stem = f"{sid}_{args.order}" + (f"_seed{seed}" if args.order == "arrival" else "")
            d = plan_to_dict(plan, scenarios[sid].demand, include_placements=args.placements)
            d["scenario"] = m
            (out / f"{stem}.json").write_text(json.dumps(d, indent=2, default=str))
            if not args.no_html:
                html_report(plan, d, f"Scenario {sid} ({args.order})", out / f"{stem}.html")
            if args.png:
                for u in plan.ulds:
                    if u.placements:
                        save_uld_png(u, plan, out / stem / f"{u.uld_id}.png")
    table = scenario_table(rows)
    (out / f"summary_{args.order}.md").write_text(table + "\n", encoding="utf8")
    (out / f"summary_{args.order}.json").write_text(json.dumps(rows, indent=2, default=str))
    print(table)
    print(f"\nreal flights (workbook): median {rows[0]['real_median_fill']:.0%} and best {rows[0]['real_best_fill']:.0%} of the chargeable weight target")
    print(f"files written to {out}")


def cmd_request(args):
    from fastapi.testclient import TestClient

    from .api import app

    body = json.loads(Path(args.file).read_text(encoding="utf8"))
    r = TestClient(app).post("/v1/plan", json=body)
    text = json.dumps(r.json(), indent=2)
    if args.output:
        Path(args.output).write_text(text)
        print(f"status {r.status_code}; written to {args.output}")
    else:
        print(text)


def cmd_serve(args):
    import uvicorn

    uvicorn.run("uld_planner.api:app", host=args.host, port=args.port, reload=False)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="uld_planner", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("baseline")
    b.add_argument("--divisor", type=float, default=6000.0)
    b.add_argument("--out")
    b.set_defaults(func=cmd_baseline)

    sub.add_parser("flights").set_defaults(func=cmd_flights)

    pl = sub.add_parser("plan")
    pl.add_argument("--flight", required=True, help="flight key as listed by 'flights', e.g. '2026-01-26 CSB7731'")
    pl.add_argument("--aircraft", default="b767-300f")
    pl.add_argument("--uld", nargs="*", help="ULD codes to open in min_ulds mode without aircraft")
    pl.add_argument("--mode", choices=["max_load", "min_ulds"], default="max_load")
    pl.add_argument("--policy", choices=["residual", "reserved", "weighted"], default="residual")
    pl.add_argument("--reserved-kg", type=float, default=0.0)
    pl.add_argument("--share-max", type=float, default=None)
    pl.add_argument("--berries", type=int, default=0, help="blueberry trays available (assumption)")
    pl.add_argument("--berry-type", default="BLUEBERRY_12x6OZ")
    pl.add_argument("--min-support", type=float, default=0.8)
    pl.add_argument("--impute", choices=["none", "proxy", "proxy_calibrated"], default="proxy_calibrated")
    pl.add_argument("--no-stage2", action="store_true")
    pl.add_argument("--no-html", action="store_true")
    pl.add_argument("--png", action="store_true", help="one PNG per contour")
    pl.add_argument("--placements", action="store_true", help="include every box coordinate in the JSON")
    pl.add_argument("--out")
    pl.set_defaults(func=cmd_plan)

    sc = sub.add_parser("scenarios")
    sc.add_argument("ids", nargs="*", help="scenario ids of the workbook (default: every scenario the heuristic covers)")
    sc.add_argument("--order", choices=["size", "arrival"], default="size", help="sorted by size (version 0) or random arrival order")
    sc.add_argument("--seed", type=int, default=0, help="first seed of the arrival order")
    sc.add_argument("--seeds", type=int, default=1, help="number of arrival orders to draw")
    sc.add_argument("--payload", type=float, default=None, help="aircraft payload in kg instead of the workbook's")
    sc.add_argument("--core", type=int, default=None, help="blueberry pallets per contour in the core mode instead of the workbook's maximum")
    sc.add_argument("--no-html", action="store_true")
    sc.add_argument("--png", action="store_true", help="one PNG per contour")
    sc.add_argument("--placements", action="store_true", help="include every box coordinate in the JSON")
    sc.add_argument("--out")
    sc.set_defaults(func=cmd_scenarios)

    rq = sub.add_parser("request")
    rq.add_argument("file")
    rq.add_argument("--output")
    rq.set_defaults(func=cmd_request)

    sv = sub.add_parser("serve")
    sv.add_argument("--host", default="127.0.0.1")
    sv.add_argument("--port", type=int, default=8000)
    sv.set_defaults(func=cmd_serve)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
