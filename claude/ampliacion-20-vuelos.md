# Ampliación a los 20 vuelos de lo que seguía con cuatro

**Qué es.** Hasta el 6-dic, de todo lo que se corrió por camiones solo la comparación de la entrega final estaba en los 20 vuelos elegibles del D3 (`claude/comparacion-20-vuelos.md`). Lo demás seguía con los cuatro vuelos de calibración (C1 a C4): el heurístico con mejora sin el manifiesto, el tamaño del camión, esperar, seguir un plan armado con el manifiesto, los tiempos de cálculo y los arándanos por camiones. El 6-dic a la noche Mariano pidió ampliar todo a los 20 vuelos (`DECISIONES.md` 59 y 64). Este documento tiene esos resultados. Lo hizo Claude entre la noche del 6-dic y el 7-dic-2026.

**Desde el 9-dic F20 queda fuera de la comparación (`DECISIONES.md` 75; `claude/revision-f20.md`).** Regla de carga mínima: entra un vuelo con al menos el 50% del objetivo de CHW del avión, y F20 voló con el 28,3%. Este documento se regeneró el 9-dic: sus tablas y sus números son de los 19 vuelos de la comparación. Las corridas se hicieron con los 20 candidatos y no cambiaron; las de F20 están aparte, en la tabla G de `uld_planner/research/batches/tablas_extra_20_es.md` y al pie de `uld_planner/research/blueberries/tablas_camiones_juntos_20_es.md`. Donde el texto dice "los 16 vuelos nuevos" habla de las corridas que se hicieron, que incluyen a F20; en la comparación quedan 15.

**Nombres (`DECISIONES.md` 52).** "Heurístico base" es el heurístico del D3 y "heurístico con mejora" es el que le suma la fase de mejora (destruir y reconstruir). En el código y en los nombres de archivos siguen figurando como `v0` y `v2` (`v2m` cuando usa el manifiesto).

**Los 19 vuelos.** F01 a F19, del más lleno al más vacío. F01, F02, F09 y F11 son C1 a C4. Cinco quedan fuera del criterio 1 de la calibración del D3 (F05, F15, F16, F17 y F18; `claude/comparacion-20-vuelos.md`). Los 15 que no son de calibración no se usaron para diseñar ni ajustar ningún heurístico: el diseño quedó como estaba (`DECISIONES.md` 61). F20, el vigésimo candidato del D3, queda fuera por la regla de carga mínima.

**Estado.** Secciones 1 a 6: completas. Sección 7 (arándanos por camiones): heurístico base, completo; heurístico con mejora y manifiesto, completo con dos casos por orden: los 30 órdenes en los 19 vuelos.

Resultados preliminares; no son ahorros.

---

## 0. Resumen

1. **Sin el manifiesto, el heurístico con mejora nunca usa más PAG que el heurístico base** en los 570 órdenes de llegada (30 por vuelo): usa menos en 67 e igual en 503. Carga más cajas extra en los 19 vuelos (sección 2).
2. **El manifiesto suma sobre eso.** Con el manifiesto usa menos PAG que sin él en 84 de 570 órdenes y nunca más. Contra el heurístico base son 151 de 570, el mismo número de `claude/comparacion-20-vuelos.md` (sección 2).
3. **Con camiones más chicos entran menos cajas extra; la cantidad de PAG casi no cambia.** De media en los 19 vuelos, con el heurístico base entran 661 cajas extra con un camión por poscosecha y 621 con dos; con el heurístico con mejora, 730 y 685. Ninguna corrida deja sin cargar cajas de las que volaron (sección 3).
4. **Esperar suma poco y nunca resta PAG.** Juntar 2 o 4 camiones antes de planificar sube las cajas extra de 662 a 673 y 686 con el heurístico base, y de 731 a 744 y 755 con el heurístico con mejora (medias de los 19 vuelos; sección 4).
5. **Seguir un plan pide más PAG en curso a la vez:** hasta 16 (F14 y F16), contra hasta 13 planificando camión por camión (sección 5).
6. **Tiempos, medidos en una sola máquina.** El heurístico base tarda décimas de segundo por vuelo. El heurístico con mejora y manifiesto, por camiones, tarda 48,5 segundos por vuelo de mediana y 85,3 como máximo; el camión más lento, 6,5 segundos de mediana y 16,2 como máximo (sección 6).
7. **Arándanos por camiones.** Con el heurístico con mejora y manifiesto, en los 1.114 casos corridos entra más que con el heurístico base en 510, lo mismo en 604 y menos en 0. Lo que entra en todos los órdenes cuando el arándano llega después de toda la flor cambia en 4 vuelos; el momento en que llega el arándano mueve el resultado más que el heurístico (sección 7).

---

## 1. Qué se corrió y cómo

Las mismas corridas que `uld_planner/research/batches/run.py` hace sobre C1 a C4, con el mismo código y los mismos órdenes de llegada (las mismas semillas), sobre los 16 vuelos que no son de calibración. Los cuatro de calibración no se corrieron de nuevo: sus corridas son las que ya estaban guardadas (`resultados_trucks.json`, `resultados_manifest.json`, `resultados_blocks.json` y `resultados_follow.json`).

- **Script:** `uld_planner/research/batches/extend20.py`. Los camiones de cada vuelo los arma `scripts/trucks.py`, como en `final20.py`.
- **Corridas:** 2.880 en los 16 vuelos: 1.120 con el heurístico base, 1.600 con el heurístico con mejora sin el manifiesto y 160 con el manifiesto. Suman 5,5 horas de cálculo (3,2 del heurístico con mejora y 2,2 con el manifiesto), en la copia de trabajo de Claude, en dos núcleos. Además, "seguir el plan" en los 16 vuelos (`extend20.py follow`).
- **Qué es cada reparto.** Un camión por poscosecha es el modelo confirmado el 1-dic (`DECISIONES.md` 31). Dos camiones por poscosecha, y camiones con tope de 500 y de 250 cajas, son las variantes de `claude/baches-camiones-resultados.md`, sección 7.1. Los topes no tienen fuente.
- **Cuántos órdenes.** 30 con uno y con dos camiones por poscosecha; 10 con cada tope, con "esperar" y con el manifiesto en el reparto de dos camiones. Es lo mismo que tenían C1 a C4.
- **Tablas:** `extend20_report.py` junta las corridas de los 20 vuelos y escribe `tablas_extra_20_es.md` y `resumen_extra_20.json`.

