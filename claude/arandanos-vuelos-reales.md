# Arándanos sobre los vuelos reales de la calibración: cuántos pallets entran

**Aviso del 9-dic-2026: F20 quedó fuera de la comparación (`DECISIONES.md` 75).** Regla de carga mínima: entra un vuelo con al menos el 50% del objetivo de CHW del avión, y F20 voló con el 28,3%. Este documento se escribió con los 20 vuelos candidatos y su texto no se reescribió: donde habla de los 20 vuelos, de 5 a 44 pallets, de medianas de 13,5 y 14,5 o de 18 de los 20 vuelos, incluye a F20. Los vigentes, con 19 vuelos: de 5 a 39 pallets con el heurístico base (mediana 12) y de 5 a 40 con el heurístico con mejora (mediana 13); 8 pallets o más en 17 de los 19 vuelos; el tope de 44 pallets ya no frena en ningún vuelo. Las tablas vigentes están en `claude/resultados-19-vuelos.md`, sección 4, y en `uld_planner/research/blueberries/` (`tablas_20_es.md`, `tablas_camiones_juntos_20_es.md` y `tablas_elecciones_es.md`). Lo de los cuatro vuelos de calibración (C1 a C4) no cambia. Por qué se sacó: `claude/revision-f20.md`.

Corrido el 2 y el 3-dic-2026; última actualización, el 3-dic a la tarde. Original: `claude/arandanos-vuelos-reales.md` en la carpeta del proyecto. Copia en el Project, en tres docs por el tamaño: `claude/arandanos-vuelos-reales.md` (secciones 0 a 4), `claude/arandanos-vuelos-reales-parte2.md` (sección 5) y `claude/arandanos-vuelos-reales-parte3.md` (secciones 6 a 11).

**Qué es.** Hoy la operación no lleva arándanos; el sponsor pregunta si se pueden llevar, y ese es el objetivo del capstone (Mariano, 2-dic; `DECISIONES.md` 38). Este documento contesta esa pregunta para los cuatro vuelos reales de la calibración del D3: con toda la flor que voló a bordo, ¿cuántos pallets de arándano entran además? Lo pidió Mariano el 2-dic (`DECISIONES.md` 37). El 3-dic se amplió a los 20 vuelos candidatos del D3 y se corrió por camiones (`DECISIONES.md` 40 y 41), y se revisó de dónde sale la regla de hasta dos pallets por PAG (sección 6.1). El 3-dic a la tarde Mariano le dejó a Claude la decisión sobre lo que quedaba de esa lectura y pidió asumir que el arándano llega junto con la flor (`DECISIONES.md` 42 a 44): la decisión y su justificación están en la sección 6.2, y la corrida nueva por camiones, en la 5.2.

**De dónde sale cada número.** De los archivos de `uld_planner/research/blueberries/`: `resultados_vuelos.json` (los cuatro vuelos), `resultados_20_vuelos.json` (los 20), `resultados_camiones.json` (por camiones, con los pallets antes que la flor), `resultados_camiones_juntos_v0.csv`, `resultados_camiones_juntos_v2m.json` y `resultados_camiones_juntos_v2m_ultimo.json` (por camiones, con el arándano junto con la flor) y `resultados_elecciones.json` (las alternativas de la sección 6.2). Las tablas las arman los scripts de reporte y los números del texto están en `resumen_vuelos.json`, `resumen_20.json`, `resumen_camiones.json`, `resumen_camiones_juntos.json` y `resumen_elecciones.json`. Cómo repetirlo: sección 11. Son resultados preliminares; no son ahorros ni ingresos.

**Vocabulario.** CHW = chargeable weight. Payload = peso bruto que puede llevar el avión. PAG combinada = hasta dos pallets de arándano en el centro de la PAG, con flor alrededor (modo "mixed" del D3; `DECISIONES.md` 36). PAG exclusiva = la PAG lleva arándano o flor, no las dos cosas.

**Nombres (6-dic-2026).** "Heurístico base" es el heurístico del D3 y "heurístico con mejora" es el que le suma la fase de mejora (destruir y reconstruir). Hasta el 6-dic se llamaban "versión 0" y "versión 2" (`DECISIONES.md` 52); el código y los nombres de archivos conservan `v0` y `v2`.

## 0. Resumen

1. **En los cuatro vuelos de calibración entran entre 5 y 16 pallets de arándano, sin dejar una sola caja de flor afuera** (tabla 1). En el vuelo más lleno (C1) entran 5; en el más cercano a la mediana (C4), 16. Son de 2.260 a 7.232 kg de arándano, entre 3,5% y 11,2% del CHW del avión.
2. **En los 20 vuelos candidatos del D3 entra arándano** (tabla 4): de 5 a 44 pallets, con mediana 14,5. En 18 de los 20 entran 8 pallets o más, que es el 5% del CHW del avión.
3. **Cuanto más lleno viene el vuelo de flor, menos arándano entra.** La flor sola usa 85,5% del volumen de las 22 posiciones en C1 y 75,3% en C4.
4. **Lo que frena es el espacio, no el peso.** En los cuatro vuelos de calibración, con el máximo de pallets quedan entre 930 y 2.293 kg de payload sin usar y las 22 PAG están en uso.
5. **Por camiones depende de cuándo llega el arándano** (sección 5). Si los pallets están antes que la flor entran uno o dos menos que con información completa: 4, 6, 10 y 14 con el heurístico base (tabla 5). Si el arándano llega junto con la flor, en un camión más que puede llegar en cualquier momento, en la mayoría de los casos entra lo mismo (entre 69% y 92% de los casos, según el vuelo), pero si llega después de toda la flor entran 2, 2, 4 y 6 (tabla 7). Lo que manda es cuántas PAG siguen vacías cuando llega: entran dos pallets por cada una.
6. **El heurístico con mejora suma poco con información completa y más por camiones.** Con información completa suma uno o dos pallets en 9 de los 20 vuelos. Por camiones, con el manifiesto y los pallets antes que la flor, llega al máximo de información completa en entre 6 y 9 de cada 10 órdenes; el heurístico base no llega en ningún orden en tres de los cuatro vuelos. Con el arándano llegando junto con la flor, el heurístico con mejora y manifiesto entra lo mismo o más que el heurístico base en los 40 casos sorteados, y más en 28. Si el arándano llega después de toda la flor, el peor caso mejora solo en C3 (6 pallets en vez de 4).
7. **Las PAG combinadas llevan más que las exclusivas en los 20 vuelos,** y el doble o más en los cuatro de calibración. Respalda la decisión de usar PAG combinadas.
8. **"Hasta dos pallets por PAG" es el máximo que entra físicamente, no una elección** (sección 6.1). Con un pallet por PAG entran menos en los 20 vuelos.
9. **Lo que quedaba de la tercera lectura quedó decidido** (sección 6.2; `DECISIONES.md` 42 y 43): los pallets van en el centro de la PAG, sin nada encima, y se colocan antes que la flor. Contra un costado entran menos pallets en 19 de los 20 vuelos. Con flor primero entra lo mismo que con PAG exclusivas. Permitir flor encima sumaría entre 1 y 5 pallets por vuelo, pero con el tope de compresión del set de prueba el pallet completo no admite nada encima, y no hay dato de cuánto aguanta.
10. **Lecturas.** Mariano confirmó dos (flor obligatoria y pallets completos; 1.4). Lo que el resultado no dice está en la sección 9, y lo que falta decidir, en la 10.

## 1. Qué se corrió

### 1.1 Los vuelos

Los cuatro vuelos de calibración del D3 (D3, sección 5.2, tabla 5.1; `uld_planner/calibration/escenarios.json`; el motivo de cada uno, en `uld_planner/scripts/calibration.py`):

