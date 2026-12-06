# Resumen de los tres papers de heurísticas

Escrito el 29-nov-2026 por Claude, a pedido de Mariano. Archivos leídos completos: los tres PDF de `papers heuristics/`.
Original: `papers heuristics/RESUMEN_papers_heuristicas.md` en la carpeta del proyecto. Copia: doc `claude/papers-heuristicas-resumen.md` del Project.

**Alcance.** Este archivo describe qué hace cada paper y qué tan sólida es su evidencia. No propone cambios a nuestro heurístico; eso queda para el paso siguiente.

**Cómo leer las marcas.**
- Entre paréntesis va la fuente dentro de cada paper (sección, tabla, figura, algoritmo).
- *(verificación mía)*: recalculé el dato con los números del propio paper.
- *(lectura mía)*: interpretación mía; el paper no lo dice así.
- Las lecturas de gráficos son aproximadas y lo aclaro en cada caso.

| Etiqueta | Archivo | Referencia |
|---|---|---|
| **A** | `2206.15116v1.pdf` (10 págs.) | Zuo, Q., Liu, X. y Chan, W. K. V. *A Constructive Heuristic Algorithm for 3D Bin Packing of Irregular Shaped Items*. Preprint arXiv:2206.15116v1. Tsinghua-Berkeley Shenzhen Institute. El PDF no dice dónde se publicó (la plantilla es "ICSS Paper Guideline") ni trae fecha impresa; el archivo se creó en junio de 2022. |
| **B** | `An_Improvement_of_a_Heuristic_Algorithm_for_3D_Bin-Packing_Problem.pdf` (6 págs.) | Krisadee, S. y Jindaluang, W. (2024). *An Improvement of a Heuristic Algorithm for 3D Bin-Packing Problem*. 28th International Computer Science and Engineering Conference (ICSEC), IEEE. DOI 10.1109/ICSEC62781.2024.10770638. Chiang Mai University. |
| **C** | `heuristic 3d packing.pdf` (87 págs.) | Zanchetta, R. *3D Bin Packing: A New Heuristic Approach for Real-Case Scenarios*. Tesis de maestría en Data Science and Engineering, Politecnico di Torino, año académico 2024-2025. Director: Prof. Federico Della Croce di Dojola. La página impresa es la del PDF menos 2. |

**Nombres (6-dic-2026).** "Heurístico base" es el heurístico del D3 y "heurístico con mejora" es el que le suma la fase de mejora (destruir y reconstruir). Hasta el 6-dic se llamaban "versión 0" y "versión 2" (`DECISIONES.md` 52); el código y los nombres de archivos conservan `v0` y `v2`.

---

## 0. En una página

| | Qué es | Idea central | Qué tan sólida es la evidencia |
|---|---|---|---|
| **A** | Heurística constructiva de una pasada para ítems blandos (verduras y frutas) en canastos | Colocar caja por caja en **puntos pivote** con regla abajo-izquierda-fondo, y modelar que la altura de cada ítem **se comprime** según el peso que tiene encima | Baja: datos inventados por el equipo autor, cuatro corridas (una por tamaño de canasto), solo compara "con compresión" contra "sin compresión", sin tiempos. Una de las cuatro filas de resultados no cierra |
| **B** | Mejora de una heurística por **capas y patrones** (TSLBH, de Y. Harrath) | No ubica caja por caja: precalcula cuántas cajas de un tipo entran en una capa, arma patrones de capas apiladas y repite el mejor patrón compatible con el stock que queda | Media dentro de su caso: 27 muestras, comparación directa contra el método original con los mismos datos. Caso muy angosto: 3 tipos de caja, un solo bin rectangular |
| **C** | Tesis: algoritmo en tres fases (**constructiva + mejora + diversificación**) que llama GRASP/VND | Construir con **espacios maximales**, después mejorar con una lista de movimientos que sacan ítems de bins poco llenos y los reubican, y por último priorizar los ítems que siempre quedan afuera | Baja en los números (tablas y texto se contradicen; no informa ítems sin cargar), útil como catálogo ordenado de conceptos y de movimientos de mejora |

**Las tres formas de representar el espacio libre** (es la diferencia de fondo entre los tres):

1. **Puntos pivote** (A, y también C para ubicar dentro de un espacio). El estado del contenedor es una lista de puntos candidatos. Cada caja colocada agrega tres puntos: a su costado, a su frente y encima.
2. **Capas y patrones** (B). No hay geometría caja por caja. Se trabaja con conteos: cajas por capa, capas por columna de altura, patrones por bin.
3. **Espacios maximales** (C). El estado es una lista de prismas vacíos, lo más grandes posible, que pueden solaparse entre sí. Cada caja colocada parte los espacios que toca.

---

## 1. Paper A: Zuo, Liu y Chan. Puntos pivote y compresión

### 1.1 Problema que resuelve