**Comprobaciones.**

- Las filas de C1 de las tablas A, C, D y E dan lo mismo que las tablas de `claude/baches-camiones-resultados.md` (5.1, 7.1, 7.2 y 6.2), que salen de otro script (`tablas_es.py`).
- El total de la comparación con el manifiesto contra el heurístico base (151 de 570 órdenes con menos PAG) es el de `claude/comparacion-20-vuelos.md`.
- Dos tests nuevos (`uld_planner/tests/test_extend20.py`): F11 corrido como C4 da los camiones y las corridas guardadas de C4 en tres repartos, y la búsqueda de pallets de la sección 7 da el número de la grilla completa de C4. Con ellos, en la copia de Claude pasan 120 tests y se saltean 3 (los que piden los Excel del sponsor).
- En ninguna de las corridas quedan sin cargar cajas de las que volaron.

---

## 2. Heurístico con mejora sin el manifiesto, y lo que suma el manifiesto

**Tabla A.** Heurístico con mejora sin el manifiesto contra el heurístico base, camión por camión, un camión por poscosecha. "Usa menos PAG": órdenes de llegada en los que el heurístico con mejora usa menos PAG que el base para lo que voló. "Cajas extra": las opcionales que todavía entran después de cargar todo lo que voló.

| Vuelo | Órdenes | Usa menos PAG | Igual | Usa más | Cajas extra, diferencia (media) | PAG fuera de centro de gravedad: menos / igual / más |
|---|---|---|---|---|---|---|
| F01 (C1) | 30 | 0 | 30 | 0 | 40,1 | 11 / 19 / 0 |
| F02 (C2) | 30 | 2 | 28 | 0 | 40,8 | 25 / 5 / 0 |
| F03 | 30 | 0 | 30 | 0 | 25,1 | 0 / 17 / 13 |
| F04 | 30 | 0 | 30 | 0 | 64,1 | 11 / 18 / 1 |
| F05 | 30 | 3 | 27 | 0 | 59,2 | 4 / 22 / 4 |
| F06 | 30 | 0 | 30 | 0 | 90,3 | 9 / 21 / 0 |
| F07 | 30 | 0 | 30 | 0 | 83,3 | 18 / 10 / 2 |
| F08 | 30 | 0 | 30 | 0 | 56,0 | 4 / 20 / 6 |
| F09 (C3) | 30 | 29 | 1 | 0 | 82,8 | 1 / 11 / 18 |
| F10 | 30 | 5 | 25 | 0 | 92,6 | 18 / 10 / 2 |
| F11 (C4) | 30 | 0 | 30 | 0 | 65,5 | 22 / 8 / 0 |
| F12 | 30 | 0 | 30 | 0 | 82,5 | 7 / 19 / 4 |
| F13 | 30 | 0 | 30 | 0 | 42,1 | 7 / 20 / 3 |
| F14 | 30 | 13 | 17 | 0 | 103,6 | 11 / 17 / 2 |
| F15 | 30 | 14 | 16 | 0 | 102,8 | 2 / 12 / 16 |
| F16 | 30 | 1 | 29 | 0 | 83,1 | 2 / 28 / 0 |
| F17 | 30 | 0 | 30 | 0 | 90,6 | 12 / 18 / 0 |
| F18 | 30 | 0 | 30 | 0 | 52,4 | 4 / 23 / 3 |
| F19 | 30 | 0 | 30 | 0 | 52,8 | 21 / 7 / 2 |
| **Los 19 vuelos** | 570 | 67 | 503 | 0 |  | 189 / 305 / 76 |

**Qué se ve.**

- Nunca usa más PAG. Usa menos en 67 de 570 órdenes, repartidos en 7 vuelos (F02, F05, F09, F10, F14, F15 y F16). En los otros 12 vuelos usa las mismas PAG en los 30 órdenes.
- Carga más cajas extra en los 19 vuelos: entre 25,1 y 103,6 cajas más de media, según el vuelo.
- Centro de gravedad: deja menos PAG fuera de la tolerancia en 189 órdenes, las mismas en 305 y más en 76. No es una restricción en ninguno de los dos heurísticos (`claude/auditoria-heuristicos.md`, hallazgo 1).

**Tabla B.** Heurístico con mejora con el manifiesto contra sin el manifiesto, mismos órdenes.

| Vuelo | Órdenes | Usa menos PAG | Igual | Usa más | Cajas extra, diferencia (media) | PAG fuera de centro de gravedad: menos / igual / más |
|---|---|---|---|---|---|---|
| F01 (C1) | 30 | 0 | 30 | 0 | 4,5 | 11 / 14 / 5 |
| F02 (C2) | 30 | 15 | 15 | 0 | 10,5 | 3 / 26 / 1 |
| F03 | 30 | 0 | 30 | 0 | 5,5 | 2 / 28 / 0 |
| F04 | 30 | 0 | 30 | 0 | 14,5 | 8 / 17 / 5 |
| F05 | 30 | 0 | 30 | 0 | 12,8 | 6 / 21 / 3 |
| F06 | 30 | 0 | 30 | 0 | -5,9 | 12 / 17 / 1 |
| F07 | 30 | 3 | 27 | 0 | 15,5 | 8 / 22 / 0 |
| F08 | 30 | 0 | 30 | 0 | 22,4 | 18 / 12 / 0 |
| F09 (C3) | 30 | 1 | 29 | 0 | 26,5 | 2 / 25 / 3 |
| F10 | 30 | 8 | 22 | 0 | 12,1 | 6 / 22 / 2 |
| F11 (C4) | 30 | 17 | 13 | 0 | 22,0 | 1 / 29 / 0 |
| F12 | 30 | 0 | 30 | 0 | 16,1 | 17 / 12 / 1 |
| F13 | 30 | 26 | 4 | 0 | 40,2 | 22 / 8 / 0 |
| F14 | 30 | 14 | 16 | 0 | 29,6 | 4 / 14 / 12 |
| F15 | 30 | 0 | 30 | 0 | 46,9 | 5 / 24 / 1 |
| F16 | 30 | 0 | 30 | 0 | 11,9 | 1 / 28 / 1 |
| F17 | 30 | 0 | 30 | 0 | 0,0 | 0 / 30 / 0 |
| F18 | 30 | 0 | 30 | 0 | 28,8 | 13 / 15 / 2 |
| F19 | 30 | 0 | 30 | 0 | 18,6 | 4 / 26 / 0 |
| **Los 19 vuelos** | 570 | 84 | 486 | 0 |  | 143 / 390 / 37 |