| Vuelo | Fecha | Cómo lo eligió el D3 | CHW del vuelo, % de la meta del avión | Cajas de flor en las 22 posiciones | Payload de las 22 posiciones (kg) |
|---|---|---|---|---|---|
| C1 | 30-ene | El más lleno | 92,8% | 4.255 | 38.078,9 |
| C2 | 26-abr | El segundo más lleno | 92,0% | 5.363 | 38.801,8 |
| C3 | 30-abr | Vuelo de LATAM, la aerolínea de la que se informa públicamente que opera el 767 carguero | 85,3% | 4.285 | 39.402,9 |
| C4 | 21-abr | El más cercano a la mediana | 81,8% | 4.692 | 39.815,9 |

- **La flor** es la de la corrida R1 de la calibración: las cajas que volaron, en la parte que va a las 22 posiciones de la cubierta principal (el 70,8% del D3), con las medidas y los pesos calibrados de cada vuelo.
- **El payload de las 22 posiciones** es el de la calibración: el payload del avión (52.480 kg, el del D3) menos el peso bruto del resto de la carga del vuelo.
- **El resto del avión** no se modela: lleva el resto de la flor del vuelo, como en la calibración. Los arándanos van solo en las 22 posiciones.

### 1.2 El arándano

- **Pallet:** el pallet completo del set de prueba del equipo, el mismo del D3: base de 120 × 103 cm, 151,6 cm de alto, 452 kg, nada encima. El D3 dice que trae 240 cajas (sección 5.4).
- **Modo de armado:** PAG combinadas, como en el D3: hasta dos pallets en el centro de la PAG, a 25 cm o más de los bordes de la base, flor alrededor.
- **Orden:** los pallets se colocan primero, en las primeras PAG. Después se carga la flor.

### 1.3 Qué cuenta como "entra"

Un número de pallets entra cuando se cargan todos los pallets y todas las cajas de flor del vuelo, dentro del payload de las 22 posiciones. Si queda una sola caja de flor sin cargar, ese número no entra.

- **Heurístico base** (`columns.build`): se corrió con 0 a 44 pallets en cada vuelo (44 es dos por PAG en las 22).
- **Heurístico con mejora** (`rebuild.build_v2`, información completa): se corrió sin pallets, con el máximo del heurístico base y de ahí hacia arriba, hasta tener tres números seguidos que no entran.
- **Referencia con PAG exclusivas:** heurístico base, con 0 a 44 pallets.

Son 381 corridas: 180 del heurístico base, 21 del heurístico con mejora y 180 de la referencia.

### 1.4 Lecturas tomadas y qué dijo Mariano

El 2-dic Mariano dijo "correlo" sin fijar estos puntos, y se tomó la lectura que sale del objetivo de los advisors: ver cuánto arándano entra en lo que sobra sin dejar de cumplir la demanda de flor (`ESTADO.md`, sección 2). El 3-dic los revisó (`DECISIONES.md` 39):

1. **La flor del vuelo es obligatoria y el arándano es lo que entre.** Confirmado. En los escenarios del D3 es al revés.
2. **Solo pallets completos.** Confirmado. No se probó un pallet parcial para aprovechar un resto.
3. **Hasta dos pallets por PAG, en las primeras PAG.** Mariano pidió ver por qué (sección 6.1). Dos es el máximo que entra físicamente, y "las primeras PAG" es el orden en que trabaja el código. Lo que quedaba (centro, nada encima, pallets o flor primero) lo decidió Claude por delegación de Mariano (sección 6.2; `DECISIONES.md` 42 y 43).
4. **Información completa** en las secciones 3 y 4; por camiones en la sección 5, con dos supuestos sobre cuándo llega el arándano.

## 2. Verificación

- **Sin pallets, el heurístico base es la corrida R1 de la calibración** en los cuatro vuelos: cajas, PAG en uso, peso bruto, volumen usado y payload iguales a `uld_planner/calibration/resultados_v0_completa.json`.
- **Heurístico base:** los números que entran van de 0 al máximo, sin saltos.
- **Heurístico con mejora:** entra con el máximo del heurístico base y con todos los números hasta su propio máximo; los tres siguientes no entran.
- **En las 381 corridas:** ninguna caja de flor queda sobre un pallet ni encima de él; el peso bruto no pasa el payload; lo único que marca el validador es la tolerancia de centro de gravedad. Con PAG combinadas, dos pallets como máximo por PAG y a 25 cm o más de los bordes.
- **Los 20 vuelos:** los cuatro de calibración salen iguales a los de `uld_planner/calibration/demanda_calibracion.csv` (360 campos, 0 diferencias) y dan los mismos máximos que en la corrida de los cuatro. En las 2.368 corridas valen los mismos chequeos.
- **Por camiones:** sin pallets, el heurístico base reproduce la corrida de baches (`uld_planner/research/batches/resultados_final.json`) en los 30 órdenes de cada vuelo. En las 700 corridas valen los mismos chequeos.
- **Las tres elecciones (sección 6.2):** 4.500 corridas. El constructor que se escribió para probar la flor encima, usado con la regla del heurístico base y sin nada encima, da el plan de `columns.build` caja por caja. Flor primero da, en los 20 vuelos, el máximo de las PAG exclusivas. Los números que entran van de 0 al máximo, sin saltos. Dos pallets como máximo por PAG, y el peso bruto no pasa el payload.
- **Arándano junto con la flor (sección 5.2):** con el camión de arándanos antes que toda la flor, las corridas del heurístico base son las de la 5.1 (450 corridas comparadas, iguales). En los 1.740 casos los números que entran van de 1 al máximo, sin saltos, y un pallet más que el máximo de información completa no entra. Los pallets cargados nunca pasan de dos por cada PAG que estaba vacía cuando llegó el arándano. Heurístico con mejora y manifiesto: 260 corridas. En cada caso entra el número informado, no entra uno más y entran todos los números menores que se corrieron; el número que entra en los 10 casos se corrió en los 10.
- **Tests:** seis tests de esta parte en `uld_planner/tests/test_blueberries.py`. La suite completa, en la copia del paquete de la sesión donde se corrió: 115 aprobados y 3 salteados (los tres piden los Excel del sponsor, que no estaban en esa copia). En la compu de Mariano no se corrieron.

## 3. Resultados en los cuatro vuelos de calibración

**Tabla 1. Cuántos pallets de arándano entran con toda la flor del vuelo a bordo.**

| Vuelo | Cajas de flor del vuelo | Volumen que usa la flor sola | PAG que usa la flor sola, heurístico base | Ídem, heurístico con mejora | Máximo de pallets de arándano, heurístico base | Ídem, heurístico con mejora | Arándano con el máximo del heurístico con mejora (kg) | Ídem, en % del CHW del avión | Qué frena el pallet siguiente | Referencia: máximo con PAG exclusivas, heurístico base |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 4.255 | 85,5% | 21 | 21 | 5 | 5 | 2.260 | 3,5% | espacio | 2 |
| C2 | 5.363 | 84,8% | 20 | 20 | 8 | 8 | 3.616 | 5,6% | espacio | 4 |
| C3 | 4.285 | 78,6% | 19 | 19 | 12 | 13 | 5.876 | 9,1% | espacio | 6 |
| C4 | 4.692 | 75,3% | 19 | 18 | 16 | 16 | 7.232 | 11,2% | espacio | 6 |

Cómo leerla:

- **El máximo va de 5 a 16 pallets.** Con las 240 cajas por pallet del D3 son entre 1.200 y 3.840 cajas de arándano por vuelo.
- **Depende de cuánta flor trae el vuelo.** C1 y C2 son los dos vuelos más llenos de los 20 candidatos del D3: la flor sola usa 21 y 20 PAG y entran 5 y 8 pallets. C4 es el más cercano a la mediana: la flor sola usa 19 PAG (18 con el heurístico con mejora) y entran 16.
- **Referencia del 5%.** El 5% del CHW del avión son 3.235 kg, es decir 8 pallets completos (7 pallets son 4,9%). C2, C3 y C4 llegan o lo pasan; C1, el vuelo más lleno, no. Que Elite espera como máximo 5% de arándano es un dato que Mariano pidió tomar como cierto y que no tiene fecha ni archivo (`PENDIENTES.md`, sección 2, punto 2).
- **Heurístico con mejora.** Suma un pallet en C3. Con flor sola usa una PAG menos en C4.
- **PAG exclusivas.** Entrarían 2, 4, 6 y 6 pallets: la mitad o menos que con PAG combinadas. Con PAG exclusivas solo sirven las PAG que la flor deja vacías; con PAG combinadas la flor comparte la PAG con los pallets.

**Tabla 2. El plan con el máximo de pallets.**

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

- **Las 22 PAG quedan en uso** y la última va cargada, con entre 392 y 485 cajas. No queda una PAG casi vacía como en los escenarios del D3: acá el peso no frena.
- **Sobra payload:** entre 930 y 2.293 kg. Por eso la cifra de payload que se tome (`PENDIENTES.md`, sección 1, punto 1) no cambia este resultado: con un payload mayor sobraría más.
- **Centro de gravedad.** Queda una PAG fuera de la tolerancia en siete de los ocho planes. El heurístico con mejora no lo corrige en estos vuelos, salvo en C3.

**Tabla 3. Un pallet más que el máximo.**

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

Con un pallet más quedan sin cargar entre 23 y 133 cajas de flor, entre 0,5% y 2,8% de las cajas del vuelo. Frena el espacio en los ocho casos. El heurístico con mejora deja menos cajas afuera que el heurístico base con el mismo número de pallets en C1, C2 y C4 (en C3 la comparación es con un pallet más).

## 4. Los 20 vuelos candidatos

El D3 partió de 35 agrupaciones de vuelo y dejó 20 candidatas; de las otras 15, 11 superan la meta de CHW del 767, 2 no van a Miami y 2 son códigos combinados o cargas partidas (`uld_planner/calibration/vuelos.csv`). De esas 20 calibró cuatro. Acá se prepararon las 20 con las mismas fórmulas de la calibración (`flights20.py`, que usa la función `scenario` de `scripts/calibration.py`) y se les hizo la misma pregunta. Los cuatro vuelos de calibración salen idénticos a los de la calibración (360 campos, 0 diferencias) y dan los mismos máximos que en la sección 3. Los vuelos se llaman F01 a F20, del más lleno al más vacío. Son 2.368 corridas.

**Tabla 4. Cuántos pallets de arándano entran en cada uno de los 20 vuelos.**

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
| F20 | 30-abr | 28,3% | 0,991 | 1,160 | no | 1.435 | 6 | 44 | 44 | 19.888 | 30,7% | tope de 44 pallets | 22 | 32 |

Cómo leerla:

- **En los 20 vuelos entra arándano.** De 5 pallets en el más lleno a 44 en el más vacío, con mediana 14,5 (heurístico con mejora). 44 es el tope que se probó: dos pallets en cada una de las 22 PAG.
- **En 18 de los 20 entran 8 pallets o más,** que es el 5% del CHW del avión. Los dos que no llegan son F01 (5 pallets) y F03 (6), el primero y el tercero más llenos.
- **Seis vuelos quedan fuera del criterio 1 de la calibración del D3** (k_vol y k_weight entre 0,90 y 1,10): F05, F15, F16, F17, F18 y F20. En esos el ajuste de las cajas al volumen y al peso facturados es más grande, y el resultado es menos confiable. Con los 14 que cumplen el criterio: de 5 a 40 pallets, mediana 12,5, y 12 de los 14 con 8 o más.
- **Frena el espacio** en 19 vuelos. En F20 se llega al tope de 44 pallets.
- **F20 es un caso aparte:** su CHW es 28,3% de la meta del avión y la flor sola usa 6 PAG.
- **Heurístico con mejora:** entra más que con el heurístico base en 9 de los 20 vuelos, uno o dos pallets más.
- **Dos pallets por PAG contra uno:** con hasta dos por PAG entra más en los 20 vuelos (sección 6.1).
- **PAG combinadas contra exclusivas:** con combinadas entra más en los 20 vuelos.

## 5. Por camiones

Hasta acá todo fue con información completa. Acá la flor llega por camiones, como en `claude/baches-camiones-resultados.md`: un camión por poscosecha (13, 17, 13 y 11 camiones en C1 a C4), en un orden sorteado, y cada camión se planifica sobre lo ya armado.

No hay ningún dato de cómo llegaría el arándano al aeropuerto, y el resultado depende de eso. Se corrió con dos supuestos:

- **5.1: los pallets están en el aeropuerto antes que la flor.** Fue el supuesto de la primera corrida del 3-dic (`DECISIONES.md` 41). Queda como referencia.
- **5.2: el arándano llega junto con la flor.** Es el supuesto que fijó Mariano el 3-dic (`DECISIONES.md` 44), y es el vigente.

### 5.1 Si los pallets están antes que la flor

**Supuesto: los pallets de arándano están en el aeropuerto antes que el primer camión de flor.** Se planifican primero, como un bache, y van a las primeras PAG. Lo planteó Claude al preguntar si se corría por camiones, y Mariano contestó que sí (3-dic; `DECISIONES.md` 41). Ese mismo día Mariano lo cambió por el supuesto de la 5.2. Es el mejor caso para el arándano: cuando llega, las 22 PAG están vacías.

- **Heurístico base, camión por camión:** 30 órdenes de llegada por vuelo, los mismos de la corrida de baches.
- **Heurístico con mejora y manifiesto, camión por camión:** los primeros 10 de esos órdenes. Es el heurístico con mejora de la entrega final (`DECISIONES.md` 34). El manifiesto incluye los pallets. Tarda unos 41 segundos por orden, contra 0,1 del heurístico base; por eso son menos órdenes.
- **Cómo se buscó el número:** se empezó en el máximo con información completa más uno y se bajó de a un pallet hasta que el número entrara en todos los órdenes probados. Son 700 corridas.

**Tabla 5. Cuántos pallets entran por camiones, con los pallets antes que la flor.**

| Vuelo | Máximo con información completa, heurístico base | Ídem, heurístico con mejora | Por camiones, heurístico base: pallets que entran en todos los órdenes | Por camiones, heurístico con mejora y manifiesto: pallets que entran en todos los órdenes |
|---|---|---|---|---|
| C1 | 5 | 5 | 4 | 4 |
| C2 | 8 | 8 | 6 | 7 |
| C3 | 12 | 13 | 10 | 12 |
| C4 | 16 | 16 | 14 | 14 |

**Tabla 6. Por camiones, con los pallets antes que la flor: detalle por número de pallets.**

