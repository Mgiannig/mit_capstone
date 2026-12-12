"""Tables and figures of the second version of the gap test.

Reads ``resultados_gap_real.jsonl`` (``gap_real.py``), ``cota_vuelos.json`` and
``cota_vuelos_check.json`` (``gap_flights.py``) and ``resultados_gap_bigm.jsonl``
(``gap_bigm.py``). Writes ``tablas_gap_real_es.md``, ``resumen_gap_real.json`` and the
figures ``figura_gap_fila_{es,en}.png`` and ``figura_techo_vuelos_{es,en}.png``.

Gap of a heuristic = (optimum - what the heuristic loaded) / optimum, in percent. The
optimum is the proven optimum of the position model without support, so the gap can only
overstate. A sample is "tight" when the optimum cannot load all of it.

    PYTHONPATH=src python research/gap/gap_real_report.py
"""
from __future__ import annotations

import json
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE / "resultados_gap_real.jsonl"
EPS = 1e-6
CG = "center of gravity outside the tolerance"
NAMES = {"v0": "heurístico base", "v2": "heurístico con mejora"}
BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"


def es(v: float, d: int = 1) -> str:
    return f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def rows(path: Path = RES) -> list:
    out = {}
    for line in path.read_text(encoding="utf8").splitlines():
        if line.strip():
            d = json.loads(line)
            out[(d["n"], d["seed"])] = d
    return [out[k] for k in sorted(out)]


def gap(d: dict, a: str, objective: str = "volume") -> float:
    key = "liters" if objective == "volume" else "fbe"
    ref = d[f"optimum_{objective}"][key]
    return max(0.0, 100.0 * (ref - d["heuristics"][a][key]) / ref)


def tight(d: dict) -> bool:
    return d["optimum_volume"]["boxes"] < d["n"]


def stats(xs: list) -> dict:
    return {"mean": st.mean(xs), "median": st.median(xs), "max": max(xs), "sd": st.pstdev(xs) if len(xs) > 1 else 0.0} if xs else {}


def summary(ds: list) -> dict:
    n = ds[0]["n"] if len({d["n"] for d in ds}) == 1 else None
    s = {"instances": len(ds), "tight": sum(tight(d) for d in ds),
         "sample_over_row": st.mean(d["sample"]["liters"] / d["row_liters"] for d in ds),
         "optimum_proven": sum(d["optimum_volume"]["status"] == "Optimal" and d["optimum_fbe"]["status"] == "Optimal" for d in ds),
         "optimum_fill_of_row": [min(d["optimum_volume"]["liters"] / d["row_liters"] for d in ds), max(d["optimum_volume"]["liters"] / d["row_liters"] for d in ds)],
         "everything_fits": {"optimum": sum(not tight(d) for d in ds), **{a: sum(d["heuristics"][a]["boxes"] == d["n"] for d in ds) for a in NAMES}},
         "same_optimum_volume_and_fbe": sum(abs(d["optimum_volume"]["liters"] - d["optimum_fbe"]["liters"]) < EPS and abs(d["optimum_volume"]["fbe"] - d["optimum_fbe"]["fbe"]) < 1e-4 for d in ds),
         "certificate_supported": sum(d["certificate"]["supported"] for d in ds),
         "optimum_seconds": {"median": st.median(d["optimum_volume"]["seconds"] for d in ds), "max": max(d["optimum_volume"]["seconds"] for d in ds)},
         "variables": {"median": st.median(d["optimum_volume"]["variables"] for d in ds), "max": max(d["optimum_volume"]["variables"] for d in ds)},
         "above_optimum": sum(d["heuristics"][a]["liters"] > d["optimum_volume"]["liters"] + EPS or d["heuristics"][a]["fbe"] > d["optimum_fbe"]["fbe"] + 1e-4 for d in ds for a in NAMES),
         "exact_validator_messages": sum(len(d[k]["validator"]) for d in ds for k in ("optimum_volume", "optimum_fbe"))}
    gu = [d for d in ds if d.get("optimum_volume_gurobi", {}).get("status") == "Optimal"]
    s["gurobi"] = {"run": len(gu), "same_optimum": sum(abs(d["optimum_volume_gurobi"]["liters"] - d["optimum_volume"]["liters"]) < EPS for d in gu),
                   "not_run": sum(d.get("optimum_volume_gurobi", {}).get("status") == "not run" for d in ds)}
    for a in NAMES:
        s[a] = {"gap_volume": stats([gap(d, a) for d in ds]), "gap_fbe": stats([gap(d, a, "fbe") for d in ds]),
                "at_optimum": sum(gap(d, a) < EPS for d in ds),
                "seconds": {"median": st.median(d["heuristics"][a]["seconds"] for d in ds), "max": max(d["heuristics"][a]["seconds"] for d in ds)},
                "cg_flag": sum(CG in d["heuristics"][a]["validator"] for d in ds),
                "other_validator_messages": sum(e != CG for d in ds for e in d["heuristics"][a]["validator"])}
    s["improvement_vs_base"] = {"more": sum(d["heuristics"]["v2"]["liters"] > d["heuristics"]["v0"]["liters"] + EPS for d in ds),
                                "same": sum(abs(d["heuristics"]["v2"]["liters"] - d["heuristics"]["v0"]["liters"]) <= EPS for d in ds),
                                "less": sum(d["heuristics"]["v2"]["liters"] < d["heuristics"]["v0"]["liters"] - EPS for d in ds)}
    s["n"] = n
    return s


