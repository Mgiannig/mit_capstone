# Heurísticos: pseudocódigos del heurístico base y del heurístico con mejora

**Qué es.** Los dos heurísticos de la etapa uno, explicados y en pseudocódigo:

- **Heurístico base** (sección 2): el heurístico del D3, Algoritmo 1 del manuscrito. El algoritmo es el mismo; lo que cambia es cómo está explicado, para responder a las críticas del feedback del D3.
- **Heurístico con mejora** (sección 3): construir, destruir y reconstruir, con la carga llegando por camiones y usando el manifiesto (`DECISIONES.md` 29, 31 y 34).

Los pseudocódigos están presentados con el estilo de los papers de `papers heuristics/`; qué se tomó de cada uno está en la sección 4.

**Fuentes.** D3 = `deliverables/D3_analysis/Third deliverable 15 nov.docx`. Feedback = `FEEDBACK Third deliverable 15 nov_D3.docx` (comentarios de Mauricio Gamez; los números son los del archivo). M23 = `meetings/23-11-2026.txt`. Código = `uld_planner/src/uld_planner/packing/columns.py` (heurístico base) y `rebuild.py` (heurístico con mejora). El código no cambió.

**Nombres (6-dic-2026).** "Heurístico base" es el heurístico del D3 y "heurístico con mejora" es el que le suma la fase de mejora (destruir y reconstruir). Hasta el 6-dic se llamaban "versión 0" y "versión 2" (`DECISIONES.md` 52); el código y los nombres de archivos conservan `v0` y `v2`.

---

## 1. Definitions and notation

Van antes de los dos pseudocódigos, como pidió Mauricio (Feedback, comentario 22; M23).

### 1.1 Terms

| Term | Meaning |
|---|---|
| Heuristic | A method that builds a good solution quickly by following fixed rules. It does not guarantee the best possible solution |
| ULD (unit load device) | The pallet or container on which cargo is built before it goes into the aircraft |
| PAG | The type of ULD used here: a pallet with a base of 88 × 125 in. The usable base in the model is 303 × 210 cm |
| Position | One of the 22 places for a PAG on the main deck of the aircraft |
| Contour | One PAG to be built, together with the shape that its load must stay inside. One contour is built for each position. The shape is stepped: the higher the load, the narrower it has to be (figure in 2.2) |
| Box type | A kind of box, with its length, width, height, weight, product (flowers or blueberries) and priority |
| Length, width | Of a contour: the 303 cm side is the length and the 210 cm side is the width |
| Floor | The base of a contour. A box on the floor starts a column |
| Column | A stack of boxes. Its surface is the top face of its highest box. For a column just opened, the surface is the floor area taken for its first box |
| Row | A strip of the floor that crosses the contour along its width. Its columns stand side by side. The depth of a row, along the length of the contour, is that of its first box. Rows follow one another along the length |
| Plan | For every loaded box: its contour, its position inside the contour and its orientation |

### 1.2 Symbols

| Symbol | Meaning | Used in |
|---|---|---|
| T | Set of box types | Both |
| q_t | Number of boxes of type t still to be placed. It goes down by one each time a box of t is placed. What is left at the end are the boxes left unloaded | Algorithm 1 |
| L | The box types in the order in which the heuristic looks at them | Both |
| C = (c_1, …, c_n) | Contours, in loading order. Each has its stepped shape and its weight limit | Both |
| P | Payload: the total weight that the cargo of all the contours may reach | Both |
| S | Plan | Both |
| M | Manifest: number of boxes of each type on the flight. Known before the first truck | Algorithm 2 |
| b = 1, …, m | Trucks, in the order they arrive. Each truck is one batch. m = 1 is the full information case | Algorithm 2 |
| q^b | Number of boxes of each type on truck b. Known when the truck arrives. The trucks add up to M | Algorithm 2 |
| f | Boxes of the manifest that have not arrived yet: after truck b, M minus q^1, …, q^b | Algorithm 2 |
| S_b | Plan after truck b. S_0 is the plan before the first truck | Algorithm 2 |
| Fixed box, free box | When truck b is planned, the boxes of S_{b−1} are fixed (already built) and the boxes of truck b are free | Algorithm 2 |
| Stock | Boxes of the truck not yet placed | Algorithm 2 |
| R = (r_0, r_1, r_2) | Rules. A rule gives the order of the box types and the way a box is placed on a column | Algorithm 2 |
| a = (a_1, …, a_n) | Rule used to build each contour for the current truck | Algorithm 2 |

### 1.3 When a box fits

The pseudocodes ask whether a box fits on the floor or fits on a column. Each question means three tests. In the pseudocode they are the functions FITS-ON-FLOOR and FITS-ON-COLUMN (2.3).

A box **fits on the floor** of a contour when:

1. **Room.** Its base has room on the floor: in a row already open (the box is not deeper than the row and there is width left in the row), or in a new row after the last one (there is length left).
2. **Shape.** Standing there, the box stays inside the stepped shape of the contour.
3. **Weight.** With the box, the weight of the contour stays within its weight limit and the total weight stays within the payload P.

A box **fits on a column** when:

1. **Support.** Its base stays inside the surface of the column, so the box rests on its whole base.
2. **Shape.** On top of the column, the box stays inside the stepped shape of the contour.
3. **Weight.** As above. If a box type limits the weight it accepts on top, that limit holds too.

Boxes lie flat and may turn only around the vertical axis. On the floor, the orientation with the longer side along the length of the contour is tried first.

Notas sobre estas definiciones:

- La forma del contorno (base útil de 303 × 210 cm y cuatro franjas de ancho según la altura) sale del archivo del sponsor tal como lo transcribió el equipo en `sets_prueba_heuristico_v1.xlsx`. Que las franjas se angosten solo del lado exterior es interpretación del equipo y está pendiente de confirmar con Claudia (`PENDIENTES.md`, sección 3).
- El límite de peso de un contorno en las corridas del D3 es 6.804 kg (D3, sección 3.5).
- La definición de heurística es general. Para el manuscrito hace falta citarla de una fuente publicada.

---

## 2. Heurístico base: el del D3 (Algoritmo 1)

| Crítica | Dónde consta | Qué cambia en esta versión |
|---|---|---|
| "What is qt?" | Feedback, comentario 20; M23 | q_t está definida en 1.2 antes de usarse, y el pseudocódigo muestra cuándo baja |
| "Contour as well. What is that?" | Feedback, comentario 21 | Definido en 1.1, con una figura en 2.2 |
| "I think you have define notations before this pseudocode, otherwise, it will be super hard to understand what the code does" | Feedback, comentario 22; M23 | Toda la notación está en la sección 1, antes del pseudocódigo |
| Definir ULD y PAG: "Every single notation you use, you have to define it" | Feedback, comentarios 1 y 36 | Definidos en 1.1 |
| Describir qué es una heurística antes de hablar de ella | Feedback, comentario 14 | Definida en 1.1 |
| El funcionamiento no se entiende a partir del pseudocódigo; revisarlo línea por línea contra el código para que se entiendan los ciclos, las condiciones y las salidas. Chris compartió la tesis de Turín como referencia de estilo | M23 | Presentación con el estilo de esa tesis y de los otros papers (sección 4): las fases antes de la caja, cajas cortas, cada ciclo con su cierre y con una bandera que dice por qué termina, y la prueba de "fits" como función aparte. Hay una tabla línea por línea contra el código (2.7) y un ejemplo corrido (2.5) |
| "This algorithm has to be cited in the text" | Feedback, comentario 19 | Es del manuscrito: ver 2.8 |
| No justificar con el consejo de los advisors; decir "heuristic" | Feedback, comentarios 16, 17 y 18 | Es del manuscrito: ver 2.8 |

En el Algoritmo 1 del D3 había además dos cosas que complicaban la lectura y que acá cambian:

- Los dos ciclos `while` estaban anidados con condiciones largas, y no decían qué pasaba al salir. Ahora cada ciclo está en su propia caja (FILL y FILL-COLUMN) y dice por qué termina.
- La línea 13 (validar y reportar indicadores) no es parte del heurístico: es un paso posterior. Acá queda afuera del pseudocódigo.

### 2.2 Qué hace

El heurístico base es un heurístico constructivo y goloso: arma el plan caja por caja, cada caja va al primer lugar donde entra y no se vuelve atrás. Chris lo identificó como First Fit Decreasing (M23). Busca cargar la mayor cantidad posible del producto pedido, respetando la forma de cada contorno y los límites de peso.

Opera en tres fases:

1. **Sorting phase.** Los tipos de caja se ordenan una sola vez: primero por prioridad de producto y después de mayor a menor volumen.
2. **Filling phase.** Los contornos se llenan de a uno, en el orden dado. En cada contorno se abre una columna en el piso con el primer tipo de la lista que entra. Se apilan cajas de ese tipo mientras entren, y la columna se completa con el primer tipo de la lista que entre arriba. Se repite hasta que nada entra en el piso, y se pasa al contorno siguiente.
3. **Centering phase.** La carga de cada contorno se corre, en bloque, hacia el centro de la base.

El piso se llena por filas. Dentro de una fila, las columnas van una al lado de la otra a lo ancho. Cuando una caja no tiene lugar en las filas abiertas, se abre una fila nueva a continuación:

```
Floor of a contour seen from above (not to scale)

             width, 210 cm  ->
          +------+------+------+------+---+
  row 1   |  k1  |  k2  |  k3  |  k4  |   |    columns side by side
          +------+------+------+------+---+
  row 2   |  k5  |  k6  |                 |    a new row opens after the last one
          +------+------+-----------------+
          |                               |    free floor
          +-------------------------------+
  length, 303 cm, downward
```

Una columna sube hasta donde la deja la forma del contorno. Cuanto más alto, menos ancho hay:

```
Shape of a contour seen along its length (cm, not to scale)

  254 +-----------+
      |           |
  210 |           +-------+
      |                   |
  157 |                   +------+
      |                          |
  119 |                          +----+
      |                               |
    0 +-------------------------------+
      0          107     150    187  210   width
```

Por ejemplo, una columna que ocupa los primeros 50 cm del ancho puede llegar a 254 cm de alto. Una que termina a 200 cm del borde solo puede llegar a 119 cm.

### 2.3 Pseudocode

El Algoritmo 1 da el pseudocódigo del heurístico base. Llama a FILL, que llena un contorno. FILL llama a FILL-COLUMN, que apila una columna. Las dos usan las funciones FITS-ON-FLOOR y FITS-ON-COLUMN, que dicen si una caja entra (las tres pruebas de 1.3).

```
Algorithm 1 Greedy columns (stage one base heuristic)
Require: box types T with the quantities q_t to load; contours C = (c_1, ..., c_n) in loading order;
         payload P
Ensure:  plan S; quantities q_t left unloaded
 1: Sort the box types of T by product priority, then by decreasing volume, into the list L
 2: Initialize the plan S: every contour starts empty
 3: for each contour c in C, in loading order do
 4:    FILL(c, q, L)
 5: end for
 6: for each contour c in C do
 7:    Move the load of c as one block toward the center of the base, as far as the contour allows
 8: end for
 9: return S and the quantities q_t left
```