**Qué se ve.**

- Con el manifiesto usa menos PAG en 84 de 570 órdenes (7 vuelos: F02, F07, F09, F10, F11, F13 y F14) y nunca más.
- Las cajas extra suben en casi todos los vuelos (hasta 46,9 de media). Bajan solo en F06 (5,9 cajas menos de media); no revisé por qué.
- Juntando las dos tablas: con el manifiesto, contra el heurístico base, usa menos PAG en 151 de 570 órdenes, las mismas en 419 y nunca más. Es la comparación de la entrega final (`claude/comparacion-20-vuelos.md`).

---

## 3. Tamaño del camión

No se sabe cuántas cajas trae un camión, y ya no se va a saber (`DECISIONES.md` 63). Por eso se prueba con cuatro repartos de las mismas cajas.

**Tabla C.** En cada celda van los cuatro repartos en este orden: un camión por poscosecha / dos por poscosecha / tope de 500 cajas / tope de 250 cajas. 30 órdenes con los dos primeros y 10 con cada tope. La última columna es el reparto de dos camiones con el manifiesto, en 10 órdenes.

| Vuelo | Camiones: uno / dos por poscosecha / tope 500 / tope 250 | PAG usadas, base | PAG usadas, con mejora | Cajas extra que entran, base (media) | Cajas extra que entran, con mejora (media) | Dos por poscosecha, con mejora y manifiesto: PAG usadas; cajas extra (media); órdenes |
|---|---|---|---|---|---|---|
| F01 (C1) | 13 / 26 / 15 / 23 | 21 / 21 a 22 / 21 / 21 a 22 | 21 / 21 a 22 / 21 / 21 | 153,2 / 120,7 / 148,2 / 126,0 | 193,4 / 149,5 / 193,9 / 163,3 | 21; 188,1; 10 |
| F02 (C2) | 17 / 34 / 22 / 32 | 21 / 21 / 21 / 21 | 20 a 21 / 21 / 20 a 21 / 21 | 304,8 / 264,4 / 281,7 / 231,5 | 345,6 / 322,6 / 346,2 / 304,3 | 20 a 21; 352,3; 10 |
| F03 | 12 / 24 / 15 / 21 | 21 / 21 / 21 / 21 | 21 / 21 / 21 / 21 | 167,6 / 147,0 / 168,5 / 159,7 | 192,7 / 169,6 / 189,4 / 173,4 | 21; 198,9; 10 |
| F04 | 15 / 30 / 19 / 28 | 20 / 21 / 20 a 21 / 21 | 20 / 20 / 20 / 20 a 21 | 275,0 / 247,0 / 265,5 / 241,1 | 339,1 / 306,8 / 329,2 / 292,7 | 20; 346,9; 10 |
| F05 | 21 / 42 / 24 / 32 | 20 a 21 / 20 a 21 / 20 a 21 / 21 | 20 / 20 a 21 / 20 / 20 a 21 | 261,4 / 228,1 / 244,4 / 225,4 | 320,6 / 262,6 / 310,6 / 255,9 | 20; 305,6; 10 |
| F06 | 12 / 24 / 14 / 21 | 20 / 20 / 20 / 20 | 20 / 20 / 20 / 20 | 325,2 / 298,7 / 317,0 / 290,9 | 415,6 / 374,4 / 419,0 / 366,5 | 20; 384,8; 10 |
| F07 | 17 / 34 / 21 / 30 | 20 / 20 / 20 / 20 | 20 / 20 / 19 a 20 / 20 | 441,4 / 382,6 / 419,9 / 384,1 | 524,7 / 472,8 / 527,9 / 465,1 | 20; 515,8; 10 |
| F08 | 18 / 36 / 20 / 25 | 20 / 20 / 20 / 20 | 20 / 20 / 20 / 20 | 336,8 / 290,0 / 326,1 / 314,1 | 392,9 / 338,4 / 381,5 / 363,0 | 20; 413,5; 10 |
| F09 (C3) | 13 / 26 / 18 / 25 | 20 / 20 / 20 / 20 | 19 a 20 / 19 a 20 / 19 / 19 a 20 | 414,5 / 370,4 / 391,2 / 376,7 | 497,2 / 456,6 / 493,9 / 463,4 | 19; 525,8; 10 |
| F10 | 17 / 34 / 19 / 25 | 20 / 20 / 20 / 20 | 19 a 20 / 20 / 19 a 20 / 20 | 398,0 / 353,3 / 380,7 / 358,6 | 490,6 / 428,5 / 468,0 / 452,7 | 19 a 20; 487,4; 10 |
| F11 (C4) | 11 / 21 / 17 / 24 | 19 / 19 / 19 / 19 | 19 / 19 / 19 / 19 | 628,2 / 583,9 / 595,9 / 572,0 | 693,7 / 654,9 / 690,7 / 641,0 | 18 a 19; 711,3; 10 |
| F12 | 12 / 24 / 15 / 24 | 19 / 19 / 19 / 19 | 19 / 19 / 19 / 19 | 642,3 / 590,9 / 629,2 / 598,2 | 724,9 / 656,4 / 709,6 / 668,4 | 19; 724,6; 10 |
| F13 | 21 / 42 / 23 / 29 | 19 / 19 / 19 / 19 | 19 / 19 / 19 / 19 | 481,4 / 460,6 / 481,7 / 481,9 | 523,5 / 496,2 / 518,9 / 515,0 | 18 a 19; 563,4; 10 |
| F14 | 19 / 37 / 21 / 25 | 18 / 18 / 18 / 18 | 17 a 18 / 18 / 17 a 18 / 17 a 18 | 690,3 / 657,9 / 682,6 / 665,8 | 793,9 / 756,6 / 775,7 / 761,3 | 17 a 18; 826,8; 10 |
| F15 | 22 / 44 / 23 / 27 | 16 a 17 / 17 / 16 a 17 / 16 a 17 | 16 / 16 a 17 / 16 / 16 | 1.068,6 / 989,5 / 1.061,4 / 1.031,6 | 1.171,4 / 1.049,1 / 1.164,1 / 1.114,2 | 16; 1.196,1; 10 |
| F16 | 13 / 26 / 17 / 22 | 16 a 17 / 16 a 17 / 16 / 16 | 16 / 16 / 16 / 16 | 994,5 / 972,1 / 986,9 / 976,3 | 1.077,6 / 1.053,3 / 1.061,8 / 1.062,5 | 16; 1.072,0; 10 |
| F17 | 2 / 3 / 9 / 16 | 16 / 16 / 16 / 16 | 16 / 16 / 16 / 16 | 1.368,4 / 1.357,1 / 1.320,1 / 1.288,9 | 1.459,0 / 1.454,2 / 1.454,3 / 1.455,7 | 16; 1.456,1; 10 |
| F18 | 15 / 30 / 17 / 23 | 14 / 15 / 14 a 15 / 14 a 15 | 14 / 14 a 15 / 14 / 14 a 15 | 1.589,5 / 1.532,8 / 1.563,6 / 1.538,5 | 1.641,9 / 1.591,7 / 1.638,0 / 1.583,3 | 14; 1.650,1; 10 |
| F19 | 10 / 20 / 13 / 17 | 13 / 13 / 13 / 13 | 13 / 13 / 13 / 13 | 2.016,9 / 1.955,4 / 1.972,9 / 1.961,2 | 2.069,7 / 2.013,7 / 2.061,7 / 2.034,8 | 13; 2.059,5; 10 |

