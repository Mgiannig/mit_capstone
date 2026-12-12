# Resultados vigentes con 19 vuelos (desde el 9-dic-2026)

Fecha: 9-dic-2026. Original: `claude/resultados-19-vuelos.md` en la carpeta del proyecto. Copia: doc `claude/resultados-19-vuelos.md` del Project. Generado por Claude desde las tablas regeneradas; no editar a mano.

Resultados preliminares; miden capacidad bajo los supuestos del modelo y no son ahorros.

## 0. Qué es este documento

1. **Desde el 9-dic la comparación usa 19 vuelos y no 20 (`DECISIONES.md` 75).** El vuelo F20 queda fuera por una regla de carga mínima: entra un vuelo con al menos el 50% del objetivo de CHW del avión. F20 voló con el 28,3% y el que le sigue (F19) con el 55,2%. El análisis y los números con y sin F20 están en `claude/revision-f20.md`.
2. **Acá están las tablas vigentes**, copiadas de los archivos que generan los scripts. Reemplazan a los números de los documentos escritos con los 20 vuelos.
3. **Documentos que conservan números con 20 vuelos:** `claude/comparacion-20-vuelos.md` y `claude/arandanos-vuelos-reales.md` llevan un aviso arriba y su texto no se reescribió. `claude/ampliacion-20-vuelos.md`, `claude/comparacion-optimo.md` y el informe para los advisors sí se actualizaron.
4. **El manuscrito tiene que decir** que la regla se agregó después de la primera corrida de los 20 vuelos, y nombrar a F20 con sus números (tabla N7).
5. **No cambió** ninguna corrida guardada, ni `columns.py`, `rebuild.py`, `exact/mip_packing.py` o la calibración del D3 (`scripts/calibration.py`). Los archivos conservan `_20` en el nombre.

## 1. Los números principales, antes y ahora

| Medida | Con los 20 vuelos | Con los 19 vuelos |
|---|---|---|
| Órdenes de llegada, por heurístico | 600 | 570 |
| Volumen que usó el vuelo real | 25,0% a 85,5% | 50,8% a 85,5% |
| Volumen usado con el heurístico base | 89,2% a 93,0% | 89,2% a 92,5% |
| Volumen usado con el heurístico con mejora y manifiesto | 90,5% a 93,4% | 90,5% a 93,4% |
| Ganancia con el heurístico base, puntos: media (mínimo a máximo) | 14,6 (3,7 a 52,3) | 12,6 (3,7 a 31,7) |
| Ganancia con el heurístico con mejora, puntos: media (mínimo a máximo) | 15,5 (4,3 a 52,4) | 13,6 (4,3 a 32,3) |
| Diferencia entre los dos heurísticos, puntos: media (mínimo a máximo) | 0,95 (0,17 a 1,66) | 0,99 (0,59 a 1,66) |
| Órdenes en que el heurístico con mejora usa menos PAG | 151 de 600 | 151 de 570 |
| Órdenes en que usa más PAG | 0 | 0 |
| Cajas extra de más con el heurístico con mejora, por orden: media (mínimo a máximo) | 83 (7 a 183) | 86 (7 a 183) |
| Vuelos fuera del criterio 1 | 6 (F05, F15, F16, F17, F18 y F20) | 5 (F05, F15, F16, F17 y F18) |
| Órdenes con alguna PAG fuera de la tolerancia de centro de gravedad: base y con mejora | 479 y 265 de 600 | 452 y 238 de 570 |

## 2. Comparación de la entrega final

Fuente: `uld_planner/research/batches/tablas_final_20_es.md` (`final20_report.py`). Figura: `figura_final_20_es.png` y `figura_final_20_en.png`, con 19 filas.

**Tabla N1.** Los 19 vuelos.

