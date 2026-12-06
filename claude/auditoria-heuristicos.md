# Auditoría de los dos heurísticos: heurístico base y heurístico con mejora

**Qué es.** Revisión de los dos heurísticos de la etapa uno, hecha el 6-dic-2026 a pedido de Mariano: el heurístico base (el del D3) y el heurístico con mejora (construir, destruir y reconstruir, por camiones). Responde tres preguntas:

1. ¿El código hace lo que dice la explicación? (secciones 1 y 2)
2. ¿Cómo funciona cada heurístico? (secciones 3 y 4)
3. ¿Cómo explican sus algoritmos los papers de `papers heuristics/`, y qué le falta a nuestra explicación al lado de ellos? (sección 6)

Los hallazgos están juntos en la sección 5 y lo que queda por decidir, en la 7.

**Qué se revisó.** Código: `uld_planner/src/uld_planner/packing/columns.py` (heurístico base) y `rebuild.py` (heurístico con mejora), como están en el commit `74506f7` del 6-dic. Explicación: `claude/heuristicos-pseudocodigos.md` (1-dic) y la sección 3.5 del manuscrito del D3. Papers: los tres PDF de `papers heuristics/`. No se modificó ningún archivo del paquete.

**De dónde salen los números.** "Corridas guardadas" son las de la comparación de la entrega final: `uld_planner/research/batches/resultados_final.json` (C1 a C4) y `resultados_final_20.jsonl` (los otros 16 vuelos). "Corridas de hoy" son las de `uld_planner/research/audit/` (sección 8).

**Una aclaración.** El doc de pseudocódigos lo escribió Claude el 1-dic y esta revisión también es de Claude. No es una auditoría de un tercero. Lo que la hace verificable es que cada chequeo se puede repetir con los scripts de la sección 8.

**Nombres.** "Heurístico base" es el heurístico del D3 y "heurístico con mejora" es el que le suma la fase de mejora (destruir y reconstruir). Hasta el 6-dic se llamaban "versión 0" y "versión 2"; el cambio de nombre se estaba aplicando a los docs del proyecto mientras se hacía esta revisión (`claude/heuristicos-pseudocodigos.md`, nota de nombres del 6-dic). El código, los nombres de archivos y los scripts de esta revisión conservan `v0` y `v2`.

---

## 0. Resumen

**El código hace lo que dice el pseudocódigo.** Tres evidencias:

- **Reimplementación.** Escribí los Algoritmos 1 y 2 de nuevo, solo a partir del pseudocódigo y sin usar código del paquete. En las 32 corridas comparadas sobre C1 a C4 arma el mismo plan que el paquete, caja por caja (sección 2.2).
- **Tests.** Los 121 tests pasan en esta computadora, sin ninguno salteado. Los tres que piden los Excel del sponsor, que en las corridas anteriores se salteaban, acá corrieron (sección 2.1).
- **Corridas guardadas.** En las 1.360 corridas de la entrega final los dos heurísticos cargan todo lo que voló y no hay ninguna violación distinta de la tolerancia de centro de gravedad (sección 2.3).

**Lo que hay que mirar** (detalle en la sección 5):

1. **El centro de gravedad no es una restricción en ninguno de los dos.** Por camiones, el heurístico base termina con al menos una PAG fuera de la tolerancia en 479 de 600 órdenes de llegada, y el heurístico con mejora en 265 de 600. Casi siempre es la última PAG, que queda a medio llenar.
2. **"Heurístico base por camiones" no tiene definición escrita.** El Algoritmo 1 no tiene camiones. Lo que se corre como heurístico base en la comparación final es la fase de construcción del Algoritmo 2.
3. **Todo está probado con cinco tipos de caja de 100 cm de largo.** Varias partes de los dos heurísticos nunca se usan con ese catálogo.
4. **A la explicación le faltan piezas que los papers sí traen:** la lista de restricciones en un solo lugar, los ejes, la tolerancia del centro de gravedad, un ejemplo y una figura del heurístico con mejora, el costo de cómputo, una tabla de parámetros y en qué máquina se midieron los tiempos.
5. **Ocho detalles que el pseudocódigo no dice** y que tuve que resolver para reimplementarlo. Ninguno cambia los resultados informados.

**Lo que no audité:**

- Qué tan lejos del óptimo están los planes. El modelo exacto existe en el paquete y no está reportado.
- Los heurísticos con tamaños reales de caja. Solo hay pruebas exploratorias del 29-nov (`claude/heuristico-v2-diseno.md`, 6.4).
- Los caminos de arándanos (pallets en el centro, PAG exclusivas) con la reimplementación. Los cubren los tests, que pasan.
- El heurístico con mejora sin el manifiesto con la reimplementación. El Algoritmo 2 lo pide como entrada.
- Los otros 16 vuelos con la reimplementación. De esos solo recorrí las corridas guardadas.
- Los papers de VNS y ALNS: los PDF no están en la carpeta, solo el resumen.

---

## 1. Qué se chequeó y cómo

| # | Chequeo | Cómo | Resultado |
|---|---|---|---|
| 1 | El paquete pasa sus tests en esta computadora | `pytest` sobre la carpeta real, con los Excel del sponsor | 121 aprobados, 0 salteados (2.1) |
| 2 | El pseudocódigo alcanza para reproducir el código | Reimplementación desde el pseudocódigo y comparación caja por caja | 32 de 32 corridas iguales (2.2) |
| 3 | Las corridas guardadas no tienen violaciones | Recuento de los archivos de resultados | 0 violaciones distintas del centro de gravedad en 1.360 corridas (2.3) |
| 4 | Las corridas guardadas se pueden repetir | Heurístico base por camiones en C1 a C4, 120 corridas, hoy | Mismo recuento que el archivo guardado (2.3) |
| 5 | Las tablas "pseudocódigo contra código" apuntan a las líneas correctas | Lectura de las 45 filas contra el código actual | Todas correctas (2.4) |
| 6 | El ejemplo del heurístico base del doc da lo que dice | Corrido hoy | Igual (3.5) |
| 7 | Las cinco garantías del heurístico con mejora tienen un test | Lectura de `tests/test_rebuild.py` | Las cinco lo tienen y pasan (4.10) |

---

## 2. Evidencia

### 2.1 Tests