**Qué se ve.**

- **Cajas extra.** Con camiones más chicos entran menos. Medias de los 19 vuelos, heurístico base: 660,9 con un camión por poscosecha, 621,2 con dos, 644,1 con tope de 500 y 622,2 con tope de 250. Heurístico con mejora: 729,9, 684,6, 722,9 y 691,4. Con dos camiones por poscosecha entran menos cajas extra que con uno en 19 de los 19 vuelos con el heurístico base y en 19 con el heurístico con mejora. Las medias con tope son de 10 órdenes y las otras de 30.
- **PAG usadas.** Casi no cambian. El máximo de PAG usadas sube respecto de un camión por poscosecha en 3 vuelos con dos camiones, en 2 con tope de 500 y en 3 con tope de 250 (heurístico base); con el heurístico con mejora, en 4, 0 y 3.
- **Con mejora, en los cuatro repartos, entra más que con el base.** La diferencia entre heurísticos es mayor que la diferencia entre repartos.
- **Dos camiones por poscosecha con el manifiesto** (190 órdenes: 10 por vuelo). Contra el mismo reparto sin el manifiesto usa menos PAG en 45, las mismas en 145 y más en 0; entran 52,4 cajas extra más de media. Contra el heurístico base usa menos PAG en 88 y más en 0.
- **Nada queda sin cargar.** En las corridas de los cuatro repartos todas las cajas que volaron quedan a bordo (cajas sin cargar: 0).

---

## 4. Esperar: juntar camiones antes de planificar

En vez de planificar cada camión cuando llega, se juntan los que llegan seguidos, de a 2 o de a 4, y se planifican juntos. Es la misma prueba de `claude/baches-camiones-resultados.md`, sección 7.2: un camión por poscosecha, sin el manifiesto, los mismos 10 órdenes en los tres casos. No se traduce a minutos: los datos no traen horas de llegada.

**Tabla D.** En cada celda: de a 1 camión / de a 2 / de a 4.

