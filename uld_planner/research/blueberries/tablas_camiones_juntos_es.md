# Tablas en castellano de los arándanos por camiones, con el arándano llegando junto con la flor (generadas por real_flights_trucks_together_report.py; no editar a mano)

## Y1. Heurístico base: cuántos pallets entran según cuándo llega el camión de arándanos

| Vuelo | Camiones de flor | Máximo con información completa, heurístico base | Arándano antes que toda la flor: pallets que entran en los 30 órdenes | Arándano en cualquier momento: pallets que entran en todos los casos | Ídem: mediana de los casos | Ídem: casos en los que entra lo mismo que llegando antes | Arándano después de toda la flor: pallets que entran en los 30 órdenes |
|---|---|---|---|---|---|---|---|
| C1 | 13 | 5 | 4 | 2 | 4 | 386 de 420 | 2 |
| C2 | 17 | 8 | 6 | 2 | 6 | 459 de 540 | 2 |
| C3 | 13 | 12 | 10 | 4 | 11 | 340 de 420 | 4 |
| C4 | 11 | 16 | 14 | 6 | 14 | 247 de 360 | 6 |

## Y2. Heurístico base, por posición del camión de arándanos: pallets que entran en los 30 órdenes (entre paréntesis, la mediana)

| Vuelo | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 4 (4) | 4 (4) | 4 (4) | 4 (4) | 4 (4) | 4 (4) | 4 (4) | 4 (4) | 4 (4) | 4 (4) | 4 (4) | 2 (4) | 2 (4) | 2 (2) |  |  |  |  |
| C2 | 6 (7) | 6 (6) | 6 (6) | 6 (6) | 6 (7) | 6 (6,5) | 6 (7) | 6 (6) | 6 (6) | 6 (6) | 6 (6) | 6 (6) | 4 (6) | 4 (6) | 2 (6) | 2 (4) | 2 (4) | 2 (2) |
| C3 | 10 (11) | 10 (11) | 10 (11) | 10 (11,5) | 10 (11) | 10 (11,5) | 10 (11) | 10 (11) | 10 (11) | 8 (11) | 6 (10) | 6 (9) | 4 (6) | 4 (4) |  |  |  |  |
| C4 | 14 (14) | 13 (14) | 13 (14) | 13 (14) | 14 (14) | 12 (14) | 10 (14) | 8 (14) | 8 (13,5) | 8 (10) | 6 (8) | 6 (6) |  |  |  |  |  |  |

## Y3. PAG vacías cuando llega el camión de arándanos, heurístico base (mínimo a máximo de los 30 órdenes)

| Vuelo | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 22 | 15 a 21 | 12 a 21 | 11 a 20 | 9 a 19 | 8 a 18 | 7 a 16 | 6 a 15 | 4 a 13 | 3 a 13 | 2 a 11 | 1 a 9 | 1 a 8 | 1 |  |  |  |  |
| C2 | 22 | 18 a 21 | 15 a 21 | 14 a 21 | 11 a 21 | 10 a 21 | 8 a 19 | 8 a 19 | 8 a 19 | 7 a 19 | 4 a 18 | 3 a 18 | 2 a 14 | 2 a 12 | 1 a 9 | 1 a 8 | 1 a 5 | 1 |
| C3 | 22 | 13 a 21 | 12 a 21 | 9 a 20 | 8 a 20 | 7 a 19 | 6 a 19 | 6 a 17 | 5 a 16 | 4 a 15 | 3 a 14 | 3 a 14 | 2 a 11 | 2 |  |  |  |  |
| C4 | 22 | 11 a 21 | 10 a 21 | 9 a 21 | 8 a 20 | 6 a 20 | 5 a 18 | 4 a 17 | 4 a 16 | 4 a 14 | 3 a 13 | 3 |  |  |  |  |  |  |

## Y4. Heurístico con mejora y manifiesto contra heurístico base, en los mismos 10 casos (posición sorteada)

| Vuelo | Camiones de flor que llegaron antes que el arándano, en cada uno de los 10 casos | Heurístico base: lo que entra en cada caso | Heurístico con mejora y manifiesto: lo que entra en cada caso | Heurístico base: entra en los 10 casos | Heurístico con mejora y manifiesto: entra en los 10 casos | Casos en los que el heurístico con mejora entra más | Casos en los que entra menos | Segundos por corrida, heurístico con mejora (media) |
|---|---|---|---|---|---|---|---|---|
| C1 | 2, 6, 13, 4, 5, 4, 5, 2, 6, 11 | 4, 4, 2, 4, 4, 4, 4, 4, 4, 4 | 5, 5, 2, 5, 5, 5, 5, 5, 5, 4 | 2 | 2 | 8 | 0 | 29,1 |
| C2 | 2, 8, 16, 5, 7, 6, 6, 2, 8, 14 | 7, 7, 4, 6, 7, 7, 6, 6, 6, 4 | 8, 7, 4, 7, 8, 8, 7, 8, 6, 4 | 4 | 4 | 6 | 0 | 45,7 |
| C3 | 2, 6, 13, 4, 5, 4, 5, 2, 6, 11 | 11, 12, 4, 11, 12, 12, 11, 12, 12, 10 | 12, 12, 6, 12, 12, 13, 12, 13, 12, 12 | 4 | 6 | 7 | 0 | 35,2 |
| C4 | 1, 5, 11, 3, 4, 4, 4, 1, 5, 9 | 14, 15, 6, 15, 14, 14, 14, 14, 14, 12 | 16, 16, 6, 16, 15, 16, 16, 14, 16, 12 | 6 | 6 | 7 | 0 | 32,0 |

## Y5. Heurístico con mejora y manifiesto contra heurístico base, con el camión de arándanos después de toda la flor (10 órdenes)

| Vuelo | Camiones de flor que llegaron antes que el arándano, en cada uno de los 10 casos | Heurístico base: lo que entra en cada caso | Heurístico con mejora y manifiesto: lo que entra en cada caso | Heurístico base: entra en los 10 casos | Heurístico con mejora y manifiesto: entra en los 10 casos | Casos en los que el heurístico con mejora entra más | Casos en los que entra menos | Segundos por corrida, heurístico con mejora (media) |
|---|---|---|---|---|---|---|---|---|
| C1 | 13, 13, 13, 13, 13, 13, 13, 13, 13, 13 | 2, 2, 2, 2, 2, 2, 2, 2, 2, 2 | 2, 2, 2, 2, 2, 2, 2, 2, 2, 2 | 2 | 2 | 0 | 0 | 32,9 |
| C2 | 17, 17, 17, 17, 17, 17, 17, 17, 17, 17 | 2, 2, 2, 2, 2, 2, 2, 2, 2, 2 | 2, 3, 3, 3, 3, 2, 2, 3, 3, 2 | 2 | 2 | 6 | 0 | 41,9 |
| C3 | 13, 13, 13, 13, 13, 13, 13, 13, 13, 13 | 4, 4, 4, 4, 4, 4, 4, 4, 4, 4 | 6, 6, 6, 6, 6, 6, 6, 6, 6, 6 | 4 | 6 | 10 | 0 | 25,3 |
| C4 | 11, 11, 11, 11, 11, 11, 11, 11, 11, 11 | 6, 6, 6, 6, 6, 6, 6, 6, 6, 6 | 6, 8, 6, 6, 6, 7, 6, 6, 6, 7 | 6 | 6 | 3 | 0 | 19,9 |
