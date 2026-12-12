# Comparación de la entrega final en los 20 vuelos elegibles

**Aviso del 9-dic-2026: F20 quedó fuera de la comparación (`DECISIONES.md` 75).** Regla de carga mínima: entra un vuelo con al menos el 50% del objetivo de CHW del avión, y F20 voló con el 28,3%. Este documento se escribió con los 20 vuelos y su texto no se reescribió: conserva los números con F20 (600 órdenes, vuelo real de 25,0% a 85,5%, heurístico base hasta 93,0%, seis vuelos fuera del criterio 1, 16 vuelos que no eran de calibración). Los vigentes, con 19 vuelos, están en `claude/resultados-19-vuelos.md` y en `uld_planner/research/batches/tablas_final_20_es.md`: 570 órdenes, vuelo real de 50,8% a 85,5%, heurístico base de 89,2% a 92,5%, cinco vuelos fuera del criterio 1 y 15 que no eran de calibración. No cambia lo que no depende de F20: el heurístico con mejora usa menos PAG en 151 órdenes y en ninguno usa más. Por qué se sacó: `claude/revision-f20.md`.

Fecha: 4-dic-2026 (las corridas terminaron a las 00:27 del 5-dic). Original: `claude/comparacion-20-vuelos.md` en la carpeta del proyecto. En el Project está partido en tres por tamaño: `claude/comparacion-20-vuelos.md` (secciones 0 a 2), `claude/comparacion-20-vuelos-parte2.md` (secciones 3 y 4) y `claude/comparacion-20-vuelos-parte3.md` (secciones 5 a 9).

**Preliminar.** Todo lo que sigue mide lugar disponible bajo los supuestos del modelo. No son ahorros ni un resultado esperable en la operación.

Este documento amplía la tabla A de `claude/baches-camiones-resultados.md`, que comparaba cuatro vuelos. No la reemplaza: los cuatro vuelos de calibración están acá con los mismos números (sección 2.5).

**Nombres (6-dic-2026).** "Heurístico base" es el heurístico del D3 y "heurístico con mejora" es el que le suma la fase de mejora (destruir y reconstruir). Hasta el 6-dic se llamaban "versión 0" y "versión 2" (`DECISIONES.md` 52); el código y los nombres de archivos conservan `v0` y `v2`.

## 0. En una página

**Qué pediste (4-dic).** Agregaste `Vuelos calibración-todos.xlsx` y pediste revisarlo y ver si se podía ampliar la comparación, porque les criticaron que solo se hubieran usado cuatro vuelos (`DECISIONES.md` 45).

**Respuesta corta.** Se puede, y está hecho. La comparación de la entrega final (vuelo real sin heurístico, heurístico base y heurístico con mejora, que usa el manifiesto, con la carga llegando por camiones) ahora cubre los 20 vuelos elegibles del D3. Son todos los que hay: los otros 15 vuelos del registro están excluidos por los criterios del D3. También rehice con los 20 las dos tablas de la calibración del D3, que eran las que tenían cuatro filas. Lo que se había dicho con cuatro vuelos se sostiene en los otros 16, con un matiz (punto 3).

**El archivo.** Dice lo mismo que los datos con los que veníamos trabajando: coincide en los 35 vuelos. Tiene un daño de formato (210 números divididos por mil y 1.185 medidas convertidas en fechas), así que no lo usé como entrada de las corridas. Usé `data/`, como la calibración del D3 (sección 1).

**Qué salió.** Son 1.200 corridas por camiones: 30 órdenes de llegada por vuelo, con cada heurístico.

1. **Los dos heurísticos cargan todo lo que voló,** en los 600 órdenes de los 20 vuelos. Ninguna corrida tuvo violaciones distintas de la tolerancia de centro de gravedad.
2. **Volumen usado.** Los vuelos reales usaron entre 25,0% y 85,5% del volumen de las 22 posiciones. Con las cajas extra que todavía entran, el heurístico base llega a entre 89,2% y 93,0%, y el heurístico con mejora a entre 90,5% y 93,4%. Eso vale para los 20 vuelos, sin importar qué tan lleno voló cada uno (figura 1).
3. **Heurístico con mejora contra heurístico base.** El heurístico con mejora nunca usa más PAG y siempre deja más lugar: en los 600 órdenes entran más cajas extra, 83 más en promedio. Usa una PAG menos en 151 de los 600 órdenes. El matiz es este: en los cuatro vuelos de calibración eso pasaba en 64 de 120 órdenes (53%), y en los otros 16 pasa en 87 de 480 (18%). El ahorro de una PAG es menos frecuente fuera de los cuatro vuelos elegidos.
4. **Ganancia sobre el vuelo real.** El heurístico con mejora queda por encima del heurístico base en los 20 vuelos: 0,95 puntos del objetivo del avión en promedio (de 0,17 a 1,66 según el vuelo). La ganancia total va de 3,7 a 52,3 puntos con el heurístico base y de 4,3 a 52,4 con el heurístico con mejora. Ese rango tan ancho no describe al heurístico: describe cuánto lugar libre tenía cada vuelo (sección 3.2, punto 5).
5. **Lo que frenó las cajas extra fue el espacio, no el peso,** en todas las corridas.
6. **Las tablas de la calibración del D3, rehechas con los 20 vuelos** (sección 4; son las tablas 5.2 y 5.3 del D3, con el heurístico base e información completa). Una PAG armada por el heurístico con la mezcla de cada vuelo llega a entre 97,0% y 101,6% del objetivo de 2.082 kg; con cuatro vuelos el D3 decía 99,1% a 101,6%. Con las cajas extra se usa entre 90,2% y 93,2% del volumen; el D3 decía 91% a 93%.
7. **Criterios de la calibración del D3 en los 20 vuelos** (sección 4.3), con información completa. El criterio 2 se cumple en los 20. El 1, en 14. El 3, en 15 con el heurístico base y en 19 con el heurístico con mejora. El 4, en 13: no lo cumplen los siete vuelos más vacíos.

**Cuidados para escribirlo.**

- Seis vuelos (F05, F15, F16, F17, F18 y F20) quedan fuera del criterio 1 de la calibración. Las tablas dan también la lectura con los 14 que lo cumplen, y dice lo mismo.
- En los vuelos más vacíos la ganancia es grande porque el vuelo voló con mucho lugar libre. El D3 ya decía que pudo no haber más carga ese día. Para comparar entre vuelos conviene el volumen usado, no la ganancia.
- F17 tiene 2 camiones y F20 tiene 4. Ahí "por camiones" dice poco.
- Del vuelo real no se sabe cuántas PAG se armaron. La comparación con "sin heurístico" es contra el total del vuelo.

**Dónde está.** Código y resultados en `uld_planner/research/batches/` (sección 8). Tests: 118 aprobados y 3 salteados. No commiteé nada a git.

## 1. El archivo nuevo: `Vuelos calibración-todos.xlsx`

### 1.1 Qué trae

Dos hojas:

- **"Lista de Vuelos".** Una fila por vuelo, 35 vuelos. Columnas: vuelo, fecha, grupo, destino, cantidad de AWB, cajas, CHW real, peso bruto real, % de wet pack y tres columnas de sí o no sobre si el vuelo excede la capacidad del avión.
- **"Todos los vuelos".** Un bloque por vuelo (35 bloques). Cada bloque tiene un encabezado (vuelo, fecha, destino, AWB, grupo, CHW real, bruto real y % de la meta del 767-300F) y el detalle de cajas por código: tipo físico, código de caja, nombre en catálogo, largo, ancho, alto, volumen de catálogo, cajas, % de cajas del vuelo, FE y tipo comercial. Son 1.122 líneas de cajas en total.

Los grupos de la hoja de lista son los del D3 (sección 5.2): 4 de calibración (C1 a C4), 16 "Elegible (no seleccionado)", 11 "Excluido: 5Y (> capacidad 767)", 2 "Excluido: destino LAX" y 2 "Excluido: vuelo partido/combinado". Total 35: 20 elegibles y 15 excluidos.

**Los 20 elegibles son todos los vuelos que se pueden usar.** No hay más vuelos en `data/`, y los 15 excluidos lo están por los criterios que el D3 fijó antes de correr el modelo. Pasar de 4 a 20 es usar todos los elegibles, no una muestra más grande.

### 1.2 Qué revisé y qué encontré

**Tabla R.** Revisión del archivo contra lo que el proyecto arma desde `data/`. Script: `uld_planner/research/batches/review_flights_workbook.py`; salida: `revision_excel_vuelos.json`.