Corridos el 6-dic en el entorno Linux que la app de Claude usa en esta computadora, sobre la carpeta del proyecto (Python 3.10.12). No es el Python de Windows ni el `.venv` del proyecto; las dependencias se instalaron en una carpeta temporal y no se tocó nada del proyecto.

- Resultado: **121 aprobados, ninguno salteado**, en 150 segundos.
- Antes: 118 aprobados y 3 salteados, en una copia del paquete en la sesión de Claude (`ESTADO.md`, sección 3). Los 3 salteados eran los que piden los Excel del sponsor, y acá sí corrieron.

### 2.2 Reimplementación desde el pseudocódigo

`uld_planner/research/audit/indep.py` implementa los Algoritmos 1 y 2 a partir de las secciones 1 a 3 de `claude/heuristicos-pseudocodigos.md`. No importa nada de `uld_planner`. `compare.py` arma cada vuelo con el paquete y con esa implementación, y compara contorno por contorno: mismo tipo de caja, misma posición y misma orientación.

| Caso | Vuelos y órdenes de llegada | Corridas | Iguales caja por caja | Mayor diferencia de posición |
|---|---|---|---|---|
| Algoritmo 1, información completa | C1 a C4 | 4 | 4 | 0,000014 cm |
| Heurístico base por camiones (ver 4.9) | C1 a C4, órdenes 0 a 4 | 20 | 20 | 0,000046 cm |
| Algoritmo 2, información completa (un camión con todo) | C1 a C4 | 4 | 4 | 0,000037 cm |
| Algoritmo 2 por camiones, con el manifiesto | C1 orden 0, C2 orden 1, C3 orden 2, C4 orden 3 | 4 | 4 | 0,000022 cm |

Cada corrida compara todas las cajas del vuelo: 4.255 en C1, 5.363 en C2, 4.285 en C3 y 4.692 en C4. La diferencia de posición que queda viene del centrado: el paquete lo busca en 20 pasos y la reimplementación lo calcula exacto.

En el Algoritmo 2 coincide también la cantidad de reconstrucciones aceptadas: 2, 0, 12 y 9 con información completa, y 9, 14, 12 y 13 por camiones.

Dos cosas que este chequeo confirma, además:

- **Saltear contornos no cambia el resultado.** El código saltea los contornos a los que no llega ninguna caja del camión; el pseudocódigo no. La reimplementación no saltea nada y da el mismo plan.
- **"f vacío" y "último camión" son lo mismo** cuando el manifiesto es exacto. El código recibe el aviso de último camión de quien lo llama; la reimplementación lo deduce del manifiesto.

Dos límites del chequeo:

- Escribí la reimplementación después de leer el código. No es una prueba a ciegas. Lo que sí asegura es que no comparte ninguna línea con el paquete.
- Donde el pseudocódigo no decía algo, tuve que elegir. Son los ocho puntos del hallazgo 5.

### 2.3 Las corridas guardadas

Recuento mío sobre los archivos de resultados de la comparación final. Son los 20 vuelos elegibles, con 30 órdenes de llegada por vuelo.

| Llegada y algoritmo | Corridas | Cargó todo lo que voló | Violaciones distintas del centro de gravedad | Corridas con alguna PAG fuera de la tolerancia | PAG fuera de la tolerancia, sobre PAG usadas |
|---|---|---|---|---|---|
| Información completa, heurístico base | 20 | 20 | 0 | 12 | 12 de 355 |
| Información completa, heurístico con mejora | 20 | 20 | 0 | 6 | 6 de 351 |
| Por camiones, heurístico base | 600 | 600 | 0 | 479 | 488 de 10.788 |
| Por camiones, heurístico con mejora y manifiesto | 600 | 600 | 0 | 265 | 267 de 10.637 |
| Por camiones, heurístico con mejora sin el manifiesto (solo C1 a C4) | 120 | 120 | 0 | 52 | 53 de 2.399 |

- Son 1.360 corridas. En todas, el plan final de cada camión es igual o mejor que el de su fase de construcción (campo `never_worse_per_truck`).
- El recuento coincide con lo que ya decía `claude/comparacion-20-vuelos.md`: 0,81 PAG fuera de la tolerancia por vuelo con el heurístico base y 0,45 con el heurístico con mejora, y una PAG menos en 151 de los 600 órdenes (10.788 contra 10.637).
- Repetí hoy el heurístico base por camiones en C1 a C4 (120 corridas, `cg.py`): 2.430 PAG usadas, 94 fuera de la tolerancia, en 93 corridas. Es lo mismo que tiene el archivo guardado.

### 2.4 Referencias de línea

Leí las dos tablas "pseudocódigo contra código" de `claude/heuristicos-pseudocodigos.md` (2.7 y 3.4, 45 filas en total) contra `columns.py` y `rebuild.py`. Todas apuntan a las líneas correctas. Los dos archivos no cambiaron desde que se escribieron las tablas.

---

## 3. Cómo funciona el heurístico base

### 3.1 En pocas palabras

El heurístico base arma las PAG de a una. En cada PAG levanta pilas de cajas, una al lado de la otra, empezando por las cajas más grandes. Cada caja va al primer lugar donde entra y nunca se mueve después. Cuando en una PAG no entra nada más en el piso, pasa a la siguiente.

Es un heurístico constructivo y goloso, de la familia First Fit Decreasing (así lo identificó Chris, M23). Tiene una diferencia de orden con el FFD que muestra la tesis de Turín: la tesis recorre caja por caja y prueba todos los contenedores; el heurístico base recorre contorno por contorno y prueba todos los tipos de caja. No medí si eso cambia el resultado.

### 3.2 Lo que el heurístico recibe

Esto es lo que el pseudocódigo da por sabido y conviene decir antes.

**Ejes.** Cada contorno tiene una base útil de 303 × 210 cm. En el código, x corre a lo largo (303 cm), y corre a lo ancho (210 cm) y z es la altura. El borde y = 0 es el lado interior de la PAG.

**Forma del contorno.** El contorno es escalonado: cuanto más alta la carga, menos ancho hay.

| La tapa de la caja llega hasta | Ancho disponible, medido desde el lado interior |
|---|---|
| 119 cm | 210 cm |
| 157 cm | 187 cm |
| 210 cm | 150 cm |
| 254 cm | 107 cm |