- Reparto mayorista de alimentos frescos: cada pedido de un cliente se arma en canastos rectangulares abiertos arriba (secciones 1 y 3.1).
- Cada ítem irregular se reemplaza por su caja envolvente mínima. Como esa aproximación desperdicia volumen, agregan la compresión: la altura de un ítem baja cuando tiene peso encima (sección 3.2).
- Dos reglas de negocio: pedidos de clientes distintos no comparten canasto; el mismo producto va primero al mismo canasto (sección 3.1).
- **Objetivo, en versión reducida:** maximizar el volumen inicial (sin comprimir) de los ítems cargados en **un solo** canasto (ecuación 3). No minimiza la cantidad de canastos.

### 1.2 Modelo de compresión

Cada ítem tiene profundidad d, ancho w, altura inicial h, peso m, compresibilidad c y razón máxima de compresión r. Durante la carga se lleva la altura real h\*, la compresión real c\* y el peso total u que tiene encima (ecuaciones 1 y 2):

- h\* = h · (1 − c\*)
- c\* = min{ r , c · u / m }

Es decir: la compresión crece en proporción al peso de arriba dividido por el peso propio, hasta un tope r que evita aplastar el producto.

Ejemplo armado por mí con datos de las Tablas 3 y 4 *(verificación mía)*: col china de 12 cm de alto, 1,2 kg, c = 0,1 y r = 0,3. Con 1,2 kg encima queda en 10,8 cm; con 2,4 kg, en 9,6 cm; con 3,6 kg o más llega al tope y queda en 8,4 cm.

Clases de ítem (Tabla 3): verduras de hoja c = 0,1 y r = 0,3; arroz 0,03 y 0,2; melones y frutas 0,01 y 0,1; resto 0 y 0 (rígidos).

### 1.3 Restricciones (sección 3.2)

Peso máximo del canasto; todo adentro del canasto; caras paralelas a las paredes; sin solapamiento; nada colgando en el aire (la base toca el piso o la cara superior de otro ítem); seis rotaciones posibles (Tabla 1).

El paper no fija un porcentaje mínimo de base apoyada: la estabilidad se busca por cómo se generan los puntos (1.4, paso 4), no con un umbral *(lectura mía)*.

### 1.4 Cómo decide (Algoritmo 1, sección 4.1)

1. **Un canasto abierto por vez.** La lista de puntos pivote arranca con el origen (0, 0, 0). El pivote es donde se apoya la esquina de atrás, izquierda y abajo del ítem.
2. **Orden de los ítems, una sola vez al inicio:** se toma como base la cara de mayor área; se ordena por área de base de mayor a menor; en empate, por compresibilidad. El criterio declarado es que lo de base grande y más compresible vaya al fondo.
3. **Para cada ítem:** prueba primero la rotación con la cara mayor hacia abajo y recorre la lista de pivotes en orden; lo coloca en el **primer** pivote donde entra. Si no entra en ninguno, rota y vuelve a recorrer, hasta agotar las seis rotaciones. Si aun así no entra, pasa a la lista de no cargados y sigue con el siguiente ítem.
4. **Pivotes nuevos:** al colocar un ítem en (x, y, z) aparecen tres pivotes: (x + d, y, z), (x, y + w, z) y (x, y, z + h) (Fig. 6). Si alguno de los dos laterales queda en el aire, se lo baja en vertical hasta la cara superior del primer ítem que encuentra debajo (Fig. 7).
5. **Orden de la lista de pivotes:** z más bajo primero; en empate, y más bajo; después x más bajo.

Es una heurística de **primer ajuste**: no compara posiciones entre sí ni puntúa alternativas; se queda con la primera factible según el orden de pivotes y de rotaciones *(lectura mía del Algoritmo 1)*.

### 1.5 Chequeo de factibilidad con compresión (Algoritmo 2, sección 4.2)

Para un ítem, un pivote y una rotación:

1. Si sobresale en ancho o en profundidad, no entra.
2. Si no tiene nada debajo: se chequea altura e intersección con lo ya cargado.
3. Si tiene ítems debajo: se suma su peso a todos los de la pila que queda abajo; se recalcula, de abajo hacia arriba, la compresión, la altura real y la posición de cada uno; recién entonces se chequea que la altura nueva no pase el borde del canasto y que no haya intersecciones.

### 1.6 Experimento y resultados (sección 5)

- Datos generados por el equipo autor porque no encontraron un set público para este problema. Python 3, laptop de 2,80 GHz y 16 GB.
- Cuatro canastos, uno por corrida (Tabla 2): 40×40×35 cm y 55 kg; 50×45×40 y 65 kg; 60×50×45 y 80 kg; 70×65×60 y 100 kg.
- Siete productos y 215 ítems candidatos (Tabla 4): tres productos con 5 unidades y cuatro con 50.

