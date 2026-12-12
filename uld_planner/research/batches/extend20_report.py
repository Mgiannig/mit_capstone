"""Tables of ``extend20.py``: the analyses of ``run.py`` on the 20 flights.

Joins the runs of the four calibration flights (``resultados_trucks.json``,
``resultados_manifest.json``, ``resultados_blocks.json``, ``resultados_follow.json``,
``resultados_final.json``; C1 to C4 are F01, F02, F09 and F11) with those of the other
16 flights (``resultados_final_20.jsonl``, ``resultados_extra_20.jsonl``,
``resultados_follow_20.json``) and writes, for the 20 flights:

1. Heuristic with improvement without the manifest against the base heuristic, truck by
   truck (one truck per postharvest site, 30 arrival orders).
2. Heuristic with improvement with the manifest against without it (same orders).
3. Truck size: one and two trucks per site (30 orders), trucks capped at 500 and at 250
   boxes (10 orders).
4. Waiting: trucks planned in blocks of 2 and of 4 consecutive arrivals (10 orders).
5. Following a plan computed from the manifest (one and two trucks per site, 30 orders).
6. Computing times measured on one machine (``timing.py``).

Writes ``resumen_extra_20.json`` and ``tablas_extra_20_es.md``. A cell whose runs are not
all there shows the number of runs it has.

Usage (from uld_planner/):
    PYTHONPATH=src python research/batches/extend20_report.py
"""

from __future__ import annotations

import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import final20 as f20run  # noqa: E402
import flight_set as fs  # noqa: E402

SUMMARY = HERE / "resumen_extra_20.json"
TABLES = HERE / "tablas_extra_20_es.md"
SCENARIOS = ["one", "two", "cap500", "cap250"]
ES = {"one": "uno por poscosecha", "two": "dos por poscosecha", "cap500": "tope de 500 cajas", "cap250": "tope de 250 cajas"}
ALG = {"v0": "base", "v2": "con mejora", "v2m": "con mejora y manifiesto"}


def es(x, d: int = 1) -> str:
    if x is None:
        return "…"
    if isinstance(x, float):
        return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{x:,}".replace(",", ".") if isinstance(x, int) and not isinstance(x, bool) else str(x)


def span(v, d: int = 0) -> str:
    v = list(v)
    if not v:
        return "…"
    lo, hi = min(v), max(v)
    return es(lo, d) if lo == hi else f"{es(lo, d)} a {es(hi, d)}"


def table(head, rows) -> str:
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def records():
    """(flight, kind, scenario, k, seed, algorithm) -> measures; kind is full, trucks or blocks."""
    sc = f20run.scenarios()
    cal = {s["calibration_id"]: cid for cid, s in sc.items() if s.get("calibration_id")}
    out = {}
    load = lambda name: json.loads((HERE / name).read_text(encoding="utf8"))  # noqa: E731
    for key, v in load("resultados_trucks.json").items():
        p = key.split("|")
        for a in ("v0", "v2"):
            if p[1] == "full":
                out[(cal[p[0]], "full", None, None, None, a)] = v[a]
            else:
                out[(cal[p[0]], "trucks", p[1], None, int(p[2]), a)] = v[a]
    for key, v in load("resultados_manifest.json").items():
        c, s, seed = key.split("|")
        out[(cal[c], "trucks", s, None, int(seed), "v2m")] = v["v2m"]
    for key, v in load("resultados_blocks.json").items():
        c, s, k, seed = key.split("|")
        for a in ("v0", "v2"):
            out[(cal[c], "blocks", s, int(k[1:]), int(seed), a)] = v[a]
    for name, keys in (("resultados_final_20.jsonl", None), ("resultados_extra_20.jsonl", None)):
        path = HERE / name
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf8").splitlines():
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if "scenario" in r:
                out[(r["flight"], r["kind"], r["scenario"], r["k"], r["seed"], r["algorithm"])] = r
            elif r["kind"] == "full":
                out[(r["flight"], "full", None, None, None, r["algorithm"])] = r
            else:
                out[(r["flight"], "trucks", "one", None, r["seed"], r["algorithm"])] = r
    follow = {}
    for key, v in load("resultados_follow.json").items():
        p = key.split("|")
        follow[(cal[p[0]], *p[1:])] = v
    if (HERE / "resultados_follow_20.json").exists():
        for key, v in load("resultados_follow_20.json").items():
            follow[tuple(key.split("|"))] = v
    return sc, out, follow


