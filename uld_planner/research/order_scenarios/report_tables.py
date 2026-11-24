"""Markdown tables of the report (Spanish), straight from results/*.json. No number is typed by hand."""
import json
import statistics as st
from pathlib import Path

R = Path(__file__).resolve().parent / "results"
F = ["C1", "C2", "C3", "C4"]
NAMES = {"G_VOL": "Grandes primero, por volumen (regla del D3)", "G_AREA": "Grandes primero, por área de base", "G_LWH": "Más largas primero (largo, ancho, alto)",
         "G_ALTO": "Más altas primero", "G_PESO": "Más pesadas primero", "C_VOL": "Chicas primero, por volumen", "C_AREA": "Chicas primero, por área de base",
         "M_G_C": "Medianas, después grandes, después chicas", "M_C_G": "Medianas, después chicas, después grandes", "M_DIST": "Desde el tamaño mediano hacia los extremos"}
ID = {"G_VOL": "G1", "G_AREA": "G2", "G_LWH": "G3", "G_ALTO": "G4", "G_PESO": "G5", "C_VOL": "CH1", "C_AREA": "CH2", "M_G_C": "M1", "M_C_G": "M2", "M_DIST": "M3"}


def L(engine, f, r, tag=""):
    return json.loads((R / f"{engine}_{f}_R{r}{tag}.json").read_text())


def pc(x, d=1):
    return f"{100 * x:.{d}f}%".replace(".", ",")