| Vuelo | Heurístico | Pallets | Órdenes de llegada en los que entra | Órdenes probados | Cajas de flor sin cargar, peor orden | PAG en uso (mínimo a máximo) | Segundos por orden (media) |
|---|---|---|---|---|---|---|---|
| C1 | Heurístico base, camión por camión | 6 | 0 | 30 | 143 | 22 | 0,1 |
| C1 | Heurístico base, camión por camión | 5 | 0 | 30 | 101 | 22 | 0,1 |
| C1 | Heurístico base, camión por camión | 4 | 30 | 30 | 0 | 22 | 0,1 |
| C1 | Heurístico base, camión por camión | 0 | 30 | 30 | 0 | 21 | 0,1 |
| C1 | Heurístico con mejora y manifiesto, camión por camión | 6 | 0 | 10 | 35 | 22 | 34,9 |
| C1 | Heurístico con mejora y manifiesto, camión por camión | 5 | 9 | 10 | 1 | 22 | 35,6 |
| C1 | Heurístico con mejora y manifiesto, camión por camión | 4 | 10 | 10 | 0 | 22 | 32,7 |
| C2 | Heurístico base, camión por camión | 9 | 0 | 30 | 268 | 22 | 0,1 |
| C2 | Heurístico base, camión por camión | 8 | 0 | 30 | 103 | 22 | 0,1 |
| C2 | Heurístico base, camión por camión | 7 | 16 | 30 | 47 | 22 | 0,1 |
| C2 | Heurístico base, camión por camión | 6 | 30 | 30 | 0 | 22 | 0,2 |
| C2 | Heurístico base, camión por camión | 0 | 30 | 30 | 0 | 21 | 0,1 |
| C2 | Heurístico con mejora y manifiesto, camión por camión | 9 | 0 | 10 | 146 | 22 | 52,1 |
| C2 | Heurístico con mejora y manifiesto, camión por camión | 8 | 8 | 10 | 9 | 22 | 56,0 |
| C2 | Heurístico con mejora y manifiesto, camión por camión | 7 | 10 | 10 | 0 | 22 | 59,1 |
| C3 | Heurístico base, camión por camión | 13 | 0 | 30 | 206 | 22 | 0,1 |
| C3 | Heurístico base, camión por camión | 12 | 12 | 30 | 77 | 22 | 0,1 |
| C3 | Heurístico base, camión por camión | 11 | 27 | 30 | 35 | 22 | 0,1 |
| C3 | Heurístico base, camión por camión | 10 | 30 | 30 | 0 | 22 | 0,1 |
| C3 | Heurístico base, camión por camión | 0 | 30 | 30 | 0 | 20 | 0,1 |
| C3 | Heurístico con mejora y manifiesto, camión por camión | 14 | 0 | 10 | 47 | 22 | 38,9 |
| C3 | Heurístico con mejora y manifiesto, camión por camión | 13 | 6 | 10 | 15 | 22 | 38,5 |
| C3 | Heurístico con mejora y manifiesto, camión por camión | 12 | 10 | 10 | 0 | 22 | 37,4 |
| C4 | Heurístico base, camión por camión | 17 | 0 | 30 | 395 | 22 | 0,1 |
| C4 | Heurístico base, camión por camión | 16 | 0 | 30 | 195 | 22 | 0,1 |
| C4 | Heurístico base, camión por camión | 15 | 7 | 30 | 154 | 22 | 0,1 |
| C4 | Heurístico base, camión por camión | 14 | 30 | 30 | 0 | 22 | 0,1 |
| C4 | Heurístico base, camión por camión | 0 | 30 | 30 | 0 | 19 | 0,1 |
| C4 | Heurístico con mejora y manifiesto, camión por camión | 17 | 0 | 10 | 147 | 22 | 35,6 |
| C4 | Heurístico con mejora y manifiesto, camión por camión | 16 | 8 | 10 | 23 | 22 | 38,6 |
| C4 | Heurístico con mejora y manifiesto, camión por camión | 15 | 9 | 10 | 3 | 22 | 38,9 |
| C4 | Heurístico con mejora y manifiesto, camión por camión | 14 | 10 | 10 | 0 | 22 | 35,6 |

Cómo leerlas:

- **Por camiones entran uno o dos pallets menos que con información completa,** si se pide que entren con cualquier orden de llegada. Con el heurístico base: 4, 6, 10 y 14 contra 5, 8, 12 y 16. Con el heurístico con mejora y el manifiesto: 4, 7, 12 y 14 contra 5, 8, 13 y 16.
- **El heurístico con mejora y manifiesto llega al máximo de información completa en la mayoría de los órdenes:** 9 de 10 en C1, 8 de 10 en C2, 6 de 10 en C3 y 8 de 10 en C4. Cuando no llega, quedan sin cargar como mucho 23 cajas de flor.
- **El heurístico base camión por camión casi nunca llega a su máximo de información completa:** en ningún orden en C1, C2 y C4, y en 12 de 30 en C3.
- **Un pallet más que el máximo de información completa no entra en ningún orden,** con ninguno de los dos.
- **Siempre frena el espacio.** En ninguna corrida faltó payload.
- **Sin pallets,** el heurístico base por camiones es la corrida de baches: mismas PAG en uso y todas las cajas cargadas en los 30 órdenes de cada vuelo.
- **Cuidado con "todos los órdenes":** son los órdenes probados, 30 para el heurístico base y 10 para el heurístico con mejora. No garantiza que entre con cualquier orden posible.

### 5.2 Si el arándano llega junto con la flor

**Supuesto (Mariano, 3-dic; `DECISIONES.md` 44): el arándano llega junto con la flor.** Mariano no cree que Claudia pueda responder ahora cómo llegaría; se le pide esa información.

**Cómo se leyó el supuesto.** En el modelo de camiones la flor no llega toda junta: llega en 11 a 17 camiones a lo largo de la ventana del vuelo. "Junto con la flor" se leyó así: el arándano llega en un camión más, en cualquier momento de esa misma ventana. Es la lectura que sigue del modelo de baches, donde un camión es lo que un origen despachó al vuelo (`DECISIONES.md` 31). El set de prueba del equipo dice que el arándano llega armado en pallets desde empaque (hoja `Pallets_arandano`). Que llegue en un solo camión es una lectura de Claude y no tiene un dato detrás. Las tablas 8 y 9 muestran el resultado para cada momento de llegada, así que sirven también si la lectura fuera otra: la primera columna es la 5.1 (antes que toda la flor) y la última es el arándano llegando después de toda la flor.

**Qué pasa cuando llega el camión de arándanos.** Sus pallets van al centro de las primeras PAG que estén vacías, hasta dos por PAG. Una PAG que ya tiene flor no recibe pallets: el pallet va sobre la base y la flor se arma alrededor (sección 6.2). La flor que llega después se arma alrededor de los pallets. Por eso el tope lo ponen las PAG que siguen vacías cuando llega el arándano: dos pallets por cada una.

**Cómo se corrió.**

- **Un caso** es un orden de llegada de los camiones de flor y un momento de llegada del camión de arándanos. El momento se mide en camiones de flor que llegaron antes: 0 es antes que toda la flor, y el total de camiones del vuelo es después de toda la flor.
- **Heurístico base, camión por camión:** todos los momentos posibles con los 30 órdenes de llegada de la flor, y de 1 pallet hasta el máximo de información completa más uno. Son 1.740 casos y 19.080 corridas.
- **Heurístico con mejora y manifiesto, camión por camión:** los primeros 10 órdenes, de dos maneras: cada uno con un momento sorteado para el camión de arándanos, y con el camión de arándanos después de toda la flor. En cada caso se partió de lo que entra con el heurístico base y se subió o se bajó de a un pallet. Son 260 corridas.

**Tabla 7. Heurístico base: cuántos pallets entran según cuándo llega el camión de arándanos.**

| Vuelo | Camiones de flor | Máximo con información completa, heurístico base | Arándano antes que toda la flor: pallets que entran en los 30 órdenes | Arándano en cualquier momento: pallets que entran en todos los casos | Ídem: mediana de los casos | Ídem: casos en los que entra lo mismo que llegando antes | Arándano después de toda la flor: pallets que entran en los 30 órdenes |
|---|---|---|---|---|---|---|---|
| C1 | 13 | 5 | 4 | 2 | 4 | 386 de 420 | 2 |
| C2 | 17 | 8 | 6 | 2 | 6 | 459 de 540 | 2 |
| C3 | 13 | 12 | 10 | 4 | 11 | 340 de 420 | 4 |
| C4 | 11 | 16 | 14 | 6 | 14 | 247 de 360 | 6 |

