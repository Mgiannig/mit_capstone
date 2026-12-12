# Comparación de los heurísticos contra el óptimo (segunda versión)

**Qué es.** La sección 3.6 del D3 dice que el heurístico se compara, en muestras de 10 a 100 cajas, con un óptimo dado por Gurobi, y Mauricio preguntó en esa frase de dónde salían los resultados (feedback del D3). Claude corrió una primera comparación en la madrugada del 9-dic (`DECISIONES.md` 65). Esa mañana Mariano dijo que no lo convencía y pidió revisarla y ver si se podía hacer mejor (`DECISIONES.md` 68). Este documento tiene la revisión de la primera versión, una segunda versión de la prueba y un análisis nuevo que lleva la comparación a los vuelos enteros. Reemplaza al documento de la madrugada; lo que queda de la primera versión está en la sección 7. Lo hizo Claude el 9-dic-2026.

**Nombres (`DECISIONES.md` 52).** "Heurístico base" es el del D3 y "heurístico con mejora" es el que le suma la fase de mejora. En el código figuran como `v0` y `v2`.

Resultados preliminares. Miden qué tan cerca del máximo posible queda cada heurístico; no son ahorros. El diseño de la segunda versión y el techo por vuelo son de Claude. El 9-dic a la noche Mariano preguntó si esta comparación es presentable en el trabajo final o se quita, y le dejó a Claude las decisiones, con la condición de documentarlas (`DECISIONES.md` 69). La respuesta y las decisiones están en la sección 9 y en `DECISIONES.md` 70 a 74.

---

**Desde el 9-dic F20 queda fuera de la comparación (`DECISIONES.md` 75; `claude/revision-f20.md`).** Regla de carga mínima: entra un vuelo con al menos el 50% del objetivo de CHW del avión. La sección 5 (techo por vuelo), sus números en el resumen, en la sección 8 y en el borrador en inglés se actualizaron ese día a los 19 vuelos; F20 va aparte, al pie de la tabla R4. La comprobación del techo contra el modelo exacto (sección 5.3) sigue hecha con las medidas de los 20 candidatos. La prueba de la fila (secciones 2 a 4) no usa vuelos y no cambia. Lo cambió Claude en otra conversación que la que escribió este documento.

## 0. Resumen

1. **La primera versión estaba bien calculada, pero el diseño no era el del problema.** Sus números se reproducen (20 de 20 muestras recalculadas dan lo mismo y las tablas regeneradas son idénticas). Pero achicaba el contorno hasta que entrara el 80% de la muestra: con 10 cajas el "contorno" medía 66 por 80 cm y el armado óptimo tenía 5 cajas. No decía de dónde venía el gap ni qué pasaba en un vuelo.
2. **Segunda versión: una fila del contorno real, sin achicar.** La fila mide 100 cm de largo (un largo de caja; la base útil de la PAG mide 303 cm, así que una PAG son tres filas), 210 de ancho y 254 de alto, con sus cuatro bandas. Se corrieron 390 muestras de 10 a 200 cajas, 30 por tamaño. El óptimo quedó probado en 390 de 390.
3. **Hasta 60 cajas entra todo**: el óptimo y los dos heurísticos cargan la muestra entera, y no hay nada que comparar. Con 80 cajas entra todo en 6 de 30 muestras y desde 90, en ninguna. En las 175 muestras en que el óptimo no puede cargar todo, **el heurístico con mejora queda a 0,72% del óptimo de media (mediana 0,79%, máximo 2,14%) y el heurístico base a 4,99% (mediana 4,30%, máximo 13,45%)**. El heurístico con mejora carga más que el base en 168 de esas muestras, lo mismo en 7 y menos en 0.
4. **El gap del heurístico con mejora sale de un solo tipo de caja, la T.** Todas las cajas menos la T tienen anchos múltiplos de 12,5 cm; con ellas una fila admite como máximo 4.226,25 litros (94,4% de la fila). El heurístico con mejora llega siempre a ese volumen. El óptimo carga además 8,4 litros por cada caja T de la muestra (33 cm de ancho, que aprovechan parte de los 10 cm que sobran en la banda de 210): eso se cumple en 120 de las 120 muestras de 100 cajas o más. El heurístico con mejora aprovecha solo una parte de las T.
5. **En los vuelos enteros hay un techo que se puede calcular, y los dos heurísticos quedan cerca.** Con las medidas de cada vuelo, lo máximo que puede usar cualquier armado con las cajas a lo largo está entre 91,3% y 95,6% del volumen de las 22 posiciones, según el vuelo. Por camiones, el heurístico con mejora y manifiesto alcanza entre 97,0% y 100,0% de ese techo (media de los 19 vuelos 98,9%) y el heurístico base entre 95,9% y 98,9% (media 97,5%). Ninguna corrida guardada pasa el techo.
6. **El gap del heurístico base en la fila no es lo que pierde en un vuelo.** En la fila la muestra es chica y las cajas grandes se acaban; en un vuelo hay miles de cajas y solo la última PAG se arma con lo que queda. Se ve en la misma prueba: el gap del base baja de 6,0% con 100 cajas a 2,4% con 200.
7. **Solver.** HiGHS resolvió todo. Gurobi, con la licencia de tamaño limitado, repitió 206 de las 390 muestras y dio el mismo óptimo en 206; las otras 184 pasan el tamaño de esa licencia. Si el manuscrito va a decir "Gurobi", hace falta una licencia académica (sección 6.4).
8. **Se presenta en el trabajo final; no se quita** (`DECISIONES.md` 70 a 74, de Claude por delegación de Mariano). La prueba principal es la de la fila real; el techo por vuelo va como complemento, presentado como cota; el solver que se nombra es HiGHS, con Gurobi como comprobación; la primera versión queda fuera del manuscrito; no se agrega una regla para las cajas T. El porqué y el material para el manuscrito están en la sección 9.