```
Function FILL(c, q, L)
Require: contour c; quantities q; ordered list L
Ensure:  c filled column after column; q updated
 1: finished <- False
 2: while finished = False do
 3:    opened <- False
 4:    for each box type t in L do
 5:       if q_t > 0 and FITS-ON-FLOOR(t, c) then
 6:          Open a new column k for t on the floor of c: in the first row with room for it,
             otherwise in a new row
 7:          FILL-COLUMN(k, t, c, q, L)
 8:          opened <- True
 9:          break
10:       end if
11:    end for
12:    if opened = False then
13:       finished <- True                # nothing more fits on the floor of c
14:    end if
15: end while
```

```
Function FILL-COLUMN(k, t, c, q, L)
Require: column k just opened for box type t in contour c; quantities q; ordered list L
Ensure:  k stacked until no box fits on it; q updated
 1: u <- t
 2: full <- False
 3: while full = False do
 4:    if q_u = 0 or FITS-ON-COLUMN(u, k, c) = False then
 5:       u <- None
 6:       for each box type v in L do
 7:          if q_v > 0 and FITS-ON-COLUMN(v, k, c) then
 8:             u <- v
 9:             break
10:          end if
11:       end for
12:    end if
13:    if u = None then
14:       full <- True                    # nothing more fits on k
15:    else
16:       Place one box of u on top of k  # the first box of k stands on the floor
17:       q_u <- q_u - 1
18:       Add the weight of the box to the weight of c and to the total weight
19:    end if
20: end while
```

```
Function FITS-ON-FLOOR(t, c)
Require: box type t; contour c
Ensure:  True if one box of t can stand on the floor of c
 1: if the base of the box has no room on the floor, neither in an open row nor in a new row then
 2:    return False
 3: end if
 4: if the box, standing there, goes beyond the stepped shape of c then
 5:    return False
 6: end if
 7: if the weight of c with the box exceeds its weight limit, or the total weight with the box exceeds P then
 8:    return False
 9: end if
10: return True
```

```
Function FITS-ON-COLUMN(u, k, c)
Require: box type u; column k of contour c
Ensure:  True if one box of u can go on top of k
 1: if the base of the box goes beyond the surface of k then
 2:    return False
 3: end if
 4: if the box, on top of k, goes beyond the stepped shape of c then
 5:    return False
 6: end if
 7: if the weight of c with the box exceeds its weight limit, or the total weight with the box exceeds P,
    or the boxes of k do not accept that weight on top then
 8:    return False
 9: end if
10: return True
```

El heurístico base es simple y rápido: tarda menos de un segundo por vuelo (`claude/baches-camiones-resultados.md`, 7.3). No garantiza el mejor plan posible. No mejora el plan después de armarlo y no dirige el centro de gravedad más allá del centrado. La validación de cada contorno (dentro del contorno, sin solapamiento, apoyo, peso y centro de gravedad) es un paso aparte, `validate.py`.

### 2.4 Cómo leerlo

**Algoritmo 1.**

- **Línea 1.** La lista L se arma una sola vez. Con las cajas de flor del D3, que tienen todas la misma prioridad, el orden es por volumen: full, half, third, quarter, eighth.
- **Líneas 3 a 5.** Cada contorno se llena una sola vez y en orden. Nunca se vuelve a un contorno anterior. Si las cajas se acaban antes del último contorno, FILL no encuentra nada que poner y los contornos que siguen quedan vacíos.
- **Líneas 6 a 8.** El centrado corre toda la carga del contorno junta, sin cambiar la posición de una caja respecto de otra. Acerca el centro de gravedad al centro de la base.
- **Línea 9.** Salen dos cosas: el plan y las cajas que no entraron. Una caja queda sin cargar cuando todos los contornos terminaron y todavía hay q_t > 0.

**FILL.**

- **Ciclo `while` (líneas 2 a 15).** Cada vuelta abre una columna nueva. Termina cuando una vuelta no pudo abrir ninguna (líneas 12 a 14). Eso pasa por una de cuatro razones: no queda piso, el contorno llegó a su límite de peso, se llegó al payload o no quedan cajas.
- **Ciclo `for` (líneas 4 a 11).** Recorre L en orden y se queda con el primer tipo que tiene cajas y entra en el piso. El `break` de la línea 9 corta la búsqueda: se abre una columna por vuelta.
- **Línea 6.** La columna se abre en la primera fila que tenga lugar. Si no hay, se abre una fila nueva a continuación de la última.

**FILL-COLUMN.**

- **Ciclo `while` (líneas 3 a 20).** Cada vuelta pone una caja en la columna. Termina cuando ningún tipo con cajas entra arriba (líneas 13 y 14).
- **Líneas 4 a 12.** Se sigue con el mismo tipo mientras entre. Solo cuando no entra otra caja de ese tipo, o se acabaron, se busca en L el primer tipo que entre arriba. Por eso una columna puede terminar con cajas más chicas encima.
- **Líneas 16 a 18.** Cada caja puesta descuenta uno de q_u y suma su peso.

Todos los ciclos terminan siempre: cada vuelta pone al menos una caja o levanta la bandera de salida, y las cajas son finitas.

### 2.5 Ejemplo

Un contorno PAG vacío y 23 cajas de tres tipos de la tabla 4.1 del D3: 5 full (100 × 50 × 21 cm), 12 half (100 × 25 × 21 cm) y 6 quarter (100 × 25 × 10,5 cm). Corrido con el código.

| Columna | Qué queda, de abajo hacia arriba | Altura final |
|---|---|---|
| 1 | 5 full y arriba 7 half | 252 cm |
| 2 | 5 half y arriba 6 quarter | 168 cm |

Paso a paso:

1. L = (full, half, quarter), de mayor a menor volumen (Algoritmo 1, línea 1).
2. El primer tipo con cajas que entra en el piso es full. Se abre la columna 1 (FILL, líneas 4 a 6).
3. Se apilan las 5 full. No quedan más (q = 0), así que se busca el primer tipo que entre arriba: half (FILL-COLUMN, líneas 4 a 12).
4. Se apilan half hasta 252 cm. La octava llegaría a 273 cm y el contorno termina a 254 cm. Quarter tampoco entra: llegaría a 262,5 cm. La columna 1 está llena (FILL-COLUMN, líneas 13 y 14).
5. De vuelta en FILL (línea 2): full ya no tiene cajas, y el primer tipo que entra en el piso es half. Se abre la columna 2 al lado de la 1, en la misma fila.
6. Se apilan las 5 half que quedaban. Arriba entran las 6 quarter.
7. No quedan cajas: la vuelta siguiente no abre ninguna columna y FILL termina (líneas 12 a 14).
8. El Algoritmo 1 centra la carga (líneas 6 a 8). Se cargaron las 23 cajas y no quedó ninguna afuera.

Para repetirlo, desde `uld_planner/`: `PYTHONPATH=src python research/pseudocode/ejemplo_v0.py`. Imprime caja por caja, en el orden en que se colocan.

### 2.6 Con arándanos

Como en el D3: antes de la línea 3 del Algoritmo 1 se colocan los pallets de arándano en los primeros contornos, según el modo de armado (exclusive o mixed). Después, las líneas 3 a 5 cargan las flores en el piso que queda alrededor. En el modo exclusive un contorno lleva un solo producto, así que a FITS-ON-FLOOR y a FITS-ON-COLUMN se les agrega esa condición. En el código: `_lots` y `_build_core` en `columns.py`.

### 2.7 Pseudocódigo contra código

Archivo: `uld_planner/src/uld_planner/packing/columns.py`, revisado el 1-dic-2026 contra mi copia, de nuevo después de renumerar las líneas del pseudocódigo. El archivo está en git y no se modificó.

| Pseudocódigo | Código |
|---|---|
| Algoritmo 1, línea 1 | `build`, línea 427; el orden es `_sort_key`, líneas 385 y 386 |
| Línea 2 | Líneas 410 a 412 |
| Líneas 3 a 5 | Líneas 435 y 436 |
| Líneas 6 a 8 | Líneas 464 a 467; el centrado es `_center`, líneas 332 a 359 |
| Línea 9 | Líneas 459 a 463 (cajas sin cargar) y 468 (plan) |
| FILL, líneas 1 a 3 | `_fill`, líneas 255 y 256 |
| FILL, líneas 4 y 5 | Líneas 257 a 259. Los tipos con cajas que el contorno admite por peso: `_candidates`, líneas 245 a 249 |
| FILL, línea 6 | `_open_column`, líneas 172 a 193: fila abierta, líneas 179 a 185; fila nueva, líneas 186 a 192 |
| FILL, línea 7 | Líneas 263 a 277. En el código el apilado está dentro de `_fill`, no en una función aparte |
| FILL, líneas 8 a 14 | Líneas 259 a 262 |
| FILL-COLUMN, línea 1 | Línea 263 |
| FILL-COLUMN, líneas 2 a 12 | Líneas 264 a 270 |
| FILL-COLUMN, líneas 13 y 14 | Líneas 276 y 277 |
| FILL-COLUMN, líneas 16 a 18 | Líneas 271 a 275; la colocación es `_put`, líneas 220 a 234 |
| FITS-ON-FLOOR, líneas 1 a 6 | `_open_column` y `_floor_y`, líneas 157 a 169; la forma del contorno es `fits`, líneas 47 a 55 |
| FITS-ON-FLOOR, líneas 7 a 9 | `_admits`, líneas 237 a 242, y `_Budget.takes`, líneas 143 a 154 |
| FITS-ON-COLUMN, líneas 1 a 6 | `_can_put`, líneas 204 a 217 |
| FITS-ON-COLUMN, líneas 7 a 9 | `_admits` y `_Budget.takes`, como arriba; el peso que aceptan las cajas de abajo, línea 207 |
| Filas y columnas | `_Row`, líneas 59 a 64; `_Column`, líneas 84 a 92 |

Cinco diferencias entre el pseudocódigo y el código, que no cambian el resultado en las corridas de calibración (22 posiciones fijas, contornos vacíos, flores solas):

- En el código, FILL-COLUMN, FITS-ON-FLOOR y FITS-ON-COLUMN no son funciones con ese nombre. El apilado está dentro de `_fill`, y las tres pruebas están repartidas entre las funciones de la tabla, con el peso primero.
- El código puede abrir contornos adicionales cuando quedan cajas, si se le pide (líneas 437 a 443). Con las 22 posiciones fijas no se usa.
- El código tiene un segundo modo, orden de llegada al azar (líneas 444 a 458), que no es el heurístico base.
- El código acepta contornos que llegan ya armados o cerrados. En las corridas llegan vacíos.
- El código tiene tres límites opcionales que las corridas no usan: un tope de altura de pila, límites de peso por grupo de posiciones y un tope de volumen total. Además, cuenta la tara de los contornos en uso contra el payload, y en las corridas la tara está en cero. Revisado en los tres lugares desde donde se corre: los escenarios del D3 (`src/uld_planner/scenarios.py`, líneas 35 y 39), los vuelos reales (`research/v2_design/checks.py`, línea 63) y los camiones (`research/batches/run.py`, líneas 73 y 143).

### 2.8 Sugerencias para el manuscrito

