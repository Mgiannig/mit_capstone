"""How far the pairwise (big M) model gets, against the position model.

The model the manuscript describes follows Paquay et al. (2016): continuous coordinates
and six relative position binaries per pair of boxes. ``gap.py`` has it with the stepped
contour added (function ``exact``). This script measures, on the tight samples of
``gap.py`` (contour scaled to 80% of the sample), how long each model needs and whether
it proves the optimum inside the time limit. It is the reason the comparison uses the
position model: both describe the same problem, and only one of them closes.

    PYTHONPATH=src python research/gap/gap_bigm.py run        # about 40 minutes on one core
    PYTHONPATH=src python research/gap/gap_bigm.py table
"""
from __future__ import annotations

import argparse
import json
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "batches"))

import gap  # noqa: E402

OUT = HERE / "resultados_gap_bigm.jsonl"
SIZES = [10, 15, 20, 25]
SEEDS = 5
LIMIT = 60.0


def done() -> dict:
    out = {}
    if OUT.exists():
        for line in OUT.read_text(encoding="utf8").splitlines():
            if line.strip():
                d = json.loads(line)
                out[(d["n"], d["seed"])] = d
    return out


def run(sizes, seeds: int, limit: float) -> None:
    have = done()
    types = gap.box_types()
    for n in sizes:
        for seed in range(seeds):
            if (n, seed) in have:
                continue
            demand = gap.sample(n, seed)
            uld = gap.container(types, demand)
            rec = {"n": n, "seed": seed, "demand": demand, "time_limit": limit,
                   "positions_highs": gap.exact_grid(types, demand, uld, "highs", limit, False),
                   "bigm_highs": gap.exact(types, demand, uld, "highs", limit),
                   "bigm_gurobi": gap.with_gurobi(gap.exact, types, demand, uld, "gurobi", limit)}
            with OUT.open("a", encoding="utf8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            p, a, b = rec["positions_highs"], rec["bigm_highs"], rec["bigm_gurobi"]
            print(f"n={n} seed={seed}: positions {p['status']} {p['liters']} in {p['seconds']} s | big M HiGHS {a['status']} {a['liters']} "
                  f"(bound {a['bound']}) in {a['seconds']} s | big M Gurobi {b.get('status')} {b.get('liters')} (bound {b.get('bound')}) in {b.get('seconds')} s", flush=True)


def table() -> None:
    rows = sorted(done().values(), key=lambda d: (d["n"], d["seed"]))
    print("| Cajas en la muestra | Muestras | Modelo de posiciones (HiGHS): óptimo probado; segundos, mediana | Modelo por pares (HiGHS): óptimo probado; segundos, mediana; "
          "distancia media entre su mejor armado y su cota al cortar | Modelo por pares (Gurobi, licencia limitada): corridas; óptimo probado; segundos, mediana |")
    print("|---|---|---|---|---|")
    for n in sorted({d["n"] for d in rows}):
        ds = [d for d in rows if d["n"] == n]
        p = [d["positions_highs"] for d in ds]
        a = [d["bigm_highs"] for d in ds]
        b = [d["bigm_gurobi"] for d in ds if d["bigm_gurobi"].get("status") != "not run"]
        open_gap = [100 * (x["bound"] - x["liters"]) / x["bound"] for x in a if x["status"] != "Optimal" and x["bound"]]
        tail = f"{st.mean(open_gap):.1f}%".replace(".", ",") if open_gap else "no se cortó"
        gb = (f"{len(b)}; {sum(x['status'] == 'Optimal' for x in b)}; {st.median(x['seconds'] for x in b):.1f}".replace(".", ",") if b else "0 (el modelo pasa el tamaño de la licencia)")
        print(f"| {n} | {len(ds)} | {sum(x['status'] == 'Optimal' for x in p)}; {st.median(x['seconds'] for x in p):.2f} | "
              f"{sum(x['status'] == 'Optimal' for x in a)}; {st.median(x['seconds'] for x in a):.1f}; {tail} | {gb} |".replace(".", ","))
    same = sum(1 for d in rows for k in ("bigm_highs", "bigm_gurobi") if d[k].get("status") == "Optimal" and abs(d[k]["liters"] - d["positions_highs"]["liters"]) < 1e-6)
    proven = sum(1 for d in rows for k in ("bigm_highs", "bigm_gurobi") if d[k].get("status") == "Optimal")
    above = sum(1 for d in rows for k in ("bigm_highs", "bigm_gurobi") if d[k].get("liters") is not None and d[k]["liters"] > d["positions_highs"]["liters"] + 1e-6)
    print(f"\nCorridas del modelo por pares que probaron el óptimo: {proven}; con el mismo valor que el modelo de posiciones: {same}. "
          f"Corridas en que el modelo por pares encontró un armado mejor que el óptimo del modelo de posiciones: {above}.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["run", "table"])
    ap.add_argument("--sizes", nargs="*", type=int, default=SIZES)
    ap.add_argument("--seeds", type=int, default=SEEDS)
    ap.add_argument("--limit", type=float, default=LIMIT)
    a = ap.parse_args()
    run(a.sizes, a.seeds, a.limit) if a.what == "run" else table()