| Qué comparé | Contra qué | Resultado |
|---|---|---|
| Cajas, CHW real, bruto real y cantidad de AWB de los 35 vuelos | `uld_planner/calibration/vuelos.csv`, que arma `scripts/calibration.py` desde `data/` | Coinciden los 35, una vez corregidos los números divididos por mil (1.3) |
| % de wet pack de los 35 vuelos | `uld_planner/research/real_catalog/vuelos_cajas.csv` (catálogo real, noviembre) | Coinciden los 35 |
| Los 20 vuelos de los grupos "Calibración" y "Elegible" | Los vuelos F01 a F20 que preparé el 3-dic para arándanos (`research/blueberries/vuelos_20.json`) | Son los mismos 20, y las etiquetas C1 a C4 caen en los mismos vuelos |
| Los 15 excluidos | El estado de cada vuelo en `calibration/vuelos.csv` | Coinciden los 15 |
| Total de cajas de cada bloque | La suma de sus líneas | Coincide en los 35 bloques |
| Largo × ancho × alto | El volumen de catálogo de la misma línea | Coincide en las 1.068 líneas que traen dimensiones, una vez recuperadas las celdas convertidas en fecha (1.3) |
| Volumen de catálogo de todas las cajas de un vuelo | El peso volumétrico facturado del vuelo | No coincide: ver 1.5 |

En contenido, el archivo dice lo mismo que los datos con los que ya veníamos trabajando. No encontré ningún vuelo ni ningún total (cajas, CHW, bruto, AWB, % de wet pack) distinto. El detalle por código de caja no lo pude comparar tipo por tipo, porque una misma línea del Excel mezcla varios tipos comerciales (por ejemplo "F/H/Q").

### 1.3 El daño de formato

El archivo tiene dos problemas de formato. No cambian las conclusiones, pero conviene saberlo antes de pasárselo a alguien o de leer números de ahí:

1. **210 números quedaron divididos por mil.** Ejemplo: en "Lista de Vuelos", la celda F2 (cajas del primer vuelo) vale 6,012 (seis enteros y doce milésimas) donde son 6.012 cajas, y la celda G2 vale 60,042 donde son 60.042 kg de CHW. Son 105 números en la hoja de lista (cajas, CHW y bruto de los 35 vuelos), 70 en los encabezados de los bloques (CHW y bruto) y 35 en los totales de los bloques.
2. **1.185 celdas de medidas quedaron convertidas en fechas.** Ejemplo: en "Todos los vuelos", la celda F8 dice 30 de mayo donde el ancho es 30,5 cm, y la celda G14 dice 20 de marzo donde el alto es 20,3 cm. Son 444 en alto, 412 en ancho, 33 en largo, 134 en volumen y 162 en FE. Se recuperan leyendo "día.mes" como el número: con eso, largo × ancho × alto da el volumen de catálogo en las 1.068 líneas con dimensiones.

Además, 2.544 medidas están guardadas como texto y no como número (por ejemplo "38.1" en la celda F6), y 54 líneas no traen dimensiones: 32 de wet pack (1.524 cajas) y 22 de "Otra / sin código" (478 cajas).

Los dos problemas son los que aparecen cuando números escritos con punto decimal pasan por una planilla configurada con coma decimal. Eso es una lectura mía a partir del patrón; no sé cómo se armó el archivo.

### 1.4 Qué usé como entrada de las corridas

No usé el Excel como entrada. Usé `data/`, por el mismo camino que la calibración del D3 (`scripts/calibration.py` → `calibration/vuelos.csv`). Dos razones:

- El Excel coincide con eso en los 35 vuelos (tabla R), así que el contenido es el mismo.
- Leer el Excel obligaba a reparar 1.395 celdas con reglas (las 210 y las 1.185), y cualquier error en esa reparación habría entrado a los resultados.

El Excel sirvió para lo que hacía falta: confirmar cuáles son los 20 vuelos y a qué grupo pertenece cada uno.

### 1.5 Lo que el Excel trae y el modelo no usa: las dimensiones por código

El detalle por código de caja con sus dimensiones de catálogo es información que el modelo no usa. El modelo del D3, y esta comparación, trabajan con los cinco tipos comerciales (F, H, Q, T y O), con medidas de catálogo ajustadas por `k_vol` y `k_weight` para que el volumen y el peso del vuelo den lo facturado.

Probé qué pasaría si se usaran las dimensiones por código tal como vienen: sumé el volumen de catálogo de todas las cajas de cada vuelo y lo comparé con el peso volumétrico facturado (a 6.000 cm³ por kg). En los 20 vuelos elegibles la suma da entre 0,95 y 2,03 veces lo facturado, con mediana 1,38, y en 17 de los 20 supera lo facturado en más de 10%. Eso sin contar las cajas de las líneas que no traen dimensiones. Es decir: con esas dimensiones, las cajas ocuparían bastante más volumen que el que se facturó.

No sé cuál de los dos números está más cerca de la caja física. Lo que sí se puede decir es que las dimensiones por código no se pueden usar directamente sin resolver antes esa diferencia. Ya lo había visto en noviembre al armar el catálogo real (`research/real_catalog/build.py`): los códigos cuya denominación maestra es wet pack daban 2,3 veces el volumétrico facturado. Queda anotado en `PENDIENTES.md`.

## 2. Qué se comparó y cómo

Es la misma comparación de la entrega final que ya estaba hecha para cuatro vuelos (`claude/baches-camiones-resultados.md`, tabla A y sección 5.3), con el mismo código, sobre los 20 vuelos.

### 2.1 Los 20 vuelos

Los nombro F01 a F20, del más lleno al más vacío por CHW. F01, F02, F09 y F11 son C1, C2, C3 y C4. Los códigos de vuelo quedan en `calibration/vuelos.csv`.

Cada vuelo se prepara con las fórmulas de la calibración del D3 (`scripts/calibration.py`, función `scenario`):

- Cajas por tipo (F, H, Q, T, O) según los despachos.
- Altos y pesos de catálogo multiplicados por `k_vol` y `k_weight`, para que el volumen y el peso del vuelo den lo facturado.
- A las 22 posiciones de la cubierta principal se les asigna el 70,8% de cada tipo de caja. El resto del avión queda como voló.
- Payload para las 22 posiciones: 52.480 kg menos el peso bruto de lo que viajó fuera de ellas.

**Tabla 1.** Los 20 vuelos.