---

## 1. Revisión de la primera versión

### 1.1 Lo que se comprobó y está bien

- **Los números se reproducen.** Se recalcularon 20 muestras (dos por tamaño): la muestra, los dos heurísticos y el óptimo dan lo mismo que lo guardado en las 20. `gap_report.py`, corrido de nuevo sobre el archivo de resultados, da tablas idénticas a las del documento.
- **El modelo exacto es correcto.** Es un modelo de posiciones sobre los patrones normales (una variable por tipo de caja y por posición de su esquina; a lo sumo una caja sobre cada punto de la grilla). Usar solo esas posiciones no pierde nada: sin restricción de apoyo, cualquier armado se puede empujar hacia abajo y hacia el costado desde donde se mide el contorno, y como el contorno se angosta hacia arriba, empujar nunca saca una caja de él. Dio el mismo óptimo que el modelo por pares (big M) en las 30 muestras de 10 cajas de esa noche y en las 10 corridas de la sección 6.3 en que ese modelo probó el óptimo, y que Gurobi en las 268 que repitió.
- **La lectura era prudente.** El óptimo no pide apoyo ni centro de gravedad, así que el gap informado solo puede exagerar.

### 1.2 Lo que no convencía

| | Problema | Qué se hizo en la segunda versión |
|---|---|---|
| 1 | **El contenedor era un contorno achicado.** Para que hubiera algo que elegir, se escalaba el contorno hasta que entrara el 80% del volumen de la muestra. Con 10 cajas medía 66 por 80 cm y el óptimo cargaba 5 cajas (mediana); con 30 cajas cargaba 19. El óptimo llenaba entre 52% y 96% del contenedor, según cómo cayeran los escalones achicados contra las medidas de las cajas. Solo las muestras de 100 cajas se parecían al contorno real | Una fila del contorno real, sin escalar. Lo que cambia entre muestras es cuántas cajas hay |
| 2 | **El número de resumen mezclaba esos tamaños** (7,7% y 1,0% sobre las 300 muestras) y no decía de dónde venía el gap | Se separan las muestras en que entra todo de las que no, y se explica el gap (sección 4) |
| 3 | **No decía nada de una PAG ni de un vuelo**, y el 7,7% del heurístico base se podía leer como lo que pierde en la operación. No es así: en los 19 vuelos, por camiones, el heurístico con mejora y manifiesto usa de media 1,29 puntos de volumen más que el base | Techo de volumen por vuelo, comparado con las corridas guardadas de los 19 vuelos (sección 5) |
| 4 | **El modelo con apoyo no cerraba** en 20 de las 300 muestras (corte a los 180 segundos), y en el tamaño real no cierra con HiGHS | Se reemplaza por un certificado por construcción (sección 6.2) |
| 5 | **La prueba de que el modelo por pares no alcanza no había quedado guardada** | Medida y guardada (sección 6.3) |
| 6 | **Se medía solo volumen.** La sección 3.3 del D3 dice que el objetivo son los FBE, y el heurístico con mejora compara FBE | El óptimo se calcula con los dos objetivos. Cargan lo mismo en 390 de 390 muestras |
| 7 | **"Gurobi".** Todo se resolvió con HiGHS y Gurobi repitió una parte | Sigue igual: depende de una licencia (sección 6.4) |

Además, un dato de reproducibilidad: los scripts usan PuLP 2.9 (`pyproject.toml` pide `pulp>=2.8,<3`). Con PuLP 4, que es lo que instala `pip install pulp` hoy, `gap.py` no corre.

---

## 2. Cómo es la segunda versión

- **Contenedor.** Una fila del contorno del sponsor (`PAG_MD767_ELITE`): 100 cm de largo, 210 de ancho y 254 de alto, con las cuatro bandas (210 cm de ancho hasta los 119 de alto, 187 hasta 157, 150 hasta 210 y 107 hasta 254). Volumen: 4.475,4 litros. Es un tercio de una PAG: la base útil mide 303 cm de largo y las cajas, 100.
- **Muestras.** `n` cajas sorteadas entre los cinco tipos de la Tabla 4.1 del D3, con las proporciones y las medidas de esa tabla, como en la primera versión (mismas semillas). Tamaños: 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 125, 150 y 200 cajas; 30 muestras por tamaño. Una fila admite unas 80 cajas de esa mezcla: la muestra de 80 cajas tiene, de media, el 100% del volumen de la fila y la de 200, el 246%.
- **Sin girar e información completa**, como en la primera versión: las cajas quedan a lo largo de la fila y todos los métodos conocen todas las cajas. Así arman los dos heurísticos (sección 5.3).
- **Qué parte del heurístico con mejora se prueba.** Con un solo contenedor no hay PAG siguientes que reconstruir: la fase de mejora queda en armar la fila con cada una de sus tres reglas (V0, SPLIT, AREA) y quedarse con la mejor. Comprobado: en 390 de las 390 muestras el heurístico con mejora carga lo mismo que la mejor de las tres reglas corridas de a una (`gap_rules.py`). La reconstrucción entre PAG y el manifiesto no se ejercitan en la fila; los cubre el techo por vuelo (sección 5).
- **Qué se mide.** Volumen cargado y FBE cargados. Gap = (óptimo − lo que cargó el heurístico) / óptimo.
- **Muestra ajustada.** Una muestra en la que el óptimo no puede cargar todas las cajas. Son 175 de las 390. En las otras 215 el óptimo carga la muestra entera.

