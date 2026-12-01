"""Truck batches of the calibration flights.

A batch is a truck that arrives at the airport and leaves its boxes (Mariano, 30 Nov 2026).
The people who build the contours have the manifest of the flight, so they know how many
boxes of each type are coming, but not when each truck arrives.

The sponsor's records have no truck identifier, no arrival time and no truck capacity.
What they have is the postharvest site that dispatched every packing line
(``PC_Despacho`` of ``shipment_detail.xlsx``), and the sponsor said that each postharvest
site sends one or two trucks a day (meeting with Elite, CAPSTONE_CONTEXT section 6). So:

* ``per_site=1``: one truck per postharvest site and flight.
* ``per_site=2``: the load of every site comes in two trucks with the same mix.
* ``cap``: sensitivity only, the value has no source. A site is split in as many trucks as
  it takes for none to carry more than ``cap`` boxes of the 22 main deck positions.

The share of the 22 main deck positions (70.8%, Delivery 3) is applied site by site with
the largest remainder method, type by type, so that the trucks add up exactly to the
demand of the calibration (``boxes_22`` of ``calibration/escenarios.json``).

Nothing is drawn at random here. The order in which the trucks arrive is not known; the
runs that use these batches draw it (``research/batches/run.py``).

Usage (from uld_planner/):
    python scripts/trucks.py          # writes calibration/camiones.csv and camiones.md
"""

from __future__ import annotations

import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                  # capstone folder
OUT = HERE.parent / "calibration"
CACHE = OUT / "cajas_por_guia.csv"      # boxes by waybill, postharvest site and denomination
SCENARIOS = OUT / "escenarios.json"
FLIGHT_LIST = ROOT / "data" / "flight_list.xlsx"

TYPES = ["F", "H", "Q", "T", "O"]       # catalog of Delivery 3, as in calibration.py
FOLD = {"S": "O", "K": "O"}             # S and K are counted as O, as in calibration.py


def scenarios() -> Dict[str, dict]:
    data = json.loads(SCENARIOS.read_text(encoding="utf8"))
    return {s["id"]: s for s in data["scenarios"]}


def waybills(date: str, flight: str) -> List[str]:
    """Waybills of one flight, in the order of ``flight_list.xlsx``."""
    import openpyxl

    wb = openpyxl.load_workbook(FLIGHT_LIST, read_only=True, data_only=True)
    rows = wb.worksheets[0].iter_rows(values_only=True)
    header = [str(h).strip() for h in next(rows)]
    ix = {h: i for i, h in enumerate(header)}
    out: List[str] = []
    for r in rows:
        if str(r[ix["date"]]).strip() == date and str(r[ix["no_vuelo"]]).strip() == flight:
            a = str(r[ix["awb"]]).strip()
            if a not in out:
                out.append(a)
    if not out:
        raise SystemExit(f"flight {date} {flight} not found in {FLIGHT_LIST.name}")
    return out


def site_boxes(cid: str) -> Dict[str, Dict[str, int]]:
    """Boxes of the whole flight by postharvest site and type."""
    s = scenarios()[cid]
    ids = set(waybills(s["date"], s["flight"]))
    out: Dict[str, Dict[str, int]] = defaultdict(lambda: {t: 0 for t in TYPES})
    with CACHE.open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            if r["awb"] in ids and int(r["cajas"]) > 0:
                out[r["pc_despacho"]][FOLD.get(r["tipo_caja"], r["tipo_caja"])] += int(r["cajas"])
    total = {t: sum(b[t] for b in out.values()) for t in TYPES}
    if total != {t: int(s["boxes"][t]) for t in TYPES}:
        raise SystemExit(f"{cid}: the sites add up to {total}, the calibration has {s['boxes']}")
    return dict(sorted(out.items()))


def site_boxes_22(cid: str) -> Dict[str, Dict[str, int]]:
    """The share of the 22 main deck positions of every site. Largest remainder, type by
    type: the sites add up exactly to ``boxes_22`` of the calibration."""
    s = scenarios()[cid]
    full = site_boxes(cid)
    out = {site: {t: 0 for t in TYPES} for site in full}
    for t in TYPES:
        n, target = int(s["boxes"][t]), int(s["boxes_22"][t])
        if n == 0:
            continue
        quota = {site: b[t] * target / n for site, b in full.items()}
        for site, q in quota.items():
            out[site][t] = int(math.floor(q + 1e-9))
        left = target - sum(b[t] for b in out.values())
        # largest remainder first; ties by site name, so the result does not depend on the run
        for site in sorted(quota, key=lambda k: (-(quota[k] - math.floor(quota[k] + 1e-9)), k))[:left]:
            out[site][t] += 1
    assert {t: sum(b[t] for b in out.values()) for t in TYPES} == {t: int(s["boxes_22"][t]) for t in TYPES}
    return {site: b for site, b in out.items() if sum(b.values()) > 0}