| Vuelo | Fecha | Grupo en el D3 | Carga del avión sobre el objetivo (CHW) | Cajas en las 22 posiciones | Volumen que usó el vuelo real | Posiciones equivalentes por peso | k_vol | k_weight | Dentro del criterio 1 | Camiones | Cajas por camión: mediana (mínimo a máximo) | Órdenes de llegada distintos entre los sorteados |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F01 | 2026-01-30 | Calibración C1 | 92,8% | 4.255 | 85,5% | 20,41 | 1,062 | 1,063 | sí | 13 | 246 (66 a 1.332) | 30 |
| F02 | 2026-04-26 | Calibración C2 | 92,0% | 5.363 | 84,8% | 20,25 | 1,096 | 1,051 | sí | 17 | 81 (7 a 1.455) | 30 |
| F03 | 2026-04-11 | Elegible, no seleccionado | 91,8% | 4.301 | 84,6% | 20,20 | 1,063 | 1,011 | sí | 12 | 260 (165 a 724) | 30 |
| F04 | 2026-04-17 | Elegible, no seleccionado | 88,2% | 4.540 | 81,2% | 19,41 | 1,021 | 0,983 | sí | 15 | 249 (4 a 1.305) | 30 |
| F05 | 2026-04-24 | Elegible, no seleccionado | 87,6% | 4.712 | 80,7% | 19,28 | 1,113 | 1,104 | no | 21 | 216 (14 a 591) | 30 |
| F06 | 2026-04-30 | Elegible, no seleccionado | 87,1% | 3.847 | 80,2% | 19,17 | 1,030 | 0,966 | sí | 12 | 242 (82 a 866) | 30 |
| F07 | 2026-03-31 | Elegible, no seleccionado | 86,4% | 4.831 | 79,5% | 19,00 | 1,031 | 1,040 | sí | 17 | 180 (2 a 1.640) | 30 |
| F08 | 2026-04-29 | Elegible, no seleccionado | 85,9% | 4.140 | 79,1% | 18,89 | 1,064 | 0,996 | sí | 18 | 173 (3 a 739) | 30 |
| F09 | 2026-04-30 | Calibración C3 | 85,3% | 4.285 | 78,6% | 18,78 | 0,960 | 0,949 | sí | 13 | 133 (38 a 2.162) | 30 |
| F10 | 2026-01-28 | Elegible, no seleccionado | 84,5% | 3.761 | 77,8% | 18,59 | 1,017 | 0,991 | sí | 17 | 111 (24 a 652) | 30 |
| F11 | 2026-04-21 | Calibración C4 | 81,8% | 4.692 | 75,3% | 17,99 | 0,981 | 0,979 | sí | 11 | 180 (1 a 2.657) | 30 |
| F12 | 2026-04-27 | Elegible, no seleccionado | 81,3% | 4.580 | 74,9% | 17,88 | 1,014 | 1,020 | sí | 12 | 316 (119 a 1.173) | 30 |
| F13 | 2026-01-26 | Elegible, no seleccionado | 81,0% | 3.809 | 74,6% | 17,83 | 0,974 | 1,013 | sí | 21 | 86 (22 a 811) | 30 |
| F14 | 2026-04-24 | Elegible, no seleccionado | 75,9% | 3.105 | 69,8% | 16,66 | 0,947 | 0,948 | sí | 19 | 117 (1 a 808) | 30 |
| F15 | 2026-04-26 | Elegible, no seleccionado | 71,6% | 3.881 | 66,0% | 15,76 | 1,149 | 1,129 | no | 22 | 144 (32 a 747) | 30 |
| F16 | 2026-04-19 | Elegible, no seleccionado | 70,1% | 3.093 | 64,5% | 15,41 | 0,811 | 0,782 | no | 13 | 75 (5 a 1.603) | 30 |
| F17 | 2026-04-14 | Elegible, no seleccionado | 68,4% | 3.691 | 63,0% | 15,05 | 0,816 | 0,884 | no | 2 | 1.846 (1 a 3.690) | 2 |
| F18 | 2026-02-02 | Elegible, no seleccionado | 62,6% | 3.311 | 57,7% | 13,78 | 1,094 | 1,126 | no | 15 | 161 (5 a 829) | 30 |
| F19 | 2026-03-28 | Elegible, no seleccionado | 55,2% | 3.132 | 50,8% | 12,14 | 0,997 | 1,040 | sí | 10 | 168 (2 a 1.630) | 30 |
| F20 | 2026-04-30 | Elegible, no seleccionado | 28,3% | 1.435 | 25,0% | 5,97 | 0,991 | 1,160 | no | 4 | 363 (42 a 667) | 18 |

Qué mirar en la tabla 1:

- **Criterio 1 de la calibración.** La calibración del D3 pide que `k_vol` y `k_weight` estén entre 0,90 y 1,10: que el ajuste de las cajas al volumen y al peso facturados no pase de 10%. Seis vuelos quedan fuera: F05, F15, F16, F17, F18 y F20. En esos seis hubo que ajustar más las medidas de catálogo para llegar a lo facturado, así que el modelo los representa peor. Por eso las tablas dan siempre dos lecturas: los 20 vuelos y los 14 que cumplen el criterio.
- **Camiones.** Un camión es todo lo que una poscosecha despachó a ese vuelo. No es necesariamente un camión físico: entre los 20 vuelos hay "camiones" de 1 y de 3.690 cajas (tabla 1), y entre 2 y 22 camiones por vuelo. Es el mismo supuesto que con los cuatro vuelos.
- **F17 y F20 tienen pocos camiones** (2 y 4). Con 2 camiones hay solo 2 órdenes de llegada posibles, así que los 30 órdenes sorteados de F17 son en realidad 2 distintos; en F20 son 18 distintos. En esos dos vuelos "por camiones" dice poco.

### 2.2 Las tres alternativas

- **Sin heurístico.** El vuelo real: lo que la operación cargó. Se conoce su total (cajas por tipo, CHW, bruto, volumétrico). No hay registro de cuántas PAG se armaron ni de qué llevó cada una, así que se mide por el total y no PAG por PAG.
- **Heurístico base.** El heurístico del D3, planificando cada camión sobre lo que ya está armado.
- **Heurístico con mejora.** Construir, destruir y reconstruir, usando el manifiesto del vuelo (cuántas cajas de cada tipo van a llegar, sin saber cuándo). Es el heurístico con mejora de la entrega final (`DECISIONES.md` 34).

Los dos heurísticos respetan lo mismo: lo que ya se armó con camiones anteriores no se mueve.

### 2.3 Órdenes de llegada

No se sabe en qué orden llegan los camiones. Cada vuelo se corre con 30 órdenes sorteados, y los dos heurísticos se corren sobre los mismos 30 órdenes, así que se pueden comparar orden por orden. Además cada vuelo se corre una vez con información completa (toda la carga de una vez), con el heurístico base y con el heurístico con mejora, como referencia.

### 2.4 Las medidas

Son las de la tabla A, que a su vez son las que usó el D3 contra los vuelos reales:

- **PAG usadas para lo que voló.** Cuántas PAG necesita el heurístico para las cajas del vuelo real.
- **Cajas extra que entran.** Después del último camión se ofrecen cajas opcionales, con la mezcla de tipos del propio vuelo, y se cuenta cuántas entran. La cantidad ofrecida es la de la corrida R2 del D3: el volumen libre de las 22 posiciones más 5%, dividido por el volumen de la caja promedio del vuelo. Mide el lugar que queda. El vuelo real no las llevó.
- **Volumen usado en las 22 posiciones.** Volumen de las cajas sobre los 298,397 m³ de las 22 posiciones. En el vuelo real, las cajas que volaron; con el heurístico, las que volaron más las extra.
- **Ganancia sobre el vuelo real.** El CHW del vuelo con las cajas extra menos el CHW del vuelo real, en puntos del objetivo del avión (64.707 kg). Es la medida del criterio 4 de la calibración del D3.
- **Payload que queda y qué frenó las cajas extra.** Nuevo en esta tabla. Peso que queda disponible en las 22 posiciones con las cajas extra a bordo, y si lo que impidió cargar más fue el espacio o el peso, con la regla de la calibración del D3: frena el peso si el payload que queda es menor que el peso de la caja extra más liviana que no entró; si no, frena el espacio.

### 2.5 Comprobaciones

- **Los cuatro vuelos de calibración dan lo mismo.** Corridos como F01, F02, F09 y F11 desde las entradas de los 20 vuelos, tienen los mismos camiones y los mismos resultados que en la comparación de cuatro vuelos (17 corridas repetidas, `final20.py check`). En las tablas de este documento sus cifras son las que ya estaban guardadas (`resultados_final.json`), y el script que arma las tablas comprueba que coinciden, orden por orden, con las de la tabla A (240 órdenes).
- **Contra una corrida independiente.** Con información completa, el heurístico base usa en los 20 vuelos las mismas PAG y el mismo volumen que las corridas de flor sola del 3-dic, hechas con otro script (`research/blueberries/real_flights_20.py`).
- **En todas las corridas** se comprueba que las cajas de camiones anteriores no se mueven y que no hay violaciones distintas de la tolerancia de centro de gravedad.
- **Repetición.** 554 corridas de los vuelos nuevos se hicieron dos veces (antes y después de agregar la medida del payload) y dieron el mismo resultado las dos veces.
- **Tests nuevos** (`tests/test_final20.py`): corren F11, que es C4, y F03, uno de los 16 nuevos, con el heurístico base, y comparan con lo guardado; y comprueban que la calibración con los 20 vuelos da, para C1 a C4, las cifras de la tabla 5.3 del D3.

## 3. Resultados

### 3.1 La comparación

**Tabla 2.** Comparación de la entrega final en los 20 vuelos, por camiones. Las cifras de los dos heurísticos son la media de los 30 órdenes de llegada; en PAG usadas se dice en cuántos órdenes salió cada cantidad. Entre paréntesis, el nombre del vuelo en la calibración.