| Canasto | Utilización con compresión | Utilización sin compresión | Ítems con | Ítems sin |
|---|---|---|---|---|
| Chico | 0,855 | 0,788 | 28 | 27 |
| Mediano | 0,892 | 0,890 | 56 | 39 |
| Grande | 0,882 | 0,868 | 64 | 49 |
| Más grande | 0,859 | 0,806 | 138 | 107 |

Fuente: Fig. 8 (a) y (b) y Tabla 5. Los valores "sin compresión" solo están en la figura.

### 1.7 Límites y cosas que no cierran

- No compara contra ningún otro algoritmo ni contra un óptimo; el propio paper deja el modelo de programación entera como trabajo futuro (sección 6).
- No informa tiempos de cómputo.
- Un canasto por corrida, sin fase de mejora, sin centro de gravedad.
- *(verificación mía)* La utilización de la Tabla 5 es volumen ya comprimido sobre volumen del canasto: da 0,855, 0,892 y 0,859 en tres filas. En la fila del canasto grande no cierra: 143.729 cm³ comprimidos en un canasto de 60×50×45 = 135.000 cm³ daría 1,065 y no 0,882. Hay un error en la Tabla 2 o en la Tabla 5 para ese canasto.
- *(lectura mía)* Como la utilización se mide con el volumen ya comprimido, en el canasto mediano entran 17 ítems más (56 contra 39) y la utilización casi no se mueve (0,892 contra 0,890). El beneficio se ve mejor en la cantidad de ítems que en la utilización.
- El pseudocódigo del Algoritmo 1 tiene erratas de notación (por ejemplo, usa el mismo símbolo para sacar un punto de la lista y para agregar los nuevos); lo de 1.4 sigue el texto de la sección 4.1.

---

## 2. Paper B: Krisadee y Jindaluang. Capas y patrones (mejora de TSLBH)

### 2.1 Problema que resuelve

- Bin packing 3D clásico: cajas rectangulares de **pocos tipos** en bins idénticos con límite de peso. Objetivo: usar la menor cantidad de bins (resumen y sección I).
- Restricciones: cajas dentro del bin, caras alineadas con las del bin, peso total por bin dentro del límite (sección III).
- Parte del método TSLBH (*Three-Stage Layer-Based Heuristic*) de Y. Harrath (2022) y le cambia las etapas 2 y 3.

### 2.2 El método base: tres etapas

**Etapa 1. Patrones horizontales** (Algoritmo 1, igual que en Harrath). Para cada tipo de caja i y cada una de las 6 orientaciones p, cuántas cajas entran en una capa de **un solo tipo y una sola orientación**:

- c(i, p) = ⌊D / d(i, p)⌋ × ⌊L / l(i, p)⌋

con D y L las medidas de la base del bin. Se guarda en `s1`.

**Etapa 2. Patrones verticales** (Algoritmo 2). Combinaciones de capas apiladas (tantas capas del tipo 1, tantas del tipo 2, etc.) cuya altura total no pasa la del bin. Se guardan en `s2` con su cantidad de cajas y su volumen.

**Etapa 3. Llenado** (Algoritmo 3). Con los patrones ordenados por volumen, se van armando bins hasta que no quedan cajas.

### 2.3 Qué cambia este paper

**En la etapa 2: guardar menos patrones.**
- Harrath guarda todos los patrones que va generando, incluso si exceden el peso.
- Acá se guarda solo el patrón "máximo": el último factible antes de que agregar una capa más pase la altura o el peso del bin (dos condiciones de la sección III y líneas 7 a 16 del Algoritmo 2).
- En su experimento, `s2` baja de 13.480 a 3.744 patrones (sección IV).

**En la etapa 3: elegir el patrón según lo que queda.**
- Problema 1 (Fig. 6): el patrón de mayor volumen puede ser de un solo tipo. Ejemplo del paper: el patrón pide 147 cajas del tipo 2 y la demanda es 17, 7 y 76; usarlo desperdicia el bin.
- Problema 2 (Fig. 7): seguir repitiendo un patrón cuando uno de sus tipos se agotó deja huecos. Ejemplo: demanda 300, 150 y 50 con patrón 35, 30 y 25 por bin; tras 2 bins queda 230, 90 y 0, y un tercer bin con el mismo patrón quedaría incompleto.
- Regla nueva (Algoritmo 3, línea 7): en cada ronda un patrón es candidato solo si usa **exactamente** los tipos que todavía tienen stock. Se descarta si pide un tipo agotado y también si deja afuera un tipo que todavía hay.
- Entre los candidatos se elige el de mayor volumen y se repite en bins sucesivos hasta que algún tipo llega a cero; ahí se vuelve a elegir (Fig. 8: sigue con 50, 45 y 0 dos veces, y termina con 80, 0 y 0).
- Dentro del patrón, los tipos de caja se ordenan por peso, de más pesado a más liviano; es lo que el paper llama balance de carga (Algoritmo 3, línea 13, y sección III).

### 2.4 Experimento (sección IV)

