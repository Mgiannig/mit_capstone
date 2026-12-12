# Tablas en castellano de la calibración del D3 en los 19 vuelos (generadas por calibration20.py; no editar a mano)

Regla de carga mínima, agregada el 9-dic-2026 después de la primera corrida de los 20 vuelos candidatos del D3 (`claude/DECISIONES.md` 75; `claude/revision-f20.md`): entra a la comparación un vuelo con carga registrada de al menos el 50% del objetivo de CHW del avión. Queda fuera F20, que va aparte en la tabla K3.

## K1. Resultados de la calibración (tabla 5.2 del D3) en los 19 vuelos

| Vuelo | PAG usadas (R1) | Posiciones equivalentes al objetivo | Payload que queda en R1 (kg) | Cajas extra ofrecidas | Cajas extra cargadas (R2) | Volumen usado (R2) | Payload que queda en R2 (kg) | Ganancia (puntos) |
|---|---|---|---|---|---|---|---|---|
| F01 (C1) | 21 | 20,4 | 3.190 | 764 | 195 | 91,0% | 930 | 4,3 |
| F02 (C2) | 20 | 20,3 | 5.638 | 1.016 | 341 | 93,2% | 2.328 | 6,5 |
| F03 | 21 | 20,2 | 6.104 | 827 | 195 | 91,0% | 3.626 | 4,9 |
| F04 | 20 | 19,4 | 7.408 | 1.103 | 304 | 90,7% | 3.680 | 7,3 |
| F05 * | 20 | 19,3 | 6.361 | 1.184 | 309 | 90,4% | 2.447 | 7,4 |
| F06 | 20 | 19,2 | 9.101 | 998 | 334 | 91,0% | 4.970 | 8,3 |
| F07 | 20 | 19,0 | 6.283 | 1.310 | 504 | 91,5% | 1.377 | 9,2 |
| F08 | 20 | 18,9 | 9.798 | 1.153 | 397 | 91,2% | 5.168 | 9,3 |
| F09 (C3) | 19 | 18,8 | 7.717 | 1.227 | 472 | 91,7% | 2.452 | 10,0 |
| F10 | 19 | 18,6 | 8.795 | 1.127 | 441 | 90,2% | 3.871 | 9,5 |
| F11 (C4) | 19 | 18,0 | 9.147 | 1.618 | 680 | 92,0% | 2.376 | 12,8 |
| F12 | 19 | 17,9 | 9.057 | 1.617 | 674 | 90,3% | 2.707 | 11,9 |
| F13 | 19 | 17,8 | 7.794 | 1.364 | 523 | 91,0% | 839 | 12,6 |
| F14 | 17 | 16,7 | 12.225 | 1.416 | 699 | 90,9% | 3.575 | 16,3 |
| F15 * | 16 | 15,8 | 15.092 | 2.103 | 1.173 | 92,4% | 4.515 | 20,3 |
| F16 * | 16 | 15,4 | 16.639 | 1.789 | 997 | 90,8% | 6.301 | 20,2 |
| F17 * | 16 | 15,0 | 13.176 | 2.280 | 1.368 | 91,4% | 639 | 21,8 |
| F18 * | 14 | 13,8 | 18.254 | 2.555 | 1.654 | 92,8% | 3.487 | 27,0 |
| F19 | 13 | 12,1 | 21.943 | 3.187 | 2.066 | 92,6% | 4.138 | 32,2 |

\* Fuera del criterio 1 de la calibración del D3 (`k_vol` o `k_weight` fuera de 0,90 a 1,10).

## K2. CHW por PAG (tabla 5.3 del D3) en los 19 vuelos

| Vuelo | PAG usadas para lo que voló (R1) | Llenado mediano de una PAG | CHW mediano de una PAG armada por el heurístico (kg) | % del objetivo de 2.082 kg | Promedio real por posición (kg) | % del objetivo |
|---|---|---|---|---|---|---|
| F01 (C1) | 21 | 91,3% | 2.063 | 99,1% | 1.932 | 92,8% |
| F02 (C2) | 20 | 93,6% | 2.115 | 101,6% | 1.916 | 92,0% |
| F03 | 21 | 91,3% | 2.064 | 99,1% | 1.912 | 91,8% |
| F04 | 20 | 90,6% | 2.048 | 98,4% | 1.837 | 88,2% |
| F05 * | 20 | 90,1% | 2.035 | 97,7% | 1.825 | 87,6% |
| F06 | 20 | 90,3% | 2.042 | 98,1% | 1.814 | 87,1% |
| F07 | 20 | 92,2% | 2.085 | 100,1% | 1.798 | 86,3% |
| F08 | 20 | 91,4% | 2.066 | 99,2% | 1.788 | 85,9% |
| F09 (C3) | 19 | 91,3% | 2.063 | 99,1% | 1.777 | 85,3% |
| F10 | 19 | 89,4% | 2.020 | 97,0% | 1.760 | 84,5% |
| F11 (C4) | 19 | 92,3% | 2.086 | 100,2% | 1.703 | 81,8% |
| F12 | 19 | 91,2% | 2.062 | 99,0% | 1.692 | 81,3% |
| F13 | 19 | 91,1% | 2.059 | 98,9% | 1.687 | 81,0% |
| F14 | 17 | 90,7% | 2.050 | 98,5% | 1.577 | 75,7% |
| F15 * | 16 | 93,1% | 2.103 | 101,0% | 1.492 | 71,7% |
| F16 * | 16 | 90,8% | 2.051 | 98,5% | 1.458 | 70,0% |
| F17 * | 16 | 91,0% | 2.057 | 98,8% | 1.424 | 68,4% |
| F18 * | 14 | 93,4% | 2.110 | 101,4% | 1.304 | 62,6% |
| F19 | 13 | 93,2% | 2.106 | 101,2% | 1.148 | 55,2% |

\* Fuera del criterio 1 de la calibración del D3 (`k_vol` o `k_weight` fuera de 0,90 a 1,10).

## K3. Fuera de la comparación por la regla de carga mínima: F20

| Vuelo | PAG usadas (R1) | Posiciones equivalentes al objetivo | Payload que queda en R1 (kg) | Cajas extra ofrecidas | Cajas extra cargadas (R2) | Volumen usado (R2) | Payload que queda en R2 (kg) | Ganancia (puntos) |
|---|---|---|---|---|---|---|---|---|
| F20 * | 6 | 6,0 | 35.613 | 4.523 | 3.753 | 92,9% | 3.190 | 52,2 |

| Vuelo | PAG usadas para lo que voló (R1) | Llenado mediano de una PAG | CHW mediano de una PAG armada por el heurístico (kg) | % del objetivo de 2.082 kg | Promedio real por posición (kg) | % del objetivo |
|---|---|---|---|---|---|---|
| F20 * | 6 | 93,2% | 2.108 | 101,2% | 565 | 27,1% |

\* Fuera del criterio 1 de la calibración del D3 (`k_vol` o `k_weight` fuera de 0,90 a 1,10).