| Vuelo | Fecha | Grupo en el D3 | Carga del avión sobre el objetivo (CHW) | Cajas en las 22 posiciones | Volumen que usó el vuelo real | Posiciones equivalentes por peso | k_vol | k_weight | Dentro del criterio 1 | Camiones | Cajas por camión: mediana (mínimo a máximo) | Órdenes de llegada distintos entre los sorteados |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F01 | 2026-01-30 | Calibración C1 | 92,8% | 4.255 | 85,5% | 20,41 | 1,062 | 1,063 | sí | 13 | 246 (66 a 1.332) | 30 |
| F02 | 2026-04-26 | Calibración C2 | 92,0% | 5.363 | 84,8% | 20,25 | 1,096 | 1,051 | sí | 17 | 81 (7 a 1.455) | 30 |
| F03 | 2026-04-11 | Elegible, no seleccionado | 91,8% | 4.301 | 84,6% | 20,20 | 1,063 | 1,011 | sí | 12 | 260 (165 a 724) | 30 |
| F04 | 2026-04-17 | Elegible, no seleccionado | 88,2% | 4.540 | 81,2% | 19,41 | 1,021 | 0,983 | sí | 15 | 249 (4 a 1.305) | 30 |
| F05 | 2026-04-24 | Elegible, no seleccionado | 87,6% | 4.712 | 80,7% | 19,28 | 1,113 | 1,104 | no | 21 | 216 (14 a 591) | 30 |
| F06 | 2026-04-30 | Elegible, no seleccionado | 87,1% | 3.847 | 80,2% | 19,17 | 1,030 | 0,966 | sí | 12 | 242 (82 a 866) | 30 |
| F07 | 2026-03-31 | Elegible, no seleccionado | 86,4% | 4.831 | 79,5% | 19,00 | 1,031 | 1,040 | sí | 17 | 180 (2 a 1.640) | 30 |
| F08 | 2026-04-29 | Elegible, no seleccionado | 85,9% | 4.140 | 79,1% | 18,89 | 1,064 | 0,996 | sí | 18 | 173 (3 a 739) | 30 |
| F09 | 2026-04-30 | Calibración C3 | 85,3% | 4.285 | 78,6% | 18,78 | 0,960 | 0,949 | sí | 13 | 133 (38 a 2.162) | 30 |
| F10 | 2026-01-28 | Elegible, no seleccionado | 84,5% | 3.761 | 77,8% | 18,59 | 1,017 | 0,991 | sí | 17 | 111 (24 a 652) | 30 |
| F11 | 2026-04-21 | Calibración C4 | 81,8% | 4.692 | 75,3% | 17,99 | 0,981 | 0,979 | sí | 11 | 180 (1 a 2.657) | 30 |
| F12 | 2026-04-27 | Elegible, no seleccionado | 81,3% | 4.580 | 74,9% | 17,88 | 1,014 | 1,020 | sí | 12 | 316 (119 a 1.173) | 30 |
| F13 | 2026-01-26 | Elegible, no seleccionado | 81,0% | 3.809 | 74,6% | 17,83 | 0,974 | 1,013 | sí | 21 | 86 (22 a 811) | 30 |
| F14 | 2026-04-24 | Elegible, no seleccionado | 75,9% | 3.105 | 69,8% | 16,66 | 0,947 | 0,948 | sí | 19 | 117 (1 a 808) | 30 |
| F15 | 2026-04-26 | Elegible, no seleccionado | 71,6% | 3.881 | 66,0% | 15,76 | 1,149 | 1,129 | no | 22 | 144 (32 a 747) | 30 |
| F16 | 2026-04-19 | Elegible, no seleccionado | 70,1% | 3.093 | 64,5% | 15,41 | 0,811 | 0,782 | no | 13 | 75 (5 a 1.603) | 30 |
| F17 | 2026-04-14 | Elegible, no seleccionado | 68,4% | 3.691 | 63,0% | 15,05 | 0,816 | 0,884 | no | 2 | 1.846 (1 a 3.690) | 2 |
| F18 | 2026-02-02 | Elegible, no seleccionado | 62,6% | 3.311 | 57,7% | 13,78 | 1,094 | 1,126 | no | 15 | 161 (5 a 829) | 30 |
| F19 | 2026-03-28 | Elegible, no seleccionado | 55,2% | 3.132 | 50,8% | 12,14 | 0,997 | 1,040 | sí | 10 | 168 (2 a 1.630) | 30 |

**Tabla N2.** Comparación por vuelo. Medias de 30 órdenes de llegada por camiones.

