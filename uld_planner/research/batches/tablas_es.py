"""Tablas en español de las corridas por camiones, para `claude/baches-camiones-resultados.md`.

Lee los JSON que escriben `run.py` y `variants.py` y escribe `tablas_es.json`: un texto
Markdown por tabla. Ningún número de ese documento se escribe a mano. Las tablas TF y TFc
son la comparación de la entrega final (`run.py final`); sus números quedan también en
`comparacion_final.json`.

Uso (desde uld_planner/):
    PYTHONPATH=src python research/batches/tablas_es.py
"""

from __future__ import annotations

import json
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import report as rp  # noqa: E402

tk = rp.tk
FLIGHTS = rp.FLIGHTS
REPARTO = {"one": "un camión por poscosecha", "two": "dos camiones por poscosecha", "cap500": "tope de 500 cajas", "cap250": "tope de 250 cajas"}
KW = {"one": {"per_site": 1}, "two": {"per_site": 2}, "cap500": {"cap": 500}, "cap250": {"cap": 250}}


def es(x, d: int = 0) -> str:
    """Número con coma decimal y punto de miles."""
    s = f"{x:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def rango(v, d: int = 1) -> str:
    v = list(v)
    if min(v) == max(v):
        return es(v[0], 0 if float(v[0]).is_integer() else d)
    return f"{es(st.mean(v), d)} ± {es(st.stdev(v), d)} ({es(min(v))} a {es(max(v))})"


def reparto_pag(v) -> str:
    v = list(v)
    if len(set(v)) == 1:
        return f"{v[0]} en las {len(v)}"
    return ", ".join(f"{k} en {v.count(k)}" for k in sorted(set(v)))