| Vuelo | Sin heurístico (vuelo real): volumen usado | Heurístico base: PAG usadas para lo que voló | Heurístico con mejora: PAG usadas para lo que voló | Heurístico base: cajas extra que entran (media) | Heurístico con mejora: cajas extra que entran (media) | Heurístico base: volumen usado (media) | Heurístico con mejora: volumen usado (media) | Heurístico base: ganancia sobre el vuelo real (puntos, media) | Heurístico con mejora: ganancia sobre el vuelo real (puntos, media) |
|---|---|---|---|---|---|---|---|---|---|
| F01 (C1) | 85,5% | 21 en las 30 | 21 en las 30 | 153 | 198 | 90,2% | 91,1% | 3,7 | 4,3 |
| F02 (C2) | 84,8% | 21 en las 30 | 20 en 17, 21 en 13 | 305 | 356 | 92,5% | 93,4% | 5,9 | 6,6 |
| F03 | 84,6% | 21 en las 30 | 21 en las 30 | 168 | 198 | 90,3% | 91,2% | 4,4 | 5,1 |
| F04 | 81,2% | 20 en las 30 | 20 en las 30 | 275 | 354 | 89,9% | 91,3% | 6,7 | 7,7 |
| F05 | 80,7% | 20 en 27, 21 en 3 | 20 en las 30 | 261 | 333 | 89,4% | 90,5% | 6,7 | 7,5 |
| F06 | 80,2% | 20 en las 30 | 20 en las 30 | 325 | 410 | 90,7% | 92,1% | 8,0 | 9,1 |
| F07 | 79,5% | 20 en las 30 | 19 en 3, 20 en 27 | 441 | 540 | 90,3% | 91,9% | 8,3 | 9,5 |
| F08 | 79,1% | 20 en las 30 | 20 en las 30 | 337 | 415 | 90,1% | 91,4% | 8,5 | 9,4 |
| F09 (C3) | 78,6% | 20 en las 30 | 19 en las 30 | 414 | 524 | 90,7% | 92,3% | 9,3 | 10,5 |
| F10 | 77,8% | 20 en las 30 | 19 en 13, 20 en 17 | 398 | 503 | 89,2% | 90,7% | 8,8 | 9,9 |
| F11 (C4) | 75,3% | 19 en las 30 | 18 en 17, 19 en 13 | 628 | 716 | 90,9% | 92,2% | 12,0 | 13,0 |
| F12 | 74,9% | 19 en las 30 | 19 en las 30 | 642 | 741 | 89,5% | 90,9% | 11,2 | 12,4 |
| F13 | 74,6% | 19 en las 30 | 18 en 26, 19 en 4 | 481 | 564 | 89,9% | 91,5% | 11,8 | 13,0 |
| F14 | 69,8% | 18 en las 30 | 17 en 27, 18 en 3 | 690 | 823 | 89,8% | 91,9% | 15,4 | 17,0 |
| F15 | 66,0% | 16 en 16, 17 en 14 | 16 en las 30 | 1.069 | 1.218 | 91,3% | 92,8% | 19,4 | 20,6 |
| F16 | 64,5% | 16 en 29, 17 en 1 | 16 en las 30 | 994 | 1.089 | 90,3% | 91,3% | 19,8 | 20,6 |
| F17 | 63,0% | 16 en las 30 | 16 en las 30 | 1.368 | 1.459 | 91,4% | 92,4% | 21,8 | 22,6 |
| F18 | 57,7% | 14 en las 30 | 14 en las 30 | 1.589 | 1.671 | 92,0% | 93,0% | 26,4 | 27,2 |
| F19 | 50,8% | 13 en las 30 | 13 en las 30 | 2.017 | 2.088 | 92,1% | 92,9% | 31,7 | 32,3 |
| F20 | 25,0% | 6 en las 30 | 6 en las 30 | 3.760 | 3.777 | 93,0% | 93,2% | 52,3 | 52,4 |

**Figura 1.** El volumen usado de la tabla 2, dibujado: `uld_planner/research/batches/figura_final_20_es.png` (en inglés, `figura_final_20_en.png`). Cada fila es un vuelo. El círculo gris es el vuelo real; el punto azul, el heurístico base; el rombo naranja, el heurístico con mejora.

### 3.2 Cómo leerla

1. **Los dos heurísticos cargan todo lo que voló.** En los 30 órdenes de los 20 vuelos: 600 corridas con cada heurístico. Ninguna dejó una caja afuera ni tuvo violaciones distintas de la tolerancia de centro de gravedad.
2. **PAG usadas.** Para la misma carga, el heurístico con mejora nunca usa más PAG que el heurístico base, y usa una menos en 151 de los 600 órdenes. Eso pasa en 10 de los 20 vuelos (F02, F05, F07, F09, F10, F11, F13, F14, F15 y F16); en uno de ellos (F09) pasa en los 30 órdenes. En los otros 10 vuelos los dos heurísticos usan siempre la misma cantidad. Del vuelo real no hay dato de PAG: el D3 supuso que su carga se repartió en las 22 posiciones.
3. **Lugar que queda.** Después del último camión, el heurístico con mejora deja entrar más cajas extra que el heurístico base en los 600 órdenes: entre 7 y 183 cajas más, 83 en promedio. En puntos de volumen de las 22 posiciones, entre 0,1 y 2,8 más por orden, 1,2 en promedio.
4. **Volumen usado.** Es la medida que mejor se compara entre vuelos. Los vuelos reales usaron entre 25,0% y 85,5%. Con las cajas extra, el heurístico base queda entre 89,2% y 93,0% (media de los 20 vuelos: 90,7%) y el heurístico con mejora entre 90,5% y 93,4% (media: 91,9%). Los 20 vuelos terminan en la misma franja aunque hayan volado muy distinto de llenos: el techo lo ponen el método de armado y los supuestos del modelo, no qué tan lleno voló el vuelo.
5. **Ganancia sobre el vuelo real.** Va de 3,7 a 52,3 puntos con el heurístico base y de 4,3 a 52,4 con el heurístico con mejora. Ese rango refleja sobre todo cuánto lugar libre tenía cada vuelo: cuanto más vacío voló, más grande es la ganancia. La correlación de rangos (Spearman) entre qué tan lleno voló el vuelo y la ganancia es -0,99 con los dos heurísticos. Lo que sí es propio del heurístico es la diferencia entre los dos: el heurístico con mejora gana más que el heurístico base en los 20 vuelos, 0,95 puntos en promedio (de 0,17 en F20 a 1,66 en F14).
6. **Qué frenó las cajas extra.** El espacio, en las 1.200 corridas por camiones y en las 40 con información completa: en todas quedó payload para al menos una caja más de las que no entraron. El margen más chico es el de F17: quedan 630 kg con el heurístico base y 199 kg con el heurístico con mejora en el peor orden. El detalle por vuelo está en la tabla 7.
7. **Centro de gravedad.** Con el heurístico base quedan en promedio 0,81 PAG por vuelo fuera de la tolerancia, y con el heurístico con mejora, 0,45. El heurístico con mejora termina con menos PAG fuera de tolerancia en 273 de los 600 órdenes y con más en 56. Por vuelo, en promedio queda mejor en 16 vuelos y peor en 3 (F03, F09 y F15). El centro de gravedad se informa como advertencia y la comparación no lo exige, igual que con cuatro vuelos.

### 3.3 ¿Se sostiene lo que se dijo con cuatro vuelos?

Esta es la tabla para responder la crítica. Pone lado a lado los cuatro vuelos de calibración y los 16 que no se habían usado.

**Tabla 3.** Las mismas medidas en los cuatro vuelos de calibración, en los otros 16, en los 20 y en los 14 que cumplen el criterio 1. "Por vuelo" quiere decir que primero se promedian los 30 órdenes de cada vuelo. Los puntos son puntos del objetivo del avión.