| Vuelo | Sin heurístico (vuelo real): volumen usado | Heurístico base: PAG usadas para lo que voló | Heurístico con mejora: PAG usadas para lo que voló | Heurístico base: cajas extra que entran (media) | Heurístico con mejora: cajas extra que entran (media) | Heurístico base: volumen usado (media) | Heurístico con mejora: volumen usado (media) | Heurístico base: ganancia sobre el vuelo real (puntos, media) | Heurístico con mejora: ganancia sobre el vuelo real (puntos, media) |
|---|---|---|---|---|---|---|---|---|---|
| F01 (C1) | 85,5% | 21 en las 30 | 21 en las 30 | 153 | 198 | 90,2% | 91,1% | 3,7 | 4,3 |
| F02 (C2) | 84,8% | 21 en las 30 | 20 en 17, 21 en 13 | 305 | 356 | 92,5% | 93,4% | 5,9 | 6,6 |
| F03 | 84,6% | 21 en las 30 | 21 en las 30 | 168 | 198 | 90,3% | 91,2% | 4,4 | 5,1 |
| F04 | 81,2% | 20 en las 30 | 20 en las 30 | 275 | 354 | 89,9% | 91,3% | 6,7 | 7,7 |
| F05 | 80,7% | 20 en 27, 21 en 3 | 20 en las 30 | 261 | 333 | 89,4% | 90,5% | 6,7 | 7,5 |
| F06 | 80,2% | 20 en las 30 | 20 en las 30 | 325 | 410 | 90,7% | 92,1% | 8,0 | 9,1 |
| F07 | 79,5% | 20 en las 30 | 19 en 3, 20 en 27 | 441 | 540 | 90,3% | 91,9% | 8,3 | 9,5 |
| F08 | 79,1% | 20 en las 30 | 20 en las 30 | 337 | 415 | 90,1% | 91,4% | 8,5 | 9,4 |
| F09 (C3) | 78,6% | 20 en las 30 | 19 en las 30 | 414 | 524 | 90,7% | 92,3% | 9,3 | 10,5 |
| F10 | 77,8% | 20 en las 30 | 19 en 13, 20 en 17 | 398 | 503 | 89,2% | 90,7% | 8,8 | 9,9 |
| F11 (C4) | 75,3% | 19 en las 30 | 18 en 17, 19 en 13 | 628 | 716 | 90,9% | 92,2% | 12,0 | 13,0 |
| F12 | 74,9% | 19 en las 30 | 19 en las 30 | 642 | 741 | 89,5% | 90,9% | 11,2 | 12,4 |
| F13 | 74,6% | 19 en las 30 | 18 en 26, 19 en 4 | 481 | 564 | 89,9% | 91,5% | 11,8 | 13,0 |
| F14 | 69,8% | 18 en las 30 | 17 en 27, 18 en 3 | 690 | 823 | 89,8% | 91,9% | 15,4 | 17,0 |
| F15 | 66,0% | 16 en 16, 17 en 14 | 16 en las 30 | 1.069 | 1.218 | 91,3% | 92,8% | 19,4 | 20,6 |
| F16 | 64,5% | 16 en 29, 17 en 1 | 16 en las 30 | 994 | 1.089 | 90,3% | 91,3% | 19,8 | 20,6 |
| F17 | 63,0% | 16 en las 30 | 16 en las 30 | 1.368 | 1.459 | 91,4% | 92,4% | 21,8 | 22,6 |
| F18 | 57,7% | 14 en las 30 | 14 en las 30 | 1.589 | 1.671 | 92,0% | 93,0% | 26,4 | 27,2 |
| F19 | 50,8% | 13 en las 30 | 13 en las 30 | 2.017 | 2.088 | 92,1% | 92,9% | 31,7 | 32,3 |

**Tabla N3.** Resumen por grupo de vuelos.

| Grupo | Vuelos | Volumen que usó el vuelo real (mínimo a máximo) | Heurístico base: ganancia en puntos, media de los vuelos (mínimo a máximo) | Heurístico con mejora: ganancia en puntos, media de los vuelos (mínimo a máximo) | Vuelos en que el heurístico con mejora gana más que el heurístico base | Órdenes en que el heurístico con mejora usa menos PAG | Órdenes en que usa más PAG | Órdenes en que deja entrar más cajas extra | Órdenes en total |
|---|---|---|---|---|---|---|---|---|---|
| Los 19 vuelos | 19 | 50,8% a 85,5% | 12,6 (3,7 a 31,7) | 13,6 (4,3 a 32,3) | 19 de 19 | 151 | 0 | 570 | 570 |
| Los 14 dentro del criterio 1 | 14 | 50,8% a 85,5% | 10,4 (3,7 a 31,7) | 11,4 (4,3 a 32,3) | 14 de 14 | 133 | 0 | 420 | 420 |
| Los 4 de calibración | 4 | 75,3% a 85,5% | 7,7 (3,7 a 12,0) | 8,6 (4,3 a 13,0) | 4 de 4 | 64 | 0 | 120 | 120 |
| Los 15 que no eran de calibración | 15 | 50,8% a 84,6% | 13,9 (4,4 a 31,7) | 14,9 (5,1 a 32,3) | 15 de 15 | 87 | 0 | 450 | 450 |
| De esos 15, los 10 dentro del criterio 1 | 10 | 50,8% a 84,6% | 11,5 (4,4 a 31,7) | 12,6 (5,1 a 32,3) | 10 de 10 | 69 | 0 | 300 | 300 |

