# Tablas de la segunda versión de la comparación contra el óptimo (generadas por gap_real_report.py; no editar a mano)

## R1. Gap contra el óptimo en una fila del contorno real, por tamaño de la muestra

| Cajas en la muestra | Volumen de la muestra sobre el de la fila | Muestras | Muestras en que entra todo: óptimo / base / con mejora | Gap del heurístico base: media (mediana; máximo) | Muestras en que el base llega al óptimo | Gap del heurístico con mejora: media (mediana; máximo) | Muestras en que el con mejora llega al óptimo | Con mejora carga más / igual / menos que el base |
|---|---|---|---|---|---|---|---|---|
| 10 | 12% | 30 | 30 / 30 / 30 | 0,00% (0,00%; 0,00%) | 30 | 0,00% (0,00%; 0,00%) | 30 | 0 / 30 / 0 |
| 20 | 24% | 30 | 30 / 30 / 30 | 0,00% (0,00%; 0,00%) | 30 | 0,00% (0,00%; 0,00%) | 30 | 0 / 30 / 0 |
| 30 | 35% | 30 | 30 / 30 / 30 | 0,00% (0,00%; 0,00%) | 30 | 0,00% (0,00%; 0,00%) | 30 | 0 / 30 / 0 |
| 40 | 50% | 30 | 30 / 30 / 30 | 0,00% (0,00%; 0,00%) | 30 | 0,00% (0,00%; 0,00%) | 30 | 0 / 30 / 0 |
| 50 | 61% | 30 | 30 / 30 / 30 | 0,00% (0,00%; 0,00%) | 30 | 0,00% (0,00%; 0,00%) | 30 | 0 / 30 / 0 |
| 60 | 73% | 30 | 30 / 30 / 30 | 0,00% (0,00%; 0,00%) | 30 | 0,00% (0,00%; 0,00%) | 30 | 0 / 30 / 0 |
| 70 | 86% | 30 | 29 / 15 / 29 | 1,56% (0,17%; 6,80%) | 15 | 0,00% (0,00%; 0,00%) | 30 | 15 / 15 / 0 |
| 80 | 100% | 30 | 6 / 3 / 6 | 5,92% (7,38%; 12,23%) | 4 | 0,17% (0,00%; 1,18%) | 21 | 25 / 5 / 0 |
| 90 | 111% | 30 | 0 / 0 / 0 | 5,34% (5,06%; 12,05%) | 1 | 0,34% (0,30%; 0,98%) | 12 | 28 / 2 / 0 |
| 100 | 121% | 30 | 0 / 0 / 0 | 6,04% (5,20%; 13,45%) | 0 | 0,64% (0,59%; 1,37%) | 4 | 29 / 1 / 0 |
| 125 | 154% | 30 | 0 / 0 / 0 | 5,75% (5,57%; 12,57%) | 0 | 1,04% (0,98%; 2,14%) | 1 | 28 / 2 / 0 |
| 150 | 182% | 30 | 0 / 0 / 0 | 4,46% (3,63%; 12,40%) | 0 | 0,95% (0,98%; 2,05%) | 2 | 30 / 0 / 0 |
| 200 | 246% | 30 | 0 / 0 / 0 | 2,42% (2,18%; 6,95%) | 0 | 1,04% (1,09%; 1,97%) | 0 | 30 / 0 / 0 |
| **Muestras ajustadas** (el óptimo no puede cargar toda la muestra) | 154% | 175 | 0 / 0 / 0 | 4,99% (4,30%; 13,45%) | 2 | 0,72% (0,79%; 2,14%) | 35 | 168 / 7 / 0 |
| **Todas** | 97% | 390 | 215 / 198 / 215 | 2,42% (0,00%; 13,45%) | 200 | 0,32% (0,00%; 2,14%) | 250 | 185 / 205 / 0 |

## R2. Tiempos y comprobaciones, por tamaño de la muestra