| Medida | Los 4 de calibración | Los 16 que no eran de calibración | Los 20 | Los 14 dentro del criterio 1 |
|---|---|---|---|---|
| Órdenes de llegada corridos, por heurístico | 120 | 480 | 600 | 420 |
| Órdenes en que el heurístico base carga todo lo que voló | 120 de 120 | 480 de 480 | 600 de 600 | 420 de 420 |
| Órdenes en que el heurístico con mejora carga todo lo que voló | 120 de 120 | 480 de 480 | 600 de 600 | 420 de 420 |
| Órdenes en que el heurístico con mejora usa más PAG que el heurístico base | 0 de 120 | 0 de 480 | 0 de 600 | 0 de 420 |
| Órdenes en que el heurístico con mejora usa menos PAG que el heurístico base | 64 de 120 | 87 de 480 | 151 de 600 | 133 de 420 |
| Vuelos en que eso pasa en algún orden | 3 de 4 | 7 de 16 | 10 de 20 | 7 de 14 |
| Órdenes en que el heurístico con mejora deja entrar más cajas extra que el heurístico base | 120 de 120 | 480 de 480 | 600 de 600 | 420 de 420 |
| Cajas extra de más con el heurístico con mejora, por orden: media (mínimo a máximo) | 73 (7 a 132) | 85 (7 a 183) | 83 (7 a 183) | 82 (7 a 160) |
| Volumen usado con el heurístico base, por vuelo: mínimo a máximo | 90,2% a 92,5% | 89,2% a 93,0% | 89,2% a 93,0% | 89,2% a 92,5% |
| Volumen usado con el heurístico con mejora, por vuelo: mínimo a máximo | 91,1% a 93,4% | 90,5% a 93,2% | 90,5% a 93,4% | 90,7% a 93,4% |
| Ganancia del heurístico con mejora por encima del heurístico base, en puntos, por vuelo: media (mínimo a máximo) | 0,90 (0,66 a 1,20) | 0,96 (0,17 a 1,66) | 0,95 (0,17 a 1,66) | 1,03 (0,59 a 1,66) |
| Vuelos en que el heurístico con mejora gana más que el heurístico base | 4 de 4 | 16 de 16 | 20 de 20 | 14 de 14 |
| Heurístico base por camiones contra heurístico base con información completa, en puntos, por vuelo: media (mínimo a máximo) | -0,69 (-0,81 a -0,60) | -0,58 (-0,90 a 0,07) | -0,60 (-0,90 a 0,07) | -0,68 (-0,90 a -0,26) |
| Heurístico con mejora por camiones contra heurístico base con información completa, en puntos, por vuelo: media (mínimo a máximo) | 0,21 (0,06 a 0,45) | 0,38 (0,05 a 0,84) | 0,34 (0,05 a 0,84) | 0,35 (0,06 a 0,84) |
| Órdenes en que el heurístico base por camiones usa más PAG que con información completa | 60 de 120 | 78 de 480 | 138 de 600 | 120 de 420 |
| Órdenes en que el heurístico con mejora por camiones usa más PAG que el heurístico con mejora con información completa | 26 de 120 | 81 de 480 | 107 de 600 | 107 de 420 |
| Qué frenó las cajas extra, heurístico base | el espacio en 120 | el espacio en 480 | el espacio en 600 | el espacio en 420 |
| Qué frenó las cajas extra, heurístico con mejora | el espacio en 120 | el espacio en 480 | el espacio en 600 | el espacio en 420 |

Lectura:

- **Se sostiene sin cambios:** los dos heurísticos cargan todo; el heurístico con mejora nunca usa más PAG; el heurístico con mejora deja más lugar en todos los órdenes; lo que frena es el espacio. Vale para los 16 vuelos nuevos igual que para los cuatro.
- **Se sostiene, con otra frecuencia: el ahorro de una PAG.** En los cuatro vuelos de calibración el heurístico con mejora usaba una PAG menos en 64 de 120 órdenes (53%). En los 16 nuevos, en 87 de 480 (18%), y en 7 de los 16 vuelos. Con los 20: 151 de 600 (25%). Si el manuscrito dice que el heurístico con mejora ahorra una PAG, conviene decirlo con la cifra de los 20 vuelos.
- **El volumen usado es parecido en los dos grupos:** el heurístico base queda entre 90,2% y 92,5% en los cuatro y entre 89,2% y 93,0% en los 16; el heurístico con mejora, entre 91,1% y 93,4% y entre 90,5% y 93,2%.
- **La ventaja del heurístico con mejora en puntos es parecida:** 0,90 puntos en promedio en los cuatro (de 0,66 a 1,20) y 0,96 en los 16 (de 0,17 a 1,66). El rango es más ancho en los 16 porque hay más vuelos y más distintos.
- **Por camiones contra información completa.** Al heurístico base, que la carga llegue por camiones le cuesta en promedio 0,60 puntos frente a tener toda la carga de una vez (0,69 en los cuatro, 0,58 en los 16). El heurístico con mejora por camiones queda en promedio 0,34 puntos por encima del heurístico base con información completa (0,21 en los cuatro, 0,38 en los 16). En PAG, la llegada por camiones cuesta algo a los dos: el heurístico base usa más PAG que con información completa en 138 de los 600 órdenes, y el heurístico con mejora, más que el heurístico con mejora con información completa, en 107. Ninguno usa nunca menos.
- **Con los 14 vuelos que cumplen el criterio 1** la lectura es la misma (última columna).

**Calibración y validación.** Los reviewers habían pedido separar la calibración de una validación independiente (`ESTADO.md`, sección 2, lo que piden los reviewers). Esta tabla sirve para eso, con un límite. Los cuatro vuelos son los de la calibración, y los otros 16 no se usaron para diseñar ni para ajustar ninguno de los dos heurísticos: el heurístico base se calibró con C1 a C4, y el heurístico con mejora se diseñó y se probó con las corridas de esos cuatro vuelos y con casos sintéticos (`ESTADO.md`, sección 2). En ese sentido los 16 funcionan como validación del heurístico. El límite: `k_vol` y `k_weight` se calculan con los datos de cada vuelo, también en los 16. Las medidas de las cajas siguen ajustadas vuelo por vuelo a lo facturado, así que no es una validación independiente de esas medidas.

## 4. La calibración del D3, rehecha con los 20 vuelos

La calibración del D3 (sección 5.2 del manuscrito) usó cuatro vuelos y dejó dos tablas de cuatro filas: los resultados de la calibración (tabla 5.2) y el CHW por ULD (tabla 5.3; en el manuscrito el texto la llama 5.3 y el rótulo dice 6.3). Esta sección las rehace con los 20 vuelos, con la misma función y los mismos supuestos: heurístico base, información completa, cajas ordenadas por tamaño. R1 es lo que voló; R2 agrega las cajas extra opcionales. Script: `research/batches/calibration20.py`.

Comprobación: las filas de F01, F02, F09 y F11 dan exactamente la calibración guardada de C1 a C4 (168 campos comparados) y, por lo tanto, las cifras de las tablas del D3. Además la corrida R2 de cada vuelo da las mismas cajas extra, el mismo volumen y el mismo CHW que la corrida con información completa de la sección 3.

### 4.1 Resultados de la calibración (tabla 5.2 del D3)

**Tabla 4.** La tabla 5.2 del D3 con los 20 vuelos. Heurístico base, información completa.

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
| F20 * | 6 | 6,0 | 35.613 | 4.523 | 3.753 | 92,9% | 3.190 | 52,2 |

\* Fuera del criterio 1 de la calibración del D3 (`k_vol` o `k_weight` fuera de 0,90 a 1,10).

Lectura:

- **R1.** El heurístico base carga todo lo que voló en los 20 vuelos y en todos queda payload disponible.
- **R2.** Con las cajas extra se usa entre 90,2% y 93,2% del volumen de las 22 posiciones. Con cuatro vuelos el D3 decía 91% a 93%. En los 20 vuelos quedaron cajas extra y payload sin usar: lo que frena es el espacio, como en el D3.
- **Tabla 5.4 del D3** (volumen usado). Con los 20 vuelos, la fila de los vuelos reales pasa de "75% a 85%" a entre 25,0% y 85,5%, y la del heurístico ordenado (R2), de "91% a 93%" a entre 90,2% y 93,2%. La fila del orden al azar no la rehice: ese supuesto se dejó de usar (`DECISIONES.md` 24).

### 4.2 CHW por PAG (tabla 5.3 del D3)

**Tabla 5.** La tabla 5.3 del D3 con los 20 vuelos: una PAG armada por el heurístico con la mezcla de cajas de cada vuelo, contra el objetivo de 2.082 kg por posición y contra el promedio real por posición.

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
| F20 * | 6 | 93,2% | 2.108 | 101,2% | 565 | 27,1% |

\* Fuera del criterio 1 de la calibración del D3 (`k_vol` o `k_weight` fuera de 0,90 a 1,10).

Lectura:

- **Una PAG armada por el heurístico** llega a entre 97,0% y 101,6% del objetivo de 2.082 kg en los 20 vuelos (entre 2.020 y 2.115 kg de CHW), con un llenado mediano de entre 89,4% y 93,6% del volumen de la PAG. Con cuatro vuelos el D3 decía 99,1% a 101,6%. El resultado casi no depende del vuelo.
- **El promedio real por posición** va de 27,1% a 92,8% del objetivo. Queda por debajo de la PAG del heurístico en los 20 vuelos.
- **Cuidado con esa comparación en los vuelos vacíos.** El promedio real es el CHW de las 22 posiciones dividido por 22, suponiendo un reparto parejo. No es una PAG medida. En los vuelos más vacíos baja porque había menos carga, no porque cada PAG se haya armado peor: no hay registro de cuántas PAG se armaron ni de cuánto llevó cada una. Sugerencia para el manuscrito: la frase del D3 que presenta esa diferencia como una mejora sobre cómo se arman hoy las PAG se sostiene mejor con los vuelos más llenos, donde el supuesto de las 22 posiciones es más creíble.