---

## 3. Resultados en la fila

**Tabla R1.**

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

**Qué se ve.**

- **De 10 a 60 cajas** (muestra de hasta 73% del volumen de la fila) entra todo con los tres métodos, en las 180 muestras.
- **Con 70 cajas** el óptimo carga la muestra entera en 29 de 30 muestras y el heurístico con mejora también en 29; el heurístico base, en 15.
- **De 80 a 200 cajas** el gap medio del heurístico con mejora va de 0,17% a 1,04%, y el del heurístico base de 2,42% a 6,04%.
- **El heurístico con mejora llega al óptimo** en 35 de las 175 muestras ajustadas; el base, en 2.
- **Nunca carga menos que el base**: más en 185 de las 390 muestras, lo mismo en 205 y menos en 0.
- **El óptimo no llena la fila**: en las muestras ajustadas ocupa entre 94,4% y 96,9% de su volumen. El resto no se puede usar con estas medidas de caja (sección 4).
- **En FBE el gap es el mismo**: en las muestras ajustadas, 0,74% el heurístico con mejora y 5,03% el base.

Figura: `uld_planner/research/gap/figura_gap_fila_es.png` (en inglés, `figura_gap_fila_en.png`).

---

## 4. De dónde sale el gap: el módulo de 12,5 cm y las cajas T

**El módulo.** Las cajas F, H, Q y O miden 50, 25, 25 y 12,5 cm de ancho: todos múltiplos de 12,5. Todas las cajas miden 21 o 10,5 cm de alto. Con esos anchos, en una banda de 210 cm entran como máximo 200 (sobran 10); en la de 187, 175; en la de 150, 150; y en la de 107, 100. El contorno tiene capas de 10,5 cm de alto: 11 en la banda de 210, 3 en la de 187, 6 en la de 150 y 4 en la de 107 cm. Sumando, una fila admite como máximo 4.226,25 litros de esas cajas: 94,4% de su volumen. Nada de lo que se haga con esas cajas pasa de ahí.

**La caja T.** Mide 33 cm de ancho. Una T y siete cajas de 25 cm suman 208 cm: ocupan 8 de los 10 cm que sobraban. Cada T puesta así agrega 8 cm por 100 cm por 10,5 cm = 8,4 litros.

**Qué hace el óptimo.** En las 120 muestras de 100 cajas o más, el óptimo es igual a 4.226,25 litros más 8,4 litros por cada caja T de la muestra: en 120 de 120.

**Qué hace el heurístico con mejora.** En esas 120 muestras nunca carga menos de 4.226,25 litros (0 casos). Carga exactamente eso en 78 y algo más, usando algunas T, en las otras 42. Su gap es lo que no aprovecha de las T.

**Tabla R3.** Muestras ajustadas según cuántas cajas T trae la muestra.

| Cajas T en la muestra | Muestras | Litros del óptimo por encima de lo que deja el módulo, media | Gap del heurístico con mejora: media (mediana; máximo) | Muestras en que el con mejora llega al óptimo | Gap del heurístico base: media (mediana; máximo) |
|---|---|---|---|---|---|
| 0 | 1 | 0,0 | 0,00% (0,00%; 0,00%) | 1 | 8,70% (8,70%; 8,70%) |
| 1 o 2 | 33 | 13,0 | 0,21% (0,20%; 0,40%) | 11 | 4,97% (4,11%; 11,53%) |
| 3 o 4 | 55 | 29,6 | 0,51% (0,59%; 0,79%) | 13 | 5,06% (4,91%; 12,94%) |
| 5 o 6 | 43 | 45,7 | 0,81% (0,98%; 1,18%) | 8 | 5,55% (4,86%; 13,45%) |
| 7 a 9 | 35 | 65,8 | 1,20% (1,28%; 1,76%) | 2 | 4,36% (2,37%; 12,57%) |
| 10 o más | 8 | 91,3 | 1,74% (1,67%; 2,14%) | 0 | 3,86% (2,65%; 11,86%) |

**En la primera versión pasaba lo mismo y no se había visto:** de sus 300 muestras, 82 no traen cajas T y en todas ellas el gap del heurístico con mejora es 0,00%; en las 218 que traen T, su gap medio es 1,42%.

**Por qué el heurístico no usa las T.** Ordena los tipos por volumen y llena el piso con las cajas más grandes: cuatro columnas de F ocupan 200 cm y en los 10 que sobran no entra nada. Para ganar esos 8 cm tendría que empezar una columna de T antes que las de F o H. No se cambió nada del heurístico (`DECISIONES.md` 61); queda como una mejora posible y como explicación del gap.

---

## 5. El techo de cada vuelo

La prueba de la fila no se puede correr con un vuelo entero (miles de cajas). Lo que sí se puede calcular es un techo: un volumen que ningún armado de las cajas de ese vuelo puede pasar. Sale de la misma cuenta de la sección 4, con las medidas de cada vuelo.

### 5.1 Cómo se calcula

1. **Tres filas.** Todas las cajas miden 100 cm de largo y la base útil, 303: a lo largo entran tres.
2. **Capas.** Los altos de las cajas de un vuelo son `g` o `2g` (`g` = 10,5 cm por el `k_vol` del vuelo). Empujar las cajas hacia abajo nunca las saca del contorno, así que se puede pensar el contorno cortado en capas de alto `g`; una caja en la capa que termina a la altura `g·j` tiene que entrar en el ancho de la banda a esa altura.
3. **Módulo.** En una capa de una fila, las cajas que no son T cubren como máximo el mayor múltiplo de su módulo que entra en el ancho de la banda: 200 de 210 cm, 175 de 187, 150 de 150 y 100 de 107.
4. **Cajas T.** Con `k` cajas T en una capa de una fila, lo cubierto es como máximo la mejor suma de `k` veces 33 cm y múltiplos del módulo. Las T del vuelo (las que volaron más las extra) se reparten entre las capas donde más ganan, con un programa entero chico.
5. **Tope.** El techo no puede pasar el volumen de todas las cajas ofrecidas.