**Tabla 8. Heurístico base: pallets que entran en los 30 órdenes, según cuántos camiones de flor llegaron antes que el de arándanos (entre paréntesis, la mediana de los 30 órdenes).**

| Vuelo | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 4 (4) | 4 (4) | 4 (4) | 4 (4) | 4 (4) | 4 (4) | 4 (4) | 4 (4) | 4 (4) | 4 (4) | 4 (4) | 2 (4) | 2 (4) | 2 (2) |  |  |  |  |
| C2 | 6 (7) | 6 (6) | 6 (6) | 6 (6) | 6 (7) | 6 (6,5) | 6 (7) | 6 (6) | 6 (6) | 6 (6) | 6 (6) | 6 (6) | 4 (6) | 4 (6) | 2 (6) | 2 (4) | 2 (4) | 2 (2) |
| C3 | 10 (11) | 10 (11) | 10 (11) | 10 (11,5) | 10 (11) | 10 (11,5) | 10 (11) | 10 (11) | 10 (11) | 8 (11) | 6 (10) | 6 (9) | 4 (6) | 4 (4) |  |  |  |  |
| C4 | 14 (14) | 13 (14) | 13 (14) | 13 (14) | 14 (14) | 12 (14) | 10 (14) | 8 (14) | 8 (13,5) | 8 (10) | 6 (8) | 6 (6) |  |  |  |  |  |  |

**Tabla 9. Heurístico base: PAG vacías cuando llega el camión de arándanos, según cuántos camiones de flor llegaron antes (mínimo a máximo de los 30 órdenes).**

| Vuelo | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 22 | 15 a 21 | 12 a 21 | 11 a 20 | 9 a 19 | 8 a 18 | 7 a 16 | 6 a 15 | 4 a 13 | 3 a 13 | 2 a 11 | 1 a 9 | 1 a 8 | 1 |  |  |  |  |
| C2 | 22 | 18 a 21 | 15 a 21 | 14 a 21 | 11 a 21 | 10 a 21 | 8 a 19 | 8 a 19 | 8 a 19 | 7 a 19 | 4 a 18 | 3 a 18 | 2 a 14 | 2 a 12 | 1 a 9 | 1 a 8 | 1 a 5 | 1 |
| C3 | 22 | 13 a 21 | 12 a 21 | 9 a 20 | 8 a 20 | 7 a 19 | 6 a 19 | 6 a 17 | 5 a 16 | 4 a 15 | 3 a 14 | 3 a 14 | 2 a 11 | 2 |  |  |  |  |
| C4 | 22 | 11 a 21 | 10 a 21 | 9 a 21 | 8 a 20 | 6 a 20 | 5 a 18 | 4 a 17 | 4 a 16 | 4 a 14 | 3 a 13 | 3 |  |  |  |  |  |  |

Cómo leerlas:

- **Si el arándano llega después de toda la flor entran 2, 2, 4 y 6 pallets.** Para entonces la flor dejó vacías 1, 1, 2 y 3 PAG, y entran dos pallets en cada una. Es el peor caso. Se parece al resultado de las PAG exclusivas (2, 4, 6 y 6 con información completa): los pallets viajan solos en su PAG.
- **Mientras queden PAG vacías suficientes, entra lo mismo que llegando antes que la flor.** En C1 entran los 4 pallets aunque hayan llegado antes hasta 10 de los 13 camiones de flor; en C2, los 6 pallets con hasta 11 de 17; en C3, los 10 con hasta 8 de 13.
- **En C4 baja antes.** Es el vuelo donde más pallets entran (14), y para 14 pallets hacen falta 7 PAG vacías. Con hasta 4 camiones de flor adelante entran 13 o 14; con 5 entran 12; de ahí baja hasta 6.
- **En la mayoría de los casos entra lo mismo que llegando antes:** 386 de 420 casos en C1 (92%), 459 de 540 en C2 (85%), 340 de 420 en C3 (81%) y 247 de 360 en C4 (69%). La mediana de los casos es 4, 6, 11 y 14 pallets.
- **Lo que entra en todos los casos es lo del peor caso:** 2, 2, 4 y 6 pallets.
- **Cuando entra menos, es porque no quedan PAG vacías.** En 303 de los 308 casos en los que entra menos que llegando antes, el pallet siguiente no tiene una PAG vacía adonde ir, y entran justo dos pallets por cada PAG que estaba vacía. En los otros 5, todos de C4, falta espacio para la flor.

**Tabla 10. Heurístico con mejora y manifiesto contra heurístico base, en los mismos 10 casos (momento de llegada sorteado).**

| Vuelo | Camiones de flor que llegaron antes que el arándano, en cada uno de los 10 casos | Heurístico base: lo que entra en cada caso | Heurístico con mejora y manifiesto: lo que entra en cada caso | Heurístico base: entra en los 10 casos | Heurístico con mejora y manifiesto: entra en los 10 casos | Casos en los que el heurístico con mejora entra más | Casos en los que entra menos | Segundos por corrida, heurístico con mejora (media) |
|---|---|---|---|---|---|---|---|---|
| C1 | 2, 6, 13, 4, 5, 4, 5, 2, 6, 11 | 4, 4, 2, 4, 4, 4, 4, 4, 4, 4 | 5, 5, 2, 5, 5, 5, 5, 5, 5, 4 | 2 | 2 | 8 | 0 | 29,1 |
| C2 | 2, 8, 16, 5, 7, 6, 6, 2, 8, 14 | 7, 7, 4, 6, 7, 7, 6, 6, 6, 4 | 8, 7, 4, 7, 8, 8, 7, 8, 6, 4 | 4 | 4 | 6 | 0 | 45,7 |
| C3 | 2, 6, 13, 4, 5, 4, 5, 2, 6, 11 | 11, 12, 4, 11, 12, 12, 11, 12, 12, 10 | 12, 12, 6, 12, 12, 13, 12, 13, 12, 12 | 4 | 6 | 7 | 0 | 35,2 |
| C4 | 1, 5, 11, 3, 4, 4, 4, 1, 5, 9 | 14, 15, 6, 15, 14, 14, 14, 14, 14, 12 | 16, 16, 6, 16, 15, 16, 16, 14, 16, 12 | 6 | 6 | 7 | 0 | 32,0 |

**Tabla 11. Heurístico con mejora y manifiesto contra heurístico base, con el camión de arándanos después de toda la flor (10 órdenes).**

| Vuelo | Camiones de flor que llegaron antes que el arándano, en cada uno de los 10 casos | Heurístico base: lo que entra en cada caso | Heurístico con mejora y manifiesto: lo que entra en cada caso | Heurístico base: entra en los 10 casos | Heurístico con mejora y manifiesto: entra en los 10 casos | Casos en los que el heurístico con mejora entra más | Casos en los que entra menos | Segundos por corrida, heurístico con mejora (media) |
|---|---|---|---|---|---|---|---|---|
| C1 | 13, 13, 13, 13, 13, 13, 13, 13, 13, 13 | 2, 2, 2, 2, 2, 2, 2, 2, 2, 2 | 2, 2, 2, 2, 2, 2, 2, 2, 2, 2 | 2 | 2 | 0 | 0 | 32,9 |
| C2 | 17, 17, 17, 17, 17, 17, 17, 17, 17, 17 | 2, 2, 2, 2, 2, 2, 2, 2, 2, 2 | 2, 3, 3, 3, 3, 2, 2, 3, 3, 2 | 2 | 2 | 6 | 0 | 41,9 |
| C3 | 13, 13, 13, 13, 13, 13, 13, 13, 13, 13 | 4, 4, 4, 4, 4, 4, 4, 4, 4, 4 | 6, 6, 6, 6, 6, 6, 6, 6, 6, 6 | 4 | 6 | 10 | 0 | 25,3 |
| C4 | 11, 11, 11, 11, 11, 11, 11, 11, 11, 11 | 6, 6, 6, 6, 6, 6, 6, 6, 6, 6 | 6, 8, 6, 6, 6, 7, 6, 6, 6, 7 | 6 | 6 | 3 | 0 | 19,9 |