**Tabla N6.** Lo que se dijo con cuatro vuelos, en los otros 15.

| Medida | Los 4 de calibración | Los 15 que no eran de calibración | Los 19 vuelos | Los 14 dentro del criterio 1 |
|---|---|---|---|---|
| Órdenes de llegada corridos, por heurístico | 120 | 450 | 570 | 420 |
| Órdenes en que el heurístico base carga todo lo que voló | 120 de 120 | 450 de 450 | 570 de 570 | 420 de 420 |
| Órdenes en que el heurístico con mejora carga todo lo que voló | 120 de 120 | 450 de 450 | 570 de 570 | 420 de 420 |
| Órdenes en que el heurístico con mejora usa más PAG que el heurístico base | 0 de 120 | 0 de 450 | 0 de 570 | 0 de 420 |
| Órdenes en que el heurístico con mejora usa menos PAG que el heurístico base | 64 de 120 | 87 de 450 | 151 de 570 | 133 de 420 |
| Vuelos en que eso pasa en algún orden | 3 de 4 | 7 de 15 | 10 de 19 | 7 de 14 |
| Órdenes en que el heurístico con mejora deja entrar más cajas extra que el heurístico base | 120 de 120 | 450 de 450 | 570 de 570 | 420 de 420 |
| Cajas extra de más con el heurístico con mejora, por orden: media (mínimo a máximo) | 73 (7 a 132) | 90 (11 a 183) | 86 (7 a 183) | 82 (7 a 160) |
| Volumen usado con el heurístico base, por vuelo: mínimo a máximo | 90,2% a 92,5% | 89,2% a 92,1% | 89,2% a 92,5% | 89,2% a 92,5% |
| Volumen usado con el heurístico con mejora, por vuelo: mínimo a máximo | 91,1% a 93,4% | 90,5% a 93,0% | 90,5% a 93,4% | 90,7% a 93,4% |
| Ganancia del heurístico con mejora por encima del heurístico base, en puntos, por vuelo: media (mínimo a máximo) | 0,90 (0,66 a 1,20) | 1,01 (0,59 a 1,66) | 0,99 (0,59 a 1,66) | 1,03 (0,59 a 1,66) |
| Vuelos en que el heurístico con mejora gana más que el heurístico base | 4 de 4 | 15 de 15 | 19 de 19 | 14 de 14 |
| Heurístico base por camiones contra heurístico base con información completa, en puntos, por vuelo: media (mínimo a máximo) | -0,69 (-0,81 a -0,60) | -0,63 (-0,90 a 0,01) | -0,64 (-0,90 a 0,01) | -0,68 (-0,90 a -0,26) |
| Heurístico con mejora por camiones contra heurístico base con información completa, en puntos, por vuelo: media (mínimo a máximo) | 0,21 (0,06 a 0,45) | 0,39 (0,05 a 0,84) | 0,35 (0,05 a 0,84) | 0,35 (0,06 a 0,84) |
| Órdenes en que el heurístico base por camiones usa más PAG que con información completa | 60 de 120 | 78 de 450 | 138 de 570 | 120 de 420 |
| Órdenes en que el heurístico con mejora por camiones usa más PAG que el heurístico con mejora con información completa | 26 de 120 | 81 de 450 | 107 de 570 | 107 de 420 |
| Qué frenó las cajas extra, heurístico base | el espacio en 120 | el espacio en 450 | el espacio en 570 | el espacio en 420 |
| Qué frenó las cajas extra, heurístico con mejora | el espacio en 120 | el espacio en 450 | el espacio en 570 | el espacio en 420 |

**Tabla N7.** Fuera de la comparación por la regla de carga mínima: F20. No entra en ningún resumen.