def num(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


def obj(m):
    return (round(m["real_loaded_share"], 6), round(m["volume_share"], 6), -m["contours_used"], -m["contours_cg_out"])


def table(head, rows):
    print("| " + " | ".join(head) + " |")
    print("|" + "---|" * len(head))
    for r in rows:
        print("| " + " | ".join(str(c) for c in r) + " |")
    print()


def main():
    print("## T1 instancias")
    table(["Vuelo", "Tamaños de caja", "Cajas que volaron (R1)", "Cajas ofrecidas (R2)", "Volumen de lo que voló sobre las 22 PAG"],
          [[f, L("v1", f, 1)["sizes"], L("v1", f, 1)["boxes"], L("v1", f, 2)["boxes"], pc(L("v1", f, 1)["real_volume_share"])] for f in F])
    for engine in ("v0", "v1"):
        print(f"## T2 {engine} R1: cajas reales cargadas (PAG usadas)")
        table(["ID", "Orden"] + F, [[ID[k], NAMES[k]] + [f"{pc(L(engine, f, 1)['fixed'][k]['real_loaded_share'])} ({L(engine, f, 1)['fixed'][k]['contours_used']})" for f in F] for k in NAMES])
        print(f"## T3 {engine} R2: volumen cargado; entre paréntesis cajas reales cargadas si no es 100%")
        rows = []
        for k in NAMES:
            row = [ID[k], NAMES[k]]
            for f in F:
                m = L(engine, f, 2)["fixed"][k]
                row.append(pc(m["volume_share"]) + ("" if m["real_loaded_share"] > 1 - 1e-9 else f" ({pc(m['real_loaded_share'])})"))
            rows.append(row)
        table(["ID", "Orden"] + F, rows)
        print(f"## T3b {engine} R2: puesto de cada orden (1 = mejor) y promedio")
        rk = {k: [] for k in NAMES}
        for f in F:
            d = L(engine, f, 2)["fixed"]
            order = sorted(NAMES, key=lambda k: obj(d[k]), reverse=True)
            for i, k in enumerate(order):
                rk[k].append(i + 1)
        table(["ID", "Orden"] + F + ["Promedio"], [[ID[k], NAMES[k]] + rk[k] + [num(st.mean(rk[k]), 2)] for k in sorted(NAMES, key=lambda k: st.mean(rk[k]))])
        print(f"## T4 {engine}: PAG fuera de tolerancia de centro de gravedad (R1 / R2) y violaciones duras")
        table(["ID", "Orden"] + F, [[ID[k], NAMES[k]] + [f"{L(engine, f, 1)['fixed'][k]['contours_cg_out']} / {L(engine, f, 2)['fixed'][k]['contours_cg_out']}" for f in F] for k in NAMES])
        inv = sum(m["contours_invalid"] for f in F for r in (1, 2) for part in ("fixed", "fixed_mix") for m in L(engine, f, r)[part].values()) \
            + sum(m["contours_invalid"] for f in F for r in (1, 2) for m in L(engine, f, r)["random"]) + sum(L(engine, f, r)["search"]["contours_invalid"] for f in F for r in (1, 2))
        print("violaciones duras en fijos, mezcla, aleatorios y resultado de búsqueda:", inv, "\n")
        print(f"## T5 {engine}: 40 órdenes de tamaños al azar, R2 volumen min / mediana / max; y R1 órdenes que cargan todo")
        rows = []
        for f in F:
            v = [m["volume_share"] for m in L(engine, f, 2)["random"]]
            ok = sum(1 for m in L(engine, f, 1)["random"] if m["real_loaded_share"] > 1 - 1e-9)
            rl = min(m["real_loaded_share"] for m in L(engine, f, 1)["random"])
            rows.append([f, pc(min(v)), pc(st.median(v)), pc(max(v)), f"{ok} de 40", pc(rl)])
        table(["Vuelo", "R2 mínimo", "R2 mediana", "R2 máximo", "R1: órdenes que cargan todo lo que voló", "R1: peor caso, cajas reales cargadas"], rows)
        print(f"## T6 {engine}: mezcla (obligatorias y extra en un solo orden), R2: volumen (cajas reales cargadas)")
        table(["ID", "Orden"] + F, [[ID[k], NAMES[k]] + [f"{pc(L(engine, f, 2)['fixed_mix'][k]['volume_share'])} ({pc(L(engine, f, 2)['fixed_mix'][k]['real_loaded_share'])})" for f in F] for k in ("G_VOL", "G_AREA", "G_LWH")])
        print(f"## T7 {engine}: búsqueda R2")
        rows = []
        for f in F:
            b = L(engine, f, 2)
            best = max(b["fixed"], key=lambda k: obj(b["fixed"][k]))
            bf = b["fixed"][best]
            row = [f, f"{ID[best]} {pc(bf['volume_share'], 2)}"]
            s150 = [b["search"]["volume_share"]] + [L(engine, f, 2, t)["search"]["volume_share"] for t in ("_seed1", "_seed2") if (R / f"{engine}_{f}_R2{t}.json").exists()]
            row.append(" / ".join(pc(x, 2) for x in s150))
            s6 = L(engine, f, 2, "_ils600")["search"]
            row += [pc(s6["volume_share"], 2), num(100 * (min(s150) - bf["volume_share"]), 2) + " a " + num(100 * (max(s150 + [s6["volume_share"]]) - bf["volume_share"]), 2),
                    f"{s6['boxes_loaded'] - bf['boxes_loaded']:+d}", num(s6["fe_loaded"] - bf["fe_loaded"]), f"{bf['contours_cg_out']} → {s6['contours_cg_out']}"]
            rows.append(row)
        table(["Vuelo", "Mejor orden fijo", "Búsqueda, 150 pasos (semillas 0 / 1 / 2)", "Búsqueda, 600 pasos (semilla 0)", "Ganancia sobre el mejor fijo (puntos)", "Cajas (600 pasos contra mejor fijo)", "FE (ídem)", "PAG fuera de CG (fijo → búsqueda)"], rows)
        print(f"## T8 {engine}: búsqueda R1 (150 pasos): PAG usadas y fuera de CG, mejor fijo → búsqueda")
        rows = []
        for f in F:
            b = L(engine, f, 1)
            bf = b["fixed"][b["search"]["start"]]
            s = b["search"]
            rows.append([f, ID[b["search"]["start"]], f"{bf['contours_used']} → {s['contours_used']}", f"{bf['contours_cg_out']} → {s['contours_cg_out']}", pc(s["real_loaded_share"])])
        table(["Vuelo", "Orden de partida", "PAG usadas", "PAG fuera de CG", "Cajas reales cargadas"], rows)
    print("## T9 resumen R2")
    rows = []
    for f in F:
        v0, v1 = L("v0", f, 2), L("v1", f, 2)
        b0 = max(v0["fixed"], key=lambda k: obj(v0["fixed"][k]))
        s0, s1 = L("v0", f, 2, "_ils600")["search"], L("v1", f, 2, "_ils600")["search"]
        b1 = max(v1["fixed"], key=lambda k: obj(v1["fixed"][k]))
        rows.append([f, pc(v1["real_volume_share"]), pc(v0["fixed"]["G_VOL"]["volume_share"]) + ("" if v0["fixed"]["G_VOL"]["real_loaded_share"] > 1 - 1e-9 else " (no carga todo lo que voló)"),
                     f"{pc(v0['fixed'][b0]['volume_share'])} ({ID[b0]})", pc(s0["volume_share"]), pc(v1["fixed"]["G_AREA"]["volume_share"]), f"{pc(v1['fixed'][b1]['volume_share'])} ({ID[b1]})", pc(s1["volume_share"])])
    table(["Vuelo", "Lo que voló", "V0, regla del D3", "V0, mejor orden fijo", "V0 con búsqueda (600)", "V1, por área de base", "V1, mejor orden fijo", "V1 con búsqueda (600)"], rows)
    print("## T10 resumen R2 en FE y cajas")
    rows = []
    for f in F:
        v0, v1 = L("v0", f, 2), L("v1", f, 2)
        s1 = L("v1", f, 2, "_ils600")["search"]
        r1 = L("v1", f, 1)["fixed"]["G_AREA"]
        g = lambda m: f"{m['boxes_loaded']} cajas, {num(m['fe_loaded'], 0)} FE"
        rows.append([f, g(r1), g(v0["fixed"]["G_VOL"]), g(v0["fixed"]["G_LWH"]), g(v1["fixed"]["G_AREA"]), g(s1)])
    table(["Vuelo", "Lo que voló (R1 completo)", "V0, regla del D3", "V0, más largas primero", "V1, por área de base", "V1 con búsqueda (600)"], rows)
    print("## tiempos (s por corrida, mediana)")
    for engine in ("v0", "v1"):
        t = [m["secs"] for f in F for r in (1, 2) for m in L(engine, f, r)["fixed"].values()]
        print(engine, num(st.median(t), 2), num(min(t), 2), num(max(t), 2))
    n = sum(sum(1 for _ in (R / p.name).open()) for p in R.glob("*.jsonl"))
    print("corridas totales en los .jsonl:", n)


if __name__ == "__main__":
    main()