El techo vale para cualquier armado con las cajas a lo largo, estén o no alineadas en filas: una caja de 100 cm de largo dentro de 303 cm siempre cruza una de tres líneas, y las cajas que cruzan la misma línea no pueden compartir ancho en la misma capa.

### 5.2 Resultados

**Tabla R4.** Volumen usado sobre el de las 22 posiciones, con las cajas extra. Entre paréntesis, porcentaje del techo.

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

**Qué se ve.**

- **El techo va de 91,3% a 95,6%** del volumen de las 22 posiciones, según las medidas y la cantidad de cajas T de cada vuelo. Usar más que eso no es posible con las cajas a lo largo.
- **Con información completa**, el heurístico con mejora alcanza entre 97,5% y 100,0% del techo (media 99,2%) y el heurístico base entre 96,9% y 99,7% (media 98,4%).
- **Por camiones** (media de 30 órdenes de llegada), el heurístico con mejora y manifiesto alcanza entre 97,0% y 100,0% (media 98,9%) y el heurístico base entre 95,9% y 98,9% (media 97,5%). En el peor orden de llegada de cualquier vuelo: 96,5% y 95,5%.
- **Los vuelos con pocas cajas T quedan pegados al techo.** En los 6 vuelos con menos de 2% de cajas T, el heurístico con mejora y manifiesto por camiones alcanza al menos 99,1% del techo. Los que quedan más lejos son los que tienen más T (F05 y F18, con más de 10% de cajas T): es el mismo efecto de la sección 4.
- **Ninguna corrida pasa el techo** (0 casos, contando el mejor orden de cada vuelo).
- **El techo se alcanza.** En F17 el heurístico con mejora y manifiesto por camiones queda, de media, a menos de 0,05% del techo (lo mismo pasa en F20, que quedó fuera de la comparación). Y en la corrida de comprobación de la sección 5.3, con C1 y todas las cajas ofrecidas de una vez, el heurístico con mejora usa 91,30% del volumen, que es exactamente el techo de ese vuelo: ese armado no se puede mejorar.

Figura: `uld_planner/research/gap/figura_techo_vuelos_es.png` (en inglés, `figura_techo_vuelos_en.png`).

### 5.3 Comprobaciones del techo

- **Contra el modelo exacto.** Con las medidas de cada uno de los 20 vuelos candidatos del D3 (F20 incluido) se resolvió el modelo de posiciones de una fila, con cajas de sobra de cada tipo y con 0, 1, 3 y 12 cajas T: 80 modelos (cada uno tarda 3 segundos como máximo). El óptimo es igual al techo de una fila en 80 y no quedó probado en 0.
- **Los dos heurísticos arman a lo largo.** Se corrieron los dos sobre C1 a C4 con información completa: en las ocho corridas todas las cajas quedan a lo largo (entre 4.450 y 5.734 cajas por corrida), en tres filas que empiezan a los 0, 100 y 200 cm. Ninguna pasa el techo de su vuelo.
- **Lo que no cubre.** El techo no está demostrado para armados con cajas giradas. La parte del módulo sí vale con cajas giradas (303 cm admite 300 y 210 admite 200 en cualquier sentido); la parte de las T, no. Tampoco tiene en cuenta el peso ni el centro de gravedad, que solo podrían bajarlo.

---

## 6. Modelos, solvers y comprobaciones

### 6.1 El óptimo

El modelo de posiciones de la primera versión, sin cambios en su lógica (`gap_real.py`, función `position_model`), con dos objetivos: volumen y FBE. Probó el óptimo en las 390 muestras con los dos; tarda 0,18 segundos de mediana y 7,00 como máximo, con hasta 4.266 variables. Los dos óptimos cargan el mismo volumen y los mismos FBE en 390 de 390. Mensajes del validador sobre los armados del modelo: 0. Algún heurístico por encima del óptimo: 0 casos.

En las 120 muestras de 100 cajas o más, que el resultado sea óptimo no depende del solver: el armado que encontró carga exactamente el techo de una fila calculado con la geometría (sección 4: 4.226,25 litros más 8,4 por cada caja T), y ese techo es una cota que ningún armado puede pasar. Coinciden en 120 de 120.

### 6.2 Apoyo: certificado por construcción

El óptimo no pide apoyo. Para saber si se puede alcanzar con todas las cajas apoyadas, se le dan al heurístico con mejora exactamente las cajas que cargó el óptimo: si las coloca todas, ese plan es un armado con apoyo completo y el volumen del óptimo. Pasa en 382 de las 390 muestras; ahí el gap es exacto. En las otras 8 (todas de 200 cajas) el gap informado es una cota superior del verdadero.

### 6.3 Por qué no se usa el modelo por pares

El modelo que describe la literatura que cita el manuscrito (Paquay y otros 2016; Chen y otros 1995: coordenadas continuas y binarias de posición relativa por cada par de cajas, con big M) está en `gap.py` con el contorno escalonado. Describe el mismo problema, pero no cierra. Medido en las muestras ajustadas de la primera versión, con 60 segundos por modelo:

| Cajas en la muestra | Muestras | Modelo de posiciones (HiGHS): óptimo probado; segundos, mediana | Modelo por pares (HiGHS): óptimo probado; segundos, mediana; distancia media entre su mejor armado y su cota al cortar | Modelo por pares (Gurobi, licencia limitada): corridas; óptimo probado; segundos, mediana |
|---|---|---|---|---|
| 10 | 5 | 5; 0,01 | 5; 1,4; no se cortó | 5; 5; 0,7 |
| 15 | 5 | 5; 0,01 | 0; 60,0; 20,9% | 5; 0; 60,0 |
| 20 | 5 | 5; 0,01 | 0; 60,0; 21,5% | 5; 0; 60,0 |
| 25 | 5 | 5; 0,01 | 0; 60,1; 17,1% | 1; 0; 60,1 |

Corridas del modelo por pares que probaron el óptimo: 10; con el mismo valor que el modelo de posiciones: 10. Corridas en que el modelo por pares encontró un armado mejor que el óptimo del modelo de posiciones: 0.

El modelo por pares: con 10 cajas prueba el óptimo en 5 de 5 muestras con HiGHS y 5 de 5 con Gurobi; con 15 cajas prueba el óptimo en 0 de 5 muestras con HiGHS y 0 de 5 con Gurobi; con 20 cajas prueba el óptimo en 0 de 5 muestras con HiGHS y 0 de 5 con Gurobi; con 25 cajas prueba el óptimo en 0 de 5 muestras con HiGHS y 0 de 1 con Gurobi. El modelo de posiciones prueba el óptimo de las mismas 20 muestras en 0,01 segundos como máximo.