- Mismo set que Harrath. Un bin de 243,8 × 178 × 317,5 cm (profundidad, altura, largo) y 6.804 kg (Tabla I).
- Tres tipos de caja (Tabla I): 40,16 × 32,86 × 25,88 cm y 10 kg; 54,8 × 42,1 × 33,5 cm y 25 kg; 22,2 × 19,7 × 28,7 cm y 13 kg.
- 27 muestras de 100 a 1.000.000 de cajas, con la mezcla de tipos sorteada.
- Python 3.8.6, Intel i5-1135G7, 8 GB.
- Eficiencia = volumen total de cajas sobre volumen total de los bins usados, por 100 (ecuación 1 y ejemplo: 60 / 80 = 75%).

### 2.5 Resultados (Tablas III y IV)

- **Hasta 10.000 cajas (14 muestras):** mismos bins y misma eficiencia que el método original en 13; la única diferencia es la de 7.000 cajas (16 bins contra 15; 71,64% contra 76,41%).
- **Desde 25.000 cajas (13 muestras):** menos bins en las 13.
- **Mejor caso, 1.000.000 de cajas:** 4.488 a 2.752 bins; eficiencia de 56,09% a 91,47%; tiempo de 543 a 226 ms.
- **Tiempo:** entre 398 y 543 ms el original y entre 182 y 230 ms el nuevo, en todas las filas. Casi no depende de la cantidad de cajas *(lectura mía de la Tabla III)*: el trabajo está en generar y recorrer patrones, no en ubicar cajas.
- **Memoria pico (etapa 3):** de 0,35156 a 0,12891 MiB.

**Ojo con los porcentajes del resumen del paper.** 38,68% menos bins, 58,42% menos tiempo y 35,38 puntos más de eficiencia son los del **mejor caso** (la muestra de 1.000.000 de cajas), no un promedio *(verificación mía: 1 − 2.752/4.488 = 38,68%; 1 − 225,78/543,02 = 58,42%; 91,47 − 56,09 = 35,38)*. El 63,33% de memoria sale de 1 − 0,12891/0,35156.

### 2.6 Límites y cosas que no cierran

- El propio paper aclara que no considera cajas de forma no rectangular ni restricciones como no apilar o no rotar (sección V).
- Cada capa es de un solo tipo y una sola orientación. No hay estabilidad ni centro de gravedad como restricción; el "balance" es solo el orden por peso dentro del patrón.
- El Algoritmo 2 anida un bucle por tipo de caja, así que la cantidad de patrones crece con la cantidad de tipos. Solo se prueba con 3 tipos *(lectura mía)*.
- *(verificación mía)* La Tabla II se reproduce con la fórmula de la etapa 1 si las tres letras de cada rotación se leen en el orden profundidad, altura, largo. El encabezado impreso dice "D L H" y con ese orden no da.
- *(lectura mía)* El pseudocódigo del Algoritmo 2 no es literal: recorre una sola orientación p para todos los tipos y arranca los contadores en 1, mientras que el texto y las figuras muestran patrones con orientaciones mezcladas y con tipos en cero (por ejemplo 0, 147 y 0).
- Los nombres confunden: en el pseudocódigo `verBoxes` es la cantidad de cajas por capa y `hoBoxes` la cantidad de capas.
- *(observación mía, no lo dice el paper)* La base del bin, 243,8 × 317,5 cm, equivale a 96 × 125 pulgadas, y 6.804 kg es el mismo valor que usamos en el D3 como límite de peso del contorno (`CAPSTONE_CONTEXT.md`, sección 3A.3). El paper menciona la carga en ULD solo en la introducción, al citar a Paquay et al., y no dice de dónde salen las medidas.

---

## 3. Paper C: Zanchetta. Constructiva + mejora + diversificación

### 3.1 Qué es y para qué caso

- Tesis de maestría ligada a una startup de logística (Insightfully). Caso que tiene en mente: operadores que cargan entre 100 y 400 camiones en unas 6 horas y necesitan una solución en 1 a 2 minutos (inicio del capítulo 4).
- Objetivos declarados: aprovechar el espacio, reducir el riesgo por fragilidad y balancear el peso (resumen y sección 1.3).
- Los capítulos 2 a 4 son contexto: bin packing 1D, 2D y 3D, optimización multiobjetivo, complejidad, heurísticas clásicas y metaheurísticas. El algoritmo propio está en el capítulo 5 y los resultados en el 6.

### 3.2 Preprocesamiento (sección 5.1)

- **Ítems dominantes:** los que superan la mitad del bin. Para cada uno arma el conjunto de ítems que podrían convivir con él; si el volumen de todos juntos entra en el bin, cierra ese bin y los saca del problema. Si no entra, quita el más chico y vuelve a probar. Es una prueba por volumen, no por geometría *(lectura mía)*.
- Ítems que ocupan una dimensión completa del bin: bin propio.
- Ítems iguales o parecidos se agrupan (tolerancia por dimensión).
- Ítems que no entran o violan el peso se descartan antes de empezar.