| Vuelo | PAG usadas, base: de a 1 / 2 / 4 camiones | PAG usadas, con mejora | Cajas extra que entran, base (media) | Cajas extra que entran, con mejora (media) | Órdenes |
|---|---|---|---|---|---|
| F01 (C1) | 21 / 21 / 21 | 21 / 21 / 21 | 150,9 / 163,3 / 181,1 | 192,1 / 205,2 / 203,6 | 10 |
| F02 (C2) | 21 / 21 / 21 | 20 a 21 / 20 a 21 / 20 a 21 | 306,4 / 312,6 / 327,2 | 347,4 / 358,5 / 367,8 | 10 |
| F03 | 21 / 21 / 21 | 21 / 21 / 21 | 167,4 / 182,6 / 188,2 | 197,6 / 202,5 / 203,2 | 10 |
| F04 | 20 / 20 / 20 | 20 / 20 / 20 | 272,7 / 278,8 / 285,7 | 339,6 / 362,4 / 377,6 | 10 |
| F05 | 20 a 21 / 20 / 20 | 20 / 20 / 20 | 262,0 / 261,8 / 279,9 | 318,4 / 336,1 / 335,5 | 10 |
| F06 | 20 / 20 / 20 | 20 / 20 / 20 | 323,0 / 326,7 / 332,7 | 417,1 / 419,8 / 428,4 | 10 |
| F07 | 20 / 20 / 20 | 20 / 20 / 19 a 20 | 442,8 / 459,7 / 489,0 | 524,7 / 540,9 / 549,2 | 10 |
| F08 | 20 / 20 / 20 | 20 / 20 / 20 | 335,3 / 357,8 / 372,6 | 387,9 / 414,5 / 420,9 | 10 |
| F09 (C3) | 20 / 19 a 20 / 19 a 20 | 19 a 20 / 19 / 19 | 417,9 / 422,8 / 443,6 | 501,7 / 513,8 / 529,9 | 10 |
| F10 | 20 / 20 / 20 | 19 a 20 / 19 a 20 / 19 a 20 | 399,7 / 404,5 / 417,3 | 484,0 / 501,6 / 504,6 | 10 |
| F11 (C4) | 19 / 19 / 19 | 19 / 18 a 19 / 18 a 19 | 633,0 / 648,7 / 662,5 | 700,3 / 707,8 / 717,8 | 10 |
| F12 | 19 / 19 / 19 | 19 / 19 / 19 | 649,7 / 666,1 / 672,0 | 735,9 / 738,0 / 731,0 | 10 |
| F13 | 19 / 19 / 19 | 19 / 18 a 19 / 18 a 19 | 484,5 / 497,1 / 508,4 | 525,2 / 552,7 / 569,3 | 10 |
| F14 | 18 / 18 / 18 | 17 a 18 / 17 a 18 / 17 | 687,5 / 689,6 / 702,0 | 792,7 / 788,5 / 812,3 | 10 |
| F15 | 16 a 17 / 16 / 16 | 16 / 16 / 16 | 1.065,1 / 1.091,5 / 1.114,0 | 1.174,8 / 1.205,8 / 1.240,6 | 10 |
| F16 | 16 / 16 / 16 | 16 / 16 / 16 | 1.000,8 / 1.001,2 / 1.001,9 | 1.085,6 / 1.085,2 / 1.090,0 | 10 |
| F17 | 16 / 16 / 16 | 16 / 16 / 16 | 1.368,5 / 1.368,0 / 1.368,0 | 1.459,0 / 1.459,0 / 1.459,0 | 10 |
| F18 | 14 / 14 / 14 | 14 / 14 / 14 | 1.588,5 / 1.618,1 / 1.644,8 | 1.642,5 / 1.662,8 / 1.681,0 | 10 |
| F19 | 13 / 13 / 13 | 13 / 13 / 12 a 13 | 2.017,4 / 2.030,5 / 2.044,8 | 2.067,7 / 2.082,4 / 2.114,5 | 10 |

**Qué se ve.**

- **Cajas extra.** Suben al juntar camiones. Medias de los 19 vuelos, heurístico base: 661,7 de a uno, 672,7 de a dos y 686,1 de a cuatro. Heurístico con mejora: 731,3, 744,1 y 754,5. Suben en 17 y 18 de los 19 vuelos con el heurístico base (de a dos y de a cuatro) y en 16 y 17 con el heurístico con mejora.
- **PAG usadas.** Nunca suben (vuelos en los que la media sube: 0). Bajan en 3 y 3 vuelos con el heurístico base, y en 6 y 8 con el heurístico con mejora.
- **El efecto es chico al lado del de la fase de mejora.** Planificar de a cuatro camiones con el heurístico base (686,1 cajas extra) deja menos que planificar de a uno con el heurístico con mejora (731,3).

---

## 5. Seguir un plan armado con el manifiesto

El plan completo se arma antes del primer camión y cada caja va al lugar que el plan guarda para su tipo (`uld_planner/src/uld_planner/packing/follow.py`). Da el resultado de información completa sea cual sea el orden de llegada. Lo que cuesta es tener más PAG en curso a la vez y cajas que esperan. Las dos medidas son las de `claude/baches-camiones-resultados.md`, sección 6.2. No entra en la comparación de la entrega final (`DECISIONES.md` 32).

**Tabla E.** En cada celda: plan armado con el heurístico base / plan armado con el heurístico con mejora. Sin límite de PAG en curso.

| Vuelo | PAG del plan: base / con mejora | PAG en curso a la vez, un camión por poscosecha: plan base / plan con mejora (mínimo a máximo de los 30 órdenes) | Ídem, dos camiones por poscosecha | Cajas en espera (máximo de los 30 órdenes), un camión por poscosecha: plan base / plan con mejora | Ídem, dos camiones por poscosecha |
|---|---|---|---|---|---|
| F01 (C1) | 21 / 21 | 4 a 5 / 5 a 6 | 5 / 6 | 0 / 18 | 0 / 18 |
| F02 (C2) | 20 / 20 | 5 a 7 / 5 a 7 | 6 a 8 / 6 a 8 | 22 / 22 | 21 / 21 |
| F03 | 21 / 21 | 7 a 8 / 7 a 11 | 7 a 8 / 7 a 10 | 35 / 56 | 19 / 32 |
| F04 | 20 / 20 | 6 a 11 / 6 a 11 | 7 a 10 / 7 a 10 | 34 / 34 | 29 / 30 |
| F05 | 20 / 20 | 8 a 11 / 7 a 12 | 8 a 11 / 7 a 12 | 47 / 68 | 22 / 39 |
| F06 | 20 / 20 | 8 a 10 / 6 a 12 | 8 a 10 / 7 a 10 | 53 / 94 | 37 / 69 |
| F07 | 20 / 19 | 5 a 9 / 6 a 9 | 6 a 8 / 6 a 10 | 36 / 72 | 20 / 48 |
| F08 | 20 / 19 | 6 a 8 / 6 a 12 | 7 a 8 / 6 a 12 | 30 / 89 | 30 / 91 |
| F09 (C3) | 19 / 19 | 5 a 14 / 5 a 13 | 6 a 12 / 6 a 12 | 55 / 172 | 48 / 148 |
| F10 | 19 / 19 | 5 a 9 / 5 a 13 | 5 a 10 / 5 a 12 | 118 / 217 | 75 / 171 |
| F11 (C4) | 19 / 18 | 5 a 7 / 5 a 8 | 5 a 7 / 5 a 8 | 24 / 45 | 21 / 38 |
| F12 | 19 / 19 | 5 a 12 / 7 a 12 | 7 a 11 / 7 a 11 | 125 / 132 | 75 / 73 |
| F13 | 19 / 18 | 6 a 11 / 6 a 9 | 7 a 9 / 6 a 9 | 13 / 23 | 17 / 16 |
| F14 | 17 / 17 | 6 a 15 / 5 a 16 | 5 a 14 / 6 a 15 | 104 / 205 | 88 / 181 |
| F15 | 16 / 16 | 7 a 10 / 7 a 10 | 6 a 9 / 7 a 10 | 25 / 26 | 31 / 33 |
| F16 | 16 / 16 | 5 a 16 / 5 a 16 | 5 a 16 / 5 a 16 | 99 / 235 | 96 / 221 |
| F17 | 16 / 16 | 1 / 1 | 4 a 5 / 5 | 8 / 16 | 8 / 16 |
| F18 | 14 / 14 | 6 a 7 / 5 a 8 | 6 a 8 / 6 a 8 | 31 / 30 | 27 / 27 |
| F19 | 13 / 13 | 5 a 6 / 5 a 6 | 5 a 6 / 5 a 6 | 13 / 19 | 13 / 19 |