Una caja está dentro del contorno si su borde exterior no pasa el ancho que corresponde a la altura de su tapa. Que el contorno se angoste solo del lado exterior es interpretación del equipo y está pendiente de confirmar con Claudia (`PENDIENTES.md`, sección 3, punto 5).

**Cajas.** En todas las corridas hay cinco tipos y todos miden 100 cm de largo. Los anchos son 50 cm (full), 25 cm (half y quarter), 33 cm (third) y 12,5 cm (eighth). La altura se ajusta por vuelo en la calibración; en C1 es 22,3 cm para full y half y 11,15 cm para los otros tres.

**Límites de peso.** 6.804 kg por contorno y el payload del vuelo, que en C1 a C4 va de 38.079 a 39.816 kg. La tara de los contornos está en cero.

**Posiciones.** 22 contornos iguales, que se llenan en el orden dado.

### 3.3 Qué restricciones respeta, y cómo

| Restricción | Cómo la trata el heurístico base | Cómo se verifica |
|---|---|---|
| Dentro del contorno escalonado | La prueba antes de colocar cada caja | Validador: 0 violaciones en las corridas guardadas |
| Sin solapamiento | Por construcción: las filas y las pilas no se pisan | Validador: 0 violaciones |
| Apoyo | Más estricta que la regla. Cada caja apoya toda su base en el piso o en una sola caja de abajo. La regla del validador pide 80% | Validador: 0 violaciones |
| Peso por contorno y payload | Los prueba antes de colocar cada caja | Validador: 0 violaciones del peso por contorno |
| Orientación | Las cajas van acostadas y solo giran sobre el eje vertical | Por construcción |
| Peso que una caja acepta encima | La prueba, pero ningún tipo de flor tiene ese dato cargado. Solo lo tiene el pallet de arándano | Hallazgo 7 |
| Centro de gravedad dentro del 10% de la base | **No la impone.** Centra la carga al final y el validador informa | Hallazgo 1 |

El validador (`validate.py`) es un programa aparte que no usa la contabilidad del heurístico.

### 3.4 Paso a paso

1. **Ordenar.** Los tipos de caja se ordenan una sola vez: primero por prioridad de producto y después de mayor a menor volumen. Con las cajas de flor queda full, half, third, quarter, eighth.
2. **Tomar el primer contorno.**
3. **Abrir una pila en el piso.** Se recorre la lista y se toma el primer tipo que tiene cajas y entra en el piso. La pila se abre en la primera fila que tenga lugar; si ninguna tiene, se abre una fila nueva a continuación. Una fila es una franja del piso que cruza el contorno a lo ancho, y su profundidad es la de su primera caja.
4. **Apilar.** Se apilan cajas de ese mismo tipo mientras entren. Cuando no entra otra, o se acabaron, se busca en la lista el primer tipo que entre arriba y se sigue con ese. La pila termina cuando ningún tipo entra arriba.
5. **Repetir 3 y 4** hasta que ningún tipo entre en el piso. Eso pasa por una de cuatro razones: no queda piso, el contorno llegó a su límite de peso, se llegó al payload o no quedan cajas.
6. **Pasar al contorno siguiente** y repetir desde 3. Nunca se vuelve a un contorno anterior. No hace falta: cuando un contorno se cierra, nada de lo que queda entra en él, porque las cajas disponibles solo bajan y el peso solo sube.
7. **Centrar.** La carga de cada contorno se corre en bloque, primero a lo largo y después a lo ancho, para acercar su centro de gravedad al centro de la base. Se corre hasta donde el contorno deja.
8. **Informar** el plan y las cajas que no entraron.

Una caja "entra" cuando pasa tres pruebas: lugar o apoyo, forma y peso. Están en `claude/heuristicos-pseudocodigos.md`, 1.3.

### 3.5 Ejemplo

Un contorno vacío y 23 cajas de la tabla 4.1 del D3: 5 full (100 × 50 × 21 cm), 12 half (100 × 25 × 21 cm) y 6 quarter (100 × 25 × 10,5 cm). Corrido hoy; da lo mismo que el ejemplo del doc de pseudocódigos.

| Pila | Qué queda, de abajo hacia arriba | Altura |
|---|---|---|
| 1 | 5 full y arriba 7 half | 252 cm |
| 2 | 5 half y arriba 6 quarter | 168 cm |

Las 7 half de la pila 1 ocupan 25 de los 50 cm de ancho de las full. Los otros 25 cm quedan vacíos desde los 105 cm hasta arriba. Ese es el lugar que recupera el heurístico con mejora (sección 4.4).

### 3.6 Dónde pierde lugar

Son cuatro mecanismos, que salen de leer el código:

1. **Una pila que se angosta no devuelve el ancho.** Cuando sobre una caja ancha va una más angosta, el resto de esa superficie queda sin usar (ejemplo de 3.5).
2. **La profundidad de una fila la fija su primera caja.** Una caja más corta deja el resto de la profundidad sin usar; una más larga no entra en esa fila. Con el catálogo de las corridas no pesa, porque todas las cajas miden 100 cm: entran tres filas y sobran 3 cm de los 303.
3. **Los contornos se llenan de a uno y el último queda a medio llenar.** Es también el que termina con el centro de gravedad fuera de la tolerancia (hallazgo 1).
4. **El orden de las cajas es uno solo.** No prueba otro orden ni compara planes.

### 3.7 Cuánto cuesta calcularlo

Cuenta mía a partir del código. Cada caja colocada pide, como mucho, una prueba por tipo de caja. Cada pila que se cierra y cada contorno que se cierra piden una prueba por tipo más. Con el catálogo y los contornos fijos, el trabajo crece en proporción a la cantidad de cajas.

Tiempo medido en las 620 corridas guardadas del heurístico base: menos de 0,2 segundos por vuelo.

### 3.8 Qué no hace

- No mejora el plan después de armarlo.
- No dirige el centro de gravedad más allá del centrado.
- No usa el orden físico de armado: el plan dice dónde va cada caja, no cómo llegar hasta ahí.
- El Algoritmo 1 no tiene camiones: recibe todas las cajas juntas (ver 4.9).

---

## 4. Cómo funciona el heurístico con mejora