### 4.3 Los criterios de la calibración

El D3 fijó cinco criterios antes de correr (`scripts/calibration.py`, función `criteria`). Acá están los cuatro que se evalúan vuelo por vuelo, aplicados a los 20. Se evalúan con información completa, como en el D3; las dos últimas columnas agregan la lectura por camiones del criterio 3.

**Tabla 6.** Criterios de la calibración en los 20 vuelos.

| Vuelo | Criterio 1: k_vol y k_weight entre 0,90 y 1,10 | Criterio 2: carga todo lo que voló | PAG usadas (heurístico base, información completa) | Posiciones equivalentes más una | Criterio 3: no usa más PAG que eso | Ganancia (puntos) | Criterio 4: ganancia entre 0 y 15 puntos | Heurístico con mejora con información completa: PAG usadas | Ídem: ganancia (puntos) | Por camiones, heurístico base: órdenes que cumplen el criterio 3 | Por camiones, heurístico con mejora: órdenes que cumplen el criterio 3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| F01 (C1) | cumple | cumple | 21 | 21,41 | cumple | 4,3 | cumple | 21 | 4,4 | 30 de 30 | 30 de 30 |
| F02 (C2) | cumple | cumple | 20 | 21,25 | cumple | 6,5 | cumple | 20 | 6,7 | 30 de 30 | 30 de 30 |
| F03 | cumple | cumple | 21 | 21,20 | cumple | 4,9 | cumple | 21 | 5,2 | 30 de 30 | 30 de 30 |
| F04 | cumple | cumple | 20 | 20,41 | cumple | 7,3 | cumple | 20 | 8,1 | 30 de 30 | 30 de 30 |
| F05 | no cumple | cumple | 20 | 20,28 | cumple | 7,4 | cumple | 20 | 7,9 | 27 de 30 | 30 de 30 |
| F06 | cumple | cumple | 20 | 20,17 | cumple | 8,3 | cumple | 20 | 9,4 | 30 de 30 | 30 de 30 |
| F07 | cumple | cumple | 20 | 20,00 | no cumple | 9,2 | cumple | 19 | 9,6 | 0 de 30 | 3 de 30 |
| F08 | cumple | cumple | 20 | 19,89 | no cumple | 9,3 | cumple | 19 | 9,7 | 0 de 30 | 0 de 30 |
| F09 (C3) | cumple | cumple | 19 | 19,78 | cumple | 10,0 | cumple | 19 | 10,6 | 0 de 30 | 30 de 30 |
| F10 | cumple | cumple | 19 | 19,59 | cumple | 9,5 | cumple | 19 | 10,5 | 0 de 30 | 13 de 30 |
| F11 (C4) | cumple | cumple | 19 | 18,99 | no cumple | 12,8 | cumple | 18 | 13,1 | 0 de 30 | 17 de 30 |
| F12 | cumple | cumple | 19 | 18,88 | no cumple | 11,9 | cumple | 19 | 12,4 | 0 de 30 | 0 de 30 |
| F13 | cumple | cumple | 19 | 18,83 | no cumple | 12,6 | cumple | 18 | 13,0 | 0 de 30 | 26 de 30 |
| F14 | cumple | cumple | 17 | 17,66 | cumple | 16,3 | no cumple | 17 | 17,4 | 0 de 30 | 27 de 30 |
| F15 | no cumple | cumple | 16 | 16,76 | cumple | 20,3 | no cumple | 16 | 20,8 | 16 de 30 | 30 de 30 |
| F16 | no cumple | cumple | 16 | 16,41 | cumple | 20,2 | no cumple | 16 | 21,0 | 29 de 30 | 30 de 30 |
| F17 | no cumple | cumple | 16 | 16,05 | cumple | 21,8 | no cumple | 16 | 22,6 | 30 de 30 | 30 de 30 |
| F18 | no cumple | cumple | 14 | 14,78 | cumple | 27,0 | no cumple | 14 | 27,3 | 30 de 30 | 30 de 30 |
| F19 | cumple | cumple | 13 | 13,14 | cumple | 32,2 | no cumple | 13 | 32,5 | 30 de 30 | 30 de 30 |
| F20 | no cumple | cumple | 6 | 6,97 | cumple | 52,2 | no cumple | 6 | 52,4 | 30 de 30 | 30 de 30 |

Lectura:

- **Criterio 1** (`k_vol` y `k_weight` entre 0,90 y 1,10): lo cumplen 14 vuelos. Quedan fuera F05, F15, F16, F17, F18 y F20. Este criterio no depende del heurístico: mide cuánto hay que ajustar las medidas de catálogo de los cinco tipos de caja para llegar al volumen y al peso facturados.
- **Criterio 2** (carga todo lo que voló): se cumple en los 20, con los dos heurísticos.
- **Criterio 3** (no usar más PAG que las posiciones equivalentes del vuelo real más una). Con el heurístico base se cumple en 15 de los 20; no se cumple en F07, F08, F11, F12 y F13. Con el heurístico con mejora se cumple en 19; no se cumple en F12. En el D3 ya se sabía que C4 (F11) no lo cumplía con el heurístico base. Por camiones, el heurístico base lo cumple en los 30 órdenes en 9 vuelos y el heurístico con mejora en 13 (342 y 476 de los 600 órdenes).
- **Criterio 4** (ganancia entre 0 y 15 puntos): se cumple en 13 de los 20. No lo cumplen los siete vuelos más vacíos (F14 a F20), que volaron al 75,9% del objetivo del avión o menos; los 13 que lo cumplen volaron al 81,0% o más. No es una falla del heurístico: en esos siete vuelos había tanto lugar libre que llenarlo da más de 15 puntos. El criterio se usó en el D3 con cuatro vuelos que volaron entre 81,8% y 92,8% del objetivo.
- **Criterio 5** (más lugar en los vuelos más vacíos): en el D3 comparaba C3 y C4 contra C1 y C2. Con 20 vuelos se puede decir más: el orden de los vuelos por ganancia es casi exactamente el inverso del orden por qué tan llenos volaron (correlación de rangos -0,99).
- **Los cuatro primeros criterios a la vez,** con información completa: 7 vuelos con el heurístico base y 11 con el heurístico con mejora.

Dos cosas para tener en cuenta al escribirlo. Primero, el D3 dice que el supuesto de que el avión era un 767 es más confiable en los vuelos más llenos (sección 5.2). Por la misma razón, en los más vacíos la comparación contra 22 posiciones es menos sólida. Segundo, el criterio 4 tal como está escrito deja de tener sentido en vuelos muy vacíos. Habría que decidir si se lo informa solo para los vuelos del rango de la calibración o si se lo reformula. Eso es una decisión de ustedes; yo lo informo tal cual está.

## 5. Detalle por vuelo

**Tabla 7.** Cada vuelo con los dos heurísticos, por camiones. Donde hay varios números son: media (mínimo a máximo) sobre los 30 órdenes. El payload que queda es el de las 22 posiciones con las cajas extra a bordo.