**Qué se ve.**

- **PAG del plan.** El plan del heurístico con mejora usa una PAG menos que el del base en 4 vuelos (F07, F08, F11 y F13).
- **PAG en curso a la vez.** Hasta 16, en F14 y F16. Con los cuatro vuelos de calibración el máximo era 14. Planificando camión por camión, en los 19 vuelos y con un camión por poscosecha, el máximo de PAG abiertas entre camiones es 13 con el heurístico base y 13 con el heurístico con mejora y manifiesto.
- **Cajas en espera.** Hasta 125 con el plan del heurístico base y hasta 235 con el del heurístico con mejora.
- Cuántas PAG se pueden tener abiertas a la vez al final de la cinta era una pregunta para Elite que no se va a responder (`DECISIONES.md` 63; `PENDIENTES.md`, sección 3, pregunta 2). Queda como supuesto a declarar.

---

## 6. Tiempos de cálculo, medidos en una sola máquina

Mauricio pidió una tabla de tiempos de cómputo (comentario 40 del feedback del D3). Los tiempos guardados en las corridas anteriores salieron de la copia de trabajo de Claude y no dicen en qué máquina. El 6-dic Mariano aceptó medirlos de nuevo en su computadora (`DECISIONES.md` 62).

- **Máquina:** Intel(R) Core(TM) i7-10700 CPU @ 2.90GHz. Las corridas se hicieron en el entorno Linux que la app de Claude usa en esa computadora: una máquina virtual con 4 procesadores, Linux-6.8.0-149-generic-x86_64-with-glibc2.35, Python 3.10.12. Un solo proceso, una corrida por vez.
- **Qué se midió:** los 19 vuelos de la comparación (la medición se hizo con los 20 candidatos; F20 no entra en la tabla). Información completa con los dos heurísticos; por camiones (un camión por poscosecha, órdenes 0, 1 y 2) con el heurístico base y con el heurístico con mejora y manifiesto. Son 152 corridas.
- **Qué mide:** el tiempo del planificador. No cuenta leer los datos ni las cajas extra, que se planifican después de completar el vuelo.
- **Script y archivos:** `uld_planner/research/batches/timing.py`; `tiempos_maquina.jsonl` y `tiempos_maquina_info.json` en la misma carpeta.

**Tabla F.**

| Llegada de la carga | Algoritmo | Corridas | Camiones por vuelo | Segundos de cálculo, vuelo entero: mediana (mínimo a máximo) | Segundos, camión más lento: mediana (máximo) |
|---|---|---|---|---|---|
| Información completa | Heurístico base | 19 | 1 | 0,08 (0,06 a 0,11) |  |
| Información completa | Heurístico con mejora | 19 | 1 | 11,39 (4,96 a 22,20) |  |
| Por camiones | Heurístico base | 57 | 2 a 22 | 0,14 (0,06 a 0,21) | 0,03 (0,07) |
| Por camiones | Heurístico con mejora y manifiesto | 57 | 2 a 22 | 48,53 (7,95 a 85,32) | 6,45 (16,17) |

**Qué se ve.**

- El heurístico base tarda décimas de segundo por vuelo, con información completa y por camiones.
- El heurístico con mejora y manifiesto, por camiones, tarda 48,5 segundos por vuelo de mediana (entre 8,0 y 85,3). Ese es el total del vuelo, repartido entre sus camiones: el camión más lento tarda 6,5 segundos de mediana y 16,2 como máximo.
- Los vuelos se llenan en un lapso de 2 a 6 horas (`DECISIONES.md` 29), así que entre un camión y el siguiente hay minutos. El cálculo no es lo que limita.
- Es una máquina virtual dentro de la computadora, no el sistema operativo directo. En el Python de Windows de esa computadora no se midió.

---

## 7. Arándanos por camiones en los 19 vuelos

El supuesto es el del 3-dic, confirmado el 6-dic (`DECISIONES.md` 44 y 50): el arándano llega en un camión más, en cualquier momento de la ventana en la que llegan los camiones de flor. Toda la flor del vuelo va a bordo; se busca cuántos pallets completos entran. Un **caso** es un orden de llegada de los camiones de flor y una posición del camión de arándano entre ellos. Es el análisis de `claude/arandanos-vuelos-reales.md`, sección 5.2, que estaba hecho con C1 a C4.

**Qué se corrió.**

- **Heurístico base: todos los casos.** Todas las posiciones del camión de arándano y los 30 órdenes: 8.970 casos en 19 vuelos (33.157 corridas).
- **Heurístico con mejora y manifiesto: dos casos por orden** (`DECISIONES.md` 64): el camión de arándano después de toda la flor, y una posición sorteada para ese orden. Estado: completo con dos casos por orden: los 30 órdenes en los 19 vuelos. Son 1.114 casos y 29,6 horas de cálculo, sumando los dos procesos que corrieron a la vez. Son menos de dos casos por orden porque en algunos órdenes la posición sorteada es la última. La grilla completa con este heurístico serían 8.970 casos en los 19 vuelos (9.120 con F20); con los 20 vuelos Claude la estimó en unas 78 horas de cálculo en dos núcleos y Mariano decidió no correrla.
- **Script:** `uld_planner/research/blueberries/real_flights_trucks_together_20.py`; tablas con `real_flights_trucks_together_20_report.py`.