Son propuestas; la Sección 3 es de Mariano.

1. Poner la tabla de definiciones y símbolos antes del Algoritmo 1 (comentario 22).
2. Presentar el heurístico como en la tesis de Turín: un párrafo, la lista de fases, una oración que anuncie la caja y un párrafo de cierre. Con eso el Algoritmo 1 queda citado en el texto antes de aparecer (comentario 19).
3. Explicar las tres pruebas de "fits" antes del pseudocódigo. En el D3 están después.
4. Sacar la validación del pseudocódigo. Ya está descrita en la sección 3.6 del D3.
5. Reemplazar "Based on the advice given by the advisor team" por las fuentes publicadas que ya están en ese párrafo (comentario 17).
6. Decir "heuristic" donde dice "algorithm" (comentarios 16 y 18).
7. Agregar un ejemplo chico como el de 2.5, o las dos figuras de 2.2.
8. De paso: en la sección 3.5 del D3 hay dos erratas, "peach one" y "eedge".

---

## 3. Heurístico con mejora: construir, destruir y reconstruir (Algoritmo 2)

Es el heurístico con mejora como quedó definido el 1-dic. Es el mismo algoritmo de `claude/heuristico-v2-diseno.md` (sección 4), con dos cambios de presentación: el manifiesto es una entrada fija y se agrega el recorrido de los camiones. No incluye seguir un plan armado de antemano (Algoritmo 3 del diseño), que quedó fuera de la comparación de la entrega final.

### 3.1 Qué hace

El heurístico con mejora toma el heurístico base y le agrega una fase de mejora. Trabaja camión por camión: lo que armaron los camiones anteriores no se mueve. Antes del primer camión conoce el manifiesto, que dice cuántas cajas de cada tipo trae el vuelo; no sabe cuándo llega cada camión ni qué trae cada uno. Usa el manifiesto para no acomodar un camión de una forma que le quite lugar a lo que falta llegar. Busca lo mismo que el heurístico base, cargar la mayor cantidad posible del producto pedido, y además usar menos contornos.

Para cada camión que llega, opera en dos fases:

1. **Construction phase.** Las cajas del camión se arman con el heurístico base sobre lo que ya está armado.
2. **Improvement phase (destroy and rebuild).** Para cada contorno, en orden, se prueba rearmarlo con otra regla: las cajas de ese camión que están en ese contorno y en los siguientes vuelven al stock y se arman de nuevo. Cada prueba se juzga por cómo terminaría el vuelo: sobre el plan de prueba se arma todo lo que, según el manifiesto, falta llegar, como si viniera en un último camión, y se compara ese final proyectado y no el plan a medio hacer. Si la prueba es mejor, reemplaza al plan; si no, se descarta. Se repite hasta que ninguna prueba mejora.

Cuando termina la fase de mejora, el plan del camión queda fijo y se espera el siguiente. La proyección solo sirve para comparar: lo que falta llegar se vuelve a planificar cuando llega de verdad.

Las tres reglas:

- r_0 (base heuristic, Algorithm 1): types by product priority, then decreasing volume; one stack per column.
- r_1: same order; a box smaller than the surface it stands on leaves the rest of that surface free for more stacks.
- r_2: types by product priority, then decreasing base area, then decreasing height; stacks as in r_1.

Los dos vecindarios:

- ONE: change the rule of one contour.
- TAIL: change the rule of one contour and of all the contours after it.

### 3.2 Pseudocode

El Algoritmo 2 da el pseudocódigo del heurístico con mejora. Recorre los camiones y llama a PLAN-TRUCK para cada uno. PLAN-TRUCK arma el camión con CONSTRUCT (fase de construcción), prueba las reconstrucciones y las compara con BETTER (fase de mejora). CONSTRUCT llena cada contorno con FILL-EXT, que es FILL del Algoritmo 1 con dos agregados. FITS-ON-FLOOR y FITS-ON-COLUMN son las de 2.3.

```
Algorithm 2 Destroy and rebuild for a flight that arrives by trucks (stage one heuristic with improvement)
Require: manifest M; initial plan S_0; contours C = (c_1, ..., c_n) in loading order; payload P;
         rules R = (r_0, r_1, r_2); trucks b = 1, ..., m with quantities q^b,
         each known only when it arrives
Ensure:  plan S_m; boxes left unloaded; rule kept for each contour
 1: Initialize f <- M                                 # nothing has arrived yet
 2: for each truck b = 1, ..., m, in order of arrival do
 3:    f <- f - q^b                                   # boxes of the manifest still to arrive
 4:    S_b <- PLAN-TRUCK(S_{b-1}, q^b, f)             # the boxes of S_{b-1} are fixed
 5: end for
 6: return S_m
```

```
Function PLAN-TRUCK(S, q, f)
Require: plan S already built (its boxes are fixed); quantities q of the truck; boxes f still to arrive
Ensure:  plan with the boxes of the truck built on top of S
 1: Initialize a <- (r_0, ..., r_0)                   # one rule per contour
 2: S* <- CONSTRUCT(S, q, a, f)                       # construction phase: base heuristic on what is already built
 3: improved <- True
 4: while improved = True do                          # improvement phase: destroy and rebuild
 5:    improved <- False
 6:    for each neighborhood N in (ONE, TAIL) do
 7:       for i <- 1 to n do
 8:          for each rule r in R do
 9:             a' <- a with r in contour c_i if N = ONE, or in contours c_i, ..., c_n if N = TAIL
10:             if a' differs from a then
11:                S' <- CONSTRUCT(S, q, a', f)       # contours c_i, ..., c_n are destroyed and rebuilt
12:                if BETTER(S', S*, f) then
13:                   a <- a'
14:                   S* <- S'
15:                   improved <- True
16:                end if
17:             end if
18:          end for
19:       end for
20:       if improved = True then
21:          break                                    # back to neighborhood ONE
22:       end if
23:    end for
24: end while
25: return S*                                         # the boxes of this truck are fixed from now on
```

