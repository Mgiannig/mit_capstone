Las corridas de `run.py` que tenían solo los cuatro vuelos de calibración, en los 19 vuelos de la comparación (`extend20.py`). Regla de carga mínima, agregada el 9-dic-2026 después de la primera corrida de los 20 vuelos candidatos del D3 (`claude/DECISIONES.md` 75; `claude/revision-f20.md`): entra a la comparación un vuelo con carga registrada de al menos el 50% del objetivo de CHW del avión. Queda fuera F20, que va aparte en la tabla G. Mismos órdenes de llegada y mismo código. PAG usadas: para lo que voló. Cajas extra: las opcionales que todavía entran. Resultados preliminares.

**Tabla A.** Heurístico con mejora sin el manifiesto contra el heurístico base, camión por camión, un camión por poscosecha.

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

**Tabla C.** Tamaño del camión. 30 órdenes con uno y con dos camiones por poscosecha y 10 con cada tope; los topes de 500 y 250 cajas no tienen fuente. En cada celda, los cuatro repartos en ese orden.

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

**Tabla D.** Esperar: los camiones se planifican de a uno, o juntando 2 o 4 que llegan seguidos. Un camión por poscosecha, los mismos 10 órdenes, sin el manifiesto.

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

**Tabla E.** Seguir un plan armado con el manifiesto antes del primer camión.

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

**Tabla F.** Tiempos de cálculo medidos en una sola máquina: Intel(R) Core(TM) i7-10700 CPU @ 2.90GHz, 4 procesadores disponibles, Linux-6.8.0-149-generic-x86_64-with-glibc2.35, Python 3.10.12, un proceso. Los 19 vuelos; por camiones, los órdenes 0, 1 y 2. Es el tiempo del planificador; no cuenta la lectura de los datos (`timing.py`).

| Llegada de la carga | Algoritmo | Corridas | Camiones por vuelo | Segundos de cálculo, vuelo entero: mediana (mínimo a máximo) | Segundos, camión más lento: mediana (máximo) |
|---|---|---|---|---|---|
| Información completa | Heurístico base | 19 | 1 | 0,08 (0,06 a 0,11) |  |
| Información completa | Heurístico con mejora | 19 | 1 | 11,39 (4,96 a 22,20) |  |
| Por camiones | Heurístico base | 57 | 2 a 22 | 0,14 (0,06 a 0,21) | 0,03 (0,07) |
| Por camiones | Heurístico con mejora y manifiesto | 57 | 2 a 22 | 48,53 (7,95 a 85,32) | 6,45 (16,17) |

**Tabla G.** Fuera de la comparación por la regla de carga mínima: F20. No entra en los totales ni en los tiempos de las tablas A a F. Las mismas tablas A a E, con ese vuelo solo.

| Vuelo | Órdenes | Usa menos PAG | Igual | Usa más | Cajas extra, diferencia (media) | PAG fuera de centro de gravedad: menos / igual / más |
|---|---|---|---|---|---|---|
| F20 | 30 | 0 | 30 | 0 | 15,9 | 0 / 27 / 3 |
| **Total** | 30 | 0 | 30 | 0 |  | 0 / 27 / 3 |

| Vuelo | Órdenes | Usa menos PAG | Igual | Usa más | Cajas extra, diferencia (media) | PAG fuera de centro de gravedad: menos / igual / más |
|---|---|---|---|---|---|---|
| F20 | 30 | 0 | 30 | 0 | 1,2 | 3 / 27 / 0 |
| **Total** | 30 | 0 | 30 | 0 |  | 3 / 27 / 0 |

| Vuelo | Camiones: uno / dos por poscosecha / tope 500 / tope 250 | PAG usadas, base | PAG usadas, con mejora | Cajas extra que entran, base (media) | Cajas extra que entran, con mejora (media) | Dos por poscosecha, con mejora y manifiesto: PAG usadas; cajas extra (media); órdenes |
|---|---|---|---|---|---|---|
| F20 | 4 / 8 / 5 / 7 | 6 / 6 a 7 / 6 a 7 / 6 a 7 | 6 / 6 / 6 / 6 a 7 | 3.759,7 / 3.748,6 / 3.752,4 / 3.750,5 | 3.775,5 / 3.772,0 / 3.777,0 / 3.765,3 | 6 a 7; 3.766,0; 10 |

| Vuelo | PAG usadas, base: de a 1 / 2 / 4 camiones | PAG usadas, con mejora | Cajas extra que entran, base (media) | Cajas extra que entran, con mejora (media) | Órdenes |
|---|---|---|---|---|---|
| F20 | 6 / 6 / 6 | 6 / 6 / 6 | 3.759,3 / 3.759,0 / 3.753,0 | 3.775,0 / 3.775,2 / 3.769,0 | 10 |

| Vuelo | PAG del plan: base / con mejora | PAG en curso a la vez, un camión por poscosecha: plan base / plan con mejora (mínimo a máximo de los 30 órdenes) | Ídem, dos camiones por poscosecha | Cajas en espera (máximo de los 30 órdenes), un camión por poscosecha: plan base / plan con mejora | Ídem, dos camiones por poscosecha |
|---|---|---|---|---|---|
| F20 | 6 / 6 | 2 a 5 / 2 a 5 | 3 a 5 / 3 a 5 | 40 / 25 | 40 / 25 |