| Vuelo | Alternativa | PAG usadas para lo que voló | Cajas extra que entran: media (mínimo a máximo) | Volumen usado: media (mínimo a máximo) | Ganancia en puntos: media (mínimo a máximo) | Payload que queda con las cajas extra, en kg: media (mínimo) | Qué frenó las cajas extra | PAG fuera de la tolerancia de centro de gravedad (media) | Segundos por orden (media) |
|---|---|---|---|---|---|---|---|---|---|
| F01 (C1) | Heurístico base, por camiones | 21 en las 30 | 153 (135 a 176) | 90,2% (89,9% a 90,6%) | 3,7 (3,4 a 3,9) | 1.247 (1.098) | el espacio en las 30 | 1,00 | 0,1 |
| F01 (C1) | Heurístico con mejora y manifiesto, por camiones | 21 en las 30 | 198 (181 a 209) | 91,1% (90,9% a 91,2%) | 4,3 (4,2 a 4,4) | 897 (828) | el espacio en las 30 | 0,43 | 25,1 |
| F02 (C2) | Heurístico base, por camiones | 21 en las 30 | 305 (283 a 335) | 92,5% (92,1% a 93,0%) | 5,9 (5,6 a 6,3) | 2.635 (2.441) | el espacio en las 30 | 0,97 | 0,1 |
| F02 (C2) | Heurístico con mejora y manifiesto, por camiones | 20 en 17, 21 en 13 | 356 (340 a 369) | 93,4% (93,2% a 93,6%) | 6,6 (6,4 a 6,8) | 2.259 (2.194) | el espacio en las 30 | 0,07 | 36,8 |
| F03 | Heurístico base, por camiones | 21 en las 30 | 168 (154 a 181) | 90,3% (89,8% a 90,5%) | 4,4 (4,1 a 4,6) | 3.897 (3.804) | el espacio en las 30 | 0,57 | 0,1 |
| F03 | Heurístico con mejora y manifiesto, por camiones | 21 en las 30 | 198 (187 a 213) | 91,2% (91,0% a 91,4%) | 5,1 (4,9 a 5,3) | 3.524 (3.452) | el espacio en las 30 | 0,93 | 29,7 |
| F04 | Heurístico base, por camiones | 20 en las 30 | 275 (263 a 291) | 89,9% (89,6% a 90,3%) | 6,7 (6,4 a 7,0) | 3.993 (3.844) | el espacio en las 30 | 0,97 | 0,1 |
| F04 | Heurístico con mejora y manifiesto, por camiones | 20 en las 30 | 354 (333 a 387) | 91,3% (91,0% a 91,9%) | 7,7 (7,5 a 8,2) | 3.449 (3.213) | el espacio en las 30 | 0,53 | 35,4 |
| F05 | Heurístico base, por camiones | 20 en 27, 21 en 3 | 261 (246 a 291) | 89,4% (89,0% a 90,1%) | 6,7 (6,4 a 7,2) | 2.841 (2.557) | el espacio en las 30 | 0,83 | 0,1 |
| F05 | Heurístico con mejora y manifiesto, por camiones | 20 en las 30 | 333 (307 a 346) | 90,5% (90,0% a 90,8%) | 7,5 (7,2 a 7,8) | 2.418 (2.274) | el espacio en las 30 | 0,73 | 44,5 |
| F06 | Heurístico base, por camiones | 20 en las 30 | 325 (317 a 361) | 90,7% (90,4% a 91,0%) | 8,0 (7,8 a 8,3) | 5.099 (4.977) | el espacio en las 30 | 1,00 | 0,1 |
| F06 | Heurístico con mejora y manifiesto, por camiones | 20 en las 30 | 410 (371 a 435) | 92,1% (91,5% a 92,7%) | 9,1 (8,7 a 9,5) | 4.553 (4.350) | el espacio en las 30 | 0,33 | 25,1 |
| F07 | Heurístico base, por camiones | 20 en las 30 | 441 (420 a 475) | 90,3% (90,0% a 90,9%) | 8,3 (8,0 a 8,7) | 1.840 (1.622) | el espacio en las 30 | 0,87 | 0,1 |
| F07 | Heurístico con mejora y manifiesto, por camiones | 19 en 3, 20 en 27 | 540 (524 a 552) | 91,9% (91,7% a 92,1%) | 9,5 (9,3 a 9,7) | 1.182 (1.097) | el espacio en las 30 | 0,03 | 39,8 |
| F08 | Heurístico base, por camiones | 20 en las 30 | 337 (301 a 355) | 90,1% (89,4% a 90,5%) | 8,5 (7,9 a 8,7) | 5.593 (5.458) | el espacio en las 30 | 0,70 | 0,1 |
| F08 | Heurístico con mejora y manifiesto, por camiones | 20 en las 30 | 415 (396 a 427) | 91,4% (91,0% a 91,6%) | 9,4 (9,2 a 9,6) | 5.109 (5.022) | el espacio en las 30 | 0,17 | 33,9 |
| F09 (C3) | Heurístico base, por camiones | 20 en las 30 | 414 (395 a 438) | 90,7% (90,4% a 91,0%) | 9,3 (9,1 a 9,5) | 2.846 (2.724) | el espacio en las 30 | 0,37 | 0,1 |
| F09 (C3) | Heurístico con mejora y manifiesto, por camiones | 19 en las 30 | 524 (466 a 547) | 92,3% (91,4% a 92,5%) | 10,5 (9,8 a 10,7) | 2.215 (2.105) | el espacio en las 30 | 0,97 | 25,0 |
| F10 | Heurístico base, por camiones | 20 en las 30 | 398 (367 a 467) | 89,2% (88,7% a 89,5%) | 8,8 (8,4 a 9,0) | 4.267 (4.143) | el espacio en las 30 | 0,87 | 0,1 |
| F10 | Heurístico con mejora y manifiesto, por camiones | 19 en 13, 20 en 17 | 503 (457 a 560) | 90,7% (90,5% a 91,1%) | 9,9 (9,7 a 10,2) | 3.679 (3.539) | el espacio en las 30 | 0,17 | 30,2 |
| F11 (C4) | Heurístico base, por camiones | 19 en las 30 | 628 (610 a 652) | 90,9% (90,6% a 91,3%) | 12,0 (11,7 a 12,3) | 2.807 (2.641) | el espacio en las 30 | 0,80 | 0,1 |
| F11 (C4) | Heurístico con mejora y manifiesto, por camiones | 18 en 17, 19 en 13 | 716 (692 a 729) | 92,2% (91,9% a 92,4%) | 13,0 (12,7 a 13,1) | 2.266 (2.200) | el espacio en las 30 | 0,03 | 21,3 |
| F12 | Heurístico base, por camiones | 19 en las 30 | 642 (608 a 705) | 89,5% (89,1% a 89,9%) | 11,2 (10,9 a 11,6) | 3.070 (2.868) | el espacio en las 30 | 0,83 | 0,1 |
| F12 | Heurístico con mejora y manifiesto, por camiones | 19 en las 30 | 741 (713 a 794) | 90,9% (90,7% a 91,1%) | 12,4 (12,2 a 12,5) | 2.457 (2.387) | el espacio en las 30 | 0,23 | 26,9 |
| F13 | Heurístico base, por camiones | 19 en las 30 | 481 (468 a 495) | 89,9% (89,6% a 90,3%) | 11,8 (11,5 a 12,0) | 1.306 (1.164) | el espacio en las 30 | 0,87 | 0,1 |
| F13 | Heurístico con mejora y manifiesto, por camiones | 18 en 26, 19 en 4 | 564 (554 a 574) | 91,5% (91,4% a 91,6%) | 13,0 (12,9 a 13,0) | 645 (600) | el espacio en las 30 | 0,00 | 32,7 |
| F14 | Heurístico base, por camiones | 18 en las 30 | 690 (643 a 752) | 89,8% (89,2% a 90,2%) | 15,4 (14,9 a 15,7) | 4.050 (3.891) | el espacio en las 30 | 0,87 | 0,1 |
| F14 | Heurístico con mejora y manifiesto, por camiones | 17 en 27, 18 en 3 | 823 (790 a 901) | 91,9% (91,2% a 92,4%) | 17,0 (16,5 a 17,4) | 3.169 (2.993) | el espacio en las 30 | 0,80 | 28,9 |
| F15 | Heurístico base, por camiones | 16 en 16, 17 en 14 | 1.069 (1.046 a 1.104) | 91,3% (90,9% a 91,7%) | 19,4 (19,2 a 19,7) | 4.959 (4.794) | el espacio en las 30 | 0,50 | 0,1 |
| F15 | Heurístico con mejora y manifiesto, por camiones | 16 en las 30 | 1.218 (1.175 a 1.233) | 92,8% (92,4% a 93,0%) | 20,6 (20,3 a 20,7) | 4.331 (4.272) | el espacio en las 30 | 0,83 | 32,2 |
| F16 | Heurístico base, por camiones | 16 en 29, 17 en 1 | 994 (968 a 1.039) | 90,3% (89,8% a 90,6%) | 19,8 (19,5 a 20,0) | 6.513 (6.389) | el espacio en las 30 | 1,03 | 0,1 |
| F16 | Heurístico con mejora y manifiesto, por camiones | 16 en las 30 | 1.089 (1.051 a 1.147) | 91,3% (90,9% a 91,8%) | 20,6 (20,3 a 20,9) | 6.091 (5.922) | el espacio en las 30 | 0,97 | 11,9 |
| F17 | Heurístico base, por camiones | 16 en las 30 | 1.368 (1.368 a 1.369) | 91,4% (91,4% a 91,4%) | 21,8 (21,8 a 21,8) | 636 (630) | el espacio en las 30 | 0,40 | 0,0 |
| F17 | Heurístico con mejora y manifiesto, por camiones | 16 en las 30 | 1.459 (1.459 a 1.459) | 92,4% (92,4% a 92,4%) | 22,6 (22,6 a 22,6) | 199 (199) | el espacio en las 30 | 0,00 | 5,3 |
| F18 | Heurístico base, por camiones | 14 en las 30 | 1.589 (1.570 a 1.633) | 92,0% (91,7% a 92,5%) | 26,4 (26,2 a 26,8) | 3.849 (3.620) | el espacio en las 30 | 1,03 | 0,1 |
| F18 | Heurístico con mejora y manifiesto, por camiones | 14 en las 30 | 1.671 (1.655 a 1.684) | 93,0% (92,8% a 93,2%) | 27,2 (27,0 a 27,3) | 3.410 (3.322) | el espacio en las 30 | 0,63 | 18,7 |
| F19 | Heurístico base, por camiones | 13 en las 30 | 2.017 (1.998 a 2.046) | 92,1% (91,9% a 92,4%) | 31,7 (31,6 a 32,0) | 4.368 (4.226) | el espacio en las 30 | 0,90 | 0,1 |
| F19 | Heurístico con mejora y manifiesto, por camiones | 13 en las 30 | 2.088 (2.057 a 2.110) | 92,9% (92,6% a 93,1%) | 32,3 (32,1 a 32,5) | 4.041 (3.960) | el espacio en las 30 | 0,13 | 8,8 |
| F20 | Heurístico base, por camiones | 6 en las 30 | 3.760 (3.752 a 3.767) | 93,0% (92,9% a 93,1%) | 52,3 (52,2 a 52,3) | 3.150 (3.107) | el espacio en las 30 | 0,90 | 0,0 |
| F20 | Heurístico con mejora y manifiesto, por camiones | 6 en las 30 | 3.777 (3.760 a 3.783) | 93,2% (93,0% a 93,2%) | 52,4 (52,3 a 52,5) | 3.043 (3.027) | el espacio en las 30 | 0,90 | 0,9 |