### 4.1 En pocas palabras

El heurístico con mejora arma cada camión con el heurístico base y después intenta mejorarlo. Para mejorarlo, desarma dentro del cálculo lo que ese camión puso en una PAG y en las que siguen, y lo vuelve a armar con otra regla. Se queda con el cambio solo si el vuelo, proyectado hasta el final, termina mejor. Nunca mueve cajas de camiones anteriores.

### 4.2 Las tres cosas que agrega al heurístico base

1. **Camiones.** Trabaja camión por camión. Lo que armaron los camiones anteriores queda fijo. Las cajas nuevas pueden ir arriba de pilas que dejaron camiones anteriores, en filas con lugar o en filas nuevas.
2. **Reglas.** Una regla dice cómo se arma un contorno. Hay tres (4.4). Cada contorno puede armarse con una regla distinta.
3. **Fase de mejora con un criterio.** Prueba cambios de regla y los compara con BETTER (4.5), que mira el final proyectado del vuelo usando el manifiesto.

### 4.3 Un camión, paso a paso

1. **Llega el camión.** Se sabe qué cajas trae. Del manifiesto se descuenta lo que ya llegó: lo que queda es lo que falta llegar.
2. **Construcción.** Las cajas del camión se arman con la regla del heurístico base, contorno por contorno. En cada contorno se intenta primero seguir las pilas que dejaron los camiones anteriores, y después se abren pilas en el piso como en el heurístico base.
3. **Centrado.** Solo se centran los contornos que no tienen cajas de camiones anteriores y que ya no reciben más de este camión. Con el último camión se centran todos los que no tienen cajas anteriores. Una PAG que se arma entre varios camiones no se centra nunca: sus cajas ya están puestas.
4. **Puntaje.** Sobre el plan del camión se arma, como si llegara todo junto en un último camión, lo que falta llegar. El puntaje sale de ese final proyectado.
5. **Mejora.** Para cada contorno, en orden, y para cada regla distinta de la que tiene, se arma el camión de nuevo con ese cambio. Hay dos maneras de cambiar: solo ese contorno (ONE), o ese contorno y todos los que siguen (TAIL). Si el plan nuevo es mejor, reemplaza al anterior.
6. **Repetir 5.** Primero se recorre todo con ONE. Solo si ONE no aceptó nada se recorre con TAIL. Cada vez que una pasada acepta algo, se vuelve a empezar con ONE.
7. **Parar.** Termina cuando una pasada completa de ONE y de TAIL no acepta nada. El código tiene además un tope de 50 pasadas.
8. **Fijar.** El plan del camión queda fijo y se espera el siguiente. Las cajas del camión que no entraron se informan como no cargadas y no se vuelven a intentar con camiones posteriores.

La proyección del paso 4 solo sirve para comparar. Lo que falta llegar se planifica de nuevo cuando llega de verdad.

### 4.4 Las tres reglas

| Regla | Orden de los tipos | Cómo apila |
|---|---|---|
| r_0 | Volumen, de mayor a menor | Una pila por columna. Es el heurístico base |
| r_1 | El mismo | Pilas lado a lado: una caja más chica que la superficie donde apoya deja libre el resto para otra pila |
| r_2 | Área de la base, de mayor a menor, y después altura | Pilas lado a lado, como r_1 |

```
Una columna vista de frente (ancho ->, altura hacia arriba)
Cajas full de 50 cm de ancho y half de 25 cm

   r_0: una pila por columna        r_1 y r_2: pilas lado a lado

   +----+                           +----+----+
   | H  |   (libre, no se usa)      | H  | H  |
   +----+                           +----+----+
   | H  |                           | H  | H  |
   +----+----+                      +----+----+
   |    F    |                      |    F    |
   +---------+                      +---------+
```

Cuando una caja no cubre toda la superficie donde apoya, lo que queda libre se parte en dos franjas. La franja de al lado de la caja toma toda la profundidad de la superficie. La franja de atrás tiene solo el ancho de la caja. Las cajas que van en una franja apoyan toda su base en la caja de abajo.

Con el catálogo de las corridas la franja de atrás nunca aparece, porque todas las cajas miden 100 cm de largo y cubren la profundidad entera.

### 4.5 Qué quiere decir "mejor"

BETTER compara dos planes del mismo camión con cinco criterios, en este orden. Gana el primero que no empata.

| # | Criterio | Dónde se mira | Mejor es |
|---|---|---|---|
| a | Producto de este camión que quedó cargado | En el plan del camión | Más |
| b | Producto de lo que falta llegar que queda cargado | En el final proyectado | Más |
| c | PAG con el centro de gravedad fuera de la tolerancia | En el final proyectado | Menos |
| d | PAG en uso | En el final proyectado | Menos |
| e | Volumen de carga en la última PAG en uso | En el final proyectado | Menos |

- **Unidades.** La flor se cuenta en full box equivalents: full 1, half 0,5, third 0,3333, quarter 0,25, eighth 0,125. El arándano, en kilos.
- **Tolerancia.** El centro de gravedad de una PAG tiene que quedar a menos del 10% del largo y del ancho de la base, medido desde el centro. Es un supuesto del equipo (`uld_planner/docs/ASSUMPTIONS.md`).
- **Cuando no falta llegar nada** (un solo camión, o el último) no hay proyección: el criterio b no se usa y c, d y e se miran sobre el plan como está.
- El orden de los criterios es propuesta de Claude y está pendiente de los advisors (`PENDIENTES.md`, sección 4, punto 6).

### 4.6 Dos ejemplos

Un contorno y las cajas de la tabla 4.1 del D3, como en 3.5. Corridos hoy con `ejemplo_v2.py`.

**Ejemplo A: la mejora se rechaza.** Las mismas 23 cajas de 3.5.

- La construcción da el plan del heurístico base: dos pilas, con el centro de gravedad en el centro de la base.
- La fase de mejora prueba r_1. Con r_1, las 12 half van todas arriba de las full, en dos pilas lado a lado, con 4 quarter encima de una de ellas, y quedan 2 quarter en el piso.
- Pero con r_1 el centro de gravedad queda a 83,5 cm a lo ancho, contra 105 cm del centro: 10,2% de desvío, fuera de la tolerancia. La carga no se puede correr más hacia afuera, porque las pilas de 252 cm tienen que quedar dentro de los primeros 107 cm.
- BETTER empata en el criterio a (12,5 full box equivalents) y r_1 pierde en el criterio c. Se rechaza. Lo mismo pasa con r_2. El heurístico con mejora devuelve el plan del heurístico base.

