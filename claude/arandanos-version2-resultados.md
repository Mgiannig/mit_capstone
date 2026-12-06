# Arándanos con el heurístico con mejora: los escenarios del D3 con información completa

Corrido el 1-dic-2026. Original: `claude/arandanos-version2-resultados.md` en la carpeta del proyecto. Copia: doc `claude/arandanos-version2-resultados.md` del Project.

**Qué es.** Los escenarios de arándanos de la sección 5.4 del D3, corridos de nuevo con el heurístico con mejora e información completa, al lado del heurístico base (el del D3). Lo pidió Mariano el 1-dic (`DECISIONES.md` 35). El caso principal son las PAG combinadas, con los arándanos en el centro de la PAG, que es el modo que se va a usar (`DECISIONES.md` 36).

**De dónde sale cada número.** De `uld_planner/research/blueberries/resultados.json`, que escribe `run.py`. Las tablas las arma `report.py` (quedan en `tablas_es.md`) y los números del texto están en `resumen.json`. Cómo repetirlo: sección 9. Son resultados preliminares sobre las cajas supuestas del set de prueba; no son ahorros.

**Vocabulario.** FE = full box equivalents. CHW = chargeable weight. Payload = peso bruto que puede llevar el avión. "PAG combinada" es el modo "mixed" del D3 y "NUC" del set de prueba. "PAG exclusiva" es el modo "exclusive" del D3 y "SEG" del set de prueba.

**Nombres (6-dic-2026).** "Heurístico base" es el heurístico del D3 y "heurístico con mejora" es el que le suma la fase de mejora (destruir y reconstruir). Hasta el 6-dic se llamaban "versión 0" y "versión 2" (`DECISIONES.md` 52); el código y los nombres de archivos conservan `v0` y `v2`.

## 0. Resumen

1. **Qué se corrió.** Nueve escenarios: flor sola, y arándano al 5, 10, 20 y 30% del CHW del avión, en PAG combinadas y en PAG exclusivas. Cada uno con el heurístico base y con el heurístico con mejora, y con tres payloads: 52.480 kg (el del D3), 53.000 kg y sin tope de peso. Son 54 corridas, más una corrida de control de 20 con otros dos payloads. Los escenarios no se tocaron: solo cambia el heurístico.
2. **El modo combinado del código es el que describió Mariano.** Hasta dos pallets de arándano en el centro de la PAG, a 25 cm o más de los bordes de la base, con flor alrededor y nada encima de los pallets (1.2).
3. **Antes de comparar, el heurístico base reproduce el D3:** 243 campos comparados contra los archivos de salida del D3, 0 diferencias (sección 2).
4. **Resultado principal: con PAG combinadas, el heurístico con mejora carga la misma flor que el heurístico base.** Con el payload del D3 la diferencia es de 0,1 FE o menos en cada escenario (tabla 1). Con 53.000 kg pasa lo mismo (tabla 2).
5. **El motivo es el peso.** En estos escenarios, con PAG combinadas, lo que frena la carga es el payload y no el espacio: el avión llega al tope de peso con los dos heurísticos. El heurístico con mejora acomoda mejor las cajas, pero no quedan kilos para usar (sección 4).
6. **Lo que sí cambia es el balance.** Con el payload del D3, el heurístico base deja una PAG fuera de la tolerancia de centro de gravedad en flor sola y en 5, 10 y 20%. El heurístico con mejora no deja ninguna (tabla 1). Con 53.000 kg pasa lo mismo (tabla 2). No es una garantía: en la corrida de control hay dos casos en los que queda una PAG fuera con los dos heurísticos (tabla 5).
7. **Si el peso no frenara,** el heurístico con mejora cargaría entre 12,7 y 17,4 FE más que el heurístico base con arándanos (entre 0,72% y 0,93% más) y 18,8 FE más con flor sola (tabla 4). Es un diagnóstico, no un plan: esos planes pesan más que el payload del D3.
8. **Qué payload se tome decide si el heurístico con mejora suma flor.** Con las cifras de payload más altas que hoy conviven, en varios escenarios deja de frenar el peso y aparece esa diferencia (tabla 5).
9. **Con PAG exclusivas frena el espacio,** y ahí el heurístico con mejora carga 14,4 FE más al 5% y 12,2 FE más al 10% (tabla 6). No es el modo que se va a usar.
10. **Lo que estos escenarios no contestan** es qué pasa en un vuelo real. En los vuelos reales de la calibración del D3 frenaba el espacio, no el peso. Con arándanos, cuál de los dos frena depende del peso real de la carga y del payload que se tome, que sigue sin definirse (secciones 7 y 8).