def t_effect(ds: list) -> list:
    """Tight samples by the number of T boxes in the sample."""
    groups = [("0", 0, 0), ("1 o 2", 1, 2), ("3 o 4", 3, 4), ("5 o 6", 5, 6), ("7 a 9", 7, 9), ("10 o más", 10, 999)]
    module = min(d["heuristics"]["v2"]["liters"] for d in ds if tight(d) and d["n"] >= 100)   # what the heuristic with improvement always reaches
    out = []
    for label, lo, hi in groups:
        g = [d for d in ds if tight(d) and lo <= d["demand"].get("T", 0) <= hi]
        if g:
            out.append({"t_boxes": label, "instances": len(g), "optimum_minus_module_liters": st.mean(d["optimum_volume"]["liters"] - module for d in g),
                        "v2_gap": stats([gap(d, "v2") for d in g]), "v0_gap": stats([gap(d, "v0") for d in g]),
                        "v2_at_optimum": sum(gap(d, "v2") < EPS for d in g)})
    return out, module


def gstr(s: dict) -> str:
    return f"{es(s['mean'], 2)}% ({es(s['median'], 2)}%; {es(s['max'], 2)}%)"


def tables(ds: list, flights: dict, check: list, bigm_table: str) -> dict:
    sizes = sorted({d["n"] for d in ds})
    by = {n: summary([d for d in ds if d["n"] == n]) for n in sizes}
    tg = [d for d in ds if tight(d)]
    total, total_tight = summary(ds), summary(tg)
    teff, module = t_effect(ds)
    L = ["# Tablas de la segunda versión de la comparación contra el óptimo (generadas por gap_real_report.py; no editar a mano)", "",
         "## R1. Gap contra el óptimo en una fila del contorno real, por tamaño de la muestra", "",
         "| Cajas en la muestra | Volumen de la muestra sobre el de la fila | Muestras | Muestras en que entra todo: óptimo / base / con mejora | Gap del heurístico base: media (mediana; máximo) | Muestras en que el base llega al óptimo | Gap del heurístico con mejora: media (mediana; máximo) | Muestras en que el con mejora llega al óptimo | Con mejora carga más / igual / menos que el base |",
         "|---|---|---|---|---|---|---|---|---|"]

    def line(label, s):
        e, i = s["everything_fits"], s["improvement_vs_base"]
        return (f"| {label} | {es(100 * s['sample_over_row'], 0)}% | {s['instances']} | {e['optimum']} / {e['v0']} / {e['v2']} | {gstr(s['v0']['gap_volume'])} | {s['v0']['at_optimum']} | "
                f"{gstr(s['v2']['gap_volume'])} | {s['v2']['at_optimum']} | {i['more']} / {i['same']} / {i['less']} |")
    for n in sizes:
        L.append(line(str(n), by[n]))
    L.append(line("**Muestras ajustadas** (el óptimo no puede cargar toda la muestra)", total_tight))
    L.append(line("**Todas**", total))
    L += ["", "## R2. Tiempos y comprobaciones, por tamaño de la muestra", "",
          "| Cajas en la muestra | Segundos del heurístico base: mediana (máximo) | Segundos del heurístico con mejora: mediana (máximo) | Segundos del óptimo con HiGHS: mediana (máximo) | Variables del modelo: mediana (máximo) | Óptimo probado (volumen y FBE) | El óptimo en volumen y el óptimo en FBE cargan lo mismo | Gurobi repitió el óptimo: muestras (coinciden) | Óptimo alcanzado con apoyo completo (certificado) |",
          "|---|---|---|---|---|---|---|---|---|"]

    def line2(label, s):
        b, m, g = s["v0"], s["v2"], s["gurobi"]
        return (f"| {label} | {es(b['seconds']['median'], 4)} ({es(b['seconds']['max'], 4)}) | {es(m['seconds']['median'], 4)} ({es(m['seconds']['max'], 4)}) | "
                f"{es(s['optimum_seconds']['median'], 2)} ({es(s['optimum_seconds']['max'], 2)}) | {es(s['variables']['median'], 0)} ({es(s['variables']['max'], 0)}) | "
                f"{s['optimum_proven']} | {s['same_optimum_volume_and_fbe']} | {g['run']} ({g['same_optimum']}) | {s['certificate_supported']} |")
    for n in sizes:
        L.append(line2(str(n), by[n]))
    L.append(line2("**Todas**", total))
    L += ["", f"## R3. Muestras ajustadas según cuántas cajas T trae la muestra (lo que el módulo de 12,5 cm deja cargar: {es(module, 2)} litros)", "",
          "| Cajas T en la muestra | Muestras | Litros del óptimo por encima de lo que deja el módulo, media | Gap del heurístico con mejora: media (mediana; máximo) | Muestras en que el con mejora llega al óptimo | Gap del heurístico base: media (mediana; máximo) |",
          "|---|---|---|---|---|---|"]
    for r in teff:
        L.append(f"| {r['t_boxes']} | {r['instances']} | {es(r['optimum_minus_module_liters'], 1)} | {gstr(r['v2_gap'])} | {r['v2_at_optimum']} | {gstr(r['v0_gap'])} |")
    out = {"sizes": {str(n): v for n, v in by.items()}, "tight": total_tight, "all": total, "t_effect": teff, "module_liters": module}
    # the module ceiling of one row, worked out from the geometry, and what one T box adds to it
    import gap as first
    import gap_flights
    cat = {t: {"length": v[0], "width": v[1], "height": v[2]} for t, v in first.CATALOG.items()}
    geo = gap_flights.geometry(cat)
    analytic = 100.0 * geo["g"] * sum(b["module"] * b["layers"] for b in geo["bands"]) / 1e3
    per_t = (cat["T"]["width"] - cat["H"]["width"]) * 100.0 * cat["T"]["height"] / 1e3
    big = [d for d in tg if d["n"] >= 100]
    out["module_ceiling"] = {"liters_from_geometry": analytic, "least_loaded_by_improvement_in_samples_of_100_or_more": module,
                             "share_of_row": analytic / ds[0]["row_liters"], "liters_per_t_box": per_t, "samples_of_100_or_more": len(big),
                             "optimum_equals_module_plus_t_boxes": sum(abs(d["optimum_volume"]["liters"] - (analytic + per_t * d["demand"].get("T", 0))) < 1e-6 for d in big),
                             "improvement_below_module": sum(d["heuristics"]["v2"]["liters"] < analytic - 1e-6 for d in big),
                             "improvement_exactly_module": sum(abs(d["heuristics"]["v2"]["liters"] - analytic) < 1e-6 for d in big)}
    m = out["module_ceiling"]
    L += ["", f"Lo que deja el módulo, calculado con la geometría de la fila: {es(analytic, 2)} litros ({es(100 * m['share_of_row'], 1)}% de la fila). En las {len(big)} muestras de 100 cajas o más, "
              f"el óptimo es igual a ese volumen más {es(per_t, 1)} litros por cada caja T de la muestra en {m['optimum_equals_module_plus_t_boxes']}; el heurístico con mejora carga menos que ese volumen en "
              f"{m['improvement_below_module']} y exactamente ese volumen en {m['improvement_exactly_module']}."]
    old_path = HERE / "resultados_gap.jsonl"
    if old_path.exists():
        od = [json.loads(x) for x in old_path.read_text(encoding="utf8").splitlines() if x.strip()]
        g2 = lambda d: 100.0 * (d["optimum"]["liters"] - d["heuristics"]["v2"]["liters"]) / d["optimum"]["liters"]
        no_t = [d for d in od if "T" not in d["demand"]]
        with_t = [d for d in od if "T" in d["demand"]]
        out["first_version"] = {"instances": len(od), "without_t": len(no_t), "improvement_gap_max_without_t": max(g2(d) for d in no_t),
                                "improvement_gap_mean_with_t": st.mean(g2(d) for d in with_t),
                                "boxes_loaded_by_optimum": {str(n): st.median(d["optimum"]["boxes"] for d in od if d["n"] == n) for n in sorted({d["n"] for d in od})},
                                "optimum_fill_of_container": {str(n): st.median(d["optimum"]["liters"] / d["container_liters"] for d in od if d["n"] == n) for n in sorted({d["n"] for d in od})}}
        f = out["first_version"]
        L += ["", f"Primera versión (contorno escalado, `resultados_gap.jsonl`): de sus {len(od)} muestras, {len(no_t)} no traen cajas T; en ellas el gap máximo del heurístico con mejora es "
                  f"{es(f['improvement_gap_max_without_t'], 2)}%. En las {len(with_t)} que traen cajas T, su gap medio es {es(f['improvement_gap_mean_with_t'], 2)}%."]
    if flights:
        fl = flights["flights"]
        L += ["", "## R4. Techo de volumen de cada vuelo en las 22 posiciones y cuánto de ese techo alcanza cada heurístico", "",
              "Volumen usado sobre el de las 22 posiciones, con las cajas extra. Entre paréntesis, porcentaje del techo.", "",
              "| Vuelo | Cajas T sobre las cajas ofrecidas | Techo solo con el módulo | Techo | Vuelo real | Heurístico base, información completa | Heurístico con mejora, información completa | Heurístico base por camiones, media de 30 órdenes | Heurístico con mejora y manifiesto por camiones, media de 30 órdenes |",
              "|---|---|---|---|---|---|---|---|---|"]
        keys = ["base_full", "improvement_full", "base_trucks_mean", "improvement_manifest_trucks_mean"]
        for f, d in fl.items():
            name = f + (f" ({d['calibration_id']})" if d.get("calibration_id") else "") + ("" if d.get("criterion1") else " *")
            L.append(f"| {name} | {es(100 * d['t_share_of_boxes'], 1)}% | {es(100 * d['module_share'], 2)}% | {es(100 * d['ceiling_share'], 2)}% | {es(100 * d['runs']['real_flight'], 1)}% | "
                     + " | ".join(f"{es(100 * d['runs'][k], 2)}% ({es(100 * d['of_ceiling'][k], 1)}%)" for k in keys) + " |")
        rng = {k: [min(d["of_ceiling"][k] for d in fl.values()), st.mean(d["of_ceiling"][k] for d in fl.values()), max(d["of_ceiling"][k] for d in fl.values())] for k in keys}
        L.append(f"| **Porcentaje del techo: mínimo, media y máximo de los {len(fl)} vuelos** | | | | | " + " | ".join(f"{es(100 * v[0], 1)}%, {es(100 * v[1], 1)}% y {es(100 * v[2], 1)}%" for v in rng.values()) + " |")
        L += ["", "\\* Vuelo fuera del criterio 1 de la calibración del D3."]
        for f, d in flights.get("left_out", {}).items():          # rule of minimum load (research/batches/flight_set.py)
            labels = ("heurístico base con información completa", "heurístico con mejora con información completa", "heurístico base por camiones", "heurístico con mejora y manifiesto por camiones")
            L += ["", f"Fuera de la comparación por la regla de carga mínima (`research/batches/flight_set.py`; `claude/DECISIONES.md` 75), {f}: techo {es(100 * d['ceiling_share'], 2)}%; "
                      f"vuelo real {es(100 * d['runs']['real_flight'], 1)}%; "
                      + "; ".join(f"{label} {es(100 * d['runs'][k], 2)}% ({es(100 * d['of_ceiling'][k], 1)}% del techo)" for k, label in zip(keys, labels)) + ". No entra en la fila de resumen."]
        few = [d for d in fl.values() if d["t_share_of_boxes"] < 0.02]
        out["flights"] = {"flights": len(fl), "left_out": list(flights.get("left_out", {})), "of_ceiling_min_mean_max": rng, "above_ceiling": sum(len(d["above_ceiling"]) for d in fl.values()),
                          "ceiling_share_range": [min(d["ceiling_share"] for d in fl.values()), max(d["ceiling_share"] for d in fl.values())],
                          "flights_with_less_than_2pct_T": len(few),
                          "of_ceiling_min_when_less_than_2pct_T": {k: min(d["of_ceiling"][k] for d in few) for k in keys} if few else None,
                          "worst_order_of_ceiling": {"base": min(d["of_ceiling"]["base_trucks_min"] for d in fl.values()),
                                                     "improvement_manifest": min(d["of_ceiling"]["improvement_manifest_trucks_min"] for d in fl.values())},
                          "best_order_of_ceiling": {"base": max(d["of_ceiling"]["base_trucks_max"] for d in fl.values()),
                                                    "improvement_manifest": max(d["of_ceiling"]["improvement_manifest_trucks_max"] for d in fl.values())}}
    if check:
        out["ceiling_check"] = {"models": len(check), "equal": sum(r["equal"] for r in check), "not_proven": sum(r["status"] != "Optimal" for r in check),
                                "seconds_max": max(r["seconds"] for r in check)}
        tb = sorted({r["t_boxes"] for r in check})
        out["ceiling_check"]["t_boxes"] = tb
        L += ["", f"Comprobación del techo con el modelo exacto: {len(check)} modelos de una fila (las medidas de cada vuelo, con {', '.join(str(x) for x in tb[:-1])} y {tb[-1]} cajas T); "
                  f"el óptimo es igual al techo de una fila en {out['ceiling_check']['equal']} y no quedó probado en {out['ceiling_check']['not_proven']}."]
    if bigm_table:
        L += ["", "## R5. Hasta dónde llega el modelo por pares (big M) y el modelo de posiciones, en las muestras ajustadas de la primera versión", "", bigm_table]
    (HERE / "tablas_gap_real_es.md").write_text("\n".join(L) + "\n", encoding="utf8")
    (HERE / "resumen_gap_real.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf8")
    return out


