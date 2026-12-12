"""Review of flight F20 (QT-3022 of 2026-04-30), the emptiest of the 20 candidate flights.

Reads the sponsor's files (data/flight_list.xlsx, data/awb_detail.xlsx), the flight table of
the calibration (calibration/vuelos.csv) and the stored summaries of the 20 flights, and
writes revision_f20.md: what the records say about each candidate flight (waybills,
departure times registered, waybills billed by gross weight) and how the main numbers
change when F20 is left out. No heuristic is run again and no result file is changed.

    PYTHONPATH=src python research/batches/review_f20.py
"""
from __future__ import annotations

import json
import statistics as st
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
PKG = HERE.parent.parent
DATA = PKG.parent / "data"
OUT = HERE / "revision_f20.md"
CAND = ["candidate", "C1", "C2", "C3", "C4"]
OUT_ID = "F20"
LOW_SHARE = 0.50  # share of the aircraft target used to list the emptiest flights
FAR_HOURS = 3.0  # registered departures further apart than this are listed


def es(v: float, d: int = 1) -> str:
    return f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def load():
    fl = pd.read_excel(DATA / "flight_list.xlsx", dtype=str)
    fl["awb"] = fl["awb"].str.strip()
    awb = pd.read_excel(DATA / "awb_detail.xlsx")
    awb["MAWB"] = awb["MAWB"].astype(str).str.strip()
    one = awb.drop_duplicates("MAWB").set_index("MAWB")
    one["dep"] = pd.to_datetime(one["Date_Departure"])
    table = pd.read_csv(PKG / "calibration" / "vuelos.csv")
    return fl, one, table


def records(fl, one, table) -> pd.DataFrame:
    info = {(r.date, r.flight): r for r in table.itertuples()}
    rows = []
    for (date, code), g in fl.groupby(["date", "no_vuelo"], sort=False):
        r = info[(date[:10], code)]
        if r.status not in CAND:
            continue
        w = one.reindex(list(dict.fromkeys(g["awb"])))
        boxes = int(r.F + r.H + r.Q + r.T + r.O)
        by_dep = [(t, len(x), float(x["AWB_Chargeable_Weight"].sum())) for t, x in w.groupby("dep")]
        rows.append({"date": date[:10], "code": code, "share": float(r.share_of_767_target), "waybills": len(w), "boxes": boxes,
                     "half_share": r.H / boxes, "by_dep": by_dep, "span_h": (w["dep"].max() - w["dep"].min()).total_seconds() / 3600,
                     "by_gross": int((w["AWB_Chargeable_Weight"] > w["AWB_Volume_Weight"] + 0.5).sum()),
                     "chw": float(r.chw_kg), "volumetric": float(r.volumetric_kg), "gross": float(r.gross_kg), "ids": list(w.index)})
    t = pd.DataFrame(rows).sort_values("share", ascending=False).reset_index(drop=True)
    t["id"] = [f"F{i + 1:02d}" for i in range(len(t))]
    return t


def stamp(t) -> str:
    return t.strftime("%d-%m %H:%M")


