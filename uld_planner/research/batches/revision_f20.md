# Revisión del vuelo F20 (generado por review_f20.py; no editar a mano)

Resultados preliminares. Nada de esto vuelve a correr un heurístico: lee los registros del sponsor y los resúmenes guardados de los 20 vuelos.

## R1. Los 20 vuelos candidatos según los registros del sponsor

| Vuelo | Fecha | Código | Carga sobre el objetivo del avión (CHW) | Guías | Cajas | Cajas H sobre el total | Horas de salida distintas registradas | Horas entre la primera y la última | Guías facturadas por peso bruto |
|---|---|---|---|---|---|---|---|---|---|
| F01 | 2026-01-30 | QT-4012 | 92,8% | 8 | 6.012 | 73% | 1 (01-02 11:27) | 0,0 | 0 |
| F02 | 2026-04-26 | M2-0252 | 92,0% | 6 | 7.575 | 32% | 1 (27-04 22:28) | 0,0 | 0 |
| F03 | 2026-04-11 | M2-0252 | 91,8% | 7 | 6.076 | 40% | 1 (13-04 21:15) | 0,0 | 0 |
| F04 | 2026-04-17 | M2-0252 | 88,2% | 7 | 6.412 | 34% | 1 (17-04 18:33) | 0,0 | 0 |
| F05 | 2026-04-24 | 21 7796 | 87,6% | 7 | 6.655 | 19% | 1 (25-04 09:31) | 0,0 | 0 |
| F06 | 2026-04-30 | W8-0252 | 87,1% | 7 | 5.434 | 45% | 1 (01-05 18:38) | 0,0 | 0 |
| F07 | 2026-03-31 | 21-7796 | 86,4% | 6 | 6.826 | 41% | 1 (01-04 00:00) | 0,0 | 0 |
| F08 | 2026-04-29 | W8-0244 | 85,9% | 11 | 5.849 | 35% | 2 (30-04 06:29; 30-04 22:46) | 16,3 | 0 |
| F09 | 2026-04-30 | L72818 | 85,3% | 10 | 6.053 | 39% | 1 (30-04 18:27) | 0,0 | 0 |
| F10 | 2026-01-28 | CSB7731 | 84,5% | 7 | 5.313 | 57% | 1 (30-01 02:50) | 0,0 | 0 |
| F11 | 2026-04-21 | 21 7792 | 81,8% | 6 | 6.629 | 30% | 1 (21-04 20:34) | 0,0 | 0 |
| F12 | 2026-04-27 | 21-7789 | 81,3% | 6 | 6.471 | 42% | 1 (28-04 19:15) | 0,0 | 0 |
| F13 | 2026-01-26 | CSB7731 | 81,0% | 6 | 5.380 | 29% | 1 (28-01 05:09) | 0,0 | 0 |
| F14 | 2026-04-24 | M2-0252 | 75,9% | 5 | 4.386 | 30% | 1 (25-04 09:31) | 0,0 | 1 |
| F15 | 2026-04-26 | 217755 | 71,6% | 7 | 5.482 | 27% | 1 (27-04 18:19) | 0,0 | 0 |
| F16 | 2026-04-19 | M2-0252 | 70,1% | 9 | 4.370 | 19% | 1 (19-04 19:11) | 0,0 | 1 |
| F17 | 2026-04-14 | QT4102 | 68,4% | 5 | 5.213 | 54% | 1 (14-04 18:10) | 0,0 | 0 |
| F18 | 2026-02-02 | QT4222 | 62,6% | 4 | 4.676 | 51% | 1 (03-02 23:25) | 0,0 | 0 |
| F19 | 2026-03-28 | M7-4716 | 55,2% | 4 | 4.424 | 47% | 3 (28-03 18:18; 28-03 18:20; 28-03 18:21) | 0,1 | 0 |
| F20 | 2026-04-30 | QT-3022 | 28,3% | 4 | 2.028 | 87% | 2 (30-04 18:27; 01-05 14:14) | 19,8 | 2 |

- F20 es QT-3022 del 2026-04-30: 4 guías, 2.028 cajas, 28,3% del objetivo del avión (18.332 de 64.707 kg). El vuelo candidato que le sigue (F19) está en 55,2%.
- 2 de sus 4 guías se facturan por peso bruto (bruto mayor que volumétrico): CHW 18.332 kg, volumétrico 17.571 kg, bruto 16.867 kg. Vuelos candidatos con alguna guía facturada por peso bruto: F14, F16, F20.
- De los 35 vuelos de la lista, los que están por debajo del 50% del objetivo del avión: QT-3022 del 2026-04-30 (28,3%, estado en `vuelos.csv`: candidate); QT3018 1PARTE MEDIO del 2026-01-27 (38,7%, estado en `vuelos.csv`: excluded: combined code or split load).