def trucks(cid: str, per_site: int = 1, cap: Optional[int] = None) -> List[dict]:
    """The batches of one flight: ``[{"id", "site", "part", "of", "boxes": {type: n}}]``.

    A site comes in ``per_site`` trucks, or in more when ``cap`` is given and its load
    needs them. The trucks of one site carry the same mix: every type is divided evenly
    and the units left over go to the trucks in turn."""
    out: List[dict] = []
    for site, boxes in site_boxes_22(cid).items():
        total = sum(boxes.values())
        k = max(1, per_site)
        if cap is not None:
            k = max(k, math.ceil(total / cap))
        k = min(k, total)
        parts = [{t: 0 for t in TYPES} for _ in range(k)]
        turn = 0
        for t in TYPES:
            q, r = divmod(boxes[t], k)
            for j in range(k):
                parts[j][t] = q
            for _ in range(r):
                parts[turn % k][t] += 1
                turn += 1
        for j, p in enumerate(parts):
            p = {t: n for t, n in p.items() if n > 0}
            if p:
                out.append({"id": f"{cid}-{len(out) + 1:02d}", "site": site, "part": j + 1, "of": k, "boxes": p})
    s = scenarios()[cid]
    assert {t: sum(b["boxes"].get(t, 0) for b in out) for t in TYPES} == {t: int(s["boxes_22"][t]) for t in TYPES}
    return out


def main(argv=None) -> int:
    sc = scenarios()
    rows, lines = [], ["# Truck batches of the calibration flights", "",
                       "Generated by `uld_planner/scripts/trucks.py` from `calibration/cajas_por_guia.csv` and "
                       "`data/flight_list.xlsx`. Do not edit by hand.", "",
                       "A truck is what one postharvest site (`PC_Despacho`) dispatched to the flight. "
                       "Boxes are the share of the 22 main deck positions (70.8%).", ""]
    lines += ["| Flight | Sites | Boxes, 22 positions | Largest truck | Median truck | Smallest truck | Share of the largest |",
              "|---|---|---|---|---|---|---|"]
    detail: List[str] = []
    for cid in sc:
        full = site_boxes(cid)
        tr = trucks(cid)
        sizes = sorted((sum(b["boxes"].values()) for b in tr), reverse=True)
        total = sum(sizes)
        med = sizes[len(sizes) // 2] if len(sizes) % 2 else (sizes[len(sizes) // 2 - 1] + sizes[len(sizes) // 2]) / 2
        lines.append(f"| {cid} | {len(tr)} | {total:,} | {sizes[0]:,} | {med:,.0f} | {sizes[-1]:,} | {sizes[0] / total:.1%} |")
        detail += ["", f"## {cid}: {sc[cid]['date']} {sc[cid]['flight']}", "",
                   "| Truck | Postharvest site | " + " | ".join(TYPES) + " | Boxes, 22 positions | Boxes, whole flight |",
                   "|---|---|" + "---|" * (len(TYPES) + 2)]
        for b in sorted(tr, key=lambda b: -sum(b["boxes"].values())):
            detail.append(f"| {b['id']} | {b['site']} | " + " | ".join(str(b["boxes"].get(t, 0)) for t in TYPES)
                          + f" | {sum(b['boxes'].values()):,} | {sum(full[b['site']].values()):,} |")
            for t in TYPES:
                if b["boxes"].get(t, 0) or full[b["site"]][t]:
                    rows.append([cid, b["id"], b["site"], t, full[b["site"]][t], b["boxes"].get(t, 0)])
    with (OUT / "camiones.csv").open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["vuelo", "camion", "pc_despacho", "tipo", "cajas_vuelo", "cajas_22"])
        w.writerows(rows)
    (OUT / "camiones.md").write_text("\n".join(lines + detail) + "\n", encoding="utf8")
    print("\n".join(lines[6:]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