Cómo leerlas:

- **Con el heurístico con mejora y el manifiesto entra lo mismo o más que con el heurístico base, caso por caso** (tabla 10). En los 40 casos sorteados entra más en 28 (8, 6, 7 y 7 de los 10 de cada vuelo) y en ninguno menos. La mediana de los 10 casos es 5, 7, 12 y 16 pallets, contra 4, 6, 11,5 y 14 del heurístico base.
- **Llega al máximo de información completa** (5, 8, 13 y 16 pallets) en 8, 4, 2 y 6 de los 10 casos.
- **Si el arándano llega después de toda la flor, el heurístico con mejora cambia el peor caso solo en C3** (tabla 11). En los 10 órdenes entran 2, 2, 6 y 6 pallets, contra 2, 2, 4 y 6 del heurístico base. En C3 entran dos más en los 10 órdenes, porque el heurístico con mejora arma la flor en una PAG menos y deja 3 vacías en vez de 2. En C2 y en C4 entra más en algunos órdenes (en 6 y en 3 de los 10), pero no en todos.
- **Con el heurístico con mejora, lo que entra no siempre crece de a un pallet.** Cuántas PAG deja vacías cambia con la cantidad de pallets que figura en el manifiesto. Se buscó subiendo de a un pallet desde lo que entra con el heurístico base, y se paró en el primero que no entra: podría entrar un número mayor que no se probó.
- **Tiempo:** entre 20 y 46 segundos por corrida del heurístico con mejora, según el vuelo, contra 0,1 del heurístico base.
- **Cuidado con "todos los casos":** son los casos probados. Para el heurístico base son todos los momentos de llegada con 30 órdenes de la flor; para el heurístico con mejora son, por vuelo, 10 casos sorteados y 10 con el arándano después de toda la flor.
- **Qué no se probó:** que el arándano llegue repartido en varios camiones, y guardar PAG vacías para los pallets hasta que lleguen.

## 6. La tercera lectura: de dónde sale y qué se decidió

### 6.1 Por qué hasta dos pallets por PAG, en las primeras PAG

Mariano pidió ver por qué se tomó esa lectura (3-dic). No fue una elección nueva: se usó el modo "mixed" del D3 tal como está, porque la decisión 36 fijó PAG combinadas con los arándanos en el centro. Pieza por pieza:

| Pieza | De dónde sale | Elección o geometría |
|---|---|---|
| Hasta dos pallets por PAG | Parámetro del set de prueba del equipo (`core_max_pallets` = 2), con su motivo: con el pallet alto entra uno a lo ancho y dos a lo largo (hoja `Parametros`). Repetido en el D3 (secciones 3.5 y 5.4) | Geometría: es el máximo que entra (ver abajo) |
| En el centro de la PAG | Set de prueba, hoja `Modos`, modo "núcleo de arándano": es una hipótesis de los advisors (el arándano al centro queda protegido térmicamente y la flor aprovecha el contorno). D3, sección 3.5; `DECISIONES.md` 36 | Elección: hipótesis de los advisors, fijada por Mariano |
| A 25 cm o más de los bordes | Set de prueba (`core_margin_cm` = 25, hoja `Parametros`): es el ancho de una caja H o Q, y define "rodeado de flor". D3 | Elección del equipo, pero no cambia el resultado (ver abajo) |
| Nada encima del pallet | Set de prueba: el pallet entra como una unidad rígida. La flor encima queda para un escenario de sensibilidad, con un tope de compresión que el pallet completo ya alcanza solo (6.2) | Elección del equipo, apoyada en un supuesto de compresión |
| En las primeras PAG | El código: los pallets se colocan antes que la flor y las PAG se recorren en orden (`columns.py`, `_lots` y `_build_core`) | Ninguna de las dos: es cómo trabaja el heurístico base. Nadie lo decidió |

**Corrección (3-dic).** La primera versión de este documento decía que ni el set de prueba ni el D3 explican por qué son dos pallets ni por qué 25 cm. Era un error de lectura: la hoja `Parametros` del set de prueba da los dos motivos, que son los de la tabla. La prueba de abajo coincide con el motivo del set.

**Dos es el máximo que entra físicamente.** Se probó en una PAG sola, ofreciendo cuatro pallets completos:

- Con la regla del centro y el margen de 25 cm: entran 2.
- Permitiendo 3 o 4 pallets por PAG y sin margen: entran 2.
- Sin la regla del centro, con los pallets tratados como cajas comunes en el piso: entran 2.

El motivo: el pallet mide 120 × 103 cm de base y la base útil de la PAG mide 303 × 210 cm. A lo largo entran dos (240 cm); tres no entrarían aunque se giraran, porque 3 × 103 = 309 cm. A lo ancho, por base entraría un segundo (206 cm), pero el pallet mide 151,6 cm de alto y a esa altura el contorno deja 187 cm de ancho. Y los pallets no se apilan.

**El margen de 25 cm no cambia el resultado.** El bloque de dos pallets va centrado y queda a 31,5 cm de los bordes. Con cualquier margen de hasta 31,5 cm el plan es el mismo. Con 32 cm entraría un solo pallet por PAG.

**"En las primeras PAG" es el orden del código.** En la etapa uno las 22 PAG tienen el mismo contorno, así que "primeras" es una etiqueta: no dice en qué posición del avión van. Lo que sí tiene efecto es el orden de armado: las PAG con pallets son las primeras que se llenan de flor, con las cajas más grandes.

**Corrección (3-dic).** Acá decía que lo contrario (flor primero y pallets en las PAG que queden) no se podía probar sin modificar `columns.py`. No era así: el heurístico base lo hace con la política de arándanos "residual", sin tocar el código. Se probó y está en la 6.2.

**Un pallet por PAG** (tabla 4, anteúltima columna). Entran menos pallets en los 20 vuelos: 4 contra 5 en C1, 5 contra 8 en C2, 8 contra 12 en C3 y 10 contra 16 en C4, siempre con el heurístico base. Repartir los pallets de a uno ocupa el centro de más PAG.

### 6.2 Lo que quedaba: decisión y justificación

Quedaban tres cosas por decidir: si los pallets van en el centro, si llevan algo encima y si se arman primero los pallets o la flor. El 3-dic Mariano le dejó la decisión a Claude y pidió justificarla (`DECISIONES.md` 42).

**Decisión (Claude, por delegación de Mariano; `DECISIONES.md` 43): los pallets van en el centro de la PAG, sin nada encima, y se colocan antes que la flor.** Es lo que ya se venía corriendo, así que no cambia ningún resultado de las secciones 3 a 5.

**Cómo se justificó.** Cada una de las tres cosas se comparó con su alternativa, en los 20 vuelos, con información completa y el motor del heurístico base, y con la misma pregunta de siempre: con toda la flor del vuelo a bordo, ¿cuántos pallets entran? Son 4.500 corridas (`real_flights_choices.py`). Las alternativas:

- **Contra un costado:** sin la regla del centro. Los pallets se colocan como cualquier caja, desde el borde interior de la PAG, que es donde el heurístico base empieza a colocar; la flor ocupa el resto del piso.
- **Flor primero:** se arma toda la flor y los pallets van, de a dos y en el centro, a las PAG que la flor deja vacías.
- **Flor encima permitida:** la flor puede ir sobre los pallets, sin límite de peso. Es el caso más favorable: no hay ningún dato de cuánto peso aguanta un pallet. Se corrió de dos maneras: apilando como el heurístico base (una pila sobre cada pallet) y con la regla SPLIT del heurístico con mejora (varias pilas sobre cada pallet). La segunda se compara con la regla SPLIT sin nada encima.

**Tabla 12. Máximo de pallets con cada alternativa, en los 20 vuelos (heurístico base, información completa).**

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
| F20 | 44 | 44 | 32 | 44 | 44 | 44 |

**Tabla 13. Los cuatro vuelos de calibración: el plan con el máximo de cada alternativa.**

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

**1. En el centro.**

- **Fuentes.** Lo fijó Mariano el 1-dic (`DECISIONES.md` 36). En el set de prueba es una hipótesis de los advisors: el arándano al centro queda protegido térmicamente y la flor aprovecha el contorno.
- **Lo que se midió.** Contra un costado entran menos pallets en 19 de los 20 vuelos: 4 contra 5 en C1, 6 contra 8 en C2, 10 contra 12 en C3 y 12 contra 16 en C4. En esos 19 la diferencia va de 1 a 8 pallets; la mediana de los 20 vuelos es 3. En el vuelo restante (F20, el más vacío) las dos llegan al tope de 44.
- **Qué se ve en los planes.** El contorno de la PAG es más alto del lado interior. Contra ese costado el pallet ocupa la parte más alta y deja 1,25 m³ de contorno sin usar encima; en el centro deja 0,96 m³ (tabla 13).
- **El centro de gravedad no las distingue.** Con las dos queda una PAG fuera de la tolerancia en los cuatro vuelos.
- **Qué no se probó.** El pallet contra el borde exterior. A la altura del pallet el contorno llega hasta 187 cm de ancho, así que no puede ir pegado a ese borde.

**2. Nada encima.**

- **Fuentes.** En el set de prueba el pallet entra como una unidad rígida. En el modo núcleo, la flor encima está prevista solo en un escenario de sensibilidad, y con un tope: la carga sobre la caja de abajo del pallet no puede pasar 27 kg. Esos 27 kg son lo que esa caja ya soporta en el pallet completo de 16 niveles. Con ese tope, el pallet completo no admite nada más encima. El set aclara que es un supuesto y no una medición, y deja pendiente pedirle a Elite la prueba de compresión de la caja.
- **Lo que se midió: cuánto se deja de ganar.** Si se permitiera flor encima sin límite de peso, entrarían más pallets en 19 de los 20 vuelos (en F20 se llega al tope de 44 de las dos maneras). Apilando como el heurístico base: 6 contra 5 en C1, 9 contra 8 en C2, 15 contra 12 en C3 y 18 contra 16 en C4; en esos 19 vuelos, entre 1 y 5 pallets más, y la mediana de los 20 es 2. Con la regla SPLIT: 7, 10, 16 y 20 contra 5, 8, 12 y 16; entre 1 y 8 más, y la mediana de los 20 es 2,5. En F19 también se llega al tope de 44 pallets con la flor encima, así que ahí la diferencia podría ser mayor.
- **Pero eso carga el pallet.** En esos planes cada pallet lleva encima entre 60 y 68 kg de flor apilando como el heurístico base, y entre 82 y 97 kg con la regla SPLIT (tabla 13). Con el tope del set no podría llevar nada.
- **Por qué se decide que no.** No hay ningún dato de cuánto aguanta el pallet. Permitir flor encima sería sacar una restricción sin tener con qué respaldarlo. Queda como pregunta para Claudia, con su valor a la vista: entre 1 y 5 pallets más por vuelo.

**3. Los pallets primero.**

- **Lo que se midió.** Con flor primero entran 2, 4, 6 y 6 pallets en C1 a C4, contra 5, 8, 12 y 16. En los 20 vuelos entra menos: entre 3 y 21 pallets menos, con mediana 8,5. Es exactamente el resultado de las PAG exclusivas en los 20 vuelos: los pallets quedan solos en las PAG que la flor dejó vacías.
- **Por qué.** El pallet va sobre la base de la PAG y la flor se arma alrededor. Una PAG que ya tiene flor no recibe un pallet en el centro.
- **Por camiones** es la regla de la sección 5.2: cuando llega el arándano, sus pallets van a las primeras PAG que estén vacías.

**Dos preguntas para Claudia que podrían cambiar esta decisión** (`PENDIENTES.md`, sección 3, pregunta 8):

1. **Cuánto peso aguanta el pallet encima.** Si aguanta flor, hay entre 1 y 5 pallets más por vuelo para ganar.
2. **Cómo se separa el arándano en Miami.** El set de prueba anota como hipótesis que el arándano se saca completo en Miami para fumigar, y que si hubiera que sacarlo sin mover flor, la flor encima no cumple. Del pallet en el centro el set no dice si cumple. Con flor en los cuatro lados habría que mover flor para sacarlo: eso es una lectura de Claude de la geometría, no un dato.

**Lo que sigue abierto y no es de esta etapa:** en qué posiciones del avión van las PAG con pallets. Es de la etapa dos (balance) y de la operación.

## 7. Tiempos

**Tabla 14. Corridas y tiempos de los cuatro vuelos con información completa.**

| Vuelo | Corridas del heurístico base | Segundos por corrida, heurístico base (máximo) | Corridas del heurístico con mejora | Segundos por corrida, heurístico con mejora (mínimo a máximo) |
|---|---|---|---|---|
| C1 | 45 | 0,1 | 5 | 7,1 a 8,6 |
| C2 | 45 | 0,1 | 5 | 5,9 a 17,1 |
| C3 | 45 | 0,1 | 6 | 8,1 a 17,4 |
| C4 | 45 | 0,1 | 5 | 8,4 a 12,3 |

Son tiempos de una sola corrida, en la sesión donde se corrió. Cambian de una corrida a otra y de una máquina a otra.

## 8. Qué contesta esto sobre la pregunta del sponsor

Con los datos y los supuestos de hoy, la respuesta es que sí hay lugar para arándanos, y cuánto depende de dos cosas: qué tan lleno viene el vuelo de flor y cuándo llega el arándano al aeropuerto.

- En los 20 vuelos candidatos entra arándano con toda la flor a bordo. En 18 entran 8 pallets o más.
- En un vuelo como el más cercano a la mediana (C4) entran 16 pallets, 7.232 kg. En el más lleno de la muestra (C1, a fines de enero) entran 5 pallets, 2.260 kg.
- Si la flor llega por camiones y el arándano está antes, hay que contar con uno o dos pallets menos para que entren con cualquier orden de llegada.
- Si el arándano llega en medio de la flor, entra lo mismo mientras queden PAG vacías para sus pallets. Si llega después de toda la flor, en estos cuatro vuelos entran entre 2 y 6 pallets.
- El límite es el espacio de las 22 posiciones. El peso alcanza.
- Conviene el armado en PAG combinadas, con dos pallets en el centro de la PAG y colocados antes que la flor: lleva más que un pallet por PAG, más que los pallets contra un costado, más que la flor primero y más que las PAG exclusivas.

Es una respuesta sobre geometría y peso. No dice nada sobre si conviene comercialmente ni sobre la operación en el aeropuerto.

## 9. Qué no dice este resultado