## 1. Qué se corrió

### 1.1 Escenarios

Son los de la sección 5.4 del D3. Los de 10, 20 y 30% se leen del set de prueba del equipo (`data_sets/sets_prueba_heuristico_v1.xlsx`). El de 5% no está en el set: se deriva con las fórmulas del propio set, igual que en el D3 (`uld_planner/scripts/d3_scenario_5pct.py`).

| Arándano (% del CHW del avión) | Pallets completos | Pallet parcial | Pallets en total | Cajas de flor ofrecidas, PAG combinadas | Cajas de flor ofrecidas, PAG exclusivas |
|---|---|---|---|---|---|
| 5% | 7 | 1, de 39,8 cm de alto y 101 kg | 8 | 5.251 | 4.669 |
| 10% | 14 | 1, de 57 cm de alto y 155 kg | 15 | 4.826 | 3.630 |
| 20% | 28 | 1, de 100 cm de alto y 290 kg | 29 | 3.978 | 1.817 |
| 30% | 42 | 1, de 143 cm de alto y 425 kg | 43 | 3.128 | 0 |

En el escenario de flor sola se ofrecen 5.706 cajas.

- **Pallet completo de arándano.** Base de 120 × 103 cm, 151,6 cm de alto, 452 kg. Es una unidad rígida: va al piso y no lleva nada encima.
- **Arándano.** Es obligatorio: se carga todo, antes que la flor.
- **Flor.** Es opcional. El set ofrece más cajas de las que entran (el volumen utilizable más 5%, repartido según la mezcla de tipos) y el heurístico carga las que puede. Las medidas y los pesos son los supuestos del set: full 100 × 50 × 21 cm y 14,352 kg; half 100 × 25 × 21 cm y 7,176 kg; third 100 × 33 × 10,5 cm y 4,783 kg; quarter 100 × 25 × 10,5 cm y 3,588 kg; eighth 100 × 12,5 × 10,5 cm y 1,794 kg.
- **Avión.** Las 22 posiciones PAG de la cubierta principal. El resto del avión no tiene geometría en el set: se toma lleno de flor a su meta de CHW, lo que pesa 15.585,6 kg. Con el payload de 52.480 kg quedan 36.894,4 kg para la cubierta principal; con 53.000 kg quedan 37.414,4 kg.

### 1.2 PAG combinadas

Es el modo que el D3 llama "mixed". En el código lo arma `_build_core` (`columns.py`), con los parámetros del set de prueba:

- Hasta dos pallets por PAG, uno a continuación del otro a lo largo.
- El bloque de pallets va centrado en la base.
- Queda a 25 cm o más de los bordes de la base. Con dos pallets completos la distancia menor es de 31,5 cm.
- La flor se carga en el piso que queda alrededor: un pasillo a cada costado, un espacio adelante y otro atrás.
- Nada va encima de los pallets.

Cada una de estas condiciones se comprobó en las 24 corridas con PAG combinadas (sección 2).

### 1.3 Payload