**Tiempos.** Son los segundos que lleva planificar un orden de llegada completo, sumando todos sus camiones. El heurístico base tarda menos de un segundo: entre 0,02 y 0,12 segundos según el vuelo. El heurístico con mejora y manifiesto tarda entre 1 y 44 segundos según el vuelo, 26 en promedio. Con el heurístico con mejora, el camión que más tardó en planificarse llevó 10 segundos. Son tiempos de una máquina con dos núcleos corriendo dos vuelos a la vez; sirven como orden de magnitud y no como medición.

## 6. Qué se puede decir y qué no

**Se puede decir:**

- Que la comparación se hizo sobre los 20 vuelos elegibles, que son todos los que el D3 no excluyó, y no solo sobre los cuatro de calibración.
- Que en los 20 vuelos los dos heurísticos cargan todo lo que voló, con cualquiera de los 30 órdenes de llegada sorteados.
- Que, bajo los supuestos del modelo, después de cargar lo que voló todavía entran cajas en los 20 vuelos, y que el volumen usado queda entre 89,2% y 93,0% con el heurístico base y entre 90,5% y 93,4% con el heurístico con mejora.
- Que el heurístico con mejora y manifiesto nunca queda peor que el heurístico base en PAG ni en lugar, en los 600 órdenes.

**No se puede decir:**

- **Que son ahorros.** Las cajas extra miden lugar. El vuelo real pudo no llevar más carga porque ese día no había más (D3, sección 5.2).
- **Que el heurístico "gana" 30 o 50 puntos.** Esas cifras son de vuelos que volaron medio vacíos.
- **Que el vuelo real usó tantas PAG.** No hay registro de PAG del vuelo real.
- **Que los resultados valen igual para los seis vuelos fuera del criterio 1.** Ahí el ajuste de las cajas al volumen y al peso facturados pasa de 10%.
- **Que las cajas tienen las medidas del modelo.** Son cinco tipos comerciales con medidas ajustadas. Las dimensiones por código del Excel no coinciden con lo facturado (sección 1.5).

**Supuestos que siguen igual que con cuatro vuelos:** el reparto del 70,8% entre las 22 posiciones y el resto del avión; un camión por poscosecha; órdenes de llegada sorteados, porque el orden real no se conoce; el manifiesto es exacto; las cajas extra tienen la mezcla de tipos del propio vuelo.

## 7. Lo que sigue hecho solo con cuatro vuelos

Amplié la comparación de la entrega final y las dos tablas de la calibración del D3. Esto otro sigue con los cuatro vuelos de calibración (`claude/baches-camiones-resultados.md`):

- El heurístico con mejora sin el manifiesto (sección 5.1 y tabla B de ese documento).
- Planificar antes y seguir el plan (sección 6).
- El tamaño del camión: dos camiones por poscosecha y camiones con tope de 500 y de 250 cajas (sección 7.1).
- Esperar y juntar camiones (sección 7.2).
- La variante de mejor mejora (sección 8).
- Arándanos por camiones, tanto con los pallets antes que la flor como llegando junto con la flor (`claude/arandanos-vuelos-reales.md`, sección 5). Arándanos con información completa ya está en los 20 vuelos (sección 4 de ese documento).

Ninguna de esas es la comparación principal. Si quieren, cualquiera se puede ampliar con el mismo mecanismo. El heurístico base corre en minutos. El heurístico con mejora y manifiesto tardó 2 horas y 2 minutos en los 30 órdenes de los 16 vuelos nuevos, en dos núcleos.

## 8. Cómo reproducir y archivos

Desde `uld_planner/`:

```
PYTHONPATH=src python research/batches/review_flights_workbook.py   # revisión del Excel
PYTHONPATH=src python research/blueberries/flights20.py             # prepara los 20 vuelos (ya estaba, 3-dic)
PYTHONPATH=src python research/batches/final20.py check             # los cuatro vuelos de calibración dan lo mismo
PYTHONPATH=src python research/batches/final20.py run               # las corridas: 2 horas y 6 minutos en dos núcleos; se puede cortar y retomar
PYTHONPATH=src python research/batches/final20_report.py            # tablas y resumen
PYTHONPATH=src python research/batches/calibration20.py             # las tablas 5.2 y 5.3 del D3 con los 20 vuelos
python research/batches/final20_figure.py                           # figura
```

| Archivo (en `uld_planner/research/batches/`) | Qué es |
|---|---|
| `review_flights_workbook.py`, `revision_excel_vuelos.json` | Revisión del Excel y su resultado |
| `final20.py` | Las corridas de los 20 vuelos |
| `resultados_final_20.jsonl` | Una línea por corrida de los 16 vuelos nuevos (992 corridas). Los cuatro de calibración salen de `resultados_final.json` |
| `corrida_final_20.log` | Registro de la corrida; de ahí salen los tiempos totales |
| `final20_report.py` | Arma las tablas y hace las comprobaciones |
| `resultados_final_20.md` | Tablas en inglés |
| `tablas_final_20_es.md` | Tablas en castellano (las de este documento) |
| `resumen_final_20.json` | Los números que cita este documento |
| `final20_figure.py`, `figura_final_20_es.png`, `figura_final_20_en.png` | La figura 1 |
| `calibration20.py`, `calibracion_20_vuelos.json`, `calibracion_20_vuelos.md`, `tablas_calibracion_20_es.md` | La calibración del D3 con los 20 vuelos (sección 4): corrida, números, tablas en inglés y en castellano |
| `../../tests/test_final20.py` | Los tres tests nuevos |

Los nombres de los vuelos (F01 a F20) y sus entradas están en `research/blueberries/vuelos_20.json` y `demanda_20_vuelos.csv`.

**Tests.** 118 aprobados y 3 salteados en mi copia del código. No los corrí en tu máquina.

**Git.** No commiteé nada. `columns.py` y `rebuild.py` no se tocaron.

## 9. Qué necesito de vos

1. **El Excel.** Si lo van a compartir o a citar, conviene rehacerlo con los números sin dividir y las medidas como números. Si querés, lo regenero yo desde `data/` con el mismo contenido. No lo hice porque es tu archivo.
2. **Cómo presentar los seis vuelos fuera del criterio 1.** Dos opciones: mostrar los 20 y marcarlos (como en la figura 1), o mostrar solo los 14. Recomiendo la primera: responde mejor a la crítica y la lectura no cambia.
3. **Qué medida va al manuscrito.** Recomiendo el volumen usado como medida principal y la ganancia en puntos como secundaria, porque la ganancia depende de qué tan vacío voló el vuelo.
4. **Si amplío algo más a los 20 vuelos** (sección 7).
5. Siguen abiertas las dos preguntas del 3-dic sobre arándanos por camiones (`PENDIENTES.md`, sección 5, punto 8).