### 3.3 Fase constructiva (sección 5.2 y Algoritmo 9)

1. **Orden.** Bins de mayor a menor volumen. Ítems de mayor a menor volumen, con la prioridad como desempate (Algoritmo 9). Los criterios secundarios son capacidad de carga encima y prioridad; su orden cambia según la sección (ecuación 4.3 contra ecuación 5.3).
2. **Espacio libre como espacios maximales.** Cada bin arranca con un único espacio igual al bin entero. Al colocar un ítem se generan espacios nuevos arriba, al frente y al costado, se resuelven los solapamientos y se descartan los que no sirven (sección 4.3).
3. **Qué espacio se usa:** el más cercano a la esquina de origen (mínimo x + y + z, ecuación 4.8); en empate, el de mayor volumen (sección 5.2).
4. **Dónde dentro del espacio:** en un punto pivote alineado con la esquina del espacio (sección 4.4). La Fig. 4.2 es el mismo esquema de tres puntos nuevos del paper A.
5. **Rotaciones:** prueba la orientación original en todos los bins; solo si no entra en ninguno prueba las seis rotaciones (Algoritmo 9). El texto de 4.4.3 dice otra cosa: elegir la orientación que más ocupa el espacio.
6. **Estabilidad:** área apoyada sobre área de base mayor o igual a un umbral. La ecuación 5.4 pone 0,75; en la calibración lo bajan a 0,25 y en el set propio apagan el chequeo (sección 6.5).
7. **Aleatorización (lo "GRASP").** El texto describe una lista restringida de candidatos con el mejor 100·δ % de las configuraciones y un δ que se ajusta solo (Reactive GRASP). No aparece en el pseudocódigo: el Algoritmo 9 es primer ajuste determinista sobre los espacios.
8. Lo que no entra queda en una lista de no ubicados.

### 3.4 Fase de mejora (sección 5.2.1 y Algoritmo 10)

**Mecánica.** Hay una lista ordenada de movimientos. Antes de cada uno se copia la solución. Si el movimiento mejora, se guarda como mejor solución y se vuelve al primer movimiento de la lista. Si no mejora, con probabilidad 0,1 se acepta igual; si no, se revierte y se pasa al movimiento siguiente. Al terminar se restaura la mejor solución vista.

**Qué cuenta como mejora.** Se comparan métricas de la solución completa: cantidad de bins, volumen empacado, utilización (volumen empacado sobre volumen de los bins, ecuaciones 5.5 y 5.6), ítems empacados e ítems sin ubicar.

**Los cinco movimientos que detalla:**

| Movimiento | Qué hace | Umbral |
|---|---|---|
| Eliminar el bin menos ocupado | Reubica todos sus ítems en los demás bins; si lo logra, el bin desaparece | Utilización del bin menor a 40% |
| Remoción selectiva | Saca una parte de los ítems del bin menos ocupado y prueba reubicarlos en otros | Típicamente 20% de los ítems |
| Partir bins | Elige un eje al azar; saca los ítems que ocupan más de la mitad del bin en ese eje y los reubica en otros bins | Sin umbral |
| Compactar | Mueve ítems de bins poco llenos a bins más llenos; si un bin queda vacío se elimina | Bins con utilización menor a 50% |
| Fusionar pares de bins | Si el volumen de dos bins entra en uno, los vacía y reempaca todo en uno | Volumen combinado dentro de la capacidad |

El texto menciona además, sin detallarlos en el pseudocódigo: reempacar de a pares los bins con utilización menor a 0,5; reordenar los ítems dentro de un bin; y sacar un porcentaje al azar de entre 30% y 90% de los ítems para reprocesarlos.

**Corte.** Tope de iteraciones (1.000 al principio), con corte temprano si pasan 5 iteraciones sin mejora; en el set propio terminan usando 10 iteraciones (sección 6.5).

### 3.5 Fase de diversificación (sección 5.2.2)

- Se activa tras varias iteraciones sin mejora.
- Cuenta, para cada ítem, en cuántas iteraciones quedó sin empacar (ecuación 5.8).
- Reordena poniendo adelante los que más veces quedaron afuera: clave (frecuencia, prioridad, volumen) (ecuación 5.9).
- Pone un solo ítem "difícil" por bin.

**Criterios de parada del algoritmo** (5.2.3): tope de iteraciones, sin mejora en la utilización, o todo empacado.

### 3.6 Experimento (secciones 6.1 a 6.5)