```
Function CONSTRUCT(S, q, a, f)
Require: plan S (its boxes are fixed); quantities q; rule a_i for each contour; boxes f still to arrive
Ensure:  plan S' with the boxes of q built on top of S; boxes of q left unloaded
 1: S' <- copy of S                                   # the free boxes are not in S': this is the destroy step
 2: stock <- q
 3: for i <- 1 to n do
 4:    FILL-EXT(c_i, stock, a_i)
 5: end for
 6: for each contour c of S' that holds no fixed box do
 7:    if f is empty or c takes no more of the stock then
 8:       Move the load of c as one block toward the center of the base, as far as the contour allows
 9:    end if
10: end for
11: return S' and the stock left
```

```
Function FILL-EXT(c, stock, r)
Require: contour c; stock; rule r
Ensure:  c filled; stock updated
 1: Sort the box types by product priority, then by the order of rule r, into the list L
 2: Initialize the queue Q with the columns of c built by earlier trucks   # empty when c holds no fixed box
 3: finished <- False
 4: while finished = False do
 5:    while Q is not empty do
 6:       k <- first column of Q; remove it from Q
 7:       while there is a type v in L with stock and FITS-ON-COLUMN(v, k, c) do
 8:          u <- the type on top of k if one more box of it fits; otherwise the first such type in L
 9:          Place one box of u on k; update the stock, the weight of c and the total weight
10:          if r allows side by side stacks and the box is smaller than the surface it was placed on then
11:             Add to Q the free part of that surface as new columns: the strip beside the box
                and the strip behind it
12:          end if
13:       end while
14:    end while
15:    if there is no type t in L with stock and FITS-ON-FLOOR(t, c) then
16:       finished <- True                            # nothing more fits on the floor of c
17:    else
18:       t <- the first such type in L
19:       Place one box of t on the floor of c, in the first row with room for it, otherwise in a new row
20:       Add the column that this box starts to Q
21:    end if
22: end while
```

```
Function BETTER(S', S, f)
Require: two plans S' and S for the same truck; boxes f still to arrive
Ensure:  True if S' is better than S
 1: if f is not empty then                            # judge by the projected end of the flight
 2:    E' <- CONSTRUCT(S', f, (r_0, ..., r_0), empty) # f as one last truck on top of S'
 3:    E <- CONSTRUCT(S, f, (r_0, ..., r_0), empty)   # and on top of S
 4: else
 5:    E' <- S'
 6:    E <- S
 7: end if
 8: for each criterion (a) to (e), in this order do
 9:    if S' is better than S on the criterion then
10:       return True
11:    end if
12:    if S' is worse than S on the criterion then
13:       return False
14:    end if
15: end for
16: return False                                      # equal on every criterion

Criteria:
 (a) product of the truck loaded in S' and in S, class by class in loading order
     (flowers in full box equivalents, blueberries in kg): more is better
 (b) product of f loaded in E' and in E, in the same units: more is better
 (c) contours of E' and of E with the center of gravity outside the tolerance: fewer is better
 (d) contours in use in E' and in E: fewer is better
 (e) cargo volume in the last contour in use of E' and of E: less is better
```

En las líneas 2 y 3 de BETTER, CONSTRUCT recibe el plan de prueba como estado inicial (sus cajas quedan fijas), lo que falta llegar como si fuera un camión más y, como cuarto argumento, "empty": después de ese camión no quedaría nada por llegar.

FILL-EXT hace lo mismo que FILL del Algoritmo 1 y agrega dos cosas: retoma las columnas que dejaron los camiones anteriores (línea 2) y, con las reglas r_1 y r_2, arma pilas lado a lado (líneas 10 a 12). Con la regla r_0 y sin camiones anteriores arma lo mismo que FILL, caja por caja (hay un test).

El heurístico con mejora nunca devuelve, para un camión, un plan peor que el de su fase de construcción, según BETTER. Con el manifiesto tarda, en promedio, entre 22 y 39 segundos por vuelo (`claude/baches-camiones-resultados.md`, 7.3, tabla 13). No garantiza el mejor plan posible: llega a un óptimo local, y el final proyectado es una estimación (3.5).

### 3.3 Notas para leerlo contra el código

- **Línea 11 de PLAN-TRUCK.** CONSTRUCT arma todo el camión de nuevo a partir de lo ya armado. Los contornos anteriores a c_i salen idénticos, porque se arman en el mismo orden, con las mismas reglas y del mismo stock. En los hechos, lo que se destruye y se reconstruye es de c_i en adelante.
- **Línea 7 de PLAN-TRUCK.** El código saltea los contornos a los que no llega ninguna caja del camión y los que están cerrados. No cambia el resultado: ahí ninguna regla puede colocar nada.
- **Línea 4 de PLAN-TRUCK.** El ciclo termina solo, porque cada cambio aceptado mejora el plan y las combinaciones de reglas son finitas. El código tiene además un tope de 50 pasadas como resguardo (`max_sweeps`).
- **Línea 7 de CONSTRUCT.** "f is empty" quiere decir que es el último camión. El código no lo deduce del manifiesto: lo recibe de quien lo llama (el argumento `final`). Con un manifiesto exacto las dos cosas coinciden.
- **Línea 2 de FILL-EXT.** Solo se retoman columnas cuya caja de arriba es del mismo producto que el que se está cargando.
- **Línea 10 de FILL-EXT.** No se divide una columna cuyas cajas limitan el peso que aceptan encima.
- **BETTER, líneas 1 a 7.** La proyección no cambia el plan: solo sirve para puntuarlo. El código la hace una vez por plan, al construirlo, y guarda el puntaje; no la repite en cada comparación.
- **BETTER, líneas 8 a 16.** El código guarda los cinco criterios como una lista de números por plan y compara las dos listas de izquierda a derecha.
- **Con arándanos.** Los pallets van primero, colocados por el heurístico base; las líneas 3 a 5 de CONSTRUCT cargan después las flores. La mejora no mueve los pallets (hay un test).
- **Validación.** Como en el heurístico base, cada contorno se valida al informar el plan (`validate.py`).