**Ejemplo B: la mejora se acepta.** 108 full y 24 half.

- El heurístico base llena el piso con 13 pilas y deja 4 half afuera. Carga 128 cajas: 118 full box equivalents.
- En la tercera fila hay una pila con 6 full y 4 half arriba. Esas 4 half ocupan 25 de los 50 cm de ancho.
- La fase de mejora prueba r_1 en ese contorno. Con r_1, al lado de esas 4 half entra otra pila de 4 half: justo las que habían quedado afuera.
- BETTER gana en el criterio a: 120 contra 118 full box equivalents. Se acepta. Probó 6 reconstrucciones en total y aceptó una.

El ejemplo A muestra para qué está el criterio c. El B muestra de dónde sale la ganancia del heurístico con mejora.

### 4.7 Qué hace en la práctica

De las corridas guardadas de C1 a C4, por camiones y con el manifiesto (120 corridas):

| Reconstrucciones aceptadas | Cantidad | Parte del total |
|---|---|---|
| ONE con r_1 | 1.367 | 82,4% |
| ONE con r_2 | 237 | 14,3% |
| TAIL con r_2 | 24 | 1,4% |
| TAIL con r_1 | 22 | 1,3% |
| ONE de vuelta a r_0 | 8 | 0,5% |
| Total | 1.658 | 100% |

- Por corrida (un vuelo con un orden de llegada) se aceptan en promedio 13,8 reconstrucciones (entre 6 y 22) de 867 probadas (entre 381 y 1.444).
- Casi toda la ganancia viene de cambiar un solo contorno a pilas lado a lado. El vecindario TAIL aporta 46 de las 1.658 aceptadas.
- En los 20 vuelos, el heurístico con mejora y manifiesto usa una PAG menos que el heurístico base en 151 de 600 órdenes y nunca usa más (`claude/comparacion-20-vuelos.md`).

### 4.8 Cuánto cuesta calcularlo

Cuenta mía a partir del código. Cada reconstrucción probada arma el camión de nuevo y, con el manifiesto, arma además todo lo que falta llegar. Una pasada completa prueba como mucho 88 reconstrucciones: 22 contornos, 2 reglas distintas de la actual y 2 vecindarios. El costo de un camión es entonces la cantidad de pasadas por 88 por el costo de armar el resto del vuelo.

Tiempos de las corridas guardadas, por camiones y con el manifiesto:

| | 16 vuelos nuevos (480 corridas) | C1 a C4 (120 corridas) |
|---|---|---|
| Promedio por corrida | 25,3 s | 27,1 s |
| Corrida más lenta | 53,4 s | 44,2 s |
| Camión más lento | 9,6 s | 10,3 s |

Una corrida es un vuelo con un orden de llegada, sumando todos sus camiones. Con información completa (un solo camión): 8,8 s en promedio en los 16 vuelos nuevos y 9,2 s en C1 a C4.

Los archivos de resultados no dicen en qué máquina se midieron estos tiempos. Los docs dicen que se corrieron en la copia de Claude, en dos núcleos, sin más datos (hallazgo 4).

### 4.9 Qué es "heurístico base por camiones"

En la comparación de la entrega final, el heurístico base también recibe la carga por camiones. Pero el Algoritmo 1 no tiene camiones. Lo que se corre es el Algoritmo 2 con una sola regla, r_0: los pasos 1 a 3 y 8 de 4.3, sin puntaje ni mejora. En el código es `Planner(improve=False)`.

Eso quiere decir que el heurístico base por camiones:

- sigue las pilas que dejaron los camiones anteriores,
- centra solo las PAG que arma un único camión,
- no usa el manifiesto, salvo saber cuál es el último camión.

Así lo reimplementé y así coincide con el paquete en las 20 corridas de 2.2.

### 4.10 Qué garantiza

Las cinco garantías de `claude/heuristicos-pseudocodigos.md`, 3.5, tienen cada una su test en `tests/test_rebuild.py`, y los tests pasan:

| Garantía | Test |
|---|---|
| Con un camión y r_0 en todo, el plan es el del heurístico base, caja por caja | `test_base_rule_is_version_0_box_by_box` y el de los vuelos de calibración |
| El plan final de un camión nunca es peor que el de su construcción | `test_improvement_is_never_worse_loses_no_box_and_stays_valid` |
| Las cajas de camiones anteriores no se mueven | `test_batches_keep_the_boxes_of_earlier_batches` |
| Toda caja queda cargada o informada | `test_manifest_keeps_earlier_boxes_adds_up_and_is_never_worse` |
| La misma entrada da el mismo plan | `test_same_input_gives_the_same_plan` |

Lo que no garantiza está en esa misma sección: no es óptimo, y "nunca peor" vale camión por camión contra el final proyectado, no para el vuelo real.

---

## 5. Hallazgos

| # | Hallazgo | Importancia |
|---|---|---|
| 1 | El centro de gravedad no es una restricción en ninguno de los dos | Alta |
| 2 | "Heurístico base por camiones" no tiene definición escrita | Media |
| 3 | Todo está probado con cinco tipos de caja de 100 cm de largo | Media |
| 4 | A la explicación le faltan piezas que los papers traen | Media |
| 5 | Ocho detalles que el pseudocódigo no dice | Baja |
| 6 | El vecindario TAIL aporta poco y repite pruebas | Baja |
| 7 | El peso que una caja acepta encima no está cargado para la flor | Baja: ya está registrado como supuesto; falta el dato |

### Hallazgo 1. El centro de gravedad no es una restricción

**Qué pasa.** El heurístico base centra la carga y nada más. El heurístico con mejora lo usa como tercer criterio de BETTER. Ninguno lo impone. El validador lo informa.

**Cuánto.** Sección 2.3: por camiones, 479 de 600 órdenes terminan con alguna PAG fuera de la tolerancia con el heurístico base y 265 de 600 con el heurístico con mejora. En PAG son 488 de 10.788 y 267 de 10.637.