def paired(rec, cid, scenario, x, y, seeds):
    """Arrival orders of ``scenario`` run with both algorithms: y against x."""
    rows = [(rec[(cid, "trucks", scenario, None, s, x)], rec[(cid, "trucks", scenario, None, s, y)]) for s in range(seeds)
            if (cid, "trucks", scenario, None, s, x) in rec and (cid, "trucks", scenario, None, s, y) in rec]
    d = {"orders": len(rows)}
    if rows:
        d.update(fewer=sum(b["contours"] < a["contours"] for a, b in rows), same=sum(b["contours"] == a["contours"] for a, b in rows),
                 more=sum(b["contours"] > a["contours"] for a, b in rows),
                 extra=statistics.mean(b["extra_loaded"] - a["extra_loaded"] for a, b in rows),
                 cg_fewer=sum(b["cg_outside"] < a["cg_outside"] for a, b in rows), cg_same=sum(b["cg_outside"] == a["cg_outside"] for a, b in rows),
                 cg_more=sum(b["cg_outside"] > a["cg_outside"] for a, b in rows),
                 left=sum(1 for a, b in rows if b["loaded"] < b["boxes"]))
    return d


def group(rec, cid, kind, scenario, k, alg, seeds):
    rows = [rec[(cid, kind, scenario, k, s, alg)] for s in range(seeds) if (cid, kind, scenario, k, s, alg) in rec]
    d = {"orders": len(rows)}
    if rows:
        d.update(trucks=sorted({r["trucks"] for r in rows}), contours=[min(r["contours"] for r in rows), max(r["contours"] for r in rows)],
                 contours_mean=statistics.mean(r["contours"] for r in rows), extra=statistics.mean(r["extra_loaded"] for r in rows),
                 left=sum(1 for r in rows if r["loaded"] < r["boxes"]))
    return d


def totals(flights: dict) -> dict:
    tot = lambda key, field: sum(f[key].get(field, 0) for f in flights.values())  # noqa: E731
    return {key: {field: tot(key, field) for field in ("orders", "fewer", "same", "more", "cg_fewer", "cg_same", "cg_more", "left")}
            for key in ("improvement_vs_base", "manifest_vs_no_manifest", "manifest_vs_base")}


def summary() -> dict:
    sc, rec, follow = records()
    out = {"flights": {}}
    for cid, s in sc.items():
        f = {"calibration_id": s.get("calibration_id"), "share": s["share_of_aircraft_target"]}
        f["improvement_vs_base"] = paired(rec, cid, "one", "v0", "v2", 30)
        f["manifest_vs_no_manifest"] = paired(rec, cid, "one", "v2", "v2m", 30)
        f["manifest_vs_base"] = paired(rec, cid, "one", "v0", "v2m", 30)
        f["sizes"] = {scn: {a: group(rec, cid, "trucks", scn, None, a, 30 if scn in ("one", "two") else 10) for a in ("v0", "v2")} for scn in SCENARIOS}
        f["sizes"]["two"]["v2m"] = group(rec, cid, "trucks", "two", None, "v2m", 10)
        f["waiting"] = {str(k): {a: (group(rec, cid, "trucks", "one", None, a, 10) if k == 1 else group(rec, cid, "blocks", "one", k, a, 10)) for a in ("v0", "v2")}
                        for k in (1, 2, 4)}
        fo = {}
        for name in ("v0", "v2"):
            plan = follow.get((cid, name, "plan"))
            if plan is None:
                continue
            fo[name] = {"plan_contours": plan["contours"]}
            for scn in ("one", "two"):
                rows = [follow[(cid, name, scn, str(seed))]["none"] for seed in range(30) if (cid, name, scn, str(seed)) in follow]
                if rows:
                    fo[name][scn] = {"orders": len(rows), "in_progress": [min(r["in_progress_max"] for r in rows), max(r["in_progress_max"] for r in rows)],
                                     "waiting_max": max(r["waiting_max"] for r in rows), "orders_without_waiting": sum(1 for r in rows if r["waiting_max"] == 0)}
        f["follow"] = fo
        out["flights"][cid] = f
    out["flights"], out["left_out"] = fs.split(out["flights"])          # rule of minimum load (flight_set.py)
    out["rule"] = {"min_share": fs.MIN_SHARE, "left_out": list(out["left_out"])}
    out["totals"] = totals(out["flights"])
    path = HERE / "tiempos_maquina.jsonl"
    if path.exists():
        rows = [json.loads(line) for line in path.read_text(encoding="utf8").splitlines() if line.strip()]
        assert {r["flight"] for r in rows} == set(out["flights"]) | set(out["left_out"])
        rows = [r for r in rows if r["flight"] in out["flights"]]
        g = defaultdict(list)
        for r in rows:
            g[(r["kind"], r["algorithm"])].append(r)
        out["times"] = {"machine": json.loads((HERE / "tiempos_maquina_info.json").read_text(encoding="utf8")), "groups": {
            f"{k}|{a}": {"runs": len(v), "flights": len({r["flight"] for r in v}), "seconds_median": statistics.median(r["seconds"] for r in v),
                         "seconds_min": min(r["seconds"] for r in v), "seconds_max": max(r["seconds"] for r in v),
                         "worst_truck_median": statistics.median(r["seconds_worst_truck"] for r in v), "worst_truck_max": max(r["seconds_worst_truck"] for r in v),
                         "trucks": [min(r["trucks"] for r in v), max(r["trucks"] for r in v)]} for (k, a), v in g.items()}}
    return out


