# Tablas en castellano de las tres elecciones de las PAG combinadas (generadas por real_flights_choices_report.py; no editar a mano)

Regla de carga mínima, agregada el 9-dic-2026 después de la primera corrida de los 20 vuelos candidatos del D3 (`claude/DECISIONES.md` 75; `claude/revision-f20.md`): entra a la comparación un vuelo con carga registrada de al menos el 50% del objetivo de CHW del avión. Queda fuera F20, que va aparte en la tabla Z3.

## Z1. Máximo de pallets con cada alternativa, en los 19 vuelos

| Vuelo | Base: pallets en el centro, nada encima, pallets primero | Pallets contra un costado (sin la regla del centro) | Flor primero y pallets en las PAG que queden vacías | Flor encima permitida, apilando como el heurístico base | Regla SPLIT, nada encima | Regla SPLIT, flor encima permitida |
|---|---|---|---|---|---|---|
| F01 (C1) | 5 | 4 | 2 | 6 | 5 | 7 |
| F02 (C2) | 8 | 6 | 4 | 9 | 8 | 10 |
| F03 | 6 | 5 | 2 | 8 | 6 | 8 |
| F04 | 9 | 7 | 4 | 11 | 10 | 12 |
| F05 | 9 | 7 | 4 | 11 | 10 | 12 |
| F06 | 10 | 8 | 4 | 12 | 12 | 14 |
| F07 | 12 | 9 | 4 | 13 | 12 | 13 |
| F08 | 12 | 9 | 4 | 14 | 12 | 15 |
| F09 (C3) | 12 | 10 | 6 | 15 | 12 | 16 |
| F10 | 12 | 10 | 6 | 14 | 13 | 17 |
| F11 (C4) | 16 | 12 | 6 | 18 | 16 | 20 |
| F12 | 15 | 12 | 6 | 18 | 16 | 20 |
| F13 | 16 | 13 | 6 | 17 | 16 | 17 |
| F14 | 20 | 16 | 10 | 24 | 21 | 26 |
| F15 | 25 | 20 | 12 | 30 | 26 | 32 |
| F16 | 26 | 21 | 12 | 31 | 26 | 34 |
| F17 | 28 | 22 | 12 | 29 | 28 | 29 |
| F18 | 34 | 26 | 16 | 37 | 34 | 40 |
| F19 | 39 | 32 | 18 | 44 | 40 | 44 |

## Z2. Los cuatro vuelos de calibración: el plan con el máximo de cada alternativa

| Vuelo | Alternativa | Máximo de pallets | PAG con pallets | PAG fuera de la tolerancia de centro de gravedad | Cajas de flor sobre los pallets | Kg de flor sobre un pallet (media) | Ídem, el pallet más cargado | Volumen del contorno que queda encima de cada pallet (m³, media) |
|---|---|---|---|---|---|---|---|---|
| C1 | Base: pallets en el centro, nada encima, pallets primero | 5 | 3 | 1 | 0 | 0,0 | 0,0 | 0,96 |
| C1 | Pallets contra un costado (sin la regla del centro) | 4 | 2 | 1 | 0 | 0,0 | 0,0 | 1,25 |
| C1 | Flor primero y pallets en las PAG que queden vacías | 2 | 1 | 1 | 0 | 0,0 | 0,0 | 0,96 |
| C1 | Flor encima permitida, apilando como el heurístico base | 6 | 3 | 1 | 30 | 66,1 | 66,1 | 0,96 |
| C1 | Regla SPLIT, nada encima | 5 | 3 | 1 | 0 | 0,0 | 0,0 | 0,96 |
| C1 | Regla SPLIT, flor encima permitida | 7 | 4 | 1 | 98 | 96,7 | 97,3 | 0,96 |
| C2 | Base: pallets en el centro, nada encima, pallets primero | 8 | 4 | 1 | 0 | 0,0 | 0,0 | 0,96 |
| C2 | Pallets contra un costado (sin la regla del centro) | 6 | 3 | 1 | 0 | 0,0 | 0,0 | 1,25 |
| C2 | Flor primero y pallets en las PAG que queden vacías | 4 | 2 | 0 | 0 | 0,0 | 0,0 | 0,96 |
| C2 | Flor encima permitida, apilando como el heurístico base | 9 | 5 | 1 | 36 | 60,4 | 60,4 | 0,96 |
| C2 | Regla SPLIT, nada encima | 8 | 4 | 1 | 0 | 0,0 | 0,0 | 0,96 |
| C2 | Regla SPLIT, flor encima permitida | 10 | 5 | 1 | 120 | 88,6 | 88,6 | 0,96 |
| C3 | Base: pallets en el centro, nada encima, pallets primero | 12 | 6 | 1 | 0 | 0,0 | 0,0 | 0,96 |
| C3 | Pallets contra un costado (sin la regla del centro) | 10 | 5 | 1 | 0 | 0,0 | 0,0 | 1,25 |
| C3 | Flor primero y pallets en las PAG que queden vacías | 6 | 3 | 1 | 0 | 0,0 | 0,0 | 0,96 |
| C3 | Flor encima permitida, apilando como el heurístico base | 15 | 8 | 0 | 75 | 68,1 | 68,1 | 0,96 |
| C3 | Regla SPLIT, nada encima | 12 | 6 | 1 | 0 | 0,0 | 0,0 | 0,96 |
| C3 | Regla SPLIT, flor encima permitida | 16 | 8 | 1 | 134 | 85,8 | 93,6 | 0,96 |
| C4 | Base: pallets en el centro, nada encima, pallets primero | 16 | 8 | 1 | 0 | 0,0 | 0,0 | 0,96 |
| C4 | Pallets contra un costado (sin la regla del centro) | 12 | 6 | 1 | 0 | 0,0 | 0,0 | 1,25 |
| C4 | Flor primero y pallets en las PAG que queden vacías | 6 | 3 | 0 | 0 | 0,0 | 0,0 | 0,96 |
| C4 | Flor encima permitida, apilando como el heurístico base | 18 | 9 | 1 | 90 | 60,9 | 60,9 | 0,96 |
| C4 | Regla SPLIT, nada encima | 16 | 8 | 1 | 0 | 0,0 | 0,0 | 0,96 |
| C4 | Regla SPLIT, flor encima permitida | 20 | 10 | 1 | 201 | 82,0 | 89,0 | 0,96 |

## Z3. Fuera de la comparación por la regla de carga mínima: F20

| Vuelo | Base: pallets en el centro, nada encima, pallets primero | Pallets contra un costado (sin la regla del centro) | Flor primero y pallets en las PAG que queden vacías | Flor encima permitida, apilando como el heurístico base | Regla SPLIT, nada encima | Regla SPLIT, flor encima permitida |
|---|---|---|---|---|---|---|
| F20 | 44 | 44 | 32 | 44 | 44 | 44 |