def figures(ds: list, flights: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED})
    T = {"es": {"x": "Cajas en la muestra", "y": "Gap contra el óptimo (%)", "v0": "Heurístico base", "v2": "Heurístico con mejora",
                "title": "Gap contra el óptimo en una fila del contorno real", "sub": "Línea: media de 30 muestras. Puntos: cada muestra. Con 10 a 60 cajas entra todo y el gap es cero.",
                "fy": "Volumen usado en las 22 posiciones (%)", "fx": "Vuelo (de más lleno a más vacío)", "ceil": "Techo: ningún armado en filas carga más",
                "v2m": "Heurístico con mejora y manifiesto", "ft": "Volumen usado por camiones y techo de cada vuelo", "fs": "Media de 30 órdenes de llegada, con las cajas extra."},
         "en": {"x": "Boxes in the sample", "y": "Gap to the optimum (%)", "v0": "Base heuristic", "v2": "Heuristic with improvement",
                "title": "Gap to the optimum on one row of the real contour", "sub": "Line: mean of 30 samples. Dots: each sample. With 10 to 60 boxes everything fits and the gap is zero.",
                "fy": "Volume used in the 22 positions (%)", "fx": "Flight (fullest to emptiest)", "ceil": "Ceiling: no row arrangement loads more",
                "v2m": "Heuristic with improvement and manifest", "ft": "Volume used by trucks and ceiling of each flight", "fs": "Mean of 30 arrival orders, with the extra boxes."}}
    sizes = [n for n in sorted({d["n"] for d in ds}) if n >= 60]
    for lang, t in T.items():
        fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=200)
        rng = np.random.default_rng(0)
        for a, color, dx in (("v0", BLUE, -0.12), ("v2", ORANGE, 0.12)):
            means = []
            for i, n in enumerate(sizes):
                g = [gap(d, a) for d in ds if d["n"] == n]
                ax.scatter(i + dx + rng.uniform(-0.07, 0.07, len(g)), g, s=9, color=color, alpha=0.28, linewidths=0, zorder=2)
                means.append(st.mean(g))
            ax.plot([i + dx for i in range(len(sizes))], means, color=color, lw=2, marker="o", ms=5.5, mec="white", mew=1.2, zorder=3)
            ax.annotate(f"{t[a]}", (len(sizes) - 1 + dx, means[-1]), xytext=(10, 6 if a == "v0" else -3), textcoords="offset points", color=INK, fontsize=9.5, va="center")
            ax.scatter([len(sizes) - 1 + dx + 0.33], [means[-1] + (0.42 if a == "v0" else -0.2)], s=0)
        ax.set_xticks(range(len(sizes)), [str(n) for n in sizes])
        ax.set_xlim(-0.5, len(sizes) + 1.45)
        ax.set_ylim(-0.3, None)
        ax.set_xlabel(t["x"]); ax.set_ylabel(t["y"])
        ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        fig.suptitle(t["title"], x=0.01, ha="left", fontsize=12, color=INK, fontweight="bold")
        ax.set_title(t["sub"], loc="left", fontsize=8.5, color=MUTED, pad=8)
        fig.tight_layout(rect=(0, 0, 1, 0.97))
        fig.savefig(HERE / f"figura_gap_fila_{lang}.png")
        plt.close(fig)
        if not flights:
            continue
        fl = flights["flights"]
        names = list(fl)
        fig, ax = plt.subplots(figsize=(7.6, 4.3), dpi=200)
        x = np.arange(len(names))
        ceil = [100 * fl[f]["ceiling_share"] for f in names]
        ax.hlines(ceil, x - 0.36, x + 0.36, color=INK, lw=2, zorder=3, label=t["ceil"])
        ax.scatter(x - 0.13, [100 * fl[f]["runs"]["base_trucks_mean"] for f in names], s=34, color=BLUE, edgecolor="white", linewidths=1, zorder=4, label=t["v0"])
        ax.scatter(x + 0.13, [100 * fl[f]["runs"]["improvement_manifest_trucks_mean"] for f in names], s=34, color=ORANGE, edgecolor="white", linewidths=1, marker="D", zorder=4, label=t["v2m"])
        ax.set_xticks(x, names, rotation=90, fontsize=8)
        ax.set_ylim(88.5, 96.2)
        ax.set_xlabel(t["fx"]); ax.set_ylabel(t["fy"])
        ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.legend(loc="upper left", frameon=False, fontsize=8.5, ncol=1, labelcolor=INK)
        fig.suptitle(t["ft"], x=0.01, ha="left", fontsize=12, color=INK, fontweight="bold")
        ax.set_title(t["fs"], loc="left", fontsize=8.5, color=MUTED, pad=8)
        fig.tight_layout(rect=(0, 0, 1, 0.97))
        fig.savefig(HERE / f"figura_techo_vuelos_{lang}.png")
        plt.close(fig)


def main() -> int:
    ds = rows()
    fpath, cpath, bpath = HERE / "cota_vuelos.json", HERE / "cota_vuelos_check.json", HERE / "resultados_gap_bigm.jsonl"
    flights = json.loads(fpath.read_text(encoding="utf8")) if fpath.exists() else {}
    check = json.loads(cpath.read_text(encoding="utf8")) if cpath.exists() else []
    bigm = ""
    if bpath.exists():
        import contextlib
        import io

        import gap_bigm
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            gap_bigm.table()
        bigm = buf.getvalue().strip()
    out = tables(ds, flights, check, bigm)
    figures(ds, flights)
    a, tg = out["all"], out["tight"]
    print(f"{a['instances']} samples, optimum proven in {a['optimum_proven']}; tight {tg['instances']}: mean gap base {tg['v0']['gap_volume']['mean']:.2f}%, "
          f"improvement {tg['v2']['gap_volume']['mean']:.2f}%; heuristic above the optimum in {a['above_optimum']}")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    sys.path.insert(0, str(HERE.parent / "batches"))
    sys.exit(main())