def name(cid, f) -> str:
    return cid + (f" ({f['calibration_id']})" if f["calibration_id"] else "")


def t_paired(s, key) -> str:
    head = ["Vuelo", "Órdenes", "Usa menos PAG", "Igual", "Usa más", "Cajas extra, diferencia (media)", "PAG fuera de centro de gravedad: menos / igual / más"]
    rows = []
    for cid, f in s["flights"].items():
        d = f[key]
        rows.append([name(cid, f), d["orders"]] + ([d["fewer"], d["same"], d["more"], es(float(d["extra"])), f"{d['cg_fewer']} / {d['cg_same']} / {d['cg_more']}"]
                                                     if d["orders"] else ["…"] * 5))
    t = s["totals"][key]
    rows.append([f"**Los {len(s['flights'])} vuelos**" if len(s["flights"]) > 1 else "**Total**", t["orders"], t["fewer"], t["same"], t["more"], "", f"{t['cg_fewer']} / {t['cg_same']} / {t['cg_more']}"])
    return table(head, rows)


def cells(f, section, keys, alg, field, d: int = 0) -> str:
    out = []
    for k in keys:
        g = f[section][k].get(alg, {})
        if not g.get("orders"):
            out.append("…")
        elif field == "contours":
            out.append(span(g["contours"]))
        elif field == "trucks":
            out.append(span(g["trucks"]))
        else:
            out.append(es(float(g[field]), d))
    return " / ".join(out)


def t_sizes(s) -> str:
    head = ["Vuelo", "Camiones: uno / dos por poscosecha / tope 500 / tope 250", "PAG usadas, base", "PAG usadas, con mejora", "Cajas extra que entran, base (media)",
            "Cajas extra que entran, con mejora (media)", "Dos por poscosecha, con mejora y manifiesto: PAG usadas; cajas extra (media); órdenes"]
    rows = []
    for cid, f in s["flights"].items():
        m = f["sizes"]["two"]["v2m"]
        rows.append([name(cid, f), cells(f, "sizes", SCENARIOS, "v0", "trucks"), cells(f, "sizes", SCENARIOS, "v0", "contours"), cells(f, "sizes", SCENARIOS, "v2", "contours"),
                     cells(f, "sizes", SCENARIOS, "v0", "extra", 1), cells(f, "sizes", SCENARIOS, "v2", "extra", 1),
                     f"{span(m['contours'])}; {es(float(m['extra']))}; {m['orders']}" if m.get("orders") else "…"])
    return table(head, rows)


def t_waiting(s) -> str:
    head = ["Vuelo", "PAG usadas, base: de a 1 / 2 / 4 camiones", "PAG usadas, con mejora", "Cajas extra que entran, base (media)", "Cajas extra que entran, con mejora (media)", "Órdenes"]
    rows = []
    for cid, f in s["flights"].items():
        n = sorted({f["waiting"][k][a].get("orders", 0) for k in ("1", "2", "4") for a in ("v0", "v2")})
        rows.append([name(cid, f), cells(f, "waiting", ("1", "2", "4"), "v0", "contours"), cells(f, "waiting", ("1", "2", "4"), "v2", "contours"),
                     cells(f, "waiting", ("1", "2", "4"), "v0", "extra", 1), cells(f, "waiting", ("1", "2", "4"), "v2", "extra", 1), span(n)])
    return table(head, rows)


def t_follow(s) -> str:
    head = ["Vuelo", "PAG del plan: base / con mejora", "PAG en curso a la vez, un camión por poscosecha: plan base / plan con mejora (mínimo a máximo de los 30 órdenes)",
            "Ídem, dos camiones por poscosecha", "Cajas en espera (máximo de los 30 órdenes), un camión por poscosecha: plan base / plan con mejora",
            "Ídem, dos camiones por poscosecha"]
    rows = []
    for cid, f in s["flights"].items():
        fo = f["follow"]
        if not all(n in fo and sc in fo[n] for n in ("v0", "v2") for sc in ("one", "two")):
            rows.append([name(cid, f)] + ["…"] * 5)
            continue
        pair = lambda sc, g: " / ".join(g(fo[n][sc]) for n in ("v0", "v2"))  # noqa: E731
        rows.append([name(cid, f), f"{fo['v0']['plan_contours']} / {fo['v2']['plan_contours']}",
                     pair("one", lambda d: span(d["in_progress"])), pair("two", lambda d: span(d["in_progress"])),
                     pair("one", lambda d: str(d["waiting_max"])), pair("two", lambda d: str(d["waiting_max"]))])
    return table(head, rows)


