# Tabla en castellano de los arándanos sobre los 19 vuelos de la comparación (generada por real_flights_20_report.py; no editar a mano)

Regla de carga mínima, agregada el 9-dic-2026 después de la primera corrida de los 20 vuelos candidatos del D3 (`claude/DECISIONES.md` 75; `claude/revision-f20.md`): entra a la comparación un vuelo con carga registrada de al menos el 50% del objetivo de CHW del avión. Queda fuera F20, que va aparte en la tabla W2.

## W1. Cuántos pallets de arándano entran en cada uno de los 19 vuelos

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

## W2. Fuera de la comparación por la regla de carga mínima: F20

| Vuelo | Fecha | CHW del vuelo, % de la meta del avión | k_vol | k_weight | Dentro del criterio 1 de la calibración | Cajas de flor en las 22 posiciones | PAG que usa la flor sola, heurístico base | Máximo de pallets, heurístico base | Ídem, heurístico con mejora | Arándano con el máximo del heurístico con mejora (kg) | Ídem, en % del CHW del avión | Qué frena el pallet siguiente | Máximo con un pallet por PAG, heurístico base | Máximo con PAG exclusivas, heurístico base |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F20 | 30-abr | 28,3% | 0,991 | 1,160 | no | 1.435 | 6 | 44 | 44 | 19.888 | 30,7% | tope de 44 pallets | 22 | 32 |
