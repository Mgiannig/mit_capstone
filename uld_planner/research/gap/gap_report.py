"""Tables of the gap test (research/gap/gap.py). Writes tablas_gap_es.md and resumen_gap.json.

Gap of a heuristic = (optimum - volume loaded by the heuristic) / optimum, in percent, where
the optimum is the proven optimum of the position model without support (its best bound if
it was not proven). Where the supported model reaches that same volume the gap is exact;
elsewhere it is an upper bound of the true gap.

    PYTHONPATH=src python research/gap/gap_report.py
"""
from __future__ import annotations

import json
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE / "resultados_gap.jsonl"
EPS = 1e-6
CG = "center of gravity outside the tolerance"
NAMES = {"v0": "heurístico base", "v2": "heurístico con mejora"}


def es(v: float, d: int = 1) -> str:
    s = f"{v:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def rows(path: Path = RES) -> list:
    out = {}
    for line in path.read_text(encoding="utf8").splitlines():
        if line.strip():
            d = json.loads(line)
            out[(d["n"], d["seed"])] = d
    return [out[k] for k in sorted(out)]


def ref(d: dict) -> float:
    o = d["optimum"]
    return o["liters"] if o["status"] == "Optimal" else o["bound"]


def gap(d: dict, a: str) -> float:
    return max(0.0, 100.0 * (ref(d) - d["heuristics"][a]["liters"]) / ref(d))


def summary(ds: list) -> dict:
    s = {"instances": len(ds), "optimum_proven": sum(d["optimum"]["status"] == "Optimal" for d in ds),
         "supported_proven": sum(d["supported"]["status"] == "Optimal" for d in ds),
         "exact": sum(d["supported"]["liters"] is not None and abs(d["supported"]["liters"] - ref(d)) < EPS for d in ds),
         "optimum_seconds_median": st.median(d["optimum"]["seconds"] for d in ds),
         "optimum_seconds_max": max(d["optimum"]["seconds"] for d in ds),
         "supported_seconds_median": st.median(d["supported"]["seconds"] for d in ds),
         "supported_seconds_max": max(d["supported"]["seconds"] for d in ds),
         "container_fill_at_optimum": [min(ref(d) / d["container_liters"] for d in ds), max(ref(d) / d["container_liters"] for d in ds)],
         "above_optimum": sum(d["heuristics"][a]["liters"] > ref(d) + EPS for d in ds for a in NAMES)}
    for a in NAMES:
        g = [gap(d, a) for d in ds]
        errs = [e for d in ds for e in d["heuristics"][a]["validator"]]
        s[a] = {"gap_mean": st.mean(g), "gap_median": st.median(g), "gap_max": max(g), "gap_sd": st.pstdev(g) if len(g) > 1 else 0.0,
                "at_optimum": sum(x < EPS for x in g), "seconds_median": st.median(d["heuristics"][a]["seconds"] for d in ds),
                "seconds_max": max(d["heuristics"][a]["seconds"] for d in ds),
                "cg_flag": sum(CG in d["heuristics"][a]["validator"] for d in ds), "other_validator_messages": sum(e != CG for e in errs),
                "gap_mean_exact_only": (st.mean([gap(d, a) for d in ds if abs((d["supported"]["liters"] or -1) - ref(d)) < EPS])
                                        if any(abs((d["supported"]["liters"] or -1) - ref(d)) < EPS for d in ds) else None)}
    s["improvement_vs_base"] = {"more": sum(d["heuristics"]["v2"]["liters"] > d["heuristics"]["v0"]["liters"] + EPS for d in ds),
                                "same": sum(abs(d["heuristics"]["v2"]["liters"] - d["heuristics"]["v0"]["liters"]) <= EPS for d in ds),
                                "less": sum(d["heuristics"]["v2"]["liters"] < d["heuristics"]["v0"]["liters"] - EPS for d in ds)}
    gu = [d for d in ds if d.get("optimum_gurobi", {}).get("status") == "Optimal"]
    s["gurobi"] = {"run": len(gu), "same_optimum": sum(abs(d["optimum_gurobi"]["liters"] - ref(d)) < EPS for d in gu),
                   "not_run": sum(1 for d in ds if d.get("optimum_gurobi", {}).get("status") == "not run"),
                   "seconds_median": st.median(d["optimum_gurobi"]["seconds"] for d in gu) if gu else None}
    bm = [d for d in ds if "bigm_gurobi" in d]
    s["big_m"] = {"run": len(bm), "proven": sum(d["bigm_gurobi"].get("status") == "Optimal" for d in bm),
                  "same_optimum": sum(d["bigm_gurobi"].get("status") == "Optimal" and abs(d["bigm_gurobi"]["liters"] - ref(d)) < EPS for d in bm),
                  "seconds_median": st.median(d["bigm_gurobi"]["seconds"] for d in bm if "seconds" in d["bigm_gurobi"]) if bm else None}
    s["exact_validator_messages"] = sum(len(d[k]["validator"]) for d in ds for k in ("optimum", "supported"))
    return s