def t_times(s) -> str:
    head = ["Llegada de la carga", "Algoritmo", "Corridas", "Camiones por vuelo", "Segundos de cálculo, vuelo entero: mediana (mínimo a máximo)",
            "Segundos, camión más lento: mediana (máximo)"]
    rows = []
    for key, label in (("full|v0", ("Información completa", "Heurístico base")), ("full|v2", ("Información completa", "Heurístico con mejora")),
                       ("trucks|v0", ("Por camiones", "Heurístico base")), ("trucks|v2m", ("Por camiones", "Heurístico con mejora y manifiesto"))):
        g = s["times"]["groups"].get(key)
        if g:
            rows.append([*label, g["runs"], "1" if key.startswith("full") else span(g["trucks"]),
                         f"{es(float(g['seconds_median']), 2)} ({es(float(g['seconds_min']), 2)} a {es(float(g['seconds_max']), 2)})",
                         "" if key.startswith("full") else f"{es(float(g['worst_truck_median']), 2)} ({es(float(g['worst_truck_max']), 2)})"])
    return table(head, rows)


def main() -> int:
    s = summary()
    SUMMARY.write_text(json.dumps(s, indent=1), encoding="utf8")
    n, codes = len(s["flights"]), ", ".join(s["left_out"])
    out = {**s, "flights": s["left_out"], "totals": totals(s["left_out"])}
    parts = [f"Las corridas de `run.py` que tenían solo los cuatro vuelos de calibración, en los {n} vuelos de la comparación (`extend20.py`). {fs.NOTE_ES} "
             f"Queda fuera {codes}, que va aparte en la tabla G. Mismos órdenes de llegada y mismo código. "
             "PAG usadas: para lo que voló. Cajas extra: las opcionales que todavía entran. Resultados preliminares.",
             "**Tabla A.** Heurístico con mejora sin el manifiesto contra el heurístico base, camión por camión, un camión por poscosecha.\n\n" + t_paired(s, "improvement_vs_base"),
             "**Tabla B.** Heurístico con mejora con el manifiesto contra sin el manifiesto, mismos órdenes.\n\n" + t_paired(s, "manifest_vs_no_manifest"),
             "**Tabla C.** Tamaño del camión. 30 órdenes con uno y con dos camiones por poscosecha y 10 con cada tope; los topes de 500 y 250 cajas no tienen fuente. "
             "En cada celda, los cuatro repartos en ese orden.\n\n" + t_sizes(s),
             "**Tabla D.** Esperar: los camiones se planifican de a uno, o juntando 2 o 4 que llegan seguidos. Un camión por poscosecha, los mismos 10 órdenes, sin el manifiesto.\n\n" + t_waiting(s),
             "**Tabla E.** Seguir un plan armado con el manifiesto antes del primer camión.\n\n" + t_follow(s)]
    if "times" in s:
        mch = s["times"]["machine"]
        parts.append(f"**Tabla F.** Tiempos de cálculo medidos en una sola máquina: {mch['processor']}, {mch['processors_available']} procesadores disponibles, "
                     f"{mch['system']}, Python {mch['python']}, un proceso. Los {n} vuelos; por camiones, los órdenes 0, 1 y 2. Es el tiempo del planificador; "
                     "no cuenta la lectura de los datos (`timing.py`).\n\n" + t_times(s))
    parts.append(f"**Tabla G.** Fuera de la comparación por la regla de carga mínima: {codes}. No entra en los totales ni en los tiempos de las tablas A a F. "
                 "Las mismas tablas A a E, con ese vuelo solo.\n\n" + "\n\n".join([t_paired(out, "improvement_vs_base"), t_paired(out, "manifest_vs_no_manifest"),
                                                                                 t_sizes(out), t_waiting(out), t_follow(out)]))
    TABLES.write_text("\n\n".join(parts) + "\n", encoding="utf8")
    t = s["totals"]["improvement_vs_base"]
    print(f"written: {SUMMARY.name}, {TABLES.name}; improvement against base: {t['orders']} orders, fewer contours {t['fewer']}, same {t['same']}, more {t['more']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
