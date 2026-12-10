# Tablas de la comparación de los heurísticos contra el óptimo en muestras de 10 a 100 cajas (generadas por gap_report.py; no editar a mano)

## G1. Gap contra el óptimo, por tamaño de la muestra

| Cajas en la muestra | Muestras | Óptimo probado | Gap del heurístico base: media (mediana; máximo) | Muestras en que el base llega al óptimo | Gap del heurístico con mejora: media (mediana; máximo) | Muestras en que el con mejora llega al óptimo | Muestras con gap exacto | Con mejora carga más / igual / menos que el base |
|---|---|---|---|---|---|---|---|---|
| 10 | 30 | 30 | 7,8% (2,8%; 26,1%) | 13 | 0,6% (0,0%; 3,1%) | 24 | 30 | 16 / 14 / 0 |
| 15 | 30 | 30 | 11,3% (6,4%; 36,1%) | 5 | 1,6% (1,6%; 6,4%) | 13 | 30 | 24 / 6 / 0 |
| 20 | 30 | 30 | 6,3% (4,0%; 26,2%) | 7 | 0,6% (0,0%; 4,0%) | 23 | 30 | 23 / 7 / 0 |
| 25 | 30 | 30 | 8,4% (8,3%; 23,0%) | 3 | 1,1% (0,8%; 3,7%) | 13 | 30 | 22 / 8 / 0 |
| 30 | 30 | 30 | 7,3% (5,9%; 17,6%) | 1 | 1,0% (0,8%; 4,3%) | 13 | 30 | 27 / 3 / 0 |
| 40 | 30 | 30 | 6,9% (6,9%; 16,0%) | 1 | 1,3% (1,3%; 3,3%) | 7 | 30 | 27 / 3 / 0 |
| 50 | 30 | 30 | 9,5% (8,5%; 17,6%) | 0 | 1,0% (1,0%; 2,5%) | 5 | 30 | 26 / 4 / 0 |
| 60 | 30 | 30 | 7,3% (6,8%; 16,6%) | 0 | 1,1% (1,1%; 2,3%) | 1 | 24 | 28 / 2 / 0 |
| 75 | 30 | 30 | 6,9% (6,7%; 14,3%) | 0 | 1,0% (1,0%; 2,6%) | 2 | 26 | 30 / 0 / 0 |
| 100 | 30 | 30 | 5,6% (4,9%; 13,2%) | 0 | 1,1% (1,1%; 1,9%) | 2 | 20 | 27 / 3 / 0 |
| **Todas** | 300 | 300 | 7,7% (6,4%; 36,1%) | 30 | 1,0% (0,8%; 6,4%) | 103 | 280 | 250 / 50 / 0 |

## G2. Tiempos y comprobaciones, por tamaño de la muestra

| Cajas en la muestra | Segundos del heurístico base: mediana (máximo) | Segundos del heurístico con mejora: mediana (máximo) | Segundos del óptimo con HiGHS: mediana (máximo) | Segundos del modelo con apoyo: mediana (máximo) | Modelo con apoyo probado óptimo | Gurobi repitió el óptimo: muestras (coinciden) | Modelo big M con Gurobi: muestras (probadas; coinciden) | Centro de gravedad fuera de tolerancia: base / con mejora |
|---|---|---|---|---|---|---|---|---|
| 10 | 0,0003 (0,0006) | 0,0010 (0,0013) | 0,01 (0,01) | 0,01 (0,02) | 30 | 30 (30) | 30 (30; 30) | 10 / 6 |
| 15 | 0,0004 (0,0007) | 0,0013 (0,0020) | 0,01 (0,02) | 0,01 (0,08) | 30 | 30 (30) | 0 (0; 0) | 2 / 8 |
| 20 | 0,0004 (0,0007) | 0,0016 (0,0020) | 0,01 (0,04) | 0,02 (1,66) | 30 | 30 (30) | 0 (0; 0) | 4 / 3 |
| 25 | 0,0004 (0,0005) | 0,0017 (0,0023) | 0,01 (0,30) | 0,04 (2,57) | 30 | 30 (30) | 0 (0; 0) | 4 / 3 |
| 30 | 0,0004 (0,0007) | 0,0020 (0,0023) | 0,01 (0,10) | 0,06 (1,21) | 30 | 30 (30) | 0 (0; 0) | 5 / 0 |
| 40 | 0,0005 (0,0008) | 0,0026 (0,0032) | 0,03 (0,11) | 0,12 (2,09) | 30 | 30 (30) | 0 (0; 0) | 4 / 1 |
| 50 | 0,0006 (0,0009) | 0,0030 (0,0042) | 0,04 (0,25) | 0,25 (14,27) | 30 | 30 (30) | 0 (0; 0) | 10 / 4 |
| 60 | 0,0007 (0,0010) | 0,0035 (0,0044) | 0,18 (1,03) | 4,54 (181,02) | 24 | 29 (29) | 0 (0; 0) | 6 / 0 |
| 75 | 0,0008 (0,0015) | 0,0046 (0,0079) | 0,14 (15,02) | 1,86 (181,37) | 26 | 18 (18) | 0 (0; 0) | 4 / 4 |
| 100 | 0,0010 (0,0015) | 0,0054 (0,0114) | 0,79 (4,08) | 54,92 (183,70) | 20 | 11 (11) | 0 (0; 0) | 0 / 0 |
| **Todas** | 0,0005 (0,0015) | 0,0023 (0,0114) | 0,02 (15,02) | 0,09 (183,70) | 280 | 268 (268) | 30 (30; 30) | 49 / 29 |