- **52.480 kg.** Es el del set de prueba y el del D3.
- **53.000 kg.** Ya se había corrido para el D3 con el heurístico base. Es una de las tres cifras de payload que hoy conviven (`PENDIENTES.md`, sección 1, punto 1).
- **Sin tope de peso.** No es un plan de carga. Sirve para ver qué entra por espacio y saber si lo que frena a cada heurístico es el peso o el espacio.
- **53.977 kg y 54.884 kg, solo en la corrida de control.** Son la cifra más baja y la más alta de las de Boeing que figuran en `PENDIENTES.md`. Se corrieron solo para flor sola y PAG combinadas, para comprobar la lectura de la sección 4.

### 1.4 Heurísticos

- **Heurístico base:** `columns.build`, el heurístico del D3.
- **Heurístico con mejora:** `rebuild.build_v2`, con información completa: toda la carga en un solo bache. Usa las tres reglas y los dos vecindarios descritos en `claude/heuristicos-pseudocodigos.md`, sección 3. Con información completa no queda nada por llegar, así que no hay un final que proyectar: cada reconstrucción se juzga por el plan tal como queda.
- **Con arándanos,** el heurístico con mejora coloca los pallets igual que el heurístico base y no los mueve. La fase de mejora solo rearma la flor.

## 2. Verificación

Antes de comparar:

- **El heurístico base reproduce el D3.** Con el payload del set da la tabla de la sección 5.4 del D3 en sus ocho escenarios (pallets, PAG con arándanos, FE de flor y factor que limita) y los cinco porcentajes de la meta que el D3 cita junto a su Figura 5.1.
- **Contra los archivos de salida del D3** (`uld_planner/outputs/scenarios/summary_size.json` y `uld_planner/outputs/d3_calibration/scenario_5pct.json`, traídos de la compu de Mariano): 243 campos en los 9 escenarios, 0 diferencias.

En cada corrida (`run.py` corta si alguna falla, y `report.py` las vuelve a leer):

- El heurístico con mejora sin su fase de mejora arma el plan del heurístico base, caja por caja.
- El heurístico con mejora carga los mismos pallets que el heurístico base y los deja en el mismo lugar.
- El heurístico con mejora no carga menos FE de flor que el heurístico base.
- Todos los pallets de arándano quedan cargados.
- Ninguna caja de flor queda apoyada sobre un pallet ni encima de él.
- El peso bruto del avión no pasa el payload (en las corridas con payload).
- Lo único que marca el validador es la tolerancia de centro de gravedad. No hay cajas fuera del contorno, superpuestas ni sin apoyo.
- En PAG combinadas: dos pallets como máximo por PAG, a 31,5 cm o más de los bordes, con el bloque centrado.
- En la corrida de control: cuando el plan armado sin tope de peso pesa menos que el payload, el plan con ese payload es el mismo y frena el espacio; cuando pesa más, frena el peso.

Hay tres tests nuevos en `uld_planner/tests/test_blueberries.py`. La suite completa, en la copia del paquete de la sesión donde se corrió: 109 aprobados y 3 salteados (los tres piden los Excel del sponsor, que no estaban en esa copia). En la compu de Mariano no se corrieron.

## 3. Resultados con PAG combinadas

**Tabla 1. PAG combinadas, payload del D3 (52.480 kg).** La meta CHW de la cubierta principal es 45.804 kg.

| Arándano (% del CHW del avión) | Pallets de arándano | PAG con arándanos | FE de flor, heurístico base | FE de flor, heurístico con mejora | Carga de cubierta principal, % de la meta CHW, heurístico base | Ídem, heurístico con mejora | PAG fuera de la tolerancia de centro de gravedad, heurístico base | Ídem, heurístico con mejora | Qué frena la carga |
|---|---|---|---|---|---|---|---|---|---|
| 0% (solo flor) | 0 | 0 | 2.570,6 | 2.570,6 | 98,2% | 98,2% | 1 | 0 | peso |
| 5% | 8 | 4 | 2.343,1 | 2.343,2 | 96,6% | 96,6% | 1 | 0 | peso |
| 10% | 15 | 8 | 2.118,9 | 2.119,0 | 95,1% | 95,1% | 1 | 0 | peso |
| 20% | 29 | 15 | 1.668,6 | 1.668,7 | 92,0% | 92,0% | 1 | 0 | peso |
| 30% | 43 | 22 | 1.218,2 | 1.218,3 | 88,9% | 88,9% | 0 | 0 | peso |