def main() -> int:
    fl, one, table = load()
    t = records(fl, one, table)
    f20 = t[t.id == OUT_ID].iloc[0]
    fin = json.loads((HERE / "resumen_final_20.json").read_text(encoding="utf8"))
    fin = {**fin["flights"], **fin.get("left_out", {})}          # the 20 candidate flights: those in the comparison and the one left out
    extra = json.loads((HERE / "resumen_extra_20.json").read_text(encoding="utf8"))
    extra = {**extra["flights"], **extra.get("left_out", {})}
    berries = json.loads((HERE.parent / "blueberries" / "resumen_20.json").read_text(encoding="utf8"))
    berries = berries["flights"] + berries.get("left_out", [])
    trucks = json.loads((HERE.parent / "blueberries" / "resumen_camiones_juntos_20.json").read_text(encoding="utf8"))
    trucks = {**trucks["flights"], **trucks.get("left_out", {})}
    target = float(table.chw_kg.iloc[0] / table.share_of_767_target.iloc[0])

    L = ["# Revisión del vuelo F20 (generado por review_f20.py; no editar a mano)", "",
         "Resultados preliminares. Nada de esto vuelve a correr un heurístico: lee los registros del sponsor y los resúmenes guardados de los 20 vuelos.", "",
         "## R1. Los 20 vuelos candidatos según los registros del sponsor", "",
         "| Vuelo | Fecha | Código | Carga sobre el objetivo del avión (CHW) | Guías | Cajas | Cajas H sobre el total | Horas de salida distintas registradas | Horas entre la primera y la última | Guías facturadas por peso bruto |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in t.itertuples():
        L.append(f"| {r.id} | {r.date} | {r.code} | {es(100 * r.share)}% | {r.waybills} | {es(r.boxes, 0)} | {es(100 * r.half_share, 0)}% | "
                 f"{len(r.by_dep)} ({'; '.join(stamp(x[0]) for x in r.by_dep)}) | {es(r.span_h)} | {r.by_gross} |")
    nxt = t.iloc[list(t.id).index(OUT_ID) - 1]
    low = table[table.share_of_767_target < LOW_SHARE].sort_values("share_of_767_target")
    L += ["", f"- {OUT_ID} es {f20.code} del {f20.date}: {f20.waybills} guías, {es(f20.boxes, 0)} cajas, {es(100 * f20.share)}% del objetivo del avión "
              f"({es(f20.chw, 0)} de {es(target, 0)} kg). El vuelo candidato que le sigue ({nxt.id}) está en {es(100 * nxt.share)}%.",
          f"- {f20.by_gross} de sus {f20.waybills} guías se facturan por peso bruto (bruto mayor que volumétrico): CHW {es(f20.chw, 0)} kg, volumétrico {es(f20.volumetric, 0)} kg, "
          f"bruto {es(f20.gross, 0)} kg. Vuelos candidatos con alguna guía facturada por peso bruto: {', '.join(t[t.by_gross > 0].id)}.",
          f"- De los {len(table)} vuelos de la lista, los que están por debajo del {es(100 * LOW_SHARE, 0)}% del objetivo del avión: "
          + "; ".join(f"{r.flight} del {r.date} ({es(100 * r.share_of_767_target)}%, estado en `vuelos.csv`: {r.status})" for r in low.itertuples()) + ".",
          "", "## R2. Vuelos candidatos cuyas guías figuran con más de una hora de salida", "",
          "La columna es `Date_Departure` de `awb_detail.xlsx`. Los archivos no dicen si es la salida real del avión o el momento en que se registró el despacho.", "",
          "| Vuelo | Código | Hora de salida registrada | Guías | CHW (kg) | Sobre el objetivo del avión | Otras guías de la lista con esa misma hora |",
          "|---|---|---|---|---|---|---|"]
    listed = fl.drop_duplicates("awb").set_index("awb")["no_vuelo"]
    for r in t.itertuples():
        if len(r.by_dep) < 2:
            continue
        for when, n, chw in r.by_dep:
            same = one[(one["dep"] == when) & ~one.index.isin(r.ids)]
            other = listed.reindex(same.index).dropna().value_counts()
            L.append(f"| {r.id} | {r.code} | {stamp(when)} | {n} | {es(chw, 0)} | {es(100 * chw / target)}% | "
                     + ("; ".join(f"{c} de {k}" for k, c in other.items()) if len(other) else "ninguna") + " |")
    far = t[t.span_h > FAR_HOURS]
    L += ["", f"- Vuelos candidatos con más de {es(FAR_HOURS, 0)} horas entre la primera y la última salida registrada: {', '.join(far.id)}.",
          "", f"## R3. Qué cambia si {OUT_ID} queda fuera", "",
          f"| Medida | Los 20 vuelos | Sin {OUT_ID} (19 vuelos) |", "|---|---|---|"]

    ids = list(fin)
    rest = [i for i in ids if i != OUT_ID]

    def row(label, fn):
        L.append(f"| {label} | {fn(ids)} | {fn(rest)} |")

    def tr(i, a, key):
        return fin[i]["trucks_summary"][a][key]["mean"]

    def pct(x):
        return es(100 * x)

    row("Volumen que usó el vuelo real: mínimo a máximo", lambda s: f"{pct(min(fin[i]['real_volume'] for i in s))}% a {pct(max(fin[i]['real_volume'] for i in s))}%")
    row("Volumen que usó el vuelo real: media de los vuelos", lambda s: f"{pct(st.mean(fin[i]['real_volume'] for i in s))}%")
    for a, name in (("v0", "heurístico base"), ("v2m", "heurístico con mejora y manifiesto")):
        row(f"Volumen usado con el {name}, por camiones: mínimo a máximo", lambda s, a=a: f"{pct(min(tr(i, a, 'volume') for i in s))}% a {pct(max(tr(i, a, 'volume') for i in s))}%")
        row(f"Ganancia con el {name}, puntos: media de los vuelos (mínimo a máximo)",
            lambda s, a=a: f"{es(st.mean(tr(i, a, 'gain') for i in s))} ({es(min(tr(i, a, 'gain') for i in s))} a {es(max(tr(i, a, 'gain') for i in s))})")
        row(f"Ganancia con el {name}, puntos: mediana de los vuelos", lambda s, a=a: es(st.median(tr(i, a, "gain") for i in s)))
        row(f"Cajas extra con el {name}: media de los vuelos", lambda s, a=a: es(st.mean(tr(i, a, "extra") for i in s), 0))
        row(f"Cajas extra con el {name}: mediana de los vuelos", lambda s, a=a: es(st.median(tr(i, a, "extra") for i in s), 0))
        row(f"Cajas extra con el {name} sobre las cajas que volaron: media, mediana y máximo",
            lambda s, a=a: " ; ".join(f"{es(100 * f([tr(i, a, 'extra') / fin[i]['boxes'] for i in s]), 0)}%" for f in (st.mean, st.median, max)))
    row("Diferencia de ganancia entre los dos heurísticos, puntos: media de los vuelos (mínimo a máximo)",
        lambda s: f"{es(st.mean(fin[i]['v2m_gain_difference']['mean'] for i in s), 2)} ({es(min(fin[i]['v2m_gain_difference']['mean'] for i in s), 2)} a {es(max(fin[i]['v2m_gain_difference']['mean'] for i in s), 2)})")
    row("Órdenes de llegada en que el heurístico con mejora usa menos PAG", lambda s: f"{sum(fin[i]['v2m_fewer_contours_orders'] for i in s)} de {30 * len(s)}")
    row("Órdenes en que usa más PAG", lambda s: f"{sum(fin[i]['v2m_more_contours_orders'] for i in s)} de {30 * len(s)}")
    row("Vuelos con algún orden en que usa menos PAG", lambda s: f"{sum(fin[i]['v2m_fewer_contours_orders'] > 0 for i in s)} de {len(s)}")
    row("Órdenes en que deja entrar más cajas extra", lambda s: f"{sum(fin[i]['v2m_more_extra_orders'] for i in s)} de {30 * len(s)}")
    row("Vuelos fuera del criterio 1 de la calibración", lambda s: f"{sum(not fin[i]['criterion1'] for i in s)} de {len(s)}")
    row("Vuelos que cumplen el criterio 4 (heurístico base, información completa)", lambda s: f"{sum(fin[i]['criteria_full_v0']['c4'] for i in s)} de {len(s)}")
    for a, name in (("v0", "heurístico base"), ("v2", "heurístico con mejora sin manifiesto")):
        row(f"Cajas extra, {name}, un camión por poscosecha: media de los vuelos", lambda s, a=a: es(st.mean(extra[i]["sizes"]["one"][a]["extra"] for i in s)))
    bmax = {f["id"]: f for f in berries}
    for a, name in (("v0", "heurístico base"), ("v2", "heurístico con mejora")):
        row(f"Pallets de arándano con información completa, {name}: mínimo a máximo (mediana)",
            lambda s, a=a: f"{min(bmax[i]['max'][a] for i in s)} a {max(bmax[i]['max'][a] for i in s)} ({es(st.median(bmax[i]['max'][a] for i in s))})")
    row("Vuelos en que entran 8 pallets de arándano o más (heurístico con mejora)", lambda s: f"{sum(bmax[i]['max']['v2'] >= 8 for i in s)} de {len(s)}")
    row("Vuelos en que lo que frena a los pallets de arándano es el tope de 44 y no el espacio", lambda s: f"{sum(bmax[i]['stop'] != 'space' for i in s)} de {len(s)}")
    row("Pallets de arándano que entran en todos los casos, por camiones (heurístico base)", lambda s: f"{min(trucks[i]['v0']['always'] for i in s)} a {max(trucks[i]['v0']['always'] for i in s)}")
    row("Casos en que entran N pallets o más, por camiones (heurístico base)",
        lambda s: f"{es(100 * min(trucks[i]['v0']['share_before'] for i in s), 0)}% a {es(100 * max(trucks[i]['v0']['share_before'] for i in s), 0)}%")
    x = fin[OUT_ID]
    xb = tr(OUT_ID, "v0", "extra")
    L += ["", f"- En {OUT_ID} el heurístico base suma {es(xb, 0)} cajas extra de media por orden: {es(xb / x['boxes'], 2)} veces las {es(x['boxes'], 0)} cajas que volaron en las 22 posiciones, "
              f"y {es(100 * xb / sum(tr(i, 'v0', 'extra') for i in ids))}% de las cajas extra de los 20 vuelos.",
          f"- En {OUT_ID} los dos heurísticos usan las mismas PAG en los 30 órdenes sorteados ({x['distinct_orders']} distintos, con {x['trucks']} camiones): "
          f"{', '.join(f'{k} en {v}' for k, v in x['trucks_summary']['v0']['contours'].items())} con el base y "
          f"{', '.join(f'{k} en {v}' for k, v in x['trucks_summary']['v2m']['contours'].items())} con el de mejora."]
    L += ["", "## R4. Cuánto mueve cada vuelo las medias (heurístico base, por camiones)", "",
          "Cada fila dice cómo quedan las medias si se saca solo ese vuelo de los 20.", "",
          "| Vuelo | Carga sobre el objetivo del avión | Volumen que usó el vuelo real | Camiones | Dentro del criterio 1 | Ganancia (puntos) | Cajas extra sobre lo que voló | Ganancia media de los otros 19 | Cajas extra medias de los otros 19 |",
          "|---|---|---|---|---|---|---|---|---|"]
    for i in ids:
        others = [k for k in ids if k != i]
        L.append(f"| {i} | {pct(fin[i]['share'])}% | {pct(fin[i]['real_volume'])}% | {fin[i]['trucks']} | {'sí' if fin[i]['criterion1'] else 'no'} | {es(tr(i, 'v0', 'gain'))} | "
                 f"{es(100 * tr(i, 'v0', 'extra') / fin[i]['boxes'], 0)}% | {es(st.mean(tr(k, 'v0', 'gain') for k in others))} | {es(st.mean(tr(k, 'v0', 'extra') for k in others), 0)} |")
    L += ["", f"- Con los 20 vuelos: ganancia media {es(st.mean(tr(k, 'v0', 'gain') for k in ids))} puntos y {es(st.mean(tr(k, 'v0', 'extra') for k in ids), 0)} cajas extra de media."]
    OUT.write_text("\n".join(L) + "\n", encoding="utf8")
    print("written", OUT.name, "|", OUT_ID, f20.code, f20.date, "| departures", [(stamp(a), n, round(c)) for a, n, c in f20.by_dep], "| span", round(f20.span_h, 1), "h | by gross", f20.by_gross)
    return 0


if __name__ == "__main__":
    sys.exit(main())