**Cuáles.** En las corridas de hoy del heurístico base sobre C1 a C4 (`cg.py`):

- Con información completa quedan fuera 2 de 79 PAG. Las dos son la última PAG del vuelo, a medio llenar: en C1, con 10,6% de desvío, y en C3, con 12,7%.
- Por camiones quedan fuera 94 de 2.430. De esas, 88 son la última PAG en uso.
- Las 96 están corridas hacia el lado interior, a lo ancho. 15 están además fuera a lo largo.
- En ninguna de las 2.509 PAG usadas el centro de gravedad queda del lado exterior.

**Por qué.** Es lectura mía del código y de esos recuentos. Las pilas altas solo entran cerca del lado interior, por la forma escalonada, y cada fila se llena desde ese lado. Una fila completa llega hasta el lado exterior con pilas cada vez más bajas. Una fila a medio llenar tiene solo las pilas altas del lado interior, y la carga no se puede correr hacia afuera porque esas pilas no entran más allá del escalón. Además, por camiones, una PAG armada entre varios camiones no se centra (4.3, paso 3).

**Por qué importa.** El validador nombra el centro de gravedad entre las restricciones esenciales del D2. El manuscrito del D3 (3.5) nombra tres pruebas, forma, apoyo y peso, y no dice que el centro de gravedad se cumpla. Si el D4 dice que los planes respetan todas las restricciones, no sería cierto para esta.

**Ya estaba anotado.** `claude/heuristico-v2-diseno.md`, sección 7, dice que el heurístico con mejora no corrige el centro de gravedad, y `PENDIENTES.md`, sección 4, punto 6, tiene abierta la pregunta de sumar una regla. Lo nuevo de hoy son los recuentos y que casi siempre es la última PAG.

**Opciones.** (a) Decir en el manuscrito que la tolerancia se verifica y se informa, con el recuento. (b) Sumar la regla que no deja pasar las pilas de 157 cm, probada el 29-nov: sacó las dos PAG fuera de tolerancia de C1 y C3, a costa de una PAG más en C3 (`claude/heuristico-v2-diseno.md`, 6.3). No está medida por camiones.

### Hallazgo 2. "Heurístico base por camiones" no tiene definición escrita

**Qué pasa.** La comparación final pone a las tres alternativas con la carga llegando por camiones. El pseudocódigo del heurístico base (Algoritmo 1) recibe todas las cajas juntas. `ESTADO.md` dice qué se corre (`Planner(improve=False)`), pero el doc de pseudocódigos no lo define como algoritmo.

**Por qué importa.** Quien lea el manuscrito va a buscar el algoritmo del heurístico base por camiones y va a encontrar uno que no tiene camiones.

**Propuesta.** Una oración en el manuscrito: el heurístico base por camiones es la fase de construcción del Algoritmo 2, con la regla r_0 y sin fase de mejora (4.9).

### Hallazgo 3. Todo está probado con cinco tipos de caja de 100 cm de largo

**Qué pasa.** Los archivos de demanda de los 20 vuelos tienen 300 filas y en todas el largo es 100 cm. Los anchos son 50, 25, 33 y 12,5 cm.

**Qué partes no se usan nunca con ese catálogo:**

- Girar una caja en el piso.
- La franja de atrás de las pilas lado a lado (4.4).
- Filas de distinta profundidad (3.6, punto 2).

**Qué se sabe con tamaños reales.** Solo las pruebas exploratorias del 29-nov, con baches inventados y medidas de wet pack sin confirmar. Ahí el heurístico base con información completa dejó 207 cajas afuera en C1, y por baches dejó entre 77 y 626 según el vuelo. El doc las marca como "no es para el manuscrito" (`claude/heuristico-v2-diseno.md`, 6.4).

**Ya estaba anotado.** `uld_planner/docs/ASSUMPTIONS.md` dice de estas cajas: "They stack without gaps, which favors any column rule".

**Propuesta.** Decir en el manuscrito, junto a los resultados, con qué catálogo se obtuvieron. No pide trabajo nuevo.

### Hallazgo 4. A la explicación le faltan piezas que los papers traen

Está desarrollado en la sección 6.2. Lo que falta:

1. La lista de restricciones en un solo lugar.
2. Los ejes y el lado interior.
3. La tolerancia del centro de gravedad y las unidades de BETTER, en la notación.
4. Un ejemplo numérico y una figura del heurístico con mejora.
5. Qué cambia del heurístico base al heurístico con mejora, parte por parte.
6. El costo de cómputo.
7. Los criterios de parada como lista.
8. Una tabla de parámetros.
9. En qué máquina y con qué versión de Python se midieron los tiempos. Los archivos de resultados no lo guardan.

Las secciones 3 y 4 de este documento y la tabla de 6.3 cubren los puntos 1 a 8.

### Hallazgo 5. Ocho detalles que el pseudocódigo no dice

Los tuve que resolver para reimplementarlo. Ninguno cambia los resultados informados; al lado de cada uno está por qué.

| # | Qué no dice | Qué hace el código | Por qué no cambia los resultados |
|---|---|---|---|
| 1 | FITS-ON-FLOOR prueba lugar y después forma "standing there". Leído al pie de la letra, si la forma falla en la primera fila con lugar devuelve falso | Si la forma falla ahí, prueba la fila siguiente y después una fila nueva | Las cajas de flor miden menos de 119 cm de alto: en el piso la forma nunca las rechaza |
| 2 | Cómo se desempata el orden cuando dos tipos tienen el mismo volumen | Por el nombre del tipo | En los vuelos no hay empates |
| 3 | Cómo se parte la superficie libre en las pilas lado a lado: qué franja se queda con la esquina | La de al lado toma toda la profundidad; la de atrás, solo el ancho de la caja (4.4) | La franja de atrás no aparece con cajas de 100 cm |
| 4 | Qué se centra y cómo | El centro de gravedad, no el centro geométrico; primero a lo largo y después a lo ancho | La reimplementación lo hizo así y coincide |
| 5 | Cuánto es la tolerancia del centro de gravedad | 10% del largo y del ancho de la base | Es un dato que falta en el doc, no una diferencia |
| 6 | Cuánto vale cada tipo en full box equivalents | Full 1, half 0,5, third 0,3333, quarter 0,25, eighth 0,125 | Ídem |
| 7 | Qué pasa con las cajas de un camión que no entran | Se informan y no se vuelven a intentar con camiones posteriores | En los 600 órdenes entra todo |
| 8 | Con arándanos: que los pallets van primero por una opción de la corrida, y que una PAG con pallets en el centro no se centra | `berry_policy="reserved"`; `_center` saltea las PAG con pallets | Describe lo que ya se corre |