Cómo leerla:

- **Flor cargada.** El heurístico con mejora carga 0,1 FE más que el heurístico base en cada escenario con arándanos, y exactamente los mismos FE con flor sola. En cajas son entre 7 y 23 más con arándanos (5 más con flor sola): para aprovechar los últimos kilos, el heurístico con mejora carga más cajas quarter y menos cajas half o third. En FE es casi lo mismo.
- **Porcentaje de la meta.** Igual en los dos heurísticos, y son los números del D3: de 96,6% al 5% a 88,9% al 30%.
- **PAG con arándanos.** Las mismas en los dos heurísticos, porque los pallets no se mueven: 4, 8, 15 y 22.
- **Flor alrededor de los pallets.** En las PAG que llevan pallets el heurístico con mejora pone más cajas de flor: 296 contra 284 al 5%, 628 contra 610 al 10%, 1.152 contra 1.107 al 20% y 1.758 contra 1.746 al 30%. No se traduce en más carga total porque el peso se acaba antes.
- **Centro de gravedad.** La tolerancia es 10% del largo y del ancho de la base. Con el heurístico base queda fuera la PAG 22, la última, en flor sola y en 5, 10 y 20%. Con el heurístico con mejora no queda ninguna. El mayor desvío del plan baja de entre 10,8% y 13,0% a entre 8,4% y 9,5%. Al 30% los dos heurísticos quedan dentro de la tolerancia; ahí el mayor desvío sube de 6,3% a 8,2%.
- **Qué frena la carga.** El peso, en todos los casos (sección 4).

**Tabla 2. PAG combinadas, payload de 53.000 kg.**

| Arándano (% del CHW del avión) | Pallets de arándano | PAG con arándanos | FE de flor, heurístico base | FE de flor, heurístico con mejora | Carga de cubierta principal, % de la meta CHW, heurístico base | Ídem, heurístico con mejora | PAG fuera de la tolerancia de centro de gravedad, heurístico base | Ídem, heurístico con mejora | Qué frena la carga |
|---|---|---|---|---|---|---|---|---|---|
| 0% (solo flor) | 0 | 0 | 2.606,9 | 2.606,9 | 99,6% | 99,6% | 1 | 0 | peso |
| 5% | 8 | 4 | 2.379,4 | 2.379,4 | 98,0% | 98,0% | 1 | 0 | peso |
| 10% | 15 | 8 | 2.155,2 | 2.155,2 | 96,5% | 96,5% | 1 | 0 | peso |
| 20% | 29 | 15 | 1.704,9 | 1.704,9 | 93,4% | 93,4% | 1 | 0 | peso |
| 30% | 43 | 22 | 1.254,5 | 1.254,6 | 90,3% | 90,3% | 1 | 0 | peso |

Con 520 kg más de payload entra más flor en los dos heurísticos, pero la comparación no cambia: la diferencia entre heurísticos es de 0,1 FE o menos y sigue frenando el peso. Con el heurístico base queda una PAG fuera de la tolerancia en los cinco escenarios (la 22, y la 21 al 30%). Con el heurístico con mejora, ninguna.

**Tabla 3. PAG combinadas, payload del D3: la última PAG en uso.**

