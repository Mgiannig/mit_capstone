Arándanos por camiones en los 19 vuelos de la comparación, con el arándano llegando en un camión más. Heurístico base: todos los casos de 19 vuelos (8970 casos, 33157 corridas). Heurístico con mejora y manifiesto: dos casos por orden de llegada (1114 casos, 29.6 horas de cálculo); entra más que con el heurístico base en 510, lo mismo en 604 y menos en 0. Un caso es un orden de llegada de los camiones de flor y una posición del camión de arándano. Regla de carga mínima, agregada el 9-dic-2026 después de la primera corrida de los 20 vuelos candidatos del D3 (`claude/DECISIONES.md` 75; `claude/revision-f20.md`): entra a la comparación un vuelo con carga registrada de al menos el 50% del objetivo de CHW del avión. Queda fuera F20, que va aparte al final. Resultados preliminares.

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