| Vuelo | Fecha | Grupo en el D3 | Carga del avión sobre el objetivo (CHW) | Cajas en las 22 posiciones | Volumen que usó el vuelo real | Posiciones equivalentes por peso | k_vol | k_weight | Dentro del criterio 1 | Camiones | Cajas por camión: mediana (mínimo a máximo) | Órdenes de llegada distintos entre los sorteados |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F20 | 2026-04-30 | Elegible, no seleccionado | 28,3% | 1.435 | 25,0% | 5,97 | 0,991 | 1,160 | no | 4 | 363 (42 a 667) | 18 |

| Vuelo | Sin heurístico (vuelo real): volumen usado | Heurístico base: PAG usadas para lo que voló | Heurístico con mejora: PAG usadas para lo que voló | Heurístico base: cajas extra que entran (media) | Heurístico con mejora: cajas extra que entran (media) | Heurístico base: volumen usado (media) | Heurístico con mejora: volumen usado (media) | Heurístico base: ganancia sobre el vuelo real (puntos, media) | Heurístico con mejora: ganancia sobre el vuelo real (puntos, media) |
|---|---|---|---|---|---|---|---|---|---|
| F20 | 25,0% | 6 en las 30 | 6 en las 30 | 3.760 | 3.777 | 93,0% | 93,2% | 52,3 | 52,4 |

| Vuelo | Criterio 1: k_vol y k_weight entre 0,90 y 1,10 | Criterio 2: carga todo lo que voló | PAG usadas (heurístico base, información completa) | Posiciones equivalentes más una | Criterio 3: no usa más PAG que eso | Ganancia (puntos) | Criterio 4: ganancia entre 0 y 15 puntos | Heurístico con mejora con información completa: PAG usadas | Ídem: ganancia (puntos) | Por camiones, heurístico base: órdenes que cumplen el criterio 3 | Por camiones, heurístico con mejora: órdenes que cumplen el criterio 3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| F20 | no cumple | cumple | 6 | 6,97 | cumple | 52,2 | no cumple | 6 | 52,4 | 30 de 30 | 30 de 30 |

## 3. Fase de mejora, manifiesto y sensibilidad

Fuente: `uld_planner/research/batches/tablas_extra_20_es.md` y `resumen_extra_20.json` (`extend20_report.py`). Las tablas por vuelo (A a E, y G con F20 aparte) están en ese archivo y en `claude/ampliacion-20-vuelos.md`.

| Comparación, mismos órdenes, un camión por poscosecha | Órdenes | Usa menos PAG | Usa las mismas | Usa más |
|---|---|---|---|---|
| Heurístico con mejora sin manifiesto, contra el heurístico base | 570 | 67 | 503 | 0 |
| Heurístico con mejora con manifiesto, contra el mismo sin manifiesto | 570 | 84 | 486 | 0 |
| Heurístico con mejora con manifiesto, contra el heurístico base | 570 | 151 | 419 | 0 |

| Reparto de las cajas en camiones | Cajas extra, heurístico base (media de los 19 vuelos) | Cajas extra, heurístico con mejora sin manifiesto | Órdenes por vuelo |
|---|---|---|---|
| Un camión por poscosecha | 660,9 | 729,9 | 30 |
| Dos camiones por poscosecha | 621,2 | 684,6 | 30 |
| Camiones con tope de 500 cajas | 644,1 | 722,9 | 10 |
| Camiones con tope de 250 cajas | 622,2 | 691,4 | 10 |

| Camiones que se juntan antes de planificar (10 órdenes por vuelo) | Cajas extra, heurístico base (media de los 19 vuelos) | Cajas extra, heurístico con mejora sin manifiesto |
|---|---|---|
| 1 | 661,7 | 731,3 |
| 2 | 672,7 | 744,1 |
| 4 | 686,1 | 754,5 |

**Tabla F.** Tiempos de cálculo medidos en una sola máquina: Intel(R) Core(TM) i7-10700 CPU @ 2.90GHz, 4 procesadores disponibles, Linux-6.8.0-149-generic-x86_64-with-glibc2.35, Python 3.10.12, un proceso. Los 19 vuelos; por camiones, los órdenes 0, 1 y 2. Es el tiempo del planificador; no cuenta la lectura de los datos (`timing.py`).

| Llegada de la carga | Algoritmo | Corridas | Camiones por vuelo | Segundos de cálculo, vuelo entero: mediana (mínimo a máximo) | Segundos, camión más lento: mediana (máximo) |
|---|---|---|---|---|---|
| Información completa | Heurístico base | 19 | 1 | 0,08 (0,06 a 0,11) |  |
| Información completa | Heurístico con mejora | 19 | 1 | 11,39 (4,96 a 22,20) |  |
| Por camiones | Heurístico base | 57 | 2 a 22 | 0,14 (0,06 a 0,21) | 0,03 (0,07) |
| Por camiones | Heurístico con mejora y manifiesto | 57 | 2 a 22 | 48,53 (7,95 a 85,32) | 6,45 (16,17) |