| Arándano (% del CHW del avión) | PAG en uso | Última PAG en uso | Cajas en la última PAG, heurístico base | Carga de la última PAG (m³), heurístico base | Cajas en la última PAG, heurístico con mejora | Carga de la última PAG (m³), heurístico con mejora | Carga mediana de una PAG (m³), heurístico base |
|---|---|---|---|---|---|---|---|
| 0% (solo flor) | 22 | PAG22 | 161 | 4,72 | 137 | 3,85 | 12,60 |
| 5% | 22 | PAG22 | 169 | 5,64 | 137 | 4,53 | 12,60 |
| 10% | 22 | PAG22 | 140 | 5,22 | 120 | 4,52 | 12,60 |
| 20% | 22 | PAG22 | 25 | 1,27 | 3 | 0,10 | 10,15 |
| 30% | 22 | PAG22 | 1 | 1,77 | 1 | 1,77 | 10,15 |

Los dos heurísticos usan las 22 PAG. Como el peso se acaba antes que el espacio, la última PAG queda a medio llenar: al 20% lleva 25 cajas con el heurístico base y 3 con el heurístico con mejora. Al 30% lleva solo el pallet parcial de arándano, en los dos.

Una PAG con 3 cajas no es práctica. El heurístico con mejora no tiene una regla que evite abrir una PAG para pocas cajas: su criterio prefiere cargar más producto antes que usar menos PAG (`claude/heuristicos-pseudocodigos.md`, función BETTER). El orden de ese criterio está pendiente de los advisors (`PENDIENTES.md`, sección 4, punto 6).

## 4. Por qué el heurístico con mejora no suma flor: el peso

Con el payload del D3, al heurístico base le quedan sin usar entre 0,7 y 1,6 kg en los escenarios con arándanos, y al heurístico con mejora entre 0,1 y 0,3 kg. La caja de flor más liviana pesa 1,794 kg: no entra ni una más. Y flor para cargar quedaba: entre 1.382 y 1.639 cajas ofrecidas sin cargar con el heurístico base. El D3 ya decía que en las PAG combinadas el factor que limita es el peso.

El heurístico con mejora usa mejor el espacio. Si lo que se acaba es el peso, no tiene de dónde sacar más carga.

Para ver cuánto lugar libera, se corrió lo mismo sin tope de peso:

**Tabla 4. PAG combinadas, sin tope de peso (diagnóstico, no es un plan de carga).**

| Arándano (% del CHW del avión) | FE de flor, heurístico base | FE de flor, heurístico con mejora | Diferencia (FE) | Diferencia (%) | Volumen usado, heurístico base | Volumen usado, heurístico con mejora | Peso bruto del avión (kg), heurístico base | Ídem, heurístico con mejora | Flor ofrecida que quedó sin cargar con el heurístico con mejora (cajas por tipo) |
|---|---|---|---|---|---|---|---|---|---|
| 0% (solo flor) | 2.645,9 | 2.664,7 | 18,8 | 0,71% | 93,1% | 93,7% | 53.558 | 53.829 | Q 1.280, O 13 |
| 5% | 2.409,5 | 2.426,9 | 17,4 | 0,72% | 89,3% | 89,9% | 53.431 | 53.680 | Q 1.280, O 11 |
| 10% | 2.186,7 | 2.203,1 | 16,4 | 0,75% | 86,0% | 86,5% | 53.452 | 53.687 | Q 1.286, O 11 |
| 20% | 1.777,3 | 1.791,6 | 14,3 | 0,80% | 80,5% | 81,0% | 54.039 | 54.244 | Q 1.154, T 4, O 5 |
| 30% | 1.363,9 | 1.376,6 | 12,7 | 0,93% | 75,0% | 75,4% | 54.569 | 54.751 | Q 906, T 95, O 21 |

Cómo leerla:

- **Por espacio, el heurístico con mejora cargaría más:** entre 12,7 y 17,4 FE más con arándanos y 18,8 FE más con flor sola. Es entre 0,71% y 0,93% más flor.
- **Esos planes no vuelan con el payload del D3.** Con arándanos pesan entre 53.431 y 54.569 kg con el heurístico base y entre 53.680 y 54.751 kg con el heurístico con mejora. Es entre 951 y 2.271 kg por encima de 52.480 kg.
- **La flor que queda es chica.** En estas corridas los dos heurísticos cargan todas las cajas full y half que ofrece el set. Lo que queda sin cargar son cajas quarter, third y eighth, así que la diferencia entre heurísticos está hecha de cajas chicas. Con otra mezcla de flor ofrecida el número sería otro.

**Qué payload se tome decide si el heurístico con mejora suma flor.** Si el payload es mayor que el peso del plan armado sin tope, el peso deja de frenar y el plan es el de la tabla 4. Para comprobarlo se corrieron, como control, la cifra más baja y la más alta de las de Boeing que figuran en `PENDIENTES.md` (sección 1, punto 1):

**Tabla 5. PAG combinadas, corrida de control con otros dos payloads.**

| Payload (kg) | Arándano (% del CHW del avión) | FE de flor, heurístico base | FE de flor, heurístico con mejora | Diferencia (FE) | Qué frena la carga | PAG fuera de la tolerancia de centro de gravedad, heurístico base | Ídem, heurístico con mejora |
|---|---|---|---|---|---|---|---|
| 53.977 | 0% (solo flor) | 2.645,9 | 2.664,7 | 18,8 | espacio | 0 | 0 |
| 53.977 | 5% | 2.409,5 | 2.426,9 | 17,4 | espacio | 0 | 0 |
| 53.977 | 10% | 2.186,7 | 2.203,1 | 16,4 | espacio | 0 | 0 |
| 53.977 | 20% | 1.772,9 | 1.773,0 | 0,1 | peso | 1 | 1 |
| 53.977 | 30% | 1.322,6 | 1.322,6 | 0,0 | peso | 1 | 1 |
| 54.884 | 0% (solo flor) | 2.645,9 | 2.664,7 | 18,8 | espacio | 0 | 0 |
| 54.884 | 5% | 2.409,5 | 2.426,9 | 17,4 | espacio | 0 | 0 |
| 54.884 | 10% | 2.186,7 | 2.203,1 | 16,4 | espacio | 0 | 0 |
| 54.884 | 20% | 1.777,3 | 1.791,6 | 14,3 | espacio | 0 | 0 |
| 54.884 | 30% | 1.363,9 | 1.376,6 | 12,7 | espacio | 0 | 0 |

Cómo leerla:

- **Con 54.884 kg frena el espacio en los cinco escenarios.** Ningún plan de la tabla 4 llega a ese peso, así que los planes son los mismos y el heurístico con mejora carga entre 12,7 y 18,8 FE más.
- **Con 53.977 kg depende del escenario.** En flor sola, 5% y 10% frena el espacio y aparece la misma diferencia. En 20% y 30% frena el peso y la diferencia vuelve a ser de 0,1 FE o menos.
- **Con 52.480 kg y con 53.000 kg** frena el peso en los cinco (tablas 1 y 2).
- **Centro de gravedad.** Con 53.977 kg, al 20% y al 30% queda la PAG 22 fuera de la tolerancia con los dos heurísticos. El heurístico con mejora reduce esos casos en las tablas 1 y 2, pero no los evita siempre.

## 5. PAG exclusivas

No es el modo que se va a usar. Queda como referencia porque el D3 lo reporta.

**Tabla 6. PAG exclusivas, payload del D3 (52.480 kg).**