def report(path: Path, tag: str) -> None:
    ds = rows(path)
    solver = {"highs": "HiGHS", "gurobi": "Gurobi"}.get(ds[0]["optimum"]["solver"], ds[0]["optimum"]["solver"])
    sizes = sorted({d["n"] for d in ds})
    by = {n: summary([d for d in ds if d["n"] == n]) for n in sizes}
    total = summary(ds)
    (HERE / f"resumen_gap{tag}.json").write_text(json.dumps({"sizes": {str(n): v for n, v in by.items()}, "all": total}, indent=1, ensure_ascii=False), encoding="utf8")
    L = ["# Tablas de la comparación de los heurísticos contra el óptimo en muestras de 10 a 100 cajas (generadas por gap_report.py; no editar a mano)", "",
         "## G1. Gap contra el óptimo, por tamaño de la muestra", "",
         "| Cajas en la muestra | Muestras | Óptimo probado | Gap del heurístico base: media (mediana; máximo) | Muestras en que el base llega al óptimo | Gap del heurístico con mejora: media (mediana; máximo) | Muestras en que el con mejora llega al óptimo | Muestras con gap exacto | Con mejora carga más / igual / menos que el base |",
         "|---|---|---|---|---|---|---|---|---|"]
    def line(label, s):
        b, m, i = s["v0"], s["v2"], s["improvement_vs_base"]
        return (f"| {label} | {s['instances']} | {s['optimum_proven']} | {es(b['gap_mean'])}% ({es(b['gap_median'])}%; {es(b['gap_max'])}%) | {b['at_optimum']} | "
                f"{es(m['gap_mean'])}% ({es(m['gap_median'])}%; {es(m['gap_max'])}%) | {m['at_optimum']} | {s['exact']} | {i['more']} / {i['same']} / {i['less']} |")
    for n in sizes:
        L.append(line(str(n), by[n]))
    L.append(line("**Todas**", total))
    L += ["", "## G2. Tiempos y comprobaciones, por tamaño de la muestra", "",
          f"| Cajas en la muestra | Segundos del heurístico base: mediana (máximo) | Segundos del heurístico con mejora: mediana (máximo) | Segundos del óptimo con {solver}: mediana (máximo) | Segundos del modelo con apoyo: mediana (máximo) | Modelo con apoyo probado óptimo | Gurobi repitió el óptimo: muestras (coinciden) | Modelo big M con Gurobi: muestras (probadas; coinciden) | Centro de gravedad fuera de tolerancia: base / con mejora |",
          "|---|---|---|---|---|---|---|---|---|"]
    def line2(label, s):
        b, m, g, bm = s["v0"], s["v2"], s["gurobi"], s["big_m"]
        return (f"| {label} | {es(b['seconds_median'], 4)} ({es(b['seconds_max'], 4)}) | {es(m['seconds_median'], 4)} ({es(m['seconds_max'], 4)}) | "
                f"{es(s['optimum_seconds_median'], 2)} ({es(s['optimum_seconds_max'], 2)}) | {es(s['supported_seconds_median'], 2)} ({es(s['supported_seconds_max'], 2)}) | "
                f"{s['supported_proven']} | {g['run']} ({g['same_optimum']}) | {bm['run']} ({bm['proven']}; {bm['same_optimum']}) | {b['cg_flag']} / {m['cg_flag']} |")
    for n in sizes:
        L.append(line2(str(n), by[n]))
    L.append(line2("**Todas**", total))
    (HERE / f"tablas_gap{tag}_es.md").write_text("\n".join(L) + "\n", encoding="utf8")
    print(f"written: resumen_gap{tag}.json, tablas_gap{tag}_es.md ({solver}); {total['instances']} instances; optimum proven in {total['optimum_proven']}; "
          f"mean gap base {total['v0']['gap_mean']:.2f}%, improvement {total['v2']['gap_mean']:.2f}%; heuristic above the optimum in {total['above_optimum']}")


def main() -> int:
    report(RES, "")
    other = HERE / "resultados_gap_gurobi.jsonl"   # written by ``gap.py run --gurobi all``
    if other.exists():
        report(other, "_gurobi")
    return 0


if __name__ == "__main__":
    sys.exit(main())