**Cómo se busca el número con el heurístico base.** Primero se corre un pallet: eso dice cuántas PAG siguen vacías cuando llega el camión de arándano. Los pallets solo van a PAG vacías, hasta dos en cada una, así que no puede entrar más que el doble de esa cantidad. Desde ese tope (o desde el máximo con información completa más uno, si es menor) se baja de a un pallet hasta que entra. En la grilla completa de C1 a C4, que probó todos los números, esta búsqueda da el mismo resultado en los 1.740 casos (`real_flights_trucks_together_20.py check`).

**Tabla 7.** N es lo que entra si el arándano llega antes que toda la flor, en los 30 órdenes. "Entra en todos los casos" es el mínimo de todos los casos. Entre paréntesis, el heurístico base en los mismos casos.

| Vuelo | Camiones de flor | Máximo con información completa (heurístico base) | Heurístico base: entra en todos los casos | Heurístico base: entra si el arándano llega antes que toda la flor (N) | Heurístico base: casos en los que entran N o más | Con mejora y manifiesto, arándano después de toda la flor: entra en todos los órdenes probados (heurístico base en los mismos órdenes) | Con mejora y manifiesto, posición sorteada: órdenes en los que entran N o más (heurístico base en los mismos casos) | Casos en los que con mejora entra más / igual / menos que con el heurístico base | Mayor diferencia (pallets) |
|---|---|---|---|---|---|---|---|---|---|
| F01 (C1) | 13 | 5 | 2 | 4 | 92% de 420 | 2 (2); órdenes: 30 | 28 de 30 (28 de 30) | 24 / 34 / 0 | 1 |
| F02 (C2) | 17 | 8 | 2 | 6 | 85% de 540 | 2 (2); órdenes: 30 | 27 de 30 (26 de 30) | 44 / 16 / 0 | 2 |
| F03 | 12 | 6 | 2 | 5 | 84% de 390 | 2 (2); órdenes: 30 | 28 de 30 (27 de 30) | 24 / 34 / 0 | 2 |
| F04 | 15 | 9 | 4 | 8 | 87% de 480 | 4 (4); órdenes: 30 | 29 de 30 (29 de 30) | 28 / 31 / 0 | 2 |
| F05 | 21 | 9 | 2 | 7 | 87% de 660 | 4 (2); órdenes: 30 | 27 de 30 (27 de 30) | 27 / 33 / 0 | 2 |
| F06 | 12 | 10 | 4 | 10 | 81% de 390 | 4 (4); órdenes: 30 | 26 de 30 (26 de 30) | 24 / 34 / 0 | 2 |
| F07 | 17 | 12 | 4 | 10 | 83% de 540 | 4 (4); órdenes: 30 | 29 de 30 (29 de 30) | 29 / 31 / 0 | 2 |
| F08 | 18 | 12 | 4 | 10 | 78% de 570 | 4 (4); órdenes: 30 | 28 de 30 (25 de 30) | 27 / 33 / 0 | 2 |
| F09 (C3) | 13 | 12 | 4 | 10 | 81% de 420 | 6 (4); órdenes: 30 | 27 de 30 (27 de 30) | 47 / 11 / 0 | 2 |
| F10 | 17 | 12 | 4 | 10 | 86% de 540 | 4 (4); órdenes: 30 | 29 de 30 (27 de 30) | 46 / 14 / 0 | 2 |
| F11 (C4) | 11 | 16 | 6 | 14 | 69% de 360 | 6 (6); órdenes: 30 | 24 de 30 (23 de 30) | 30 / 28 / 0 | 2 |
| F12 | 12 | 15 | 6 | 12 | 82% de 390 | 6 (6); órdenes: 30 | 28 de 30 (28 de 30) | 21 / 37 / 0 | 2 |
| F13 | 21 | 16 | 6 | 14 | 75% de 660 | 6 (6); órdenes: 30 | 24 de 30 (24 de 30) | 31 / 29 / 0 | 2 |
| F14 | 19 | 20 | 8 | 18 | 68% de 600 | 8 (8); órdenes: 30 | 24 de 30 (23 de 30) | 45 / 15 / 0 | 3 |
| F15 | 22 | 25 | 10 | 23 | 62% de 690 | 12 (10); órdenes: 30 | 21 de 30 (20 de 30) | 34 / 26 / 0 | 2 |
| F16 | 13 | 26 | 10 | 22 | 49% de 420 | 12 (10); órdenes: 30 | 16 de 30 (16 de 30) | 8 / 50 / 0 | 2 |
| F17 | 2 | 28 | 12 | 28 | 53% de 90 | 12 (12); órdenes: 30 | 21 de 30 (21 de 30) | 1 / 51 / 0 | 2 |
| F18 | 15 | 34 | 16 | 30 | 49% de 480 | 16 (16); órdenes: 30 | 17 de 30 (17 de 30) | 12 / 47 / 0 | 2 |
| F19 | 10 | 39 | 18 | 38 | 37% de 330 | 18 (18); órdenes: 30 | 11 de 30 (11 de 30) | 8 / 50 / 0 | 2 |

Fuera de la comparación por la regla de carga mínima: F20.

| Vuelo | Camiones de flor | Máximo con información completa (heurístico base) | Heurístico base: entra en todos los casos | Heurístico base: entra si el arándano llega antes que toda la flor (N) | Heurístico base: casos en los que entran N o más | Con mejora y manifiesto, arándano después de toda la flor: entra en todos los órdenes probados (heurístico base en los mismos órdenes) | Con mejora y manifiesto, posición sorteada: órdenes en los que entran N o más (heurístico base en los mismos casos) | Casos en los que con mejora entra más / igual / menos que con el heurístico base | Mayor diferencia (pallets) |
|---|---|---|---|---|---|---|---|---|---|
| F20 | 4 | 44 | 32 | 44 | 20% de 150 | 32 (32); órdenes: 30 | 7 de 30 (7 de 30) | 0 / 57 / 0 | 0 |