| Arándano (% del CHW del avión) | Pallets de arándano | PAG con arándanos | FE de flor, heurístico base | FE de flor, heurístico con mejora | Carga de cubierta principal, % de la meta CHW, heurístico base | Ídem, heurístico con mejora | PAG fuera de la tolerancia de centro de gravedad, heurístico base | Ídem, heurístico con mejora | Qué frena la carga |
|---|---|---|---|---|---|---|---|---|---|
| 0% (solo flor) | 0 | 0 | 2.570,6 | 2.570,6 | 98,2% | 98,2% | 1 | 0 | peso |
| 5% | 8 | 4 | 2.165,6 | 2.180,0 | 89,8% | 90,4% | 1 | 1 | espacio |
| 10% | 15 | 7 | 1.805,2 | 1.817,4 | 83,1% | 83,6% | 1 | 1 | espacio |
| 20% | 29 | 14 | 951,0 | 951,0 | 64,6% | 64,6% | 2 | 2 | se acabó la flor ofrecida |
| 30% | 43 | 22 | 0,0 | 0,0 | 42,4% | 42,4% | 0 | 0 | el escenario no ofrece flor |

- **Acá frena el espacio.** Las PAG con arándanos no llevan flor, y el payload no se alcanza. Por eso el resultado es el mismo con 53.000 kg y sin tope de peso.
- **El heurístico con mejora carga más flor al 5% y al 10%:** 14,4 y 12,2 FE más. Es flor en las PAG que no llevan arándanos.
- **Al 20% no hay diferencia** porque la flor ofrecida se acaba: los dos heurísticos cargan las 1.817 cajas. El D3 lo aclara en una nota de su tabla. **Al 30%** los pallets ocupan las 22 PAG y el escenario no ofrece flor.
- **Centro de gravedad.** La PAG 1 queda fuera de la tolerancia en 5, 10 y 20% con los dos heurísticos, y al 20% también la 22. El heurístico con mejora no lo corrige porque en la PAG 1 solo hay pallets y los pallets no se mueven.
- **Un detalle del D3.** La nota de la tabla del D3 dice que cada ULD lleva hasta dos pallets de arándano. En PAG exclusivas, la PAG 1 lleva tres en 5, 10 y 20%: dos completos y el parcial. Viene del heurístico base y de las corridas del D3; no cambió ahora. En PAG combinadas son dos como máximo.

## 6. Tiempos

**Tabla 7. Tiempos y fase de mejora, payload del D3.**

| Escenario | Segundos, heurístico base | Segundos, heurístico con mejora | Reconstrucciones probadas | Cambios aceptados | PAG con cada regla al final (r_0 / r_1 / r_2) |
|---|---|---|---|---|---|
| 0% solo flor | 0,1 | 8,1 | 138 | 11 | 16 / 0 / 6 |
| 5% combinadas | 0,1 | 11,6 | 221 | 2 | 0 / 22 / 0 |
| 10% combinadas | 0,1 | 11,0 | 233 | 3 | 13 / 9 / 0 |
| 20% combinadas | 0,0 | 5,4 | 153 | 16 | 6 / 15 / 1 |
| 30% combinadas | 0,0 | 5,7 | 231 | 2 | 5 / 17 / 0 |
| 5% exclusivas | 0,1 | 10,1 | 189 | 18 | 13 / 0 / 9 |
| 10% exclusivas | 0,1 | 13,6 | 280 | 15 | 8 / 0 / 14 |
| 20% exclusivas | 0,1 | 16,3 | 328 | 10 | 0 / 5 / 17 |
| 30% exclusivas | 0,0 | 0,2 | 88 | 0 | 22 / 0 / 0 |

- El heurístico base tarda 0,1 segundos o menos por escenario. Con el payload del D3, el heurístico con mejora tarda entre 5,4 y 16,3 segundos en los escenarios con flor. En el total de las 54 corridas, la que más tardó llevó 20,3 segundos.
- Son tiempos de una sola corrida, en la sesión donde se corrió. Cambian de una corrida a otra y de una máquina a otra.
- Las reglas son las de `claude/heuristicos-pseudocodigos.md`, sección 3: r_0 es la del heurístico base, r_1 arma pilas lado a lado y r_2 además ordena por base. En PAG combinadas la regla que más queda es r_1: 63 de las 88 PAG de los cuatro escenarios.

## 7. Qué no dice este resultado