Coincide con lo publicado. En Paquay, Limbourg, Schyns y Oliveira (2018) el branch and bound (CPLEX 12.6) sobre su modelo dejó sin resolver 3 de las 30 instancias de 10 cajas, 24 de las 30 de 20 cajas y las 30 desde 30 cajas (su Tabla 7). Verificado el 9-dic contra la versión de autor (https://orbi.uliege.be/bitstream/2268/213279/1/mipbasedheuristics.pdf), por lectura automática del PDF: confirmar la tabla al citar.

### 6.4 Gurobi

- **Qué se corrió.** HiGHS 1.16 resolvió todo. Gurobi 14, con la licencia de tamaño limitado que trae `gurobipy` (2.000 variables y 2.000 restricciones; https://www.gurobi.com/pricing/), repitió 206 de las 390 muestras con el mismo óptimo en 206. Las otras 184 pasan ese tamaño: en la fila real el modelo tiene más posiciones que en el contorno achicado.
- **Para correr todo con Gurobi** hace falta una licencia sin límite de tamaño. Gurobi ofrece licencias académicas gratuitas (https://www.gurobi.com/academia/academic-program-and-licenses/). Con la licencia instalada: `PYTHONPATH=src python research/gap/gap_real.py run --gurobi all` y después `gap_real_report.py`. En la carpeta `.venv` de Windows no está `gurobipy`.
- **Qué decir mientras tanto.** Que el óptimo se calculó con un solver de programación entera (HiGHS) y se comprobó con Gurobi en las muestras que entran en su licencia limitada. El óptimo es el mismo con cualquier solver exacto.

### 6.5 Otras comprobaciones

- Los tests: `tests/test_gap_real.py` (cuatro) y `tests/test_gap.py` (tres) pasan.
- Centro de gravedad: el validador lo marca fuera de tolerancia en 125 armados del heurístico base y 99 del heurístico con mejora, de 390. No se impone en ningún método, y acá el contenedor es una fila, no una PAG. Otros mensajes del validador sobre los heurísticos: 0.
- Tiempos de los heurísticos en la fila: 0,0006 segundos de mediana el base y 0,0036 el con mejora (copia de trabajo de Claude, dos núcleos; no son los tiempos del manuscrito).

**Tabla R2.**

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

---

## 7. Qué queda de la primera versión

Sus resultados son correctos y siguen en `research/gap/` (`gap.py`, `resultados_gap.jsonl`, `tablas_gap_es.md`, `resumen_gap.json`). Sirven como prueba con otros tamaños de contorno: 300 muestras de 10 a 100 cajas en un contorno escalado al 80% del volumen de la muestra, óptimo probado en las 300; heurístico con mejora a 1,0% del óptimo de media (máximo 6,4%) y heurístico base a 7,7% (máximo 36,1%). La lectura cambia en dos puntos: el armado óptimo de esas muestras tiene entre 5 cajas (muestras de 10) y 71 (muestras de 100), de mediana; y todo el gap del heurístico con mejora viene de las muestras con cajas T (sección 4).

---

## 8. Qué se puede decir y qué no

**Se puede decir.**

- Que la comparación con un óptimo exacto está hecha en una fila del contorno real, con 390 muestras de 10 a 200 cajas y el óptimo probado en todas.
- Que hasta 60 cajas la muestra entra entera con los tres métodos, y que en las 175 muestras que no entran el heurístico con mejora queda a 0,72% del óptimo de media (máximo 2,14%) y el base a 4,99% (máximo 13,45%).
- Que ese gap es prudente: el óptimo no pide apoyo ni centro de gravedad, y en 382 de 390 muestras se mostró que se alcanza con apoyo completo.
- Que el gap del heurístico con mejora se explica por las cajas T, y que con las otras cajas llega al máximo que admite el contorno.
- Que en los 19 vuelos, por camiones, el heurístico con mejora y manifiesto usa entre 97,0% y 100,0% del volumen máximo que admite cualquier armado con las cajas a lo largo, y el base entre 95,9% y 98,9%.

**No se puede decir.**

- **Que los heurísticos sean óptimos para un vuelo.** El techo es una cota: dice cuánto como máximo se podría mejorar, no que exista un armado que lo alcance en todos los vuelos.
- **Nada sobre cajas giradas.** La fila y el techo suponen las cajas a lo largo.
- **Nada sobre el centro de gravedad.** Ningún método lo impone; lo trabaja Pedro (`DECISIONES.md` 66).
- **Nada sobre otras medidas de caja.** Son las cinco de la Tabla 4.1, supuestas; en los vuelos, esas medidas con el alto ajustado por `k_vol`. Si las medidas reales no comparten un módulo, la cuenta del techo cambia.
- **Que el 0,72% sea mejor que el 3,9% a 4,5% de Paquay y otros (2018).** Ese gap es el de sus matheurísticas contra el óptimo, en las 16 instancias que su branch and bound resolvió. Es otro problema: varios tipos de contenedor, otras cajas y otras restricciones. Sirve como referencia de método, no como comparación de números.
- **Que la prueba de la fila mida la reconstrucción entre PAG o el manifiesto.** En una fila el heurístico con mejora es la mejor de sus tres reglas de armado (sección 2).
- **Que todo se resolvió con Gurobi** (sección 6.4).

---

## 9. Si es presentable, las decisiones y el material para el manuscrito

### 9.1 La respuesta

**Sí: se puede comparar el heurístico con mejora con una solución óptima, y es presentable en el trabajo final. No se quita** (`DECISIONES.md` 70).

Lo que hay para presentar:

- **Un óptimo probado** en una fila del contorno real, que es la unidad con la que se arma una PAG, en 390 muestras. El heurístico con mejora queda a 0,72% de media y 2,14% como máximo en las 175 muestras que no entran enteras.
- **Un techo** para los vuelos enteros, donde un óptimo no se puede calcular. El heurístico con mejora y manifiesto alcanza entre 97,0% y 100,0% de ese techo por camiones.
- **Tres comprobaciones independientes** del óptimo: un segundo solver (Gurobi, 206 de 206 iguales), un segundo modelo (el modelo por pares, donde cierra) y la cuenta geométrica (120 de 120 muestras de 100 cajas o más).

Por qué se presenta y no se quita:

1. **El D3 la promete y Mauricio preguntó por ella.** La sección 3.6 dice que el heurístico se compara con un óptimo, y el comentario de Mauricio en esa frase es "Where these results come from?". Quitarla es contestar ese comentario borrando la frase.
2. **El resultado es favorable y está explicado.** No es un número suelto: el gap sale de las cajas T, y con las demás cajas el heurístico con mejora llega al máximo que admite el contorno.
3. **Sigue un protocolo publicado.** Paquay, Limbourg, Schyns y Oliveira (2018) arman muestras de 10 a 100 cajas, con 30 instancias por tamaño, y miden el gap contra el óptimo en las instancias que su modelo exacto resuelve. Es lo mismo que se hizo acá.
4. **No agrega escenarios.** Mide los dos heurísticos que ya están, con el contorno y las cajas que ya están. Los reviewers pidieron más solidez en lo que hay, y esto es eso.

Lo que el texto tiene que decir para que sea honesto (va en el borrador de la sección 9.4):

- El óptimo está probado para **una fila** con **información completa**. No es el óptimo de una PAG ni de un vuelo.
- En una fila, el heurístico con mejora es **la mejor de sus tres reglas de armado**. La reconstrucción entre PAG y el manifiesto se evalúan con el techo, no con el óptimo.
- El techo es **una cota**, no un armado.
- El solver que probó el óptimo es **HiGHS**.

### 9.2 Las decisiones

Las tomó Claude el 9-dic a la noche, por delegación de Mariano (`DECISIONES.md` 69). Cualquiera se puede cambiar.

| `DECISIONES.md` | Decisión | Motivo |
|---|---|---|
| 70 | La comparación contra el óptimo se presenta. La prueba principal es la de la fila real. La primera versión (contorno achicado) queda fuera del manuscrito y sigue en la carpeta | Los cuatro motivos de la sección 9.1. La primera versión mide un contorno que no es el del sponsor; mostrar las dos confunde y suma un escenario |
| 71 | El techo por vuelo entra al manuscrito como complemento, presentado como cota y no como óptimo: dos o tres oraciones y una figura en resultados, la tabla por vuelo en un apéndice. También entra al informe para los advisors, como resultado y no como pregunta | Es lo único que dice algo de los vuelos enteros, que son los resultados principales del D4, y responde a la crítica de los reviewers sobre el desempeño general del heurístico. Va corto porque nadie lo pidió |
| 72 | El manuscrito nombra a HiGHS como el solver que probó el óptimo, y a Gurobi como comprobación en las muestras que entran en su licencia de tamaño limitado. Si antes de la entrega hay una licencia académica, se corre todo con Gurobi y se nombra Gurobi | Es lo que se hizo. El óptimo no depende del solver, y en 120 muestras coincide con una cota calculada a mano. Cambia cómo se informa la decisión 8, que decía Gurobi |
| 73 | La sección 3.6 describe lo que se hizo: muestras de 10 a 200 cajas en una fila del contorno. Se mantiene la cita de Paquay y otros (2018) como referencia de método, con su dato ya verificado, aclarando que es otro problema | El rango "10 a 100" era el de ese artículo; acá hasta 60 cajas entra todo y la prueba útil empieza en 70. La cita se verificó el 9-dic (sección 9.5) |
| 74 | No se agrega al heurístico con mejora una regla para las cajas T. Va como explicación del gap y como trabajo futuro | Mariano trabaja hasta el 14-dic y cambiar el heurístico obliga a correr de nuevo todos los resultados. Lo que se puede ganar está acotado por el techo: por camiones el heurístico con mejora y manifiesto está, de media, a 1,0% de él (1,1% con los 19 vuelos, desde el 9-dic). Sigue a la decisión 61 |

### 9.3 Qué va en el manuscrito y dónde

| Dónde | Qué |
|---|---|
| Sección 3.6, primera etapa | El párrafo de método del borrador (9.4, párrafo A). Reemplaza las oraciones que hoy hablan de la muestra de 10 a 100 cajas y de Gurobi |
| Resultados | La tabla del borrador (9.4) con el párrafo B. Para los vuelos, el párrafo C y la figura `figura_techo_vuelos_en.png` |
| Limitaciones o discusión | El párrafo D |
| Apéndice | Tabla R4 (techo por vuelo), Tabla R3 (cajas T), Tabla R5 (modelo por pares) y, si hay lugar, la figura `figura_gap_fila_en.png` |
| No va | La primera versión (contorno achicado) |

### 9.4 Borrador en inglés

Es material para que Mariano lo reescriba con sus palabras (`DECISIONES.md` 4 y 5); no es texto final. Todos los números salen de `resumen_gap_real.json` y `cota_vuelos.json`.

**A. Method (Section 3.6, first stage).**

> The first stage compares the two heuristics with a proven optimum. Exact models of this problem do not scale: Paquay et al. (2018) report that branch and bound on their formulation left every instance of 30 boxes or more unsolved, and in our runs the pairwise formulation proved the optimum for samples of 10 boxes and for none of the samples of 15, 20 and 25 boxes within 60 seconds. A contour holds about 200 boxes. The comparison therefore uses one row of the contour: a slice one box length (100 cm) long with the full width, height and stepped profile of the contour. Every box type is 100 cm long and the usable base is 303 cm long, so a contour is built as three such rows. Following the protocol of Paquay et al. (2018), 30 samples were drawn for each sample size, here from 10 to 200 boxes, with the box types and shares of Table 4.1. For each sample, the base heuristic and the heuristic with improvement load the row with every box known in advance, and an exact model finds the largest volume that fits. The exact model is a position formulation on normal patterns (Herz, 1972; Christofides & Whitlock, 1977; Beasley, 1985): one binary variable per box type and corner position, and at most one box over each grid point. It asks for no support and no center of gravity limit, so its optimum is an upper bound for any heuristic that respects them, and the reported gap can only overstate the true gap. The model was solved to proven optimality with HiGHS, and the optimum was reproduced with Gurobi (Gurobi Optimization, 2024) on the samples that fit its size-limited license. The gap is the optimum minus the volume loaded by the heuristic, divided by the optimum.

**B. Results on one row.**

> With up to 60 boxes the whole sample fits in the row, and the optimum and both heuristics load every box (180 samples). In the 175 samples that the optimum cannot load in full, the heuristic with improvement is on average 0.72% below the optimum (maximum 2.14%) and the base heuristic 4.99% (maximum 13.45%). The heuristic with improvement never loads less than the base heuristic. The optimum itself fills between 94.4% and 96.9% of the row. Every box type except T has a width that is a multiple of 12.5 cm, and with those widths at most 200 of the 210 cm of the widest band can be covered, which caps the row at 4,226.25 liters (94.4% of its volume). In the 120 samples of 100 boxes or more, the heuristic with improvement always loads at least that volume, and the optimum loads 8.4 liters more for every T box in the sample: a T box is 33 cm wide and covers part of the 10 cm left over. The remaining gap of the heuristic with improvement is the part of the T boxes it does not use.

Table. Gap to the optimum on one row of the contour, by sample size (30 samples per size).

| Boxes in the sample | Samples | Samples loaded in full: optimum / base heuristic / heuristic with improvement | Base heuristic, gap to the optimum: mean (maximum) | Heuristic with improvement, gap to the optimum: mean (maximum) |
|---|---|---|---|---|
| 10 to 60 | 180 | 180 / 180 / 180 | 0.00% (0.00%) | 0.00% (0.00%) |
| 70 | 30 | 29 / 15 / 29 | 1.56% (6.80%) | 0.00% (0.00%) |
| 80 | 30 | 6 / 3 / 6 | 5.92% (12.23%) | 0.17% (1.18%) |
| 90 | 30 | 0 / 0 / 0 | 5.34% (12.05%) | 0.34% (0.98%) |
| 100 | 30 | 0 / 0 / 0 | 6.04% (13.45%) | 0.64% (1.37%) |
| 125 | 30 | 0 / 0 / 0 | 5.75% (12.57%) | 1.04% (2.14%) |
| 150 | 30 | 0 / 0 / 0 | 4.46% (12.40%) | 0.95% (2.05%) |
| 200 | 30 | 0 / 0 / 0 | 2.42% (6.95%) | 1.04% (1.97%) |
| Samples the optimum cannot load in full | 175 | 0 / 0 / 0 | 4.99% (13.45%) | 0.72% (2.14%) |

**C. Ceiling for a whole flight.**

> The same count gives a ceiling for a whole flight: a volume that no arrangement with the boxes placed lengthwise can exceed, computed from the box dimensions and the number of T boxes of each flight. Across the 19 flights the ceiling is between 91.3% and 95.6% of the volume of the 22 positions. With the load arriving by trucks, the heuristic with improvement and manifest reaches between 97.0% and 100.0% of the ceiling (mean 98.9%), and the base heuristic between 95.9% and 98.9% (mean 97.5%). The ceiling is a bound, not a plan: it says how much could be gained at most.

**D. Limits.**

> These results are preliminary. The optimum is proven for one row, with every box known in advance, boxes placed lengthwise and the assumed box dimensions of Table 4.1; it is not the optimum of a contour or of a flight. In one row the improvement phase comes down to choosing the best of its three building rules; rebuilding across contours and the use of the manifest are assessed only against the flight ceiling. Neither the optimum nor the ceiling includes support, weight or the center of gravity.

### 9.5 Referencias

- **Paquay, C., Limbourg, S., Schyns, M. y Oliveira, J. F. (2018).** "MIP-based constructive heuristics for the three-dimensional Bin Packing Problem with transportation constraints", International Journal of Production Research 56(4), 1581–1592. **Verificada el 9-dic** contra la versión de autor (https://orbi.uliege.be/bitstream/2268/213279/1/mipbasedheuristics.pdf): arma muestras "ranging from 10 to 100 boxes" con 30 instancias por tamaño; en las 16 instancias que su branch and bound resolvió, el gap medio es 4,5% con Insert-and-Fix y 3,9% con las dos variantes de Fractional Relax-and-Fix (sección 4.2.1); el solver es CPLEX 12.6. La frase del D3 ("a gap ranging from 3.9% to 4.5%") es correcta. La lectura del PDF fue automática: confirmar sección y tabla al citar.
- **"Paquay (2017)".** El D3 la cita para el rango de 10 a 100 cajas. Ese rango está en el artículo de 2018, así que se puede citar el artículo. La tesis no se leyó.
- **Patrones normales:** Herz (1972), "Recursive computational procedure for two-dimensional stock cutting", IBM Journal of Research and Development 16(5), 462–469, y Christofides y Whitlock (1977), "An algorithm for two-dimensional cutting problems", Operations Research 25(1), 30–44. **Modelo de posiciones:** Beasley (1985), "An exact two-dimensional non-guillotine cutting tree search procedure", Operations Research 33(1), 49–64. Los datos de las tres (autores, año, revista, páginas) se confirmaron por búsqueda web el 9-dic; los artículos no se leyeron. Que el modelo de posiciones está en Beasley (1985) es de memoria de Claude: confirmarlo contra el artículo antes de citarlo.
- **HiGHS.** Falta la referencia. De memoria de Claude es Huangfu y Hall (2018), "Parallelizing the dual revised simplex method", Mathematical Programming Computation 10(1), 119–142: **sin verificar**, confirmarla antes de citarla.

### 9.6 Lo que queda por hacer

1. **Mariano:** escribir con sus palabras la sección 3.6 y los párrafos de resultados y límites (`DECISIONES.md` 5).
2. **Informe para los advisors:** hoy plantea la comparación como pregunta. Por la decisión 71 pasa a ser un resultado. El informe no se tocó en esta sesión.
3. **Referencias:** confirmar Beasley (1985) y la de HiGHS.
4. **Opcional:** si aparece una licencia académica de Gurobi, correr `gap_real.py run --gurobi all` (sección 6.4).

---

## 10. Cómo reproducir y archivos

Desde `uld_planner/`, con PuLP 2.9:

```
PYTHONPATH=src python research/gap/gap_real.py run                 # 390 muestras en la fila real; HiGHS, y Gurobi donde alcanza la licencia limitada
PYTHONPATH=src python research/gap/gap_real.py run --gurobi all    # todo con Gurobi (pide licencia completa)
PYTHONPATH=src python research/gap/gap_flights.py bound            # techo de los 19 vuelos, y de F20 aparte
PYTHONPATH=src python research/gap/gap_flights.py check            # el techo de una fila contra el modelo exacto
PYTHONPATH=src python research/gap/gap_flights.py rows             # las cajas de los dos heurísticos quedan a lo largo
PYTHONPATH=src python research/gap/gap_bigm.py run                 # hasta dónde llega el modelo por pares
PYTHONPATH=src python research/gap/gap_rules.py                    # en una fila, el heurístico con mejora es la mejor de sus tres reglas
PYTHONPATH=src python research/gap/gap_real_report.py              # tablas R1 a R5 y las dos figuras
PYTHONPATH=src python -m pytest tests/test_gap_real.py tests/test_gap.py
```

| Qué | Archivo |
|---|---|
| Prueba en la fila real | `research/gap/gap_real.py`; resultados en `resultados_gap_real.jsonl` |
| Techo por vuelo | `research/gap/gap_flights.py`; resultados en `cota_vuelos.json`, `cota_vuelos_check.json` y `cota_vuelos_filas.json` |
| Modelo por pares contra modelo de posiciones | `research/gap/gap_bigm.py`; resultados en `resultados_gap_bigm.jsonl` |
| Qué parte del heurístico con mejora se prueba en una fila | `research/gap/gap_rules.py`; resultado en `reglas_en_una_fila.json` |
| Tablas, números y figuras | `research/gap/gap_real_report.py`; `tablas_gap_real_es.md`, `resumen_gap_real.json`, `figura_gap_fila_es.png` y `_en.png`, `figura_techo_vuelos_es.png` y `_en.png` |
| Tests | `tests/test_gap_real.py` (cuatro tests) |
| Primera versión (sin cambios) | `research/gap/gap.py`, `gap_report.py`, `resultados_gap.jsonl`, `tablas_gap_es.md`, `resumen_gap.json`, `tests/test_gap.py` |

El techo por vuelo lee las corridas guardadas (`research/batches/resumen_final_20.json`, que separa los 19 vuelos de la comparación y F20) y las medidas de `research/blueberries/demanda_20_vuelos.csv`. Nada de esto modifica `columns.py`, `rebuild.py` ni `exact/mip_packing.py`.