Sobre el punto 8: sin esa opción, el código carga primero la flor y los pallets solo pueden ir a PAG vacías. Las corridas de arándanos sobre vuelos reales la usan (`research/blueberries/real_flights.py`).

### Hallazgo 6. El vecindario TAIL aporta poco y repite pruebas

**Qué pasa.** TAIL da 46 de las 1.658 reconstrucciones aceptadas en C1 a C4 (4.7). Además, en el último contorno TAIL prueba lo mismo que ONE ya probó: en el ejemplo A, de las 4 reconstrucciones probadas, 2 son repetidas.

**Por qué importa poco.** No afecta el resultado, solo el tiempo. Los advisors pidieron una o dos reglas adicionales y no hablaron de vecindarios (M23).

**Propuesta.** Dejarlo como está. Si hiciera falta simplificar la explicación, se puede presentar el heurístico con mejora con un solo vecindario y medir cuánto cambia; no lo medí.

### Hallazgo 7. El peso que una caja acepta encima no está cargado para la flor

**Qué pasa.** FITS-ON-COLUMN incluye la prueba "the boxes of k do not accept that weight on top". En las corridas de flor ningún tipo tiene ese límite, así que la prueba nunca actúa. En C1 una pila llega a 11 cajas full (245 cm): la de abajo carga 10 cajas, unos 153 kg.

**Ya estaba anotado.** `uld_planner/docs/ASSUMPTIONS.md` lo registra como supuesto: "Load on top of a box: Not limited. The parameter exists but there is no crush data".

**Qué falta.** El dato de cuánto peso aguanta una caja de flor. El manuscrito del D3 cita a Kim y Lee (2026) para preferir el apilado en columna, pero no da un límite. Es una pregunta para Claudia. Mientras no esté, conviene que el manuscrito diga que ese límite no se modela.

---

## 6. Cómo explican sus algoritmos los papers

Revisé los tres PDF de `papers heuristics/` mirando solo cómo presentan el algoritmo. El doc de pseudocódigos ya había tomado el estilo de las cajas (su sección 4). Acá miro el resto: qué ponen alrededor de la caja.

### 6.1 Qué hace cada uno

**Zanchetta, tesis del Politecnico di Torino, 2024-2025** (`heuristic 3d packing.pdf`; las páginas son las del PDF).

- Para cada heurístico clásico (páginas 32 y 33): un párrafo que dice qué es y qué busca, la frase "operates in two main phases" con las fases numeradas, una oración que anuncia el pseudocódigo, la caja, y un párrafo final que dice que no garantiza el óptimo.
- Un capítulo aparte para el costo de cómputo (sección 3.3): la complejidad de cada heurístico y una tabla que los compara.
- Para el algoritmo propio (capítulo 5): preprocesamiento, fase constructiva, fase de mejora, diversificación, criterios de parada como lista (5.2.3) y un cierre que atribuye cada pieza a su fuente (5.2.4).
- La clave de orden y el umbral de apoyo van como fórmulas con número.
- Cada vecindario de la mejora tiene su subsección con nombre y un párrafo.
- En resultados: figuras paso a paso del armado, solución inicial contra solución mejorada, tiempos, y una sección de fortalezas y debilidades (6.10).

**Zuo, Liu y Chan** (`2206.15116v1.pdf`).

- Antes del algoritmo: los supuestos numerados, la función objetivo y seis restricciones numeradas (peso, espacio, ortogonalidad, sin solapamiento, estabilidad, orientación).
- Una figura con el sistema de ejes y cómo se representa una caja.
- El algoritmo se cuenta primero en prosa, con figuras del concepto central, y después viene la caja (página 6).
- La prueba de si una caja entra es un algoritmo aparte que devuelve verdadero o falso (página 7).
- En experimentos: la máquina y el lenguaje, y tablas con los contenedores y los ítems.

**Krisadee y Jindaluang, ICSEC 2024** (`An_Improvement_of_a_Heuristic_Algorithm_for_3D_Bin-Packing_Problem.pdf`). El 1-dic se había revisado una sola de sus cajas; hoy miré las tres (páginas 2 a 4).

- Es el más parecido a nuestro caso: mejora un heurístico que ya existía. Primero repasa el algoritmo base en tres etapas y después dice, etapa por etapa, qué deja igual y qué cambia.
- Antes de las cajas: las restricciones como lista y los símbolos como lista.
- Una figura por etapa.
- **Ejemplos numéricos chicos** (figuras 6 a 8) que muestran el problema del algoritmo base y cómo lo resuelve la mejora.
- El texto explica cada caja citando sus números de línea.
- En experimentos: máquina, sistema operativo y versión de Python, y tablas que comparan base contra mejora en contenedores, tiempo, eficiencia y memoria. La medida de eficiencia se define con un ejemplo de cuentas.

### 6.2 Nuestra explicación al lado de los papers

"Nuestro doc" es `claude/heuristicos-pseudocodigos.md`.