## R2. Vuelos candidatos cuyas guías figuran con más de una hora de salida

La columna es `Date_Departure` de `awb_detail.xlsx`. Los archivos no dicen si es la salida real del avión o el momento en que se registró el despacho.

| Vuelo | Código | Hora de salida registrada | Guías | CHW (kg) | Sobre el objetivo del avión | Otras guías de la lista con esa misma hora |
|---|---|---|---|---|---|---|
| F08 | W8-0244 | 30-04 06:29 | 3 | 5.436 | 8,4% | ninguna |
| F08 | W8-0244 | 30-04 22:46 | 8 | 50.137 | 77,5% | ninguna |
| F19 | M7-4716 | 28-03 18:18 | 1 | 13.282 | 20,5% | ninguna |
| F19 | M7-4716 | 28-03 18:20 | 2 | 19.305 | 29,8% | ninguna |
| F19 | M7-4716 | 28-03 18:21 | 1 | 3.100 | 4,8% | ninguna |
| F20 | QT-3022 | 30-04 18:27 | 2 | 7.235 | 11,2% | 10 de L72818 |
| F20 | QT-3022 | 01-05 14:14 | 2 | 11.097 | 17,1% | ninguna |

- Vuelos candidatos con más de 3 horas entre la primera y la última salida registrada: F08, F20.

## R3. Qué cambia si F20 queda fuera

| Medida | Los 20 vuelos | Sin F20 (19 vuelos) |
|---|---|---|
| Volumen que usó el vuelo real: mínimo a máximo | 25,0% a 85,5% | 50,8% a 85,5% |
| Volumen que usó el vuelo real: media de los vuelos | 71,7% | 74,1% |
| Volumen usado con el heurístico base, por camiones: mínimo a máximo | 89,2% a 93,0% | 89,2% a 92,5% |
| Ganancia con el heurístico base, puntos: media de los vuelos (mínimo a máximo) | 14,6 (3,7 a 52,3) | 12,6 (3,7 a 31,7) |
| Ganancia con el heurístico base, puntos: mediana de los vuelos | 10,2 | 9,3 |
| Cajas extra con el heurístico base: media de los vuelos | 816 | 661 |
| Cajas extra con el heurístico base: mediana de los vuelos | 461 | 441 |
| Cajas extra con el heurístico base sobre las cajas que volaron: media, mediana y máximo | 30% ; 12% ; 262% | 18% ; 11% ; 64% |
| Volumen usado con el heurístico con mejora y manifiesto, por camiones: mínimo a máximo | 90,5% a 93,4% | 90,5% a 93,4% |
| Ganancia con el heurístico con mejora y manifiesto, puntos: media de los vuelos (mínimo a máximo) | 15,5 (4,3 a 52,4) | 13,6 (4,3 a 32,3) |
| Ganancia con el heurístico con mejora y manifiesto, puntos: mediana de los vuelos | 11,4 | 10,5 |
| Cajas extra con el heurístico con mejora y manifiesto: media de los vuelos | 899 | 747 |
| Cajas extra con el heurístico con mejora y manifiesto: mediana de los vuelos | 552 | 540 |
| Cajas extra con el heurístico con mejora y manifiesto sobre las cajas que volaron: media, mediana y máximo | 32% ; 14% ; 263% | 20% ; 13% ; 67% |
| Diferencia de ganancia entre los dos heurísticos, puntos: media de los vuelos (mínimo a máximo) | 0,95 (0,17 a 1,66) | 0,99 (0,59 a 1,66) |
| Órdenes de llegada en que el heurístico con mejora usa menos PAG | 151 de 600 | 151 de 570 |
| Órdenes en que usa más PAG | 0 de 600 | 0 de 570 |
| Vuelos con algún orden en que usa menos PAG | 10 de 20 | 10 de 19 |
| Órdenes en que deja entrar más cajas extra | 600 de 600 | 570 de 570 |
| Vuelos fuera del criterio 1 de la calibración | 6 de 20 | 5 de 19 |
| Vuelos que cumplen el criterio 4 (heurístico base, información completa) | 13 de 20 | 13 de 19 |
| Cajas extra, heurístico base, un camión por poscosecha: media de los vuelos | 815,9 | 660,9 |
| Cajas extra, heurístico con mejora sin manifiesto, un camión por poscosecha: media de los vuelos | 882,2 | 729,9 |
| Pallets de arándano con información completa, heurístico base: mínimo a máximo (mediana) | 5 a 44 (13,5) | 5 a 39 (12,0) |
| Pallets de arándano con información completa, heurístico con mejora: mínimo a máximo (mediana) | 5 a 44 (14,5) | 5 a 40 (13,0) |
| Vuelos en que entran 8 pallets de arándano o más (heurístico con mejora) | 18 de 20 | 17 de 19 |
| Vuelos en que lo que frena a los pallets de arándano es el tope de 44 y no el espacio | 1 de 20 | 0 de 19 |
| Pallets de arándano que entran en todos los casos, por camiones (heurístico base) | 2 a 32 | 2 a 18 |
| Casos en que entran N pallets o más, por camiones (heurístico base) | 20% a 92% | 37% a 92% |