- **Benchmark:** 12 instancias de Osaba et al. (2023), de 38 a 53 ítems, con distintas combinaciones de límite de peso, afinidades entre categorías, orden relativo y balance de carga (Tabla 6.1).
- **Set propio:** describe 13 instancias de 50 a 120 ítems en bins de 1.200 × 1.200 × 1.200; la tabla de resultados tiene 12 tests.
- **Contra qué compara:** First Fit Decreasing (FFD) y recocido simulado (SA: temperatura inicial 500, enfriamiento 0,99, mínimo 0,1, hasta 1.000 iteraciones), los dos programados en la tesis.
- Intel i7, 8 GB.
- Configuración final en el set propio: ítems grandes primero, repartir ítems entre bins, punto fijo de referencia, sin chequeo de estabilidad, 3 decimales, 10 iteraciones de mejora.

### 3.7 Resultados

Promedios **recalculados por mí** desde las Tablas 6.2 y 6.3 (12 tests cada una):

| Algoritmo | Benchmark: utilización media | Benchmark: bins (suma) | Benchmark: tiempo medio | Set propio: utilización media | Set propio: bins (suma) | Set propio: tiempo medio |
|---|---|---|---|---|---|---|
| GRASP/VND | 61,9% | 13 | 149 s | 37,8% | 51 | 69 s |
| FFD | 26,8% | 17 | 93 s | 27,8% | 68 | 33 s |
| SA | 52,0% | 15 | 178 s | 35,3% | 58 | 107 s |

El texto de la tesis da promedios algo distintos: utilización en el benchmark 61,9%, 27,6% y 53,3%; en el set propio 38,8%, 27,6% y 38,6% (sección 6.7.2); tiempos en el set propio 64,22, 32,98 y 106,42 s (sección 6.7.1).

Conteos test por test *(verificación mía)*:
- **Bins contra FFD:** menos en 4 de 12 e igual en 8 (benchmark); menos en 11 e igual en 1 (set propio).
- **Bins contra SA:** menos en 2 e igual en 10 (benchmark); menos en 8, igual en 2 y más en 2 (set propio).
- **Tiempo:** más rápido que FFD en 1 de 24 tests; más rápido que SA en 20 de 24.

Otros resultados:
- **Curva de mejora (Fig. 6.9, lectura aproximada):** la utilización arranca cerca de 20%, llega a unos 53% a los 30 s, unos 67% a los 75 s y unos 78% entre los 180 y 200 s, con dos retrocesos en el camino. La tesis no dice de qué instancia es la curva.
- **Tiempo contra iteraciones (Fig. 6.1, lectura aproximada):** de 1 a 100 iteraciones, de unos 35 a unos 280 s en el set chico y de unos 75 a unos 450 s en el grande.
- **Centro de masa (Fig. 6.5):** comparación solo visual; GRASP/VND y SA quedan más centrados que FFD. No hay una medida numérica.

### 3.8 Cosas que no cierran en la tesis

1. **No informa cuántos ítems quedaron sin cargar en cada test,** y eso cambia la lectura de las tablas. Con los mismos ítems y la misma cantidad de bins, la utilización debería ser igual si todos cargaron todo. No lo es: en el Test 2 del benchmark los tres usan 1 bin y dan 60,19%, 22,9% y 60,23%. En el Test 8 del set propio GRASP/VND usa 4 bins a 16,53% y FFD 6 bins a 18,38%, o sea que FFD habría cargado más volumen (1,10 bins llenos contra 0,66) *(verificación mía)*. "Menos bins" no es comparable sin saber qué quedó afuera.
2. **Texto y tablas se contradicen** en varios puntos: el texto dice que FFD tiene 18,86% en el Test 6 del set propio, y en la tabla ese número es el tiempo (la utilización es 38,95%); atribuye a SA los 134,44 s que en la tabla son de GRASP/VND (Test 7 del set propio); dice que GRASP/VND usó un bin en el Test 5 del benchmark y la tabla dice 2; dice que FFD usó dos bins en el Test 6 del benchmark y la tabla dice 1.
3. **Las conclusiones afirman mejor tiempo de ejecución** que los otros dos métodos (secciones 6.9 y 7.1). Las tablas muestran a FFD más rápido en 23 de 24 tests.
4. **Lo que se describe no siempre es lo que está en el pseudocódigo:** la aleatorización GRASP no aparece en el Algoritmo 9, y el "VND" acepta empeoramientos con probabilidad 0,1 (un VND estricto no lo hace) *(lectura mía)*.
5. **Las fórmulas 4.4 a 4.6 no coinciden con la definición de espacio maximal** ni con la Fig. 4.1: le dan a cada espacio nuevo las medidas de la caja en dos de los tres ejes, cuando un espacio maximal debería extenderse hasta la pared o hasta otro ítem *(lectura mía)*.
6. **Tiempos de FFD de 53 a 153 s** para unos 50 ítems. La tesis no lo explica; para un método de una pasada es mucho, lo que sugiere que los tiempos dependen de la implementación más que del método *(lectura mía)*.
7. La fragilidad figura entre los objetivos y no se mide en ningún resultado.