1. **No es un vuelo real.** Los escenarios usan las cajas supuestas del set de prueba, con 14,35 kg por FE. En los vuelos reales de la calibración del D3 (C1 a C4) lo que frenaba era el espacio: quedaban cajas y payload sin usar (D3, sección 5.2). Si en un vuelo real con arándanos frena el peso o el espacio, estos escenarios no lo contestan.
2. **No es el heurístico con mejora de la entrega final.** Acá corre con información completa. El de la entrega final trabaja por camiones y con el manifiesto (`DECISIONES.md` 32 a 34). No hay ningún dato de cómo llegan los arándanos al aeropuerto.
3. **El payload sigue sin definirse** (`PENDIENTES.md`, sección 1, punto 1), y con PAG combinadas decide el resultado (sección 4, tabla 5).
4. **Solo etapa uno.** No se asignan las PAG a posiciones del avión ni se revisa el balance del avión.
5. **El escenario de 5% es derivado.** No está en el set de prueba: se arma con sus fórmulas, como en el D3.
6. **Una corrida por caso.** Ninguno de los dos heurísticos tiene sorteos: la misma entrada da siempre el mismo plan.
7. **Son resultados preliminares.** Comparan dos heurísticos sobre los mismos escenarios supuestos. No miden ahorros.

## 8. Qué queda por decidir

1. **Si se corren arándanos sobre los vuelos reales de la calibración.** Resuelto el 2-dic: se corrieron, y los resultados están en `claude/arandanos-vuelos-reales.md`. Ahí frena el espacio y entran entre 5 y 16 pallets con toda la flor del vuelo a bordo.
2. **Si se corren por camiones.** Falta saber cómo llegan los arándanos al aeropuerto (`PENDIENTES.md`, sección 3).
3. **Qué payload se usa.** Con PAG combinadas cambia la conclusión (tabla 5).
4. **Qué hacer con una última PAG casi vacía** (tabla 3). Va junto con la pregunta a los advisors sobre el orden del criterio del heurístico con mejora.

## 9. Cómo repetirlo

Desde `uld_planner/`:

```
PYTHONPATH=src python research/blueberries/run.py       # las 54 corridas; unos 5 minutos
PYTHONPATH=src python research/blueberries/run.py --ids E00_FLOR E05_NUC E10_NUC E20_NUC E30_NUC --payloads 53977 54884 --out research/blueberries/resultados_control.json    # la corrida de control; unos 3 minutos
PYTHONPATH=src python research/blueberries/report.py    # chequeos y tablas
PYTHONPATH=src python -m pytest tests/test_blueberries.py
```

| Archivo | Qué tiene |
|---|---|
| `uld_planner/research/blueberries/run.py` | Arma los nueve escenarios y corre los dos heurísticos con los tres payloads |
| `uld_planner/research/blueberries/report.py` | Chequeos contra el D3 y tablas |
| `uld_planner/research/blueberries/resultados.json` | Todos los indicadores de las 54 corridas |
| `uld_planner/research/blueberries/resultados_control.json` | Lo mismo para las 20 corridas de control |
| `uld_planner/research/blueberries/resultados.md` | Las tablas en inglés, con los chequeos |
| `uld_planner/research/blueberries/tablas_es.md` | Las tablas de este documento |
| `uld_planner/research/blueberries/resumen.json` | Los números que cita el texto |
| `uld_planner/tests/test_blueberries.py` | Tres tests: que los escenarios son los nueve del D3, y dos sobre el de 10% con PAG combinadas (con el payload del D3 y sin tope de peso) |

Hace falta el set de prueba en `data_sets/sets_prueba_heuristico_v1.xlsx`. Para la comparación contra los archivos de salida del D3 hacen falta además los dos archivos de `uld_planner/outputs/` de la sección 2; si no están, `report.py` saltea esa comparación y lo dice. Nada de esto modifica `columns.py` ni `rebuild.py`.