## 4. Arándanos

Fuente: `uld_planner/research/blueberries/tablas_20_es.md` (`real_flights_20_report.py`) y `tablas_camiones_juntos_20_es.md` (`real_flights_trucks_together_20_report.py`).

- **Con información completa:** heurístico base, de 5 a 39 pallets (mediana 12); heurístico con mejora, de 5 a 40 (mediana 13). Entran 8 pallets o más en 17 de los 19 vuelos. El de mejora carga más en 9 vuelos y en ninguno menos. Lo que frena el pallet siguiente es el espacio en los 19 vuelos.
- **Por camiones:** heurístico base, 8.970 casos. Heurístico con mejora y manifiesto, 1.114 casos: entra más que con el base en 510, lo mismo en 604 y menos en 0.

**Tabla W1.** Pallets de arándano con información completa, por vuelo.

| Vuelo | Fecha | CHW del vuelo, % de la meta del avión | k_vol | k_weight | Dentro del criterio 1 de la calibración | Cajas de flor en las 22 posiciones | PAG que usa la flor sola, heurístico base | Máximo de pallets, heurístico base | Ídem, heurístico con mejora | Arándano con el máximo del heurístico con mejora (kg) | Ídem, en % del CHW del avión | Qué frena el pallet siguiente | Máximo con un pallet por PAG, heurístico base | Máximo con PAG exclusivas, heurístico base |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F01 (C1) | 30-ene | 92,8% | 1,062 | 1,063 | sí | 4.255 | 21 | 5 | 5 | 2.260 | 3,5% | espacio | 4 | 2 |
| F02 (C2) | 26-abr | 92,0% | 1,096 | 1,051 | sí | 5.363 | 20 | 8 | 8 | 3.616 | 5,6% | espacio | 5 | 4 |
| F03 | 11-abr | 91,8% | 1,063 | 1,011 | sí | 4.301 | 21 | 6 | 6 | 2.712 | 4,2% | espacio | 4 | 2 |
| F04 | 17-abr | 88,2% | 1,021 | 0,983 | sí | 4.540 | 20 | 9 | 10 | 4.520 | 7,0% | espacio | 6 | 4 |
| F05 | 24-abr | 87,6% | 1,113 | 1,104 | no | 4.712 | 20 | 9 | 10 | 4.520 | 7,0% | espacio | 6 | 4 |
| F06 | 30-abr | 87,1% | 1,030 | 0,966 | sí | 3.847 | 20 | 10 | 12 | 5.424 | 8,4% | espacio | 7 | 4 |
| F07 | 31-mar | 86,4% | 1,031 | 1,040 | sí | 4.831 | 20 | 12 | 12 | 5.424 | 8,4% | espacio | 8 | 4 |
| F08 | 29-abr | 85,9% | 1,064 | 0,996 | sí | 4.140 | 20 | 12 | 12 | 5.424 | 8,4% | espacio | 8 | 4 |
| F09 (C3) | 30-abr | 85,3% | 0,960 | 0,949 | sí | 4.285 | 19 | 12 | 13 | 5.876 | 9,1% | espacio | 8 | 6 |
| F10 | 28-ene | 84,5% | 1,017 | 0,991 | sí | 3.761 | 19 | 12 | 13 | 5.876 | 9,1% | espacio | 8 | 6 |
| F11 (C4) | 21-abr | 81,8% | 0,981 | 0,979 | sí | 4.692 | 19 | 16 | 16 | 7.232 | 11,2% | espacio | 10 | 6 |
| F12 | 27-abr | 81,3% | 1,014 | 1,020 | sí | 4.580 | 19 | 15 | 16 | 7.232 | 11,2% | espacio | 10 | 6 |
| F13 | 26-ene | 81,0% | 0,974 | 1,013 | sí | 3.809 | 19 | 16 | 16 | 7.232 | 11,2% | espacio | 11 | 6 |
| F14 | 24-abr | 75,9% | 0,947 | 0,948 | sí | 3.105 | 17 | 20 | 22 | 9.944 | 15,4% | espacio | 14 | 10 |
| F15 | 26-abr | 71,6% | 1,149 | 1,129 | no | 3.881 | 16 | 25 | 26 | 11.752 | 18,2% | espacio | 17 | 12 |
| F16 | 19-abr | 70,1% | 0,811 | 0,782 | no | 3.093 | 16 | 26 | 26 | 11.752 | 18,2% | espacio | 17 | 12 |
| F17 | 14-abr | 68,4% | 0,816 | 0,884 | no | 3.691 | 16 | 28 | 28 | 12.656 | 19,6% | espacio | 19 | 12 |
| F18 | 2-feb | 62,6% | 1,094 | 1,126 | no | 3.311 | 14 | 34 | 34 | 15.368 | 23,8% | espacio | 22 | 16 |
| F19 | 28-mar | 55,2% | 0,997 | 1,040 | sí | 3.132 | 13 | 39 | 40 | 18.080 | 27,9% | espacio | 22 | 18 |