**Lo que sí queda en pie** *(lectura mía)*: la estructura en tres fases, la lista concreta de movimientos de mejora con sus umbrales, el conteo de ítems que quedan afuera para reordenar, y la curva de mejora como forma de mostrar cuánto rinde el tiempo extra de cómputo.

---

## 4. Los tres lado a lado

| | A: Zuo et al. | B: Krisadee y Jindaluang | C: Zanchetta |
|---|---|---|---|
| Tipo de método | Constructivo, una pasada | Constructivo por patrones precalculados | Constructivo + mejora + diversificación |
| Unidad que decide | Un ítem por vez | Un patrón (bin completo) por vez | Un ítem por vez; después, grupos de ítems entre bins |
| Espacio libre | Lista de puntos pivote | Conteos por capa y por patrón | Lista de espacios maximales, con pivote adentro |
| Orden de entrada | Área de base de mayor a menor; empate por compresibilidad | Patrones por volumen; dentro del patrón, por peso | Volumen de mayor a menor; prioridad y capacidad de carga como secundarios |
| Regla de ubicación | Primer pivote factible (z, luego y, luego x) | Mayor volumen entre los patrones que usan exactamente los tipos con stock | Espacio más cercano al origen; primer ajuste |
| Rotaciones | 6; primero cara mayor abajo | 6, fijas dentro de cada capa | 6; primero la original |
| Apoyo y estabilidad | Nada en el aire; sin umbral de área | No se modela | Razón de apoyo (0,75 en la fórmula; 0,25 o apagado en las corridas) |
| Peso | Límite por canasto; el peso de arriba comprime lo de abajo | Límite por bin; pesado primero | Límite por bin; centro de masa solo graficado |
| Contenedor | Prisma rectangular abierto arriba | Prisma rectangular | Prisma rectangular |
| Varios contenedores | No: uno por corrida | Sí: minimiza bins | Sí: minimiza bins |
| Fase de mejora | No | No | Sí: 5 movimientos entre bins, con reversión |
| Información al empezar | Lista completa | Lista completa | Lista completa ("static input data", sección 7.2) |
| Tamaño de las pruebas | 215 ítems, 7 productos, 4 canastos | 100 a 1.000.000 de cajas, 3 tipos | 38 a 120 ítems |
| Tiempo informado | No informa | 0,2 a 0,5 s | 20 a 213 s |
| Contra qué se compara | Contra sí mismo sin compresión | Contra el método original | Contra FFD y SA propios |

---

## 5. Alcance: qué queda afuera en los tres

- **Contenedor no rectangular.** Los tres usan prismas rectangulares. Ninguno modela un contorno que se angosta con la altura.
- **Llegada parcial o por tandas.** Los tres parten de la lista completa de ítems. B menciona el caso *online* solo en la introducción y en la revisión de literatura (sus referencias [3] y [6]); C lo deja como trabajo futuro (sección 7.2).
- **Contenedor ya empezado como dato de entrada.** Los tres arrancan de contenedores vacíos. Los movimientos de C reubican ítems entre bins ya armados, pero dentro de una misma corrida.
- **Centro de gravedad con tolerancia.** A no lo trata; B solo ordena por peso; C lo grafica sin medirlo. El benchmark que usa C sí trae instancias con balance de carga (Tabla 6.1, instancias 9 a 12).

---

## 6. Para ubicarse: el heurístico base con estas mismas palabras

No es una propuesta. Solo describe el heurístico base con el vocabulario de la tabla de la sección 4, para poder compararlo después. Fuente: `claude/v0-logic-and-test-scenarios.md`, sección 1, y `claude/ESTADO.md`, sección 3.

- **Tipo de método:** constructivo, una pasada, sin fase de mejora.
- **Unidad que decide:** un tipo de caja por vez (apila el mismo tipo mientras entra).
- **Espacio libre:** filas en el piso y columnas; una sola pila por columna.
- **Orden de entrada:** por tipo, una sola vez: prioridad de producto y después volumen de mayor a menor.
- **Regla de ubicación:** primer tipo del orden que entra; fila existente antes que fila nueva.
- **Orientación:** lado largo de la caja a lo largo de la PAG.
- **Apoyo:** la caja de arriba tiene que caber dentro de la base de la de abajo.
- **Peso y forma:** contorno de la PAG, tope de peso por PAG, payload y grupos de posiciones; al final corre la carga en bloque hacia el centro.
- **Varios contenedores:** toma las PAG de a una, en el orden dado, y no vuelve a una anterior dentro del mismo lote de producto.

---

## 7. Glosario