### 3.4 Pseudocódigo contra código

Archivo: `uld_planner/src/uld_planner/packing/rebuild.py`. Las líneas son las del archivo como quedó el 30-nov-2026; las revisé el 1-dic contra mi copia, de nuevo después de renumerar las líneas del pseudocódigo.

| Pseudocódigo | Código |
|---|---|
| Algoritmo 2, línea 1 | `Planner.__init__`, línea 258: guarda el manifiesto como lo que falta llegar |
| Algoritmo 2, líneas 2, 4 y 5 | Quien usa el planificador llama a `Planner.add_batch` una vez por camión. En las corridas: `research/batches/run.py`, `run_sequence`, líneas 147 a 155 |
| Algoritmo 2, línea 3 | Línea 340 (lo que falta después de este camión) y líneas 410 a 413 (descuenta del manifiesto lo que trajo el camión) |
| PLAN-TRUCK, líneas 1 y 2 | `Planner.add_batch`, líneas 378 y 379 |
| PLAN-TRUCK, líneas 3 a 5 y 24 | Líneas 382 a 385 |
| PLAN-TRUCK, línea 6 | Línea 386 |
| PLAN-TRUCK, línea 7 | Líneas 387 a 390 y 401 (incluye el salteo de `_worth_trying`, líneas 361 a 367) |
| PLAN-TRUCK, líneas 8 a 10 | Líneas 391 a 394 |
| PLAN-TRUCK, línea 11 | Línea 395 |
| PLAN-TRUCK, líneas 12 a 16 | Líneas 397 a 400 |
| PLAN-TRUCK, líneas 20 a 22 | Líneas 402 y 403 |
| PLAN-TRUCK, línea 25 | Línea 409 |
| CONSTRUCT, líneas 1 y 2 | `Planner._construct`, líneas 268 a 273 y 291 |
| CONSTRUCT, líneas 3 a 5 | Líneas 301 a 303 |
| CONSTRUCT, líneas 6 a 10 | Líneas 319 a 329 |
| CONSTRUCT, línea 11 | Líneas 330 a 332 |
| FILL-EXT, línea 1 | `ranked`, líneas 280 y 281 |
| FILL-EXT, línea 2 | Línea 302 y línea 189 |
| FILL-EXT, líneas 3 a 6 | Líneas 190 a 192 |
| FILL-EXT, líneas 7 a 9 | `stack`, líneas 170 a 187 |
| FILL-EXT, líneas 10 a 12 | `_put`, líneas 147 a 155 |
| FILL-EXT, líneas 15 a 21 | Líneas 193 a 204 |
| BETTER, líneas 1 a 7 | `Planner._evaluate`, líneas 334 a 348: lo que falta llegar, línea 340; la proyección, líneas 342 a 346 |
| BETTER, criterios (a) a (e) | `Planner._score`, líneas 351 a 359; con proyección el puntaje se arma en la línea 347 |
| BETTER, líneas 8 a 16 | La comparación es la línea 397 |
| Reglas r_0, r_1, r_2 | `V0`, `SPLIT`, `AREA`, líneas 65 a 67; órdenes en `ORDERS`, líneas 73 a 79 |

La geometría (si una caja entra en el contorno, abrir una columna en el piso, apoyar una caja) es la de `columns.py`, sin cambios.

Cómo se usa en el código: `Planner(..., manifest=M)` y después `add_batch(q, final=...)` por cada camión, con `final=True` en el último.

### 3.5 Qué garantiza y qué supone

**Garantiza** (cada punto tiene un test en `uld_planner/tests/test_rebuild.py`):

- Con un solo camión y la regla r_0 en todos los contornos, el plan es el del heurístico base, caja por caja.
- Para cada camión, el plan final nunca es peor que el de la fase de construcción, según el criterio de BETTER (es decir, según el final proyectado).
- Las cajas de camiones anteriores quedan en el mismo lugar.
- Toda caja queda cargada o informada como no cargada; los camiones suman el total.
- La misma entrada da el mismo plan. No hay sorteos.

**No garantiza:**

- Que el plan sea óptimo. Es un óptimo local y depende del orden en que se recorren los contornos y las reglas.
- Que el resultado final del vuelo sea mejor en cada orden de llegada. La proyección supone que lo que falta llega todo junto y se arma con la regla base; es una estimación. En las corridas el resultado fue igual o mejor en PAG en todos los órdenes y mejor en promedio en lugar libre, no en cada orden (`claude/baches-camiones-resultados.md`, 5.3).

**Supone:**

- Que quienes arman las PAG pueden leer el manifiesto antes del primer camión (Mariano, 1-dic; `DECISIONES.md` 34).
- Que el manifiesto es exacto. No está medido qué pasa si llega más o menos carga que la del manifiesto; es una pregunta abierta para Claudia (`PENDIENTES.md`, sección 3).