- En F20 el heurístico base suma 3.760 cajas extra de media por orden: 2,62 veces las 1.435 cajas que volaron en las 22 posiciones, y 23,0% de las cajas extra de los 20 vuelos.
- En F20 los dos heurísticos usan las mismas PAG en los 30 órdenes sorteados (18 distintos, con 4 camiones): 6 en 30 con el base y 6 en 30 con el de mejora.

## R4. Cuánto mueve cada vuelo las medias (heurístico base, por camiones)

Cada fila dice cómo quedan las medias si se saca solo ese vuelo de los 20.

| Vuelo | Carga sobre el objetivo del avión | Volumen que usó el vuelo real | Camiones | Dentro del criterio 1 | Ganancia (puntos) | Cajas extra sobre lo que voló | Ganancia media de los otros 19 | Cajas extra medias de los otros 19 |
|---|---|---|---|---|---|---|---|---|
| F01 | 92,8% | 85,5% | 13 | sí | 3,7 | 4% | 15,2 | 851 |
| F02 | 92,0% | 84,8% | 17 | sí | 5,9 | 6% | 15,1 | 843 |
| F03 | 91,8% | 84,6% | 12 | sí | 4,4 | 4% | 15,1 | 850 |
| F04 | 88,2% | 81,2% | 15 | sí | 6,7 | 6% | 15,0 | 844 |
| F05 | 87,6% | 80,7% | 21 | no | 6,7 | 6% | 15,0 | 845 |
| F06 | 87,1% | 80,2% | 12 | sí | 8,0 | 8% | 14,9 | 842 |
| F07 | 86,4% | 79,5% | 17 | sí | 8,3 | 9% | 14,9 | 836 |
| F08 | 85,9% | 79,1% | 18 | sí | 8,5 | 8% | 14,9 | 841 |
| F09 | 85,3% | 78,6% | 13 | sí | 9,3 | 10% | 14,9 | 837 |
| F10 | 84,5% | 77,8% | 17 | sí | 8,8 | 11% | 14,9 | 838 |
| F11 | 81,8% | 75,3% | 11 | sí | 12,0 | 13% | 14,7 | 826 |
| F12 | 81,3% | 74,9% | 12 | sí | 11,2 | 14% | 14,8 | 825 |
| F13 | 81,0% | 74,6% | 21 | sí | 11,8 | 13% | 14,7 | 833 |
| F14 | 75,9% | 69,8% | 19 | sí | 15,4 | 22% | 14,6 | 822 |
| F15 | 71,6% | 66,0% | 22 | no | 19,4 | 28% | 14,3 | 803 |
| F16 | 70,1% | 64,5% | 13 | no | 19,8 | 32% | 14,3 | 806 |
| F17 | 68,4% | 63,0% | 2 | no | 21,8 | 37% | 14,2 | 787 |
| F18 | 62,6% | 57,7% | 15 | no | 26,4 | 48% | 14,0 | 775 |
| F19 | 55,2% | 50,8% | 10 | sí | 31,7 | 64% | 13,7 | 753 |
| F20 | 28,3% | 25,0% | 4 | no | 52,3 | 262% | 12,6 | 661 |

- Con los 20 vuelos: ganancia media 14,6 puntos y 816 cajas extra de media.