**Tabla W2.** Fuera de la comparación: F20.

| Vuelo | Fecha | CHW del vuelo, % de la meta del avión | k_vol | k_weight | Dentro del criterio 1 de la calibración | Cajas de flor en las 22 posiciones | PAG que usa la flor sola, heurístico base | Máximo de pallets, heurístico base | Ídem, heurístico con mejora | Arándano con el máximo del heurístico con mejora (kg) | Ídem, en % del CHW del avión | Qué frena el pallet siguiente | Máximo con un pallet por PAG, heurístico base | Máximo con PAG exclusivas, heurístico base |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F20 | 30-abr | 28,3% | 0,991 | 1,160 | no | 1.435 | 6 | 44 | 44 | 19.888 | 30,7% | tope de 44 pallets | 22 | 32 |

**Por camiones, por vuelo.** Arándanos por camiones en los 19 vuelos de la comparación, con el arándano llegando en un camión más. Heurístico base: todos los casos de 19 vuelos (8970 casos, 33157 corridas). Heurístico con mejora y manifiesto: dos casos por orden de llegada (1114 casos, 29.6 horas de cálculo); entra más que con el heurístico base en 510, lo mismo en 604 y menos en 0. Un caso es un orden de llegada de los camiones de flor y una posición del camión de arándano. Regla de carga mínima, agregada el 9-dic-2026 después de la primera corrida de los 20 vuelos candidatos del D3 (`claude/DECISIONES.md` 75; `claude/revision-f20.md`): entra a la comparación un vuelo con carga registrada de al menos el 50% del objetivo de CHW del avión. Queda fuera F20, que va aparte al final. Resultados preliminares.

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

## 5. Techo de volumen por vuelo

Fuente: `uld_planner/research/gap/tablas_gap_real_es.md` (`gap_flights.py` y `gap_real_report.py`); el método está en `claude/comparacion-optimo.md`, sección 5. Volumen usado sobre el de las 22 posiciones, con las cajas extra; entre paréntesis, porcentaje del techo.

