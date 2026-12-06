# Tablas en castellano de los arándanos sobre los vuelos de calibración (generadas por real_flights_report.py; no editar a mano)

## V1. Cuántos pallets de arándano entran con toda la flor del vuelo a bordo

| Vuelo | Cajas de flor del vuelo | Volumen que usa la flor sola | PAG que usa la flor sola, heurístico base | Ídem, heurístico con mejora | Máximo de pallets de arándano, heurístico base | Ídem, heurístico con mejora | Arándano con el máximo del heurístico con mejora (kg) | Ídem, en % del CHW del avión | Qué frena el pallet siguiente | Referencia: máximo con PAG exclusivas, heurístico base |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 4.255 | 85,5% | 21 | 21 | 5 | 5 | 2.260 | 3,5% | espacio | 2 |
| C2 | 5.363 | 84,8% | 20 | 20 | 8 | 8 | 3.616 | 5,6% | espacio | 4 |
| C3 | 4.285 | 78,6% | 19 | 19 | 12 | 13 | 5.876 | 9,1% | espacio | 6 |
| C4 | 4.692 | 75,3% | 19 | 18 | 16 | 16 | 7.232 | 11,2% | espacio | 6 |

## V2. El plan con el máximo de pallets

| Vuelo | Heurístico | Pallets | PAG con arándanos | PAG en uso | Volumen usado | Payload sin usar (kg) | PAG fuera de la tolerancia de centro de gravedad | Cajas en la última PAG |
|---|---|---|---|---|---|---|---|---|
| C1 | base | 5 | 3 | 22 | 88,6% | 930 | 1 | 427 |
| C1 | con mejora | 5 | 3 | 22 | 88,6% | 930 | 1 | 417 |
| C2 | base | 8 | 4 | 22 | 89,8% | 2.022 | 1 | 439 |
| C2 | con mejora | 8 | 4 | 22 | 89,8% | 2.022 | 1 | 420 |
| C3 | base | 12 | 6 | 22 | 86,1% | 2.293 | 1 | 392 |
| C3 | con mejora | 13 | 7 | 22 | 86,8% | 1.841 | 0 | 485 |
| C4 | base | 16 | 8 | 22 | 85,4% | 1.915 | 1 | 456 |
| C4 | con mejora | 16 | 8 | 22 | 85,4% | 1.915 | 1 | 403 |

## V3. Un pallet más que el máximo

| Vuelo | Heurístico | Pallets | Cajas de flor del vuelo que quedan sin cargar | En % de las cajas del vuelo | Qué frena | Payload sin usar (kg) |
|---|---|---|---|---|---|---|
| C1 | base | 6 | 61 | 1,43% | espacio | 594 |
| C1 | con mejora | 6 | 23 | 0,54% | espacio | 522 |
| C2 | base | 9 | 131 | 2,44% | espacio | 1.964 |
| C2 | con mejora | 9 | 118 | 2,20% | espacio | 1.896 |
| C3 | base | 13 | 65 | 1,52% | espacio | 2.062 |
| C3 | con mejora | 14 | 60 | 1,40% | espacio | 1.593 |
| C4 | base | 17 | 133 | 2,83% | espacio | 1.930 |
| C4 | con mejora | 17 | 72 | 1,53% | espacio | 1.691 |

## V4. Corridas y tiempos

| Vuelo | Corridas del heurístico base | Segundos por corrida, heurístico base (máximo) | Corridas del heurístico con mejora | Segundos por corrida, heurístico con mejora (mínimo a máximo) |
|---|---|---|---|---|
| C1 | 45 | 0,1 | 5 | 7,1 a 8,6 |
| C2 | 45 | 0,1 | 5 | 5,9 a 17,1 |
| C3 | 45 | 0,1 | 6 | 8,1 a 17,4 |
| C4 | 45 | 0,1 | 5 | 8,4 a 12,3 |