**Qué se ve.**

- **Heurístico base.** Lo que entra en todos los casos es siempre lo que entra cuando el arándano llega después de toda la flor: los pallets solo pueden ir a las PAG que siguen vacías. N o más entra en entre 37% y 92% de los casos, según el vuelo: en 16 de los 19 vuelos, en más de la mitad de los casos. En los vuelos más vacíos N es alto, porque si el arándano llega primero casi todas las PAG están vacías, y baja mucho cuando llega más tarde.
- **Heurístico con mejora y manifiesto.** En los 1.114 casos corridos entra más que con el heurístico base en 510, lo mismo en 604 y menos en 0. La diferencia más grande es de 3 pallets.
- **El peor caso mejora en pocos vuelos.** Con el arándano después de toda la flor, lo que entra en todos los órdenes probados cambia en 4 vuelos: F05, 4 en vez de 2; F09, 6 en vez de 4; F15, 12 en vez de 10; F16, 12 en vez de 10.
- **N o más, con una posición sorteada.** Con el heurístico con mejora y manifiesto entran N o más pallets en 464 de los 570 órdenes (81%); con el heurístico base, en los mismos casos, en 454 (80%). Sube en 7 vuelos (F02, F03, F08, F10, F11, F14 y F15) y no baja en ninguno. N es el del heurístico base en cada vuelo.
- **Ese porcentaje no se compara con el de todos los casos.** Es una muestra de 30 casos por vuelo, y las posiciones sorteadas son las mismas fracciones de la ventana en los 19 vuelos, porque la posición depende solo del número de orden (función `drawn` de `real_flights_trucks_together.py`): lo que le toca a la muestra le toca a todos los vuelos a la vez. La posición media sorteada queda entre 0,46 y 0,47 de la ventana, según el vuelo (0,50 sería el medio). Con el heurístico base, que tiene los dos números, la muestra da N o más en 80% de los casos y todos los casos dan 73% (media de los 19 vuelos). La muestra queda por encima en 18 vuelos, igual en 1 y por debajo en 0; la diferencia es de 5,6 puntos de mediana y 16,7 como máximo (F17). El 81% del heurístico con mejora se lee contra el 80% del base en los mismos casos. Con todos los casos, el porcentaje del heurístico con mejora no está medido.
- **Lectura.** El momento en que llega el arándano mueve el resultado mucho más que el heurístico. Cómo llegaría es un supuesto que no se va a poder confirmar con Elite (`DECISIONES.md` 63).

---

## 8. Qué se puede decir y qué no

**Se puede decir.**

- Que lo que se había visto con cuatro vuelos se sostiene con 19: sin el manifiesto, el heurístico con mejora nunca usa más PAG que el base y carga más cajas extra; el manifiesto suma; el tamaño del camión y la espera mueven las cajas extra y casi no mueven las PAG.
- Que los 15 vuelos nuevos de la comparación no participaron del diseño ni del ajuste de los heurísticos.
- Cuánto tarda cada heurístico en una máquina descrita.

**No se puede decir.**

- **Que sean ahorros.** Las cajas extra son lugar que queda, no carga que exista.
- **Cuál es el reparto real.** Cuántas cajas trae un camión no se sabe, y los topes de 500 y 250 cajas no tienen fuente. Los cuatro repartos son un rango, no una estimación.
- **Que los órdenes de llegada sean los reales.** Son sorteados: los datos traen fechas, no horas.
- **Que el centro de gravedad se cumpla.** Se verifica y se informa; no se impone (`claude/auditoria-heuristicos.md`, hallazgo 1).
- **Nada sobre otros tamaños de caja.** Todo está corrido con los cinco tipos de caja del D3, de 100 cm de largo (`claude/auditoria-heuristicos.md`, hallazgo 3).
- **Que los tiempos valgan para otra máquina.** Son de una máquina virtual en una computadora.

---

## 9. Cómo reproducir y archivos

Desde `uld_planner/`:

```
PYTHONPATH=src python research/batches/extend20.py run        # 2.880 corridas; se puede cortar y retomar
PYTHONPATH=src python research/batches/extend20.py follow     # seguir el plan, 16 vuelos
PYTHONPATH=src python research/batches/extend20_report.py     # tablas A a F
PYTHONPATH=src python research/batches/timing.py              # tiempos en la máquina donde se corre
PYTHONPATH=src python research/blueberries/real_flights_trucks_together_20.py v0                     # heurístico base, todos los casos
PYTHONPATH=src python research/blueberries/real_flights_trucks_together_20.py check                  # contra la grilla completa de C1 a C4
PYTHONPATH=src python research/blueberries/real_flights_trucks_together_20.py v2m --positions both   # con mejora y manifiesto, dos casos por orden
PYTHONPATH=src python research/blueberries/real_flights_trucks_together_20_report.py                 # tabla 7
PYTHONPATH=src python -m pytest tests/test_extend20.py
```

| Qué | Archivo |
|---|---|
| Corridas de los 16 vuelos nuevos | `research/batches/resultados_extra_20.jsonl`, `resultados_follow_20.json` |
| Tablas A a F y sus números | `research/batches/tablas_extra_20_es.md`, `resumen_extra_20.json` |
| Tiempos medidos | `research/batches/tiempos_maquina.jsonl`, `tiempos_maquina_info.json` |
| Arándanos por camiones, 20 vuelos | `research/blueberries/resultados_camiones_juntos_20_v0.jsonl`, `resultados_camiones_juntos_20_v2m.jsonl`, `tablas_camiones_juntos_20_es.md`, `resumen_camiones_juntos_20.json` |
| Tests | `tests/test_extend20.py` |

Nada de esto modifica `columns.py` ni `rebuild.py`.