1. **Son 20 vuelos de cuatro meses.** Son los candidatos del D3, con fechas entre el 26-ene y el 30-abr de 2026. No es una distribución del año. Solo los cuatro de calibración pasaron los criterios del D3; seis de los otros quedan fuera del criterio 1 (tabla 4).
2. **Solo las 22 posiciones de la cubierta principal.** El resto del avión no tiene geometría en el modelo.
3. **Las cajas de flor son las calibradas.** Sus medidas se ajustaron para que el volumen coincida con el facturado; no son medidas reales de cada caja (D3, sección 4.4).
4. **El pallet es el del set de prueba.** Qué valores del pallet vienen de Elite y cuáles de fuentes públicas sigue sin estar registrado (`PENDIENTES.md`, sección 2, punto 6).
5. **Las alternativas de la sección 6.2 se probaron con el heurístico base y con información completa.** No se probaron con el heurístico con mejora ni por camiones. La flor encima se probó sin límite de peso, que es el caso más favorable.
6. **Solo etapa uno.** No se asignan las PAG a posiciones del avión ni se revisa el balance del avión. Los pallets son la carga más densa y quedan todos en las primeras PAG.
7. **Por camiones, solo los cuatro vuelos de calibración.** No se sabe cómo llegarían los arándanos al aeropuerto: se corrieron dos supuestos (5.1 y 5.2). Que lleguen en un solo camión es una lectura de Claude. El heurístico con mejora se corrió con 10 órdenes o casos por vuelo.
8. **No hay nada de operación ni de negocio:** frío, manipuleo, tiempos, tarifa. No hay datos de eso en la carpeta.
9. **Son resultados preliminares.** No miden ahorros ni ingresos.

## 10. Qué queda por decidir

1. **Qué número se informa por camiones.** Con el arándano llegando junto con la flor hay tres números por vuelo (tabla 7). En C4 y con el heurístico base, por ejemplo: 6 pallets es lo que entra en todos los casos probados, incluso si el arándano llega último; 14 es lo que entra en la mayoría de los casos (69%) y es la mediana; 16 es el máximo con información completa. Hay que elegir cuál va en la tabla principal: el que entra siempre, el de la mayoría de los casos con su porcentaje, o los dos.
2. **La lectura del supuesto de los camiones.** Mariano fijó que el arándano llega junto con la flor (`DECISIONES.md` 44). Se leyó como un camión más que llega en cualquier momento (5.2). Falta que Mariano confirme esa lectura, y el dato de Claudia.
3. **Qué se le pregunta a Elite** (`PENDIENTES.md`, sección 3, pregunta 8). Como hoy no vuelan arándanos, las preguntas son sobre lo que harían: cuándo y en qué camión llegaría el arándano; cuánto peso aguanta el pallet encima; cómo se separa el arándano en Miami; si aceptan dos pallets en el centro de una PAG con flor alrededor; y cuánto arándano quieren llevar.

La tercera lectura (pallets en el centro, nada encima, pallets primero) quedó decidida el 3-dic (sección 6.2).

## 11. Cómo repetirlo

Desde `uld_planner/`:

```
PYTHONPATH=src python research/blueberries/real_flights.py            # los cuatro vuelos: 381 corridas; unos 6 minutos
PYTHONPATH=src python research/blueberries/real_flights.py --report   # chequeos y tablas
PYTHONPATH=src python research/blueberries/flights20.py               # prepara los 20 vuelos
PYTHONPATH=src python research/blueberries/real_flights_20.py         # los 20 vuelos: 2.368 corridas; unos 12 minutos en dos núcleos
PYTHONPATH=src python research/blueberries/real_flights_20_report.py
PYTHONPATH=src python research/blueberries/real_flights_trucks.py     # por camiones, pallets antes que la flor: 700 corridas; unos 70 minutos en dos núcleos
PYTHONPATH=src python research/blueberries/real_flights_trucks_report.py
PYTHONPATH=src python research/blueberries/real_flights_trucks_together.py grid   # arándano junto con la flor, heurístico base: 19.080 corridas; unos 25 minutos en dos núcleos
PYTHONPATH=src python research/blueberries/real_flights_trucks_together.py v2m --case drawn   # ídem, heurístico con mejora y manifiesto, momento sorteado: unos 45 minutos en dos núcleos
PYTHONPATH=src python research/blueberries/real_flights_trucks_together.py v2m --case last    # ídem, arándano después de toda la flor: unos 30 minutos en dos núcleos
PYTHONPATH=src python research/blueberries/real_flights_trucks_together_report.py
PYTHONPATH=src python research/blueberries/real_flights_choices.py                # las tres elecciones: 4.500 corridas; unos 10 minutos en dos núcleos
PYTHONPATH=src python research/blueberries/real_flights_choices_report.py
PYTHONPATH=src python -m pytest tests/test_blueberries.py
```

| Archivo | Qué tiene |
|---|---|
| `uld_planner/research/blueberries/real_flights.py` | Arma cada vuelo con n pallets y corre los dos heurísticos y la referencia |
| `uld_planner/research/blueberries/real_flights_report.py` | Chequeos contra la calibración y tablas |
| `uld_planner/research/blueberries/resultados_vuelos.json` | Todos los indicadores de las 381 corridas |
| `uld_planner/research/blueberries/resultados_vuelos.md` | Las tablas en inglés, con los chequeos |
| `uld_planner/research/blueberries/tablas_vuelos_es.md` | Las tablas de este documento |
| `uld_planner/research/blueberries/resumen_vuelos.json` | Los números que cita el texto sobre los cuatro vuelos |
| `uld_planner/research/blueberries/flights20.py` | Prepara los 20 vuelos candidatos con las fórmulas de la calibración (`demanda_20_vuelos.csv`, `vuelos_20.json`) |
| `uld_planner/research/blueberries/real_flights_20.py` y `real_flights_20_report.py` | Los 20 vuelos: corridas (`resultados_20_vuelos.json`), tabla (`tablas_20_es.md`, `resultados_20_vuelos.md`) y números del texto (`resumen_20.json`) |
| `uld_planner/research/blueberries/real_flights_trucks.py` y `real_flights_trucks_report.py` | Por camiones: corridas (`resultados_camiones.json`), tablas (`tablas_camiones_es.md`, `resultados_camiones.md`) y números del texto (`resumen_camiones.json`) |
| `uld_planner/research/blueberries/real_flights_trucks_together.py` y `real_flights_trucks_together_report.py` | Por camiones con el arándano llegando junto con la flor: corridas (`resultados_camiones_juntos_v0.csv`, `resultados_camiones_juntos_v2m.json`, `resultados_camiones_juntos_v2m_ultimo.json`), tablas (`tablas_camiones_juntos_es.md`, `resultados_camiones_juntos.md`) y números del texto (`resumen_camiones_juntos.json`) |
| `uld_planner/research/blueberries/real_flights_choices.py` y `real_flights_choices_report.py` | Las tres elecciones de las PAG combinadas contra su alternativa: corridas (`resultados_elecciones.json`), tablas (`tablas_elecciones_es.md`, `resultados_elecciones.md`) y números del texto (`resumen_elecciones.json`) |

Hacen falta `uld_planner/calibration/demanda_calibracion.csv` y `vuelos.csv` (los vuelos), `uld_planner/calibration/cajas_por_guia.csv`, `escenarios.json` y `data/flight_list.xlsx` (con los que `scripts/trucks.py` arma los camiones) y `data_sets/sets_prueba_heuristico_v1.xlsx` (el pallet). Nada de esto modifica `columns.py` ni `rebuild.py`.

Los escenarios de arándanos del D3 con el heurístico con mejora están en `claude/arandanos-version2-resultados.md`.