| Cajas en la muestra | Segundos del heurístico base: mediana (máximo) | Segundos del heurístico con mejora: mediana (máximo) | Segundos del óptimo con HiGHS: mediana (máximo) | Variables del modelo: mediana (máximo) | Óptimo probado (volumen y FBE) | El óptimo en volumen y el óptimo en FBE cargan lo mismo | Gurobi repitió el óptimo: muestras (coinciden) | Óptimo alcanzado con apoyo completo (certificado) |
|---|---|---|---|---|---|---|---|---|
| 10 | 0,0001 (0,0002) | 0,0004 (0,0007) | 0,02 (0,18) | 400 (2.113) | 30 | 30 | 29 (29) | 30 |
| 20 | 0,0001 (0,0003) | 0,0011 (0,0018) | 0,05 (0,46) | 1.052 (3.363) | 30 | 30 | 27 (27) | 30 |
| 30 | 0,0004 (0,0005) | 0,0027 (0,0032) | 0,05 (0,70) | 1.052 (4.266) | 30 | 30 | 25 (25) | 30 |
| 40 | 0,0005 (0,0007) | 0,0025 (0,0035) | 0,08 (0,52) | 1.375 (3.363) | 30 | 30 | 25 (25) | 30 |
| 50 | 0,0006 (0,0010) | 0,0031 (0,0053) | 0,11 (0,92) | 1.602 (4.266) | 30 | 30 | 20 (20) | 30 |
| 60 | 0,0007 (0,0009) | 0,0034 (0,0055) | 0,34 (1,09) | 3.363 (4.266) | 30 | 30 | 10 (10) | 30 |
| 70 | 0,0007 (0,0010) | 0,0047 (0,0067) | 0,14 (1,24) | 1.725 (4.266) | 30 | 30 | 17 (17) | 30 |
| 80 | 0,0007 (0,0010) | 0,0047 (0,0085) | 0,47 (4,74) | 2.962 (4.266) | 30 | 30 | 14 (14) | 30 |
| 90 | 0,0007 (0,0011) | 0,0046 (0,0086) | 0,30 (5,44) | 2.560 (4.266) | 30 | 30 | 13 (13) | 30 |
| 100 | 0,0007 (0,0040) | 0,0048 (0,0209) | 0,92 (7,00) | 3.625 (4.266) | 30 | 30 | 11 (11) | 30 |
| 125 | 0,0006 (0,0009) | 0,0041 (0,0075) | 1,05 (5,55) | 4.266 (4.266) | 30 | 30 | 9 (9) | 30 |
| 150 | 0,0006 (0,0010) | 0,0039 (0,0076) | 1,75 (6,61) | 4.266 (4.266) | 30 | 30 | 4 (4) | 30 |
| 200 | 0,0005 (0,0008) | 0,0036 (0,0058) | 1,31 (5,39) | 4.266 (4.266) | 30 | 30 | 2 (2) | 22 |
| **Todas** | 0,0006 (0,0040) | 0,0036 (0,0209) | 0,18 (7,00) | 1.757 (4.266) | 390 | 390 | 206 (206) | 382 |

## R3. Muestras ajustadas según cuántas cajas T trae la muestra (lo que el módulo de 12,5 cm deja cargar: 4.226,25 litros)

| Cajas T en la muestra | Muestras | Litros del óptimo por encima de lo que deja el módulo, media | Gap del heurístico con mejora: media (mediana; máximo) | Muestras en que el con mejora llega al óptimo | Gap del heurístico base: media (mediana; máximo) |
|---|---|---|---|---|---|
| 0 | 1 | 0,0 | 0,00% (0,00%; 0,00%) | 1 | 8,70% (8,70%; 8,70%) |
| 1 o 2 | 33 | 13,0 | 0,21% (0,20%; 0,40%) | 11 | 4,97% (4,11%; 11,53%) |
| 3 o 4 | 55 | 29,6 | 0,51% (0,59%; 0,79%) | 13 | 5,06% (4,91%; 12,94%) |
| 5 o 6 | 43 | 45,7 | 0,81% (0,98%; 1,18%) | 8 | 5,55% (4,86%; 13,45%) |
| 7 a 9 | 35 | 65,8 | 1,20% (1,28%; 1,76%) | 2 | 4,36% (2,37%; 12,57%) |
| 10 o más | 8 | 91,3 | 1,74% (1,67%; 2,14%) | 0 | 3,86% (2,65%; 11,86%) |

Lo que deja el módulo, calculado con la geometría de la fila: 4.226,25 litros (94,4% de la fila). En las 120 muestras de 100 cajas o más, el óptimo es igual a ese volumen más 8,4 litros por cada caja T de la muestra en 120; el heurístico con mejora carga menos que ese volumen en 0 y exactamente ese volumen en 78.

Primera versión (contorno escalado, `resultados_gap.jsonl`): de sus 300 muestras, 82 no traen cajas T; en ellas el gap máximo del heurístico con mejora es 0,00%. En las 218 que traen cajas T, su gap medio es 1,42%.

## R4. Techo de volumen de cada vuelo en las 22 posiciones y cuánto de ese techo alcanza cada heurístico

Volumen usado sobre el de las 22 posiciones, con las cajas extra. Entre paréntesis, porcentaje del techo.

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

Comprobación del techo con el modelo exacto: 80 modelos de una fila (las medidas de cada vuelo, con 0, 1, 3 y 12 cajas T); el óptimo es igual al techo de una fila en 80 y no quedó probado en 0.

## R5. Hasta dónde llega el modelo por pares (big M) y el modelo de posiciones, en las muestras ajustadas de la primera versión

| Cajas en la muestra | Muestras | Modelo de posiciones (HiGHS): óptimo probado; segundos, mediana | Modelo por pares (HiGHS): óptimo probado; segundos, mediana; distancia media entre su mejor armado y su cota al cortar | Modelo por pares (Gurobi, licencia limitada): corridas; óptimo probado; segundos, mediana |
|---|---|---|---|---|
| 10 | 5 | 5; 0,01 | 5; 1,4; no se cortó | 5; 5; 0,7 |
| 15 | 5 | 5; 0,01 | 0; 60,0; 20,9% | 5; 0; 60,0 |
| 20 | 5 | 5; 0,01 | 0; 60,0; 21,5% | 5; 0; 60,0 |
| 25 | 5 | 5; 0,01 | 0; 60,1; 17,1% | 1; 0; 60,1 |

Corridas del modelo por pares que probaron el óptimo: 10; con el mismo valor que el modelo de posiciones: 10. Corridas en que el modelo por pares encontró un armado mejor que el óptimo del modelo de posiciones: 0.