- **Heurística constructiva:** arma la solución agregando piezas de a una, sin volver atrás.
- **First Fit Decreasing (FFD):** ordenar de mayor a menor y poner cada ítem en el primer contenedor donde entra. **Best Fit Decreasing (BFD):** igual, pero eligiendo el contenedor donde sobra menos espacio.
- **Bottom-Left (BL) y Bottom-Left-Fill (BLF):** ubicar cada ítem lo más abajo posible, después lo más a la izquierda y al fondo; BLF además intenta rellenar huecos antes de subir de nivel.
- **Punto pivote, punto de esquina, punto extremo:** coordenadas candidatas donde apoyar la esquina de un ítem, generadas por los ítems ya colocados.
- **Espacio maximal:** prisma vacío que no se puede agrandar sin chocar con un ítem o con una pared. Varios pueden solaparse.
- **Método por capas:** llenar el contenedor con capas horizontales, en general de un solo tipo de caja.
- **Patrón:** receta fija de cuántas capas o cajas de cada tipo van en un contenedor.
- **GRASP:** repetir muchas veces una construcción golosa con algo de azar, cada una seguida de búsqueda local, y quedarse con la mejor. **Lista restringida de candidatos (RCL):** el grupo de mejores opciones entre las que se sortea en cada paso. **Reactive GRASP:** el tamaño de esa lista se ajusta solo según lo que vino funcionando.
- **Vecindario y movimiento:** un movimiento es un cambio chico sobre una solución (sacar, mover, intercambiar); el vecindario es todo lo que se alcanza con un tipo de movimiento.
- **VND (Variable Neighborhood Descent):** probar los vecindarios en un orden fijo; cuando uno mejora la solución, volver al primero; terminar cuando ninguno mejora.
- **Diversificación:** cambiar a propósito el punto de partida o las prioridades para salir de una solución trabada.
- **Recocido simulado (SA):** búsqueda local que al principio acepta empeoramientos con cierta probabilidad y la va bajando.
- **Razón de apoyo:** fracción de la base de un ítem que descansa sobre el piso o sobre otros ítems.
- **Problema online y offline:** en el offline se conoce toda la lista antes de empezar; en el online los ítems aparecen de a uno y hay que ubicarlos al llegar.

---

## 8. Referencias que citan estos papers y conviene tener a mano

No las leí; figuran en las listas de referencias de A, B o C. Las anoto porque son la base de lo que cada uno usa.

- **Base de B:** Harrath, Y. (2022). *A Three-Stage Layer-Based Heuristic (TSLBH) to Solve the 3D Bin-Packing Problem Under Balancing Constraint*. Journal of King Saud University, 34(8), parte B.
- **Base constructiva de C:** Parreño, F., Alvarez-Valdés, R., Tamarit, J. y Oliveira, J. (2008). *A maximal-space algorithm for the container loading problem*. INFORMS Journal on Computing, 20, 412-422.
- **Espacios maximales y puntos extremos (citado en A y en C; C le atribuye las dos ideas):** Crainic, T. G., Perboli, G. y Tadei, R. (2009). *TS2PACK: A two-level tabu search for the three-dimensional bin packing problem*. European Journal of Operational Research, 195(3), 744-760. En el proyecto ya aparece Crainic et al. (2008) citado a través de Paquay (2017).
- **GRASP:** Feo, T. y Resende, M. (1995). *Greedy randomized adaptive search procedures*. Journal of Global Optimization, 6, 109-133. **Reactive GRASP:** Prais, M. y Ribeiro, C. (2000). INFORMS Journal on Computing, 12, 164-176.
- **VND:** Hansen, P., Mladenović, N. y Moreno-Pérez, J. (2010). *Variable neighbourhood search: methods and applications*. 4OR.
- **Restricciones prácticas:** Bortfeldt, A. y Wäscher, G. (2013). *Constraints in container loading: a state-of-the-art review*. European Journal of Operational Research, 229(1), 1-20.
- **Benchmark de C:** Osaba, E., Villar-Rodriguez, E. y Romero, S. (2023). *Benchmark dataset and instance generator for real-world three-dimensional bin packing problems*. Data in Brief, 49, 109309.
- **Carga aérea:** Paquay, Schyns y Limbourg, formulación de programación entera para carga aérea (International Transactions in Operational Research, 2016; referencia 11 de A) y *Three Dimensional Bin Packing Problem applied to air cargo* (2011; referencia [4] de B). Paquay et al. (2016) ya está en la lista de referencias del proyecto.
- **Caso online (citados por B):** Ha, C. T., Nguyen, T. T., Bui, L. T. y Wang, R. (2017), heurística online para carga de contenedores en entornos dinámicos (EvoApplications 2017); Lixin, M. et al. (2024), algoritmo goloso online con fusión de indicadores (SPIE, vol. 13171).
- **Paletizado con restricciones prácticas (citados por A):** Gzara, F., Elhedhli, S. y Yildiz, B. C. (2020), *The Pallet Loading Problem: Three-dimensional Bin Packing with Practical Constraints*, European Journal of Operational Research; Elhedhli, S., Gzara, F. y Yildiz, B. (2019), *Three-Dimensional Bin Packing and Mixed-Case Palletization*, INFORMS Journal on Optimization, 1(4).