| Vuelo | Cajas T sobre las cajas ofrecidas | Techo solo con el módulo | Techo | Vuelo real | Heurístico base, información completa | Heurístico con mejora, información completa | Heurístico base por camiones, media de 30 órdenes | Heurístico con mejora y manifiesto por camiones, media de 30 órdenes |
|---|---|---|---|---|---|---|---|---|
| F01 (C1) | 0,2% | 91,27% | 91,30% | 85,5% | 90,99% (99,7%) | 91,17% (99,9%) | 90,21% (98,8%) | 91,07% (99,8%) |
| F02 (C2) | 4,1% | 93,58% | 94,39% | 84,8% | 93,24% (98,8%) | 93,49% (99,1%) | 92,45% (98,0%) | 93,41% (99,0%) |
| F03 | 1,0% | 91,31% | 91,46% | 84,6% | 90,96% (99,5%) | 91,40% (99,9%) | 90,26% (98,7%) | 91,22% (99,7%) |
| F04 | 1,5% | 91,89% | 92,13% | 81,2% | 90,74% (98,5%) | 91,82% (99,7%) | 89,94% (97,6%) | 91,32% (99,1%) |
| F05 * | 11,5% | 91,15% | 93,28% | 80,7% | 90,40% (96,9%) | 90,95% (97,5%) | 89,42% (95,9%) | 90,46% (97,0%) |
| F06 | 0,3% | 92,67% | 92,71% | 80,2% | 91,04% (98,2%) | 92,48% (99,7%) | 90,70% (97,8%) | 92,13% (99,4%) |
| F07 | 2,6% | 92,23% | 92,68% | 79,5% | 91,46% (98,7%) | 92,06% (99,3%) | 90,33% (97,5%) | 91,93% (99,2%) |
| F08 | 5,7% | 91,39% | 92,29% | 79,1% | 91,21% (98,8%) | 91,75% (99,4%) | 90,10% (97,6%) | 91,36% (99,0%) |
| F09 (C3) | 4,0% | 92,56% | 93,16% | 78,6% | 91,67% (98,4%) | 92,41% (99,2%) | 90,69% (97,3%) | 92,25% (99,0%) |
| F10 | 0,0% | 91,54% | 91,55% | 77,8% | 90,24% (98,6%) | 91,51% (100,0%) | 89,24% (97,5%) | 90,72% (99,1%) |
| F11 (C4) | 5,5% | 92,26% | 93,23% | 75,3% | 91,97% (98,7%) | 92,33% (99,0%) | 90,91% (97,5%) | 92,23% (98,9%) |
| F12 | 4,5% | 91,22% | 92,03% | 74,9% | 90,34% (98,2%) | 91,00% (98,9%) | 89,45% (97,2%) | 90,94% (98,8%) |
| F13 | 3,1% | 91,65% | 92,08% | 74,6% | 91,05% (98,9%) | 91,55% (99,4%) | 89,95% (97,7%) | 91,50% (99,4%) |
| F14 | 3,1% | 92,36% | 92,73% | 69,8% | 90,94% (98,1%) | 92,41% (99,7%) | 89,78% (96,8%) | 91,94% (99,1%) |
| F15 * | 6,3% | 93,37% | 94,58% | 66,0% | 92,36% (97,7%) | 93,03% (98,4%) | 91,25% (96,5%) | 92,82% (98,1%) |
| F16 * | 2,5% | 91,86% | 92,14% | 64,5% | 90,81% (98,6%) | 91,85% (99,7%) | 90,27% (98,0%) | 91,34% (99,1%) |
| F17 * | 0,0% | 92,38% | 92,38% | 63,0% | 91,38% (98,9%) | 92,38% (100,0%) | 91,39% (98,9%) | 92,38% (100,0%) |
| F18 * | 12,6% | 93,35% | 95,62% | 57,7% | 92,84% (97,1%) | 93,19% (97,5%) | 91,99% (96,2%) | 93,02% (97,3%) |
| F19 | 4,8% | 93,18% | 94,03% | 50,8% | 92,64% (98,5%) | 93,15% (99,1%) | 92,11% (98,0%) | 92,87% (98,8%) |
| **Porcentaje del techo: mínimo, media y máximo de los 19 vuelos** | | | | | 96,9%, 98,4% y 99,7% | 97,5%, 99,2% y 100,0% | 95,9%, 97,5% y 98,9% | 97,0%, 98,9% y 100,0% |

\* Vuelo fuera del criterio 1 de la calibración del D3.

Fuera de la comparación por la regla de carga mínima (`research/batches/flight_set.py`; `claude/DECISIONES.md` 75), F20: techo 93,25%; vuelo real 25,0%; heurístico base con información completa 92,91% (99,6% del techo); heurístico con mejora con información completa 93,15% (99,9% del techo); heurístico base por camiones 93,00% (99,7% del techo); heurístico con mejora y manifiesto por camiones 93,22% (100,0% del techo). No entra en la fila de resumen.

## 6. Cómo se regenera

```
cd uld_planner
PYTHONPATH=src python research/batches/final20_report.py
PYTHONPATH=src python research/batches/final20_figure.py
PYTHONPATH=src python research/batches/calibration20.py
PYTHONPATH=src python research/batches/extend20_report.py
PYTHONPATH=src python research/blueberries/real_flights_20_report.py
PYTHONPATH=src python research/blueberries/real_flights_trucks_together_20_report.py
PYTHONPATH=src python research/blueberries/real_flights_choices_report.py
PYTHONPATH=src python research/gap/gap_flights.py bound
PYTHONPATH=src python research/gap/gap_real_report.py
PYTHONPATH=src python research/batches/review_f20.py
```

La regla está en `research/batches/flight_set.py` (`MIN_SHARE = 0.50`). Cada reporte separa los vuelos en los que entran a la comparación (`flights`) y los que quedan fuera (`left_out`). Los tests de `tests/test_flight_set.py` comprueban que los cinco resúmenes tienen 19 vuelos y a F20 aparte.