| Elemento | Tesis | Zuo | Krisadee | Nuestro doc | Dónde queda cubierto ahora |
|---|---|---|---|---|---|
| Párrafo de qué es y qué busca | Sí | Sí | Sí | Sí | |
| Fases numeradas antes de la caja | Sí | No | Sí | Sí | |
| Definiciones y símbolos antes de la caja | Parcial | Sí | Sí | Sí | |
| Restricciones en un solo lugar | Parcial | Sí | Sí | **No**: están repartidas | 3.3 |
| Ejes y representación de una caja | En el texto | Sí, con figura | Parcial | **No** | 3.2 |
| Función objetivo o criterio escrito | Sí | Sí | En palabras | Sí para el heurístico con mejora; para el heurístico base, una oración | 4.5 |
| Caja con entradas y salida | Sí | No | No | Sí | |
| Prueba de "entra" como función aparte | No | Sí | No | Sí | |
| Texto que cita números de línea | No | No | Sí | Sí | |
| Ejemplo numérico | No | No | Sí | Sí para el heurístico base; **no** para el heurístico con mejora | 4.6 |
| Figuras del concepto | Sí | Sí | Sí | Dos, del heurístico base; **ninguna** del heurístico con mejora | 4.4 |
| Qué cambia respecto del algoritmo base | Sí | No | Sí | Parcial: dice qué agrega FILL-EXT | 4.2 |
| Análisis del costo de cómputo | Sí | No | No: solo tiempos medidos | **No**: solo tiempos medidos | 3.7 y 4.8 |
| Criterios de parada como lista | Sí | No | No | **No**: están en una nota | 4.3, pasos 6 y 7 |
| Tabla con los datos de la instancia y los parámetros | Sí | Sí | Sí | **No** | 6.3 |
| Máquina y software de las corridas | Sí | Sí | Sí | **No** | Falta el dato |
| Qué garantiza y qué no | Sí | No | Parcial | Sí para el heurístico con mejora; **no** para el heurístico base | 3.6 y 3.8 |

### 6.3 Tabla de parámetros

Es la que falta según 6.2. Valores del código y de las corridas.

| Parámetro | Valor | Fuente |
|---|---|---|
| Posiciones | 22 | `research/batches/run.py` |
| Base útil del contorno | 303 × 210 cm | Archivo del sponsor, transcrito por el equipo |
| Altura máxima del contorno | 254 cm | Ídem |
| Límite de peso por contorno | 6.804 kg | D3, 3.5 |
| Tara del contorno | 0 | `research/batches/run.py` |
| Apoyo que pide el validador | 80% de la base | Supuesto del equipo, `ASSUMPTIONS.md` |
| Apoyo que dan los heurísticos | 100% de la base | Por construcción |
| Tolerancia del centro de gravedad | 10% del largo y del ancho | Supuesto del equipo, `ASSUMPTIONS.md` |
| Reglas del heurístico con mejora | r_0, r_1, r_2 | `rebuild.py` |
| Vecindarios | ONE, TAIL | `rebuild.py` |
| Tope de pasadas de la mejora | 50 | `rebuild.py`, `max_sweeps` |
| Órdenes de llegada por vuelo | 30 | `research/batches/final20.py` |

### 6.4 Qué no conviene copiar de los papers

- **Tesis.** En todas sus cajas las líneas llevan el número "0:". Es un error de composición. Además, el texto de la fase de mejora dice en un lugar que se vuelve al primer vecindario cuando no hay mejora, y el Algoritmo 10 y el párrafo siguiente dicen lo contrario. Si se cita, conviene citar el Algoritmo 10.
- **Zuo.** La numeración de sus cajas tiene saltos: el Algoritmo 1 pasa de la línea 10 a la 12 y el Algoritmo 2 repite las líneas 5 y 6.
- **Krisadee.** Sus cajas llevan mucha notación con subíndices y marcan los bloques solo con sangría. Es lo que los reviewers pidieron evitar.

### 6.5 El manuscrito del capstone anterior

En la raíz de la carpeta apareció hoy `PREVIOUS CAPSTONE AS EXAMPLE - 01_Manuscript_Capstone_Flowers 4rd Deliverable-mg.docx`. Lo abrí solo para ver si explica un heurístico. No: su método es un modelo de programación entera, presentado como índices y conjuntos, parámetros, variables, función objetivo y restricciones. Sirve como modelo de estructura del D4, no de cómo explicar un heurístico. No lo revisé más allá de los títulos.

---

## 7. Qué queda por decidir

Para Mariano:

1. **Centro de gravedad en el D4** (hallazgo 1): se informa como indicador, o se suma la regla que baja las pilas.
2. **Definir "heurístico base por camiones"** en el manuscrito (hallazgo 2).
3. **Qué entra a la Sección 3 del manuscrito** de las secciones 3 y 4 de este documento: la tabla de restricciones, los ejes, el ejemplo B, la figura de las pilas lado a lado, la tabla de parámetros.
4. **En qué máquina se midieron los tiempos** (hallazgo 4, punto 9). Hace falta para la tabla de tiempos que pidió Mauricio. Si no se sabe, se pueden volver a medir en una sola máquina.

Para Claudia: cuánto peso aguanta una caja de flor encima (hallazgo 7). El anclaje del contorno ya estaba en la lista.

---

## 8. Cómo repetir la revisión

Scripts en `uld_planner/research/audit/`. Se corren desde `uld_planner/`.

| Qué | Comando | Tiempo aproximado |
|---|---|---|
| Tests | `python -m pytest` | 2 a 3 minutos |
| Algoritmo 1 contra el paquete | `PYTHONPATH=src python research/audit/compare.py v0full C1,C2,C3,C4` | Segundos |
| Heurístico base por camiones | `PYTHONPATH=src python research/audit/compare.py v0trucks C1,C2,C3,C4 0,1,2,3,4` | Segundos |
| Algoritmo 2, información completa | `PYTHONPATH=src python research/audit/compare.py v2full C1` | Menos de un minuto por vuelo |
| Algoritmo 2 por camiones | `PYTHONPATH=src python research/audit/compare.py v2mtrucks C1 0` | 1 a 2 minutos por corrida |
| Centro de gravedad con el heurístico base | `PYTHONPATH=src python research/audit/cg.py` | Medio minuto |
| Ejemplos A y B | `PYTHONPATH=src python research/audit/ejemplo_v2.py` | Segundos |

Archivos:

| Archivo | Qué tiene |
|---|---|
| `research/audit/indep.py` | La reimplementación de los Algoritmos 1 y 2 |
| `research/audit/compare.py` | La comparación caja por caja |
| `research/audit/cg.py` | Qué PAG quedan fuera de la tolerancia con el heurístico base |
| `research/audit/ejemplo_v2.py` | Los ejemplos A y B |
| `research/audit/resultados/` | Las salidas del 6-dic |
| `claude/heuristicos-pseudocodigos.md` | Los pseudocódigos y sus tablas contra el código |
| `claude/heuristico-v2-diseno.md` | Por qué el heurístico con mejora es así |
| `claude/comparacion-20-vuelos.md` | Los resultados de la comparación final |