def tabla(head, rows) -> str:
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def main() -> int:
    tr = rp.load("resultados_trucks*.json")
    for k, v in rp.load("resultados_manifest*.json").items():   # heurístico con mejora y manifiesto, mismos órdenes
        tr[k]["v2m"] = v["v2m"]
    ALG = {"v0": "heurístico base", "v2": "heurístico con mejora", "v2m": "heurístico con mejora y manifiesto"}

    def algs(ks):
        return [a for a in ALG if ks and all(a in tr[k] for k in ks)]
    fo = rp.load("resultados_follow*.json")
    bl = rp.load("resultados_blocks*.json")
    best = rp.load("resultados_best.json")
    sc = tk.scenarios()
    T = {}

    def keys(cid, s):
        return sorted((k for k in tr if k.startswith(f"{cid}|{s}|")), key=lambda k: int(k.split("|")[2]))

    # T1: camiones por vuelo
    rows = []
    for cid in FLIGHTS:
        for s in KW:
            sizes = sorted(sum(b["boxes"].values()) for b in tk.trucks(cid, **KW[s]))
            rows.append([cid, es(sum(sizes)), REPARTO[s], len(sizes), es(sizes[-1]), es(st.median(sizes)), es(sizes[0]), f"{es(100 * sizes[-1] / sum(sizes), 1)}%"])
    T["T1"] = tabla(["Vuelo", "Cajas en las 22 posiciones", "Reparto", "Camiones", "Camión más grande", "Mediana", "Camión más chico", "El más grande sobre el vuelo"], rows)

    # T2 y T3: resultado principal
    for name, s in (("T2", "one"), ("T3", "two")):
        rows = []
        for cid in FLIGHTS:
            f, ks = tr[f"{cid}|full"], keys(cid, s)
            rows.append([cid, "Información completa, heurístico base", f["v0"]["contours"], f["v0"]["extra_loaded"], f["v0"]["cg_outside"], ""])
            for a in algs(ks):
                lab = ALG[a]
                r = [tr[k][a] for k in ks]
                assert all(x["loaded"] == x["boxes"] for x in r)
                rows.append([cid, f"Por camiones, {lab} ({len(r)} órdenes)", reparto_pag(x["contours"] for x in r), rango(x["extra_loaded"] for x in r),
                             es(st.mean(x["cg_outside"] for x in r), 2), max(x["open_between_trucks"] for x in r)])
            rows.append([cid, "Información completa, heurístico con mejora", f["v2"]["contours"], f["v2"]["extra_loaded"], f["v2"]["cg_outside"], ""])
        T[name] = tabla(["Vuelo", "Llegada y algoritmo", "PAG usadas", "Cajas extra que todavía entran", "PAG fuera de centro de gravedad (media)",
                         "PAG abiertas entre camiones (máximo)"], rows)

    # T4: comparaciones apareadas, mismos órdenes
    def apareada(x, y, escenarios):
        rows = []
        for cid in FLIGHTS:
            for s in escenarios:
                ks = keys(cid, s)
                if x not in algs(ks):
                    continue
                dc = [tr[k][x]["contours"] - tr[k][y]["contours"] for k in ks]
                dx = [tr[k][x]["extra_loaded"] - tr[k][y]["extra_loaded"] for k in ks]
                dg = [tr[k][x]["cg_outside"] - tr[k][y]["cg_outside"] for k in ks]
                rows.append([cid, REPARTO[s], len(ks), sum(d < 0 for d in dc), sum(d == 0 for d in dc), sum(d > 0 for d in dc), rango(dx),
                             f"{sum(d < 0 for d in dg)} / {sum(d == 0 for d in dg)} / {sum(d > 0 for d in dg)}"])
        return tabla(["Vuelo", "Reparto", "Órdenes", "Usa menos PAG", "Igual", "Usa más", "Cajas extra, diferencia",
                      "PAG fuera de centro de gravedad: menos / igual / más"], rows) if rows else ""

    T["T4"] = apareada("v2", "v0", ("one", "two"))
    T["T4m"] = apareada("v2m", "v2", ("one", "two"))
    T["T4m0"] = apareada("v2m", "v0", ("one", "two"))

    # T3m: dos camiones por poscosecha, los órdenes en que también se corrió el heurístico con mejora y manifiesto
    rows = []
    for cid in FLIGHTS:
        ks = [k for k in keys(cid, "two") if "v2m" in tr[k]]
        if not ks:
            continue
        lim = sc[cid]["equivalent_positions"] + 1
        for a in ALG:
            r = [tr[k][a] for k in ks]
            assert all(x["loaded"] == x["boxes"] and not x["other_violations"] for x in r)
            rows.append([cid, f"Por camiones, {ALG[a]}", len(r), reparto_pag(x["contours"] for x in r), rango(x["extra_loaded"] for x in r),
                         es(st.mean(x["cg_outside"] for x in r), 2), f"{sum(1 for x in r if x['contours'] <= lim)} de {len(r)}"])
    if rows:
        T["T3m"] = tabla(["Vuelo", "Algoritmo", "Órdenes", "PAG usadas", "Cajas extra que todavía entran", "PAG fuera de centro de gravedad (media)",
                          "Órdenes que cumplen el criterio 3"], rows)

    # T5: contra los vuelos reales
    rows = []
    cols = [(s, a) for s in ("one", "two") for a in ALG if all(a in algs(keys(c, s)) for c in FLIGHTS)]
    for cid in FLIGHTS:
        lim = sc[cid]["equivalent_positions"] + 1
        f = tr[f"{cid}|full"]
        row = [cid, es(sc[cid]["equivalent_positions"], 2), es(lim, 2)]
        row += [f"{f[a]['contours']} PAG: {'cumple' if f[a]['contours'] <= lim else 'no cumple'}" for a in ("v0", "v2")]
        for s, a in cols:
            r = [tr[k][a] for k in keys(cid, s)]
            row.append(f"{sum(1 for x in r if x['contours'] <= lim)} de {len(r)}")
        rows.append(row)
    T["T5"] = tabla(["Vuelo", "Posiciones equivalentes del vuelo real", "Límite (más una)", "Información completa, heurístico base", "Información completa, heurístico con mejora"]
                    + [f"Por camiones, {ALG[a]}, {'uno' if s == 'one' else 'dos'} por poscosecha" for s, a in cols], rows)

    # T6: seguir el plan del manifiesto, sin límite
    rows = []
    for cid in FLIGHTS:
        for a, lab in (("v0", "heurístico base"), ("v2", "heurístico con mejora")):
            for s in ("one", "two"):
                ks = [k for k in fo if k.startswith(f"{cid}|{a}|{s}|")]
                rows.append([cid, lab, fo[f"{cid}|{a}|plan"]["contours"], REPARTO[s], len(ks), rango(fo[k]["none"]["in_progress_max"] for k in ks),
                             rango(fo[k]["none"]["waiting_max"] for k in ks), sum(1 for k in ks if fo[k]["none"]["waiting_max"] == 0)])
    T["T6"] = tabla(["Vuelo", "Plan", "PAG del plan", "Reparto", "Órdenes", "PAG en curso a la vez (máximo de cada orden)",
                     "Cajas en espera (máximo de cada orden)", "Órdenes sin ninguna caja en espera"], rows)

    # T7: seguir el plan con un límite de PAG en curso (un camión por poscosecha)
    rows = []
    for cid in FLIGHTS:
        for a, lab in (("v0", "heurístico base"), ("v2", "heurístico con mejora")):
            ks = [k for k in fo if k.startswith(f"{cid}|{a}|one|")]
            row = [cid, lab]
            for lim in ("none", "8", "6", "4", "3"):
                w = [fo[k][lim]["waiting_max"] for k in ks]
                row.append(f"{es(st.mean(w))} (hasta {es(max(w))})")
            rows.append(row)
    T["T7"] = tabla(["Vuelo", "Plan", "Sin límite", "Hasta 8 PAG en curso", "Hasta 6", "Hasta 4", "Hasta 3"], rows)

    # T8: tamaño del camión
    rows = []
    for cid in FLIGHTS:
        for s in sorted(KW, key=lambda q: len(tk.trucks(cid, **KW[q]))):
            ks = keys(cid, s)
            n = len(tk.trucks(cid, **KW[s]))
            r0, r2 = [tr[k]["v0"] for k in ks], [tr[k]["v2"] for k in ks]
            rows.append([cid, REPARTO[s], n, len(ks), reparto_pag(x["contours"] for x in r0), reparto_pag(x["contours"] for x in r2),
                         es(st.mean(x["extra_loaded"] for x in r0), 1), es(st.mean(x["extra_loaded"] for x in r2), 1)])
    T["T8"] = tabla(["Vuelo", "Reparto", "Camiones", "Órdenes", "PAG usadas, v0", "PAG usadas, v2", "Cajas extra que entran, v0 (media)", "Cajas extra que entran, v2 (media)"], rows)

    # T9: esperar (bloques de camiones), mismos 10 órdenes
    if bl:
        rows = []
        for cid in FLIGHTS:
            n = len([k for k in bl if k.startswith(f"{cid}|one|k2|")])
            base = keys(cid, "one")[:n]
            for lab, recs in ((1, [tr[k] for k in base]), (2, [bl[f"{cid}|one|k2|{i}"] for i in range(n)]), (4, [bl[f"{cid}|one|k4|{i}"] for i in range(n)])):
                rows.append([cid, lab, n, reparto_pag(x["v0"]["contours"] for x in recs), es(st.mean(x["v0"]["extra_loaded"] for x in recs), 1),
                             reparto_pag(x["v2"]["contours"] for x in recs), es(st.mean(x["v2"]["extra_loaded"] for x in recs), 1)])
            f = tr[f"{cid}|full"]
            rows.append([cid, "todos (información completa)", 1, f["v0"]["contours"], f["v0"]["extra_loaded"], f["v2"]["contours"], f["v2"]["extra_loaded"]])
        T["T9"] = tabla(["Vuelo", "Camiones que se juntan antes de planificar", "Órdenes", "PAG usadas, v0", "Cajas extra que entran, v0 (media)",
                         "PAG usadas, v2", "Cajas extra que entran, v2 (media)"], rows)

    # T10: qué hizo la mejora
    rows = []
    for cid in FLIGHTS:
        for s, alg in [(s, a) for s in ("one", "two") for a in algs(keys(cid, s)) if a != "v0"]:
            r = [tr[k][alg] for k in keys(cid, s)]
            acc = lambda h: st.mean(x["accepted"].get(h, 0) for x in r)  # noqa: E731
            sh = lambda q: st.mean(x["rule_shares"].get(q, 0.0) for x in r)  # noqa: E731
            rows.append([cid, REPARTO[s], ALG[alg], es(st.mean(x["evaluations"] for x in r)), es(st.mean(x["moves"] for x in r), 1), es(acc("one:SPLIT"), 1),
                         es(acc("one:AREA"), 1), es(acc("one:V0"), 1), es(acc("tail:SPLIT") + acc("tail:AREA") + acc("tail:V0"), 1),
                         f"{es(100 * sh('V0'))}%", f"{es(100 * sh('SPLIT'))}%", f"{es(100 * sh('AREA'))}%"])
            assert all(x["never_worse_per_truck"] for x in r)
    T["T10"] = tabla(["Vuelo", "Reparto", "Algoritmo", "Reconstrucciones probadas", "Aceptadas", "ONE con SPLIT", "ONE con AREA", "ONE con V0", "TAIL (cualquier regla)",
                      "PAG que quedan con V0", "con SPLIT", "con AREA"], rows)

    # T11: tiempos
    rows = []
    for cid in FLIGHTS:
        for s, alg in [(s, a) for s in ("one", "two") for a in algs(keys(cid, s)) if a != "v0"]:
            r = [tr[k][alg] for k in keys(cid, s)]
            n = r[0]["trucks"]
            rows.append([cid, REPARTO[s], ALG[alg], n, es(st.mean(x["seconds"] for x in r), 1), es(max(x["seconds_worst_truck"] for x in r), 1),
                         es(120 / n, 1), es(360 / n, 1)])
    T["T11"] = tabla(["Vuelo", "Reparto", "Algoritmo", "Camiones", "Segundos de cálculo, vuelo entero (media)", "Segundos, camión más lento (máximo)",
                      "Minutos entre camiones si llegan parejo en 2 horas", "en 6 horas"], rows)

    # T12: primera mejora contra mejor mejora
    if best:
        rows = []
        for run, r in best.items():
            a, b = r["first"], r["best"]
            rows.append([run, f"{a['contours']} / {b['contours']}", f"{a['extra_loaded']} / {b['extra_loaded']}", f"{a['cg_outside']} / {b['cg_outside']}",
                         f"{es(a['evaluations'])} / {es(b['evaluations'])}", f"{es(a['seconds'], 1)} / {es(b['seconds'], 1)}", "sí" if r["same_score"] else "no"])
        T["T12"] = tabla(["Corrida", "PAG usadas", "Cajas extra cargadas", "PAG fuera de centro de gravedad", "Reconstrucciones probadas", "Segundos", "Mismo puntaje final"], rows)

    # TF y TFc: la comparación de la entrega final (sin heurístico, heurístico base, heurístico con mejora)
    fc = rp.final_comparison(tr)
    if fc:
        def pct(x, d=1):
            return f"{es(100 * x, d)}%"

        def fila(cid, etiqueta, r, share, corta=False):
            E = [x["extra"] for x in r]
            V = [x["volume"] for x in r]
            G = [x["gain"] for x in r]
            if corta:
                return [cid, etiqueta, reparto_pag(x["contours"] for x in r), es(st.mean(E)), pct(st.mean(V)), es(st.mean(G), 1)]
            return [cid, etiqueta, reparto_pag(x["contours"] for x in r), f"{es(st.mean(E))} ({es(min(E))} a {es(max(E))})",
                    es(fc[cid]["real"]["boxes"] + st.mean(E)), f"{pct(st.mean(V))} ({pct(min(V))} a {pct(max(V))})",
                    pct(share + st.mean(G) / 100), f"{es(st.mean(G), 1)} ({es(min(G), 1)} a {es(max(G), 1)})"]
        rows, cortas = [], []
        for cid in FLIGHTS:
            f = fc[cid]
            re = f["real"]
            sin_dato = f"sin dato ({re['positions']} posiciones; {es(re['equivalent_positions'], 2)} equivalentes por peso)"
            rows.append([cid, "Sin heurístico (vuelo real)", sin_dato, "0", es(re["boxes"]), pct(re["volume"]), pct(re["share"]), "0"])
            cortas.append([cid, "Sin heurístico (vuelo real)", "sin dato", "0", pct(re["volume"]), "0"])
            for a, lab in (("v0", "Heurístico base (el del D3), por camiones"), ("v2", "Heurístico con mejora sin el manifiesto, por camiones"),
                           ("v2m", "Heurístico con mejora y manifiesto, por camiones")):
                rows.append(fila(cid, lab, f["trucks"][a], re["share"]))
            cortas.append(fila(cid, "Heurístico base (el del D3)", f["trucks"]["v0"], re["share"], corta=True))
            cortas.append(fila(cid, "Heurístico con mejora", f["trucks"]["v2m"], re["share"], corta=True))
            for a, lab in (("v0", "Referencia: heurístico base con información completa (resultado del D3)"), ("v2", "Referencia: heurístico con mejora con información completa")):
                r = f["full"][a]
                rows.append([cid, lab, r["contours"], es(r["extra"]), es(re["boxes"] + r["extra"]), pct(r["volume"]), pct(re["share"] + r["gain"] / 100), es(r["gain"], 1)])
        T["TF"] = tabla(["Vuelo", "Alternativa", "PAG usadas para lo que voló", "Cajas extra que todavía entran", "Cajas en las 22 posiciones",
                         "Volumen usado en las 22 posiciones", "Carga del avión sobre el objetivo (CHW)", "Ganancia sobre el vuelo real (puntos)"], rows)
        T["TFc"] = tabla(["Vuelo", "Alternativa", "PAG usadas para lo que voló", "Cajas extra que entran (media)", "Volumen usado en las 22 posiciones (media)",
                          "Ganancia sobre el vuelo real (puntos, media)"], cortas)
        (HERE / "comparacion_final.json").write_text(json.dumps(fc, indent=1), encoding="utf8")

    (HERE / "tablas_es.json").write_text(json.dumps(T, indent=1, ensure_ascii=False), encoding="utf8")
    print("tablas:", ", ".join(T))
    return 0


if __name__ == "__main__":
    sys.exit(main())