**Pendiente de los advisors:** el orden de los criterios (a) a (e) de BETTER. El orden entre el centro de gravedad y la cantidad de contornos es una propuesta de Claude; la función objetivo no quedó fijada en la reunión del 23-nov (`PENDIENTES.md`, sección 4).

---

## 4. El estilo: qué se tomó de los papers

Los pseudocódigos de este archivo siguen la forma de presentar de los papers de `papers heuristics/`, con la página 32 de la tesis como modelo principal. De los papers se tomó la forma. No se tomó texto ni pseudocódigo: los algoritmos de este archivo son los del código del proyecto.

### 4.1 De la tesis de Turín

Zanchetta, R., *3D Bin Packing: A New Heuristic Approach for Real-Case Scenarios*, tesis de maestría, Politecnico di Torino, año académico 2024-2025 (`heuristic 3d packing.pdf`). Es la que compartió Chris como referencia de estilo (M23). Las páginas son las del PDF; la numeración impresa es dos menos.

| Dónde, en la tesis | Qué hace | Dónde está acá |
|---|---|---|
| Página 32, First Fit Decreasing | Abre con un párrafo que dice qué es el heurístico y qué busca. Sigue con la frase "operates in two main phases" y una lista numerada: cada fase con su nombre en negrita y una oración | 2.2 y 3.1 |
| Página 32 | Una oración presenta el pseudocódigo antes de la caja | Primer párrafo de 2.3 y de 3.2 |
| Página 33, Algoritmo 1 | Caja con el título "Algorithm N" y un nombre; entradas en `Require` y salida en `Ensure`; una acción por línea, en inglés llano; palabras clave en negrita | Todas las cajas |
| Página 33 | Cada `for` y cada `if` cierra con su `end for` o `end if` | Todas las cajas |
| Página 33 | Una bandera con nombre guarda si el ítem se pudo colocar, y de ella depende el paso siguiente | `finished`, `opened` y `full` (2.3); `improved` y `finished` (3.2) |
| Página 33 | Después de la caja, un párrafo dice qué da el heurístico y que no garantiza el óptimo | Último párrafo de 2.3 y de 3.2 |
| Página 51, Algoritmo 9, y página 55, Algoritmo 10 | La construcción y la mejora van en cajas separadas, con `Input` y `Output`. La mejora usa una bandera `improved`, una función aparte que dice si una solución es mejor que otra, y vuelve al primer vecindario cuando encuentra una mejora | PLAN-TRUCK y BETTER (3.2). El heurístico con mejora ya funcionaba así; ahora está escrito de la misma manera |

### 4.2 De Zuo, Liu y Chan

Zuo, Q., Liu, X. y Chan, W. K. V., *A Constructive Heuristic Algorithm for 3D Bin Packing of Irregular Shaped Items* (`2206.15116v1.pdf`), páginas 6 y 7.

| Qué hace el paper | Dónde está acá |
|---|---|
| El texto anuncia cada caja antes de mostrarla, con la fórmula "gives the pseudo-code of" | Primer párrafo de 2.3 y de 3.2 |
| Todas las líneas de la caja van numeradas | Todas las cajas |
| La prueba de si un ítem entra es un algoritmo aparte (su Algoritmo 2), que devuelve verdadero o falso | FITS-ON-FLOOR y FITS-ON-COLUMN (2.3) |

### 4.3 De Krisadee y Jindaluang

Krisadee, S. y Jindaluang, W., *An Improvement of a Heuristic Algorithm for 3D Bin-Packing Problem*, ICSEC 2024 (`An_Improvement_of_a_Heuristic_Algorithm_for_3D_Bin-Packing_Problem.pdf`).

- El texto explica cada caja citando sus números de línea. Es lo que hacen 2.4 y 3.3.
- Su Algoritmo 2 (página 3; es la única caja de ese paper que se revisó) marca los bloques con sangría, sin líneas de cierre, y lleva mucha notación. No se tomó de modelo: los revisores pidieron que el pseudocódigo se entienda sin conocer la notación de antemano.

### 4.4 Qué no se tomó y qué queda distinto

- El Algoritmo 10 de la tesis acepta al azar, con cierta probabilidad, soluciones que no mejoran. El heurístico con mejora no tiene sorteos.
- Las cajas de este archivo van en bloques de código, que no admiten negrita. En el manuscrito las palabras clave irían en negrita, como en la tesis.
- Solo las dos cajas principales se llaman "Algorithm" (1 y 2), para no cambiar la numeración que ya usan el D3 y los otros docs. Las demás son funciones, con los nombres en mayúsculas que ya usaba `claude/heuristico-v2-diseno.md`. En el manuscrito se pueden numerar todas seguidas, como hace la tesis.

---

## 5. Dónde está lo demás

| Tema | Archivo |
|---|---|
| Algoritmo 1 como se entregó en el D3, con su explicación | D3, sección 3.5 |
| Papers que sirvieron de modelo para el estilo | `papers heuristics/`; qué se tomó de cada uno, sección 4 |
| Por qué el heurístico con mejora es así, qué se tomó de los papers para el algoritmo, referencias para citar | `claude/heuristico-v2-diseno.md`, secciones 1, 2 y 9 |
| Resultados por camiones y comparación de la entrega final | `claude/baches-camiones-resultados.md`, secciones 0 y 5.3 |
| Seguir un plan armado con el manifiesto (fuera de la entrega final) | `claude/heuristico-v2-diseno.md`, Algoritmo 3; `claude/baches-camiones-resultados.md`, sección 6 |
| Ejemplo del heurístico base | `uld_planner/research/pseudocode/ejemplo_v0.py` |
| Tests | `uld_planner/tests/test_columns.py` (heurístico base), `test_rebuild.py` y `test_batches.py` (heurístico con mejora) |
