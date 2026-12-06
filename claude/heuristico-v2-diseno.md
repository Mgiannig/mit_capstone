# Heurístico con mejora: diseño y pseudocódigo

Escrito el 29-nov-2026 por Claude, a pedido de Mariano. Actualizado el 30-nov-2026: un bache es un camión, uso del manifiesto (2.5, 2.8 y Algoritmo 3), lectura de los papers de VNS y ALNS (1.2 y sección 9) y resultados por camiones (6.5). El 1-dic-2026 cambiaron los puntos 2 y 5 de la sección 8 (decisiones de ese día) y la cuenta de tests (6.1 y sección 10).
Original: `claude/heuristico-v2-diseno.md` en la carpeta del proyecto. Copia: doc `claude/heuristico-v2-diseno.md` del Project.

**Qué es.** El diseño del heurístico con mejora de la etapa uno: el heurístico base del D3 más una fase de mejora que destruye y reconstruye PAG. Trae el pseudocódigo y lo que se validó con un prototipo y tests. No es texto para el manuscrito (la Sección 3 la redacta Mariano); el pseudocódigo va en inglés para poder llevarlo.

**Fuentes.** M23 = `meetings/23-11-2026.txt`. D3 = `deliverables/D3_analysis/Third deliverable 15 nov.docx`. Papers = `papers heuristics/RESUMEN_papers_heuristicas.md`. Código = `uld_planner/src/uld_planner/packing/`. Los números de las secciones 6.2 a 6.4 salen de `uld_planner/research/v2_design/resultados.md`, que genera `checks.py`; los de la sección 6.5, de `uld_planner/research/batches/resultados.md`, que generan `run.py` y `report.py`. Ninguno está escrito a mano.

**Nombre.** Hasta el 29-nov `ESTADO.md` lo llamaba "versión 1"; ese día Mariano pidió llamarlo "versión 2" y el 6-dic, heurístico con mejora (`DECISIONES.md` 28 y 52). El heurístico del D3, que hasta el 6-dic se llamaba "versión 0", es el heurístico base. El nombre de este archivo, el código (`build_v2`, la regla `V0`) y los nombres de archivos conservan `v0` y `v2`. No tiene relación con la "versión 1" de mapa de alturas que se borró el 24-nov.

---

## 0. Resumen

1. **El heurístico base no se toca.** Pasa a ser la fase 1 del heurístico con mejora. Con un solo bache y la regla base, el heurístico con mejora arma lo mismo que el heurístico base, caja por caja, en las ocho corridas de calibración del D3 (hay un test).
2. **Fase 2, la mejora.** Para cada PAG, en orden, se prueba reconstruirla con otra regla. Las cajas de esa PAG y de las que siguen vuelven al stock, se reconstruye, y el plan nuevo reemplaza al mejor solo si es mejor. Si no, se conserva el anterior.
3. **Dos reglas nuevas,** como pidió Mauricio: una cambia la colocación (pilas lado a lado sobre una caja más grande) y la otra cambia además el orden (base más grande primero).
4. **Baches.** Un bache es un camión. Lo que armaron los camiones anteriores es el estado inicial y no se mueve. La mejora solo destruye cajas del camión que acaba de llegar.
5. **Manifiesto (30-nov).** Quienes arman las PAG saben cuántas cajas de cada tipo trae el vuelo, aunque no cuándo llegan. Con ese dato, cada reconstrucción se juzga por cómo terminaría el vuelo y no solo por cómo queda el plan después de este camión (2.5).
6. **Cuánto mejora con el catálogo del D3 e información completa: poco.** En R1 carga todo, igual que el heurístico base, y en C4 usa 18 PAG en vez de 19. En R2 carga entre 20 y 70 cajas extra más, que son entre 0,3 y 0,7 puntos de volumen (sección 6.2).
7. **Por camiones (30-nov; 30 órdenes de llegada por vuelo, un camión por poscosecha).** El heurístico base usa una PAG más que con información completa en C2 y en C3. El heurístico con mejora y manifiesto usa las PAG de información completa en C1 y C3 en los 30 órdenes y en C2 y C4 en 17 de 30, y deja lugar para entre 45 y 109 cajas extra más que el heurístico base, según el vuelo (sección 6.5).
8. **Dónde mejora más con información completa (exploratorio, no para el manuscrito).** Con los tamaños reales de caja: en C1 carga 4.249 de 4.255 cajas contra 4.048, y en C3 y C4 usa una PAG menos (sección 6.4).
9. **Costo.** Con información completa, entre 7 y 23 segundos por vuelo. Por camiones, entre 9 y 16 sin el manifiesto y entre 22 y 39 con él. El heurístico base tarda 0,1.
10. **Quedan decisiones abiertas** (sección 8). La más importante: el orden del criterio "mejor", porque los advisors no fijaron la función objetivo.

---

## 1. De qué parte el diseño

### 1.1 Lo que pidieron los advisors y cómo se toma

| Pedido (M23) | Cómo lo toma el diseño |
|---|---|
| Conservar la mejor solución; desarmar dentro del algoritmo la asignación de una PAG y reconstruirla con otro orden o regla; si sale peor, conservar la anterior (Mauricio) | Fase 2: Algoritmo 2, líneas 3 a 13 |
| Una o dos reglas adicionales (Mauricio) | Dos: SPLIT cambia la colocación; AREA cambia el orden |
| Mejora acotada a la ULD que se está armando (Chris) | El movimiento se define sobre una PAG. Como las PAG se arman en orden y comparten el stock, las que siguen se reconstruyen con la regla que ya tenían (2.4) |
| "Destruir y armar otra vez el bache" (nota de Mariano) | Vecindario TAIL aplicado desde la primera PAG |
| ¿Se puede romper una PAG ya armada y reasignar sus cajas a otras, dentro del bache? (nota de Mariano) | Sí, para las cajas del bache en curso. Las de baches anteriores no se mueven |
| Lo que hay antes es el estado inicial; se optimiza el bache que llega; la suma de los baches da el total (Mauricio) | El plan anterior es entrada del algoritmo; un test comprueba que los baches suman |
| No elegir una regla universal; informar el rendimiento de cada operador (Mauricio) | Cada PAG queda con la regla que le sirvió. El informe cuenta las reconstrucciones aceptadas por vecindario y regla, y la proporción de PAG armadas con cada regla |
| Hacer por lo menos lo mismo que el sponsor | Dentro de un bache, la fase 2 nunca devuelve un plan peor que el de la fase 1 |
| Mostrar constructivo contra constructivo más mejora; número de ULD y de cajas | El informe guarda el puntaje antes y después de la mejora, por bache |
| No borrar lo existente | `columns.py` queda igual; el Algoritmo 1 del D3 sigue valiendo |
| Definir la notación antes de usarla; revisar el pseudocódigo línea por línea contra el código | Secciones 3 y 5 |
| Salida para quien arma: tipo y posición de las cajas | La hoja de armado que ya existe (`metrics.build_instructions`) funciona con los planes del heurístico con mejora (hay un test) |
| VNS y ALNS como fuentes de ideas (Chris) | La búsqueda es un descenso por vecindarios variables sobre movimientos de destruir y reconstruir. Qué se tomó de cada paper: 1.2 y sección 9 |
| Llegadas por lotes con anticipación: se conoce la composición futura y se puede reservar lugar (Mauricio, escenario 3). Quienes arman las PAG tienen el manifiesto del vuelo (Mariano, 30-nov) | Con el manifiesto, cada reconstrucción se juzga por cómo terminaría el vuelo (2.5). Además se puede armar el plan de antemano y seguirlo (2.8, Algoritmo 3) |

### 1.2 Lo que toma de los papers

| Paper | Qué se toma | Qué no |
|---|---|---|
| Zanchetta (tesis) | La estructura constructiva más mejora. La mecánica del descenso: lista ordenada de vecindarios, volver al primero cuando hay una mejora, guardar la mejor solución (su Algoritmo 10). De sus movimientos, "eliminar el bin menos ocupado" quedó dentro del criterio: menos PAG en uso y menos carga en la última | Aceptar empeoramientos con probabilidad 0,1. M23 pide conservar la anterior si la nueva es peor, y así el método queda determinista |
| Zuo, Liu y Chan | Ordenar por área de base de mayor a menor: es la regla AREA. Su idea de que cada caja colocada abre puntos nuevos al costado, al frente y encima: SPLIT hace lo mismo, pero solo sobre la cara superior de la caja de abajo, para que el apoyo siga siendo completo | La compresión de los ítems |
| Krisadee y Jindaluang | Su observación de que seguir con el mismo patrón cuando un tipo se agotó deja huecos: es lo que le pasa al heurístico base en las PAG donde cambia el tipo de caja | Los patrones por capas. Su criterio de elegir según el stock que queda se probó como orden ("STOCK") y no quedó entre las dos reglas (6.3) |
| Pisinger y Røpke (2010) y Ropke y Pisinger (2006): LNS y ALNS | El marco: destruir una parte de la solución y repararla con la heurística golosa que ya existe; aceptar solo mejoras; registrar qué dio cada regla | Elegir las reglas por ruleta con pesos que se ajustan. Con dos reglas nuevas se prueban todas |
| Mladenović y Hansen (1997) y la revisión de Brimberg y otros (2023): VNS | El cambio sistemático de vecindario, del más chico al más grande, volviendo al primero después de cada mejora (es el descenso llamado VND) | La sacudida al azar. El método queda determinista |

Los tres primeros están en `papers heuristics/RESUMEN_papers_heuristicas.md`. Los de LNS, ALNS y VNS, con lo que pude leer completo y lo que no, en `papers heuristics/RESUMEN_VNS_ALNS.md` (30-nov).

### 1.3 Qué le pasa hoy al heurístico base

Fuente: `uld_planner/calibration/resultados_v0_completa.json` (corridas R1, lo que voló).

- **Las PAG de un solo tipo de caja salen todas iguales.** En C1, 19 de las 21 PAG tienen 91,3% de llenado; en C2, 17 de 20 tienen 93,6%. Ahí no hay nada que una regla de orden pueda cambiar.
- **Donde cambia el tipo de caja, la PAG queda menos llena.** En C1 hay una PAG con 88,4%; en C2, dos con 92,3%. Coincide con el límite conocido del heurístico base, una sola pila por columna: si una caja angosta sigue arriba de una ancha, el resto de esa superficie queda vacío hasta el techo. La regla SPLIT recupera ese espacio (6.3).
- **La última PAG puede abrirse para muy poco.** En C4 el heurístico base abre la PAG 19 para 4 cajas (0,8% de llenado).
- **El centro de gravedad no se dirige.** Una PAG queda fuera de la tolerancia en C1 y otra en C3 (10,6% y 12,7% de desvío contra 10%). En las dos es la última, a medio llenar; eso lo vi corriendo el heurístico base, porque el archivo solo da la cantidad de PAG y el desvío máximo.

Las dos reglas nuevas apuntan a los dos primeros problemas, y el criterio de comparación al tercero. El cuarto queda medido pero sin resolver (sección 7).

---

## 2. Diseño

### 2.1 La idea en cinco pasos

1. Armar el bache con el heurístico base sobre lo que ya está armado. Ese plan es el mejor conocido.
2. Elegir una PAG y otra regla.
3. **Destruir:** las cajas del bache que están en esa PAG y en las que siguen vuelven al stock. Las cajas de baches anteriores quedan donde están.
4. **Reconstruir:** esa PAG con la otra regla; las que siguen, con la regla que cada una tenía.
5. Si el plan nuevo es mejor, pasa a ser el mejor conocido. Si no, se descarta. Repetir desde 2 hasta que ninguna prueba mejore.

### 2.2 Estado inicial y baches

- **Un bache es un camión** que llega al aeropuerto y deja sus cajas (Mariano, 30-nov). Cómo se arman los camiones de los vuelos de prueba: `claude/baches-camiones-resultados.md`, sección 2.
- Un **plan** dice, para cada PAG, qué cajas tiene, dónde y en qué orientación.
- Al planificar el bache b, las cajas del plan anterior son **fijas**: ya están armadas. Las cajas del bache b son **libres**.
- Las cajas nuevas pueden ir en tres lugares: arriba de columnas que dejaron los baches anteriores, en filas que todavía tienen lugar, o en filas nuevas.
- Destruir nunca toca una caja fija.
- Con un solo bache que trae toda la carga, es el caso de información completa.
- **Centrado.** El heurístico base corre la carga de cada PAG, en bloque, hacia el centro de la base. Entre baches eso solo se hace con las PAG que ya no reciben más del stock del bache: una PAG abierta que se centrara perdería el piso libre de un costado. En el último bache se centran todas las que no tienen cajas fijas, como en el heurístico base. Es una decisión de diseño mía; ver sección 8.

### 2.3 Las reglas

Una regla dice dos cosas: en qué orden se miran los tipos de caja y cómo se apoya una caja sobre una columna.

| Regla | Orden de los tipos (después de la prioridad de producto) | Colocación |
|---|---|---|
| **V0** (la del heurístico base) | Volumen de mayor a menor | Una pila por columna |
| **SPLIT** | Volumen de mayor a menor | Pilas lado a lado |
| **AREA** | Área de base de mayor a menor; a igual base, la más alta primero | Pilas lado a lado |

**Pilas lado a lado.** Cuando una caja se apoya sobre otra más grande, la parte de la superficie que queda libre se convierte en columnas nuevas a esa misma altura: una franja al costado de la caja y una franja detrás. Lo que se apoye ahí descansa entero sobre la caja de abajo, así que la regla de apoyo del heurístico base se sigue cumpliendo.

```
        V0: una pila                 SPLIT: pilas lado a lado

        +----+                       +----+----+
        | H  |  vacío                | H  | H  |
        +----+                       +----+----+
        | H  |  vacío                | H  | H  |
     +--+----+----+               +--+----+----+
     |     F      |               |     F      |
     +------------+               +------------+
```

Contado a mano (es un test): tres cajas full arrancan una columna y arriba siguen medias cajas. El heurístico base pone una pila de 9 medias; con SPLIT entra una segunda pila de 9 al lado. En esa PAG pasan de 225 a 234 medias cajas.

**Base más grande primero.** Por volumen, una caja alta y angosta puede ir antes que una baja y ancha, y la ancha después no puede apoyarse sobre la angosta. Por área de base, la ancha va primero y la angosta viaja arriba. Otro test lo muestra con dos cajas inventadas: el heurístico base carga 80 y 82; con AREA, 120 y 67, que son más full box equivalents.

Si las cajas de abajo tienen un límite de peso encima (`max_load_on_top`), la columna no se divide: el límite tendría que repartirse entre las pilas. Sobre un pallet de arándano sigue sin apoyarse nada, igual que en el heurístico base, porque su límite es cero.

### 2.4 Vecindarios y búsqueda

Hay dos formas de cambiar el plan, de la más chica a la más grande:

- **ONE:** cambiar la regla de una PAG. Las que siguen se reconstruyen con la regla que ya tenían.
- **TAIL:** cambiar la regla de una PAG y de todas las que siguen. Aplicado a la primera PAG, es rearmar el bache entero con otra regla.

Se recorre ONE por todas las PAG en orden, aceptando cada mejora en el momento. Si en la pasada hubo alguna mejora, se vuelve a recorrer ONE. Recién cuando una pasada entera de ONE no mejora nada se prueba TAIL; si TAIL mejora, se vuelve a ONE. La búsqueda termina cuando una pasada de los dos no mejora nada.

**Por qué se reconstruyen también las PAG que siguen.** El heurístico base llena las PAG de a una y todas sacan del mismo stock. Si una PAG se arma de otra manera, cambia lo que les queda a las siguientes, así que dejarlas como estaban daría un plan con cajas repetidas o faltantes. Las PAG anteriores no cambian: se arman en el mismo orden, con las mismas reglas y del mismo stock.

Una versión más local, que reconstruya una sola PAG y deje el resto, solo podría sumar cajas que habían quedado sin cargar; no podría vaciar la última PAG. Por eso no la elegí. Es un razonamiento, no una prueba: esa variante no la programé. Queda para confirmar con Chris (sección 8).

### 2.5 Qué quiere decir "mejor"

Se comparan dos planes en este orden y decide la primera diferencia:

1. **Producto cargado,** clase por clase en el orden en que las clases se cargan (por ejemplo, primero las cajas reales, después las extra). Flores en full box equivalents, arándanos en kilos. Más es mejor.
2. **PAG con el centro de gravedad fuera de la tolerancia.** Menos es mejor.
3. **PAG en uso.** Menos es mejor.
4. **Carga en la última PAG en uso.** Menos es mejor: empuja a vaciarla.

El punto 1 sigue el objetivo que declara el D3 (sección 3.3: producto pedido que se transporta, en full box equivalents). El orden entre 2 y 3 es una propuesta mía. M23 dice que la función objetivo no quedó fijada (`PENDIENTES.md`, sección 4).

**Con el manifiesto.** Quienes arman las PAG saben cuántas cajas de cada tipo trae el vuelo, aunque no cuándo llegan (Mariano, 30-nov). Si al planificador se le da el manifiesto, los puntos 2 a 4 no se miran en el plan como queda después de este camión, sino en el **final proyectado del vuelo**: sobre ese plan se arma todo lo que falta llegar, como si viniera en un último camión y con la regla base. Entre el punto 1 y el 2 se agrega el producto que ese último camión alcanza a cargar. Así un camión no se acomoda de una forma que le cierre el lugar a lo que viene después. Con un solo bache no falta llegar nada y el criterio es el de arriba, sin cambios.

### 2.6 Qué garantiza y qué no

**Garantiza** (cada punto tiene un test):

- Con un bache y la regla V0 en todas las PAG, el plan es el del heurístico base, caja por caja.
- Dentro de un bache, el plan final nunca es peor que el constructivo, según el criterio de 2.5 (con el manifiesto: según el final proyectado).
- Las cajas de baches anteriores quedan en el mismo lugar.
- Toda caja queda cargada o informada como no cargada; los baches suman el total.
- La misma entrada da el mismo plan. No hay sorteos, así que no hace falta repetir corridas ni informar desvíos.
- Termina: cada cambio aceptado mejora el plan y las combinaciones de reglas son finitas.

**No garantiza:**

- Que el plan sea óptimo. Es un óptimo local, y depende del orden en que se recorren las PAG y las reglas.
- Que cada medida mejore por separado. Una puede bajar si mejora otra de más prioridad.
- **Entre baches, que el resultado final del vuelo sea mejor que el del heurístico base por baches.** La comparación se hace bache por bache. Sin el manifiesto no se sabe qué llega después: en las 16 corridas exploratorias con baches sintéticos (6.4) nunca cargó menos cajas, pero en tres terminó con más PAG fuera de la tolerancia de centro de gravedad. Con el manifiesto se compara el final proyectado, que es una estimación: supone que lo que falta llega todo junto y se arma con la regla base. Qué pasó con los camiones de los vuelos de prueba: 6.5.

### 2.7 Qué informa

Por bache: el puntaje del plan constructivo y el del plan final; cada reconstrucción aceptada, con la PAG, la regla y el vecindario; cuántas reconstrucciones se probaron. Al final: con qué regla quedó cada PAG y qué proporción de las PAG corresponde a cada regla. Con eso se arma lo que pidió Mauricio sobre el rendimiento de cada operador.

### 2.8 Otra forma de usar el manifiesto: armar el plan antes y seguirlo

Con el manifiesto se puede armar el plan completo antes de que llegue el primer camión: es el plan de información completa. El plan le guarda a cada tipo de caja sus lugares, y cuando llega un camión cada caja va a un lugar libre de su tipo (Algoritmo 3):

- Un lugar está libre si está sobre el piso de la PAG o si la caja que va debajo en el plan ya está puesta.
- Entre los lugares libres de su tipo, la caja va a la primera PAG del plan que esté en curso o que se pueda empezar.
- Si no hay lugar libre, la caja espera al costado hasta que llegue la que va debajo.

Como las cajas de un mismo tipo son intercambiables, cuando llegó el último camión las PAG quedan exactamente como el plan, sea cual sea el orden de llegada. Lo que el orden cambia es cuántas PAG están en curso a la vez y cuántas cajas esperan.

No reemplaza al heurístico con mejora: lo usa para armar el plan. Es otra manera de trabajar, con otros requisitos. La comparación está en `claude/baches-camiones-resultados.md`, sección 6.

---

## 3. Notación

Va antes del pseudocódigo, como pidió Mauricio. En inglés, para el manuscrito.

| Symbol | Meaning |
|---|---|
| T | Set of box types. A type has length, width, height, weight, product, priority and full box equivalent |
| b = 1, …, m | Batches, in the order they arrive. m = 1 is the full information case |
| q^b | Number of boxes of each type in batch b. The batches add up to the cargo of the flight |
| M | Manifest: number of boxes of each type that the flight brings in total. Known before the first batch |
| f^b | Boxes of the manifest that have not arrived after batch b: M minus q^1, …, q^b |
| C = (c_1, …, c_n) | Contours, in loading order. Each has its stepped shape and its weight limit |
| P | Payload available to the contours |
| S_b | Plan after batch b: position and orientation of every box loaded so far, contour by contour. S_0 is the plan before the first batch |
| Fixed box, free box | When batch b is planned, the boxes of S_{b−1} are fixed (already built) and the boxes of batch b are free |
| Stock | Boxes of the batch not yet placed |
| Column | A stack of boxes. Its surface is the top face of its highest box |
| R = (r_0, r_1, r_2) | Rules. A rule gives the order of the box types and the way a box is placed on a column. r_0 is the rule of the base heuristic (Algorithm 1) |
| a = (a_1, …, a_n) | Rule used to build each contour in the current batch |

Rules:

- r_0: types by product priority, then decreasing volume; one stack per column.
- r_1: same order; a box smaller than the surface it stands on leaves the rest of that surface free for more stacks.
- r_2: types by product priority, then decreasing base area, then decreasing height; stacks as in r_1.

---

## 4. Pseudocódigo

```
Algorithm 2. Stage one heuristic with improvement: construction and improvement of batch b.

Input:  plan S_{b-1} (initial state; its boxes are fixed); quantities q^b of the batch;
        contours C = (c_1, ..., c_n) in loading order; payload P; rules R = (r_0, r_1, r_2);
        optional: boxes f^b of the manifest that have not arrived after this batch
Output: plan S_b; boxes of the batch left unloaded; rule kept for each contour

 1: a <- (r_0, ..., r_0)                              # one rule per contour
 2: S* <- CONSTRUCT(S_{b-1}, q^b, a)                  # phase 1: base heuristic on the initial state
 3: repeat                                            # phase 2: destroy and rebuild
 4:    improved <- false
 5:    for each neighborhood N in (ONE, TAIL) do
 6:       for i <- 1 to n do
 7:          for each rule r in R do
 8:             a' <- a with r in contour c_i (N = ONE), or in contours c_i, ..., c_n (N = TAIL)
 9:             if a' differs from a then
10:                S' <- CONSTRUCT(S_{b-1}, q^b, a')    # contours c_i, ..., c_n are destroyed and rebuilt
11:                if BETTER(S', S*) then a <- a'; S* <- S'; improved <- true
12:       if improved then break                      # back to neighborhood ONE
13: until improved = false
14: return S_b <- S*                                  # the boxes of batch b are fixed from now on
```

```
Procedure CONSTRUCT(S, q, a)

 1: S' <- copy of S; stock <- q                       # the free boxes are not in S': this is the destroy step
 2: for i <- 1 to n do
 3:    FILL(c_i, stock, a_i)
 4: for each contour of S' that holds no fixed box do
 5:    if b is the last batch or the contour takes no more of the stock then
 6:       move its load as one block toward the center of the base, as far as the contour allows
 7: return S' and the stock left (boxes left unloaded)
```

```
Procedure FILL(c, stock, r)                           # lines 3 to 10 of Algorithm 1, extended

 1: L <- box types sorted by product priority, then by the order of rule r
 2: Q <- columns of c built by earlier batches        # empty when c holds no fixed box
 3: loop
 4:    while Q is not empty do
 5:       k <- first column of Q; remove it from Q
 6:       while a type in L with stock fits on k, within the weight limit of c and within P do
 7:          u <- the type on top of k if one more box of it fits; otherwise the first such type in L
 8:          place one box of u on k; update the stock, the weight of c and the total weight
 9:          if r allows side by side stacks and the box is smaller than the surface it was placed on then
10:             add to Q the free part of that surface as new columns: the strip beside the box and the strip behind it
11:    if no type in L with stock fits on the free floor of c, within the weight limit of c and within P then return
12:    t <- the first such type in L
13:    place one box of t on the floor of c, in the first row with room for it, otherwise in a new row
       along the length; this box starts a column, which is added to Q
```

```
Procedure BETTER(S', S)                               # true if S' is better than S

 1: if the manifest is given and f^b is not empty then          # judge by the projected end of the flight
 2:    E' <- CONSTRUCT(S', f^b, (r_0, ..., r_0)); E <- CONSTRUCT(S, f^b, (r_0, ..., r_0))
 3: else
 4:    E' <- S'; E <- S
Compare on the following, in this order, and decide at the first difference:
 5: product of batch b loaded in S' and in S, class by class in loading order
    (flowers in full box equivalents, blueberries in kg): more is better
 6: product of f^b loaded in E' and in E, in the same units: more is better     # only with the manifest
 7: contours of E' and of E with the center of gravity outside the tolerance: fewer is better
 8: contours in use in E' and in E: fewer is better
 9: cargo volume in the last contour in use of E' and of E: less is better
Return false if they are all equal.
```

```
Algorithm 3. Following the plan of the manifest: truck b arrives.

Input:  plan S computed from the manifest M before the first truck (Algorithm 1, or Algorithm 2
        with one batch); places of S already filled; boxes w waiting from earlier trucks;
        quantities q^b of the truck; optional limit K of contours in progress
Output: places filled by this truck; boxes left waiting

 1: stock <- w + q^b
 2: repeat
 3:    placed <- false
 4:    for each box type t with stock, in the order of Algorithm 1 do
 5:       while stock of t > 0 do
 6:          c <- first contour of S, in loading order, that has a free place of type t and is in progress,
                 or has not been started while fewer than K contours are in progress
 7:          if there is no such contour then break
 8:          fill the first free place of type t in c, in the order in which S was built
 9:          stock of t <- stock of t - 1; placed <- true
10: until placed = false
11: w <- stock

A place is free when it is empty and it is on the floor of the contour or the box under it in S is in place.
A contour is in progress from its first box until its last planned box.
```

Notas para leerlo contra el código:

- **Línea 10 del Algoritmo 2.** CONSTRUCT arma todo el bache de nuevo a partir del estado inicial. Las PAG anteriores a c_i salen idénticas, porque se arman en el mismo orden, con las mismas reglas y del mismo stock. En los hechos, lo que se destruye y se reconstruye es de c_i en adelante.
- **Línea 6 del Algoritmo 2.** El código saltea las PAG a las que no llega ninguna caja del bache y las que están cerradas. No cambia el resultado: ahí ninguna regla puede colocar nada.
- **"Fits on k"** quiere decir lo mismo que en el heurístico base: dentro de la superficie de la caja de abajo, dentro del contorno escalonado y sin pasar el peso que las cajas de abajo aceptan encima.
- **Línea 2 de FILL.** Solo se retoman columnas cuya caja de arriba es del mismo producto que el que se está cargando.
- **Línea 9 de FILL.** No se divide una columna cuyas cajas limitan el peso que aceptan encima.
- **Con arándanos.** Los lotes se liberan como en el heurístico base: los pallets van primero, como núcleos, colocados por el heurístico base; las líneas 2 y 3 de CONSTRUCT cargan después las flores. La mejora no mueve los pallets (hay un test).
- **Validación.** Como en el Algoritmo 1, cada PAG se valida al informar el plan (`validate.py`): dentro del contorno, sin solapamiento, apoyo, peso y centro de gravedad.
- **BETTER, líneas 1 a 4.** La proyección se arma como si fuera el último bache (centra la carga como el heurístico base) y no cambia el plan: solo sirve para puntuarlo. El código la hace una vez por plan, al construirlo, y guarda el puntaje; no la repite en cada comparación.
- **Algoritmo 3.** No empaca nada: recorre los lugares del plan. Qué caja va debajo de cada lugar se saca de la geometría del plan.

---

## 5. Pseudocódigo contra código

Archivo: `uld_planner/src/uld_planner/packing/rebuild.py`, líneas al 30-nov-2026.

| Pseudocódigo | Código |
|---|---|
| Algoritmo 2, líneas 1 y 2 | `Planner.add_batch`, líneas 378 y 379 |
| Líneas 3, 4 y 13 | Líneas 383 a 385 |
| Línea 5 | Línea 386 |
| Línea 6 | Líneas 387 a 390 (incluye el salteo de `_worth_trying`, líneas 361 a 367) |
| Líneas 7 a 9 | Líneas 391 a 394 |
| Línea 10 | Línea 395 |
| Línea 11 | Líneas 397 a 400 |
| Línea 12 | Líneas 402 y 403 |
| Línea 14 | Línea 409. Las líneas 410 a 413 descuentan del manifiesto lo que trajo el bache |
| CONSTRUCT, línea 1 | `Planner._construct`, líneas 268 a 273 y 291 |
| CONSTRUCT, líneas 2 y 3 | Líneas 301 a 303 |
| CONSTRUCT, líneas 4 a 6 | Líneas 319 a 329 |
| CONSTRUCT, línea 7 | Líneas 330 a 332 |
| FILL, línea 1 | `ranked`, líneas 280 y 281 |
| FILL, línea 2 | Línea 302 y línea 189 |
| FILL, líneas 3 a 5 | Líneas 190 a 192 |
| FILL, líneas 6 a 8 | `stack`, líneas 170 a 187 |
| FILL, líneas 9 y 10 | `_put`, líneas 147 a 155 |
| FILL, líneas 11 a 13 | Líneas 193 a 204 |
| BETTER, líneas 1 a 4 | `Planner._evaluate`, líneas 334 a 348: lo que falta llegar, línea 340; la proyección, líneas 342 a 346 |
| BETTER, líneas 5 a 9 | `Planner._score`, líneas 351 a 359; con proyección el puntaje se arma en la línea 347; la comparación es la línea 397 |
| Reglas r_0, r_1, r_2 | `V0`, `SPLIT`, `AREA`, líneas 65 a 67; órdenes en `ORDERS`, líneas 73 a 79 |

Archivo: `uld_planner/src/uld_planner/packing/follow.py`, líneas al 30-nov-2026.

| Pseudocódigo | Código |
|---|---|
| Algoritmo 3, línea 1 | `Follower.arrive`, líneas 105 a 109 |
| Líneas 2, 3 y 10 | Líneas 111 a 113 y 131 |
| Líneas 4 y 5 | Líneas 114 y 115 |
| Líneas 6 y 7 | `Follower._take`, líneas 95 a 101, y líneas 116 a 118 |
| Líneas 8 y 9 | Líneas 119 a 131 |
| Línea 11 | Línea 132 |
| Lugar libre | Qué caja va debajo: `supports`, líneas 39 a 53. Lugares del piso: línea 85. Lugares que se liberan al poner una caja: líneas 127 y 128 |

La geometría (si una caja entra en el contorno, abrir una columna en el piso, apoyar una caja) es la de `columns.py`, sin cambios.

---

## 6. Validación

### 6.1 Tests

`uld_planner/tests/test_rebuild.py`: 31 tests, unos 7 segundos. Del 30-nov: `test_follow.py` (8 tests), `test_trucks.py` (37) y `test_batches.py` (2, unos 20 segundos; el 1-dic se le sumó uno). La suite completa da 105 aprobados y 4 salteados (los que piden los Excel del sponsor).

| Qué promete el diseño | Test |
|---|---|
| La fase 1 es el heurístico base, caja por caja | Seis casos chicos (un tipo; cuatro tipos con límites de peso; un producto por PAG; núcleo de arándano; PAG que se abren hasta cargar todo; PAG recibidas ya armadas) y las ocho corridas de calibración |
| Pilas lado a lado | Caso contado a mano: 225 medias cajas pasan a 234; dos pilas sobre las cajas full; el validador no encuentra nada |
| La mejora libera una PAG | Con 9 medias cajas más de las que el heurístico base mete en una PAG, el heurístico base abre la segunda y el heurístico con mejora no |
| Base más grande primero | Caso de dos cajas: más full box equivalents que el heurístico base |
| Nunca peor, no pierde cajas, PAG válidas | Tres tipos, tres PAG: puntaje final mayor o igual; cada caja cargada o informada; sin violaciones aparte del centro de gravedad |
| Determinista | Dos corridas iguales dan el mismo plan y las mismas reconstrucciones |
| Arándanos | Los pallets quedan donde los pone el heurístico base; nada encima; un producto por PAG en el modo exclusivo |
| Baches | Las cajas de baches anteriores son los mismos objetos en el mismo lugar; los baches suman; un tipo en dos baches llena igual que en uno; la caja nueva se apoya sobre la columna anterior |
| Hoja de armado | Las instrucciones por columna suman todas las cajas cuando hay pilas lado a lado |
| C4 del D3 | El heurístico base usa 19 PAG y la última lleva 4 cajas; el heurístico con mejora usa 18, carga todo y no tiene violaciones |
| Manifiesto (2.5) | Con un solo bache no cambia nada. La proyección es exactamente lo que pasa si el resto llega en un bache y se arma con la regla base. Con el manifiesto las cajas anteriores no se mueven, los baches suman y el plan nunca es peor |
| Seguir el plan (Algoritmo 3) | Una caja nunca toma un lugar sin la caja de abajo. Cualquier orden de llegada termina en el plan. Las cajas esperan cuando falta la de abajo. El límite de PAG en curso se respeta. Se llena primero la primera PAG del plan |
| Camiones | Suman la demanda de la calibración en los cuatro vuelos y con los cuatro repartos. El reparto del 70,8% nunca se aparta una caja de la proporción exacta. Ningún camión pasa el tope |
| C4 por camiones | Con un orden de llegada fijo: el heurístico base usa 19 PAG y el heurístico con mejora y manifiesto 18, con todo cargado. Seguir el plan termina en el plan |

Además rompí el prototipo a propósito de cinco maneras (columna nueva solapada, aceptar planes peores, copiar las cajas fijas, cambiar la regla base, no retomar columnas anteriores) y en los cinco casos falló algún test. Eso lo hice a mano en la sesión; no quedó como script. El 30-nov repetí la prueba con lo nuevo: cinco maneras de romper `follow.py` y cinco de romper la opción del manifiesto. Una de las de `follow.py` (llenar primero la última PAG del plan) no la detectaba ningún test; agregué el test y ahora fallan las diez.

### 6.2 Corridas de calibración del D3: heurístico base contra heurístico con mejora

Entrada: `uld_planner/calibration/demanda_calibracion.csv`. Reglas V0, SPLIT y AREA; vecindarios ONE y TAIL. R1 es lo que voló; R2 agrega cajas extra opcionales.

| Corrida | Cajas reales cargadas | Cajas extra cargadas (base → con mejora) | PAG en uso (base → con mejora) | Volumen usado (base → con mejora) | CHW en kg (base → con mejora) | PAG fuera de centro de gravedad (base → con mejora) | Reconstrucciones aceptadas | Segundos |
|---|---|---|---|---|---|---|---|---|
| C1_R1 | Todas (4.255) | Sin extra | 21 → 21 | 85,46% → 85,46% | 42.500 → 42.500 | 1 → 1 | 2 | 8 |
| C1_R2 | Todas | 195 → 215 de 764 | 22 → 22 | 90,99% → 91,30% | 45.253 → 45.404 | 0 → 0 | 5 | 16 |
| C2_R1 | Todas (5.363) | Sin extra | 20 → 20 | 84,78% → 84,78% | 42.161 → 42.161 | 0 → 0 | 0 | 7 |
| C2_R2 | Todas | 341 → 371 de 1.016 | 22 → 22 | 93,24% → 93,77% | 46.370 → 46.634 | 0 → 0 | 8 | 23 |
| C3_R1 | Todas (4.285) | Sin extra | 19 → 19 | 78,60% → 78,60% | 39.092 → 39.092 | 1 → 1 | 12 | 12 |
| C3_R2 | Todas | 472 → 531 de 1.227 | 22 → 22 | 91,67% → 92,41% | 45.589 → 45.957 | 0 → 0 | 19 | 20 |
| C4_R1 | Todas (4.692) | Sin extra | 19 → 18 | 75,33% → 75,33% | 37.463 → 37.463 | 0 → 0 | 9 | 17 |
| C4_R2 | Todas | 680 → 750 de 1.618 | 22 → 22 | 91,97% → 92,52% | 45.737 → 46.013 | 0 → 0 | 17 | 20 |

Lectura:

- En las ocho corridas la fase 1 coincide con el heurístico base y ninguna tiene violaciones distintas del centro de gravedad.
- **R1:** no hay nada más para cargar. La mejora se ve en C4, que usa una PAG menos. Con eso C4 cumple el criterio 3 de la calibración (18 PAG contra 18,99), que el heurístico base no pasaba.
- **R2:** entre 20 y 70 cajas extra más, entre 0,31 y 0,74 puntos de volumen, entre 152 y 368 kg de CHW en la cubierta principal.
- **El centro de gravedad no cambia:** la última PAG de C1_R1 y de C3_R1 sigue fuera de la tolerancia.
- En C2_R1 la mejora no encontró nada: el plan del heurístico base quedó como estaba.

### 6.3 Qué aporta cada pieza

Mismas ocho corridas. Tabla completa en `resultados.md`, sección 2.

- **SPLIT sola, vecindario ONE:** en R2 suma 15, 18, 31 y 22 cajas extra y libera la PAG de C4_R1. Es la regla que más aporta con este catálogo.
- **AREA sola, vecindario ONE:** suma 20, 33, 34 y 38 cajas extra, pero no libera la PAG de C4_R1.
- **Las dos reglas, solo ONE:** 20, 33, 43 y 39 cajas extra, y libera la PAG.
- **Las dos reglas, ONE y TAIL (lo propuesto):** 20, 30, 59 y 70 cajas extra, y libera la PAG. En C2_R2 son menos cajas que sin TAIL pero más volumen (93,77% contra 93,60%): el criterio compara full box equivalents, no cantidad de cajas.
- **Una sola regla en todas las PAG, sin búsqueda.** AREA en todas da casi el mismo volumen en R2 (91,30%, 93,76%, 92,41% y 92,40%), pero deja una PAG fuera de la tolerancia de centro de gravedad en C2_R1 y en C4_R1, donde el heurístico base no tenía ninguna. SPLIT en todas hace lo mismo en C2_R1. La búsqueda evita eso porque solo acepta un cambio si el plan mejora.
- **Órdenes que probé y no dejé.** Por altura y por ancho: resultado idéntico al propuesto en las ocho corridas. Por stock restante (el tipo con más volumen pendiente primero): suma en dos corridas, C3_R2 (92,59% contra 92,41%) y C4_R2 (92,57% contra 92,52%), y nada en las otras seis. Lo dejé afuera por el límite de una o dos reglas; queda en el código como opción.
- **Regla candidata para el centro de gravedad.** Una cuarta regla que no deja pasar las pilas de 157 cm (la altura de la segunda banda del contorno) saca las dos PAG que estaban fuera de tolerancia. En C1_R1 lo hace con las mismas 21 PAG; en C3_R1 usa 20 en vez de 19. No está en la propuesta; ver sección 8.

### 6.4 Exploratorio: tamaños reales y baches

**No es para el manuscrito.** Sirve para saber dónde rinde el diseño. Dos advertencias:

- Los tamaños reales salen de `research/real_catalog/vuelos_cajas.csv`. Para wet pack usan las medidas del alias, que es un supuesto sin confirmar por Elite (`claude/box-master-findings.md`). Tomé el 70,8% de cada tamaño, todo obligatorio, con 14,3518 kg por full box equivalent.
- Los baches son inventados: 8 por vuelo, cada tipo de caja concentrado en pocos baches, orden de llegada sorteado, dos semillas. Son pruebas del 29-nov, anteriores al modelo de camiones y sin el manifiesto. Para el catálogo del D3 las reemplazan las corridas por camiones de 6.5.

**Tamaños reales, información completa.**

| Vuelo | Tamaños de caja | Cajas cargadas (base → con mejora) | PAG en uso (base → con mejora) | PAG fuera de centro de gravedad (base → con mejora) |
|---|---|---|---|---|
| C1 | 21 | 4.048 → 4.249 de 4.255 | 22 → 22 | 2 → 2 |
| C2 | 40 | 5.363 → 5.363 de 5.363 | 22 → 22 | 3 → 1 |
| C3 | 24 | 4.284 → 4.284 de 4.284 | 21 → 20 | 4 → 1 |
| C4 | 29 | 4.693 → 4.693 de 4.693 | 21 → 20 | 5 → 1 |

Acá la que trabaja es AREA: queda en entre 18% y 25% de las PAG y el resto sigue con V0. SPLIT en todas las PAG da las mismas cifras que el heurístico base. Y la búsqueda sí importa: AREA en todas las PAG, sin búsqueda, carga 4.182 cajas en C1 (contra 4.249) y usa 21 PAG en C3 (contra 20).

**Baches sintéticos, catálogo del D3 (corridas R1).** En las ocho corridas se cargan todas las cajas, con o sin mejora. Cambia la cantidad de PAG:

| Vuelo | PAG con información completa (base) | PAG por baches, base (semillas 0 y 1) | PAG por baches, con mejora (semillas 0 y 1) |
|---|---|---|---|
| C1 | 21 | 21 y 21 | 21 y 21 |
| C2 | 20 | 21 y 21 | 20 y 21 |
| C3 | 19 | 20 y 20 | 19 y 19 |
| C4 | 19 | 19 y 19 | 18 y 19 |

Con este catálogo, llegar por baches le cuesta al heurístico base a lo sumo una PAG, y el heurístico con mejora por baches usa una PAG menos que él en cuatro de las ocho corridas. En C3, el heurístico con mejora por baches termina con una PAG fuera de la tolerancia de centro de gravedad y el heurístico base por baches con ninguna, pero con una PAG más.

**Baches sintéticos, tamaños reales.** Cajas cargadas:

| Vuelo | Cajas del vuelo | Base, información completa | Base por baches (semillas 0 y 1) | Con mejora por baches (semillas 0 y 1) |
|---|---|---|---|---|
| C1 | 4.255 | 4.048 | 3.629 y 3.714 | 3.807 y 3.796 |
| C2 | 5.363 | 5.363 | 4.769 y 4.811 | 4.980 y 4.991 |
| C3 | 4.284 | 4.284 | 4.183 y 4.207 | 4.284 y 4.284 |
| C4 | 4.693 | 4.693 | 4.482 y 4.577 | 4.642 y 4.577 |

Con tamaños reales, llegar por baches sí cuesta: el heurístico base por baches deja entre 77 y 626 cajas afuera. El heurístico con mejora por baches carga entre 0 y 211 cajas más que él, y en C3 las carga todas. En C4 con la semilla 1 carga las mismas cajas y termina con 10 PAG fuera de la tolerancia de centro de gravedad contra 6: es el caso que muestra que la garantía vale bache por bache y no para el vuelo entero.

En ninguna de las corridas exploratorias hubo violaciones distintas del centro de gravedad, y en todas las cajas de baches anteriores quedaron en su lugar (el script lo comprueba en cada bache).

### 6.5 Baches por camión (30-nov)

El informe completo, con el modelo de baches, todas las tablas y los supuestos, es `claude/baches-camiones-resultados.md`. Acá va lo principal: vuelos C1 a C4, corrida R1, catálogo del D3, un camión por poscosecha y 30 órdenes de llegada sorteados por vuelo. PAG usadas, y en cuántos órdenes:

| Vuelo | PAG con información completa (heurístico base y heurístico con mejora) | Por camiones, heurístico base | Por camiones, heurístico con mejora | Por camiones, heurístico con mejora y manifiesto |
|---|---|---|---|---|
| C1 | 21 y 21 | 21 en las 30 | 21 en las 30 | 21 en las 30 |
| C2 | 20 y 20 | 21 en las 30 | 20 en 2, 21 en 28 | 20 en 17, 21 en 13 |
| C3 | 19 y 19 | 20 en las 30 | 19 en 29, 20 en 1 | 19 en las 30 |
| C4 | 19 y 18 | 19 en las 30 | 19 en las 30 | 18 en 17, 19 en 13 |

- Los tres cargan todas las cajas en todos los órdenes, sin violaciones distintas del centro de gravedad, y las cajas de camiones anteriores nunca se mueven.
- El heurístico con mejora, con o sin el manifiesto, nunca usa más PAG que el heurístico base en el mismo orden y siempre deja más lugar.
- El manifiesto es lo que recupera las PAG de C2 y C4. Sin él, el heurístico con mejora acomoda bien cada camión por separado pero termina abriendo una última PAG para pocas cajas.
- Por camiones casi todo lo hace el vecindario ONE: TAIL se acepta menos de una vez por vuelo.
- El centro de gravedad sigue sin dirigirse: en C3 el heurístico con mejora termina, en promedio, con más PAG fuera de la tolerancia que el heurístico base.
- Seguir un plan armado de antemano con el manifiesto (2.8) da siempre el resultado de información completa, con entre 4 y 14 PAG en curso a la vez.

---

## 7. Límites

- **Con el catálogo del D3 e información completa la mejora es chica.** Las cajas son modulares y el heurístico base ya llena igual todas las PAG de un solo tipo; lo que hay para ganar está en las PAG donde cambia el tipo y en la última.
- **No corrige el centro de gravedad.** Lo compara, y por eso no acepta cambios que lo empeoren dentro de un bache, pero ninguna de las dos reglas lo dirige. La regla candidata de 6.3 lo hace a costa de una PAG en un caso.
- **Hereda lo demás del heurístico base:** cada fila conserva la profundidad de su primera caja; el núcleo de arándano va siempre centrado; nada va sobre un pallet.
- **Pilas lado a lado ponen más peso sobre la caja de abajo.** El heurístico base ya apoyaba una caja angosta sobre una ancha; ahora pueden ser dos. No hay dato de resistencia de las cajas de flor. Si lo hubiera, se carga como `max_load_on_top` y esas columnas dejan de dividirse.
- **Por camiones no espera ni reserva lugar.** Sin el manifiesto decide cada camión sin saber qué llega después. Con el manifiesto mira el final proyectado, que supone que lo que falta llega todo junto: es una estimación, no un plan para lo que falta. Esperar equivale a juntar camiones antes de planificar; está medido en `claude/baches-camiones-resultados.md`, 7.2.
- **El manifiesto se supone exacto.** No está medido qué pasa si llega más o menos carga que la del manifiesto.
- **PAG recibidas ya armadas desde afuera** (el campo `existing` de la API): se comportan como en el heurístico base, con filas nuevas después de lo existente. Solo se retoman las columnas que armó el propio planificador en baches anteriores.
- **Es un prototipo.** No está conectado a la API, a la línea de comandos ni a los escenarios de arándano del D3. Los tests de arándano son casos chicos.
- **Tiempo.** Cada prueba rearma el bache entero y, con el manifiesto, también lo que falta llegar. Alcanza para estas instancias; se puede bajar guardando el estado de las PAG que no cambian.

---

## 8. Decisiones que faltan

**Para Mariano**

1. ¿Va este diseño: dos reglas y dos vecindarios? Por camiones TAIL casi no se usa (6.5), y con información completa con ONE solo se pierde poco (6.3). Si preferís algo más simple de explicar, se puede dejar ONE solo.
2. El manifiesto entra en el criterio "mejor" (2.5): decidido el 1-dic (`DECISIONES.md` 34). El heurístico con mejora de la entrega final lo usa, con el supuesto de que quienes arman las PAG siempre pueden leerlo. Agrega un paso al procedimiento BETTER.
3. ¿El D4 usa el catálogo del D3 o los tamaños reales? Cambia cuánto se ve la mejora con información completa (6.2 contra 6.4).
4. ¿El prototipo queda como base de la implementación o lo reescribís vos?
5. El modelo de baches (un camión es lo que una poscosecha despachó al vuelo) quedó confirmado el 1-dic (`DECISIONES.md` 31). Ese día también quedó que la entrega final compara tres alternativas: sin heurístico (los vuelos reales), heurístico base y heurístico con mejora (`DECISIONES.md` 32 y 33; tabla en `claude/baches-camiones-resultados.md`, secciones 0 y 5.3).

**Para los advisors**

6. El orden del criterio "mejor" (2.5). En particular: full box equivalents o cantidad de cajas (lo que planteó Edgar), y si el centro de gravedad va antes que la cantidad de PAG.
7. Si alcanza con reconstruir la PAG y las que siguen, o quieren una mejora limitada estrictamente a una PAG (Chris).
8. Si conviene sumar la regla que baja las pilas para el centro de gravedad, aunque sea una tercera regla nueva.
9. Cómo centrar la carga entre baches (2.2).
10. Si quieren el escenario con anticipación en el D4, y de cuál de las dos formas: el manifiesto dentro del criterio (2.5) o seguir un plan armado de antemano (2.8).
11. El paper de Mauricio con el operador de desarme y reconstrucción: lo busqué en la web el 29 y el 30-nov y no lo encontré. Pedírselo.

**Para Claudia:** cuántas cajas trae un camión, cuántas PAG se pueden tener abiertas a la vez y si el manifiesto es exacto antes del primer camión (ya están en `PENDIENTES.md`).

---

## 9. Referencias para citar el método

Las leí el 30-nov-2026 por la web. Qué dice cada una, qué pude leer completo y qué no, está en `papers heuristics/RESUMEN_VNS_ALNS.md`. Los PDF no están en la carpeta: antes de citar un detalle hay que confirmarlo contra el original.

- Mladenović, N., & Hansen, P. (1997). Variable neighborhood search. *Computers & Operations Research, 24*(11), 1097–1100. https://doi.org/10.1016/S0305-0548(97)00031-2. Es la fuente del cambio sistemático de vecindario dentro de una búsqueda local. Leí solo el resumen (el texto es de pago).
- Brimberg, J., Salhi, S., Todosijević, R., & Urošević, D. (2023). Variable neighborhood search: The power of change and simplicity. *Computers & Operations Research, 155*. Revisión de VNS; describe el esquema de 1997 y el descenso por vecindarios (VND). Texto completo. Falta anotar el número de artículo y el DOI.
- Schrimpf, G., Schneider, J., Stamm-Wilbrandt, H., & Dueck, G. (2000). Record breaking optimization results using the ruin and recreate principle. *Journal of Computational Physics, 159*(2), 139–171. https://doi.org/10.1006/jcph.1999.6413. Es la fuente del principio de arruinar una parte de la solución y reconstruirla. Leí solo el resumen (el texto es de pago).
- Ropke, S., & Pisinger, D. (2006). An adaptive large neighborhood search heuristic for the pickup and delivery problem with time windows. *Transportation Science, 40*(4), 455–472. https://doi.org/10.1287/trsc.1050.0135. Es la fuente de ALNS: varios operadores que compiten y se usan según cómo rindieron. Texto completo.
- Pisinger, D., & Røpke, S. (2010). Large neighborhood search. In M. Gendreau & J.-Y. Potvin (Eds.), *Handbook of metaheuristics* (2nd ed., pp. 399–419). Springer. https://doi.org/10.1007/978-1-4419-1665-5_13. Describe el marco de destruir y reparar, y ALNS. Texto completo (preprint).

Cómo ubicar el heurístico con mejora frente a esos nombres: es una búsqueda por destrucción y reconstrucción (la familia de LNS y de "ruin and recreate") cuyos movimientos se recorren de forma sistemática, como en un descenso por vecindarios variables (VND). No es ALNS, porque no sortea operadores ni ajusta pesos, y no es VNS completo, porque no tiene sacudida al azar. El descenso por vecindarios también lo describe la tesis de Zanchetta, que ya está en la carpeta, citando a Hansen, Mladenović y Moreno-Pérez (2010).

---

## 10. Archivos de este trabajo

| Archivo | Qué es |
|---|---|
| `uld_planner/src/uld_planner/packing/rebuild.py` | Prototipo del heurístico con mejora. `build_v2` para información completa; `Planner.add_batch` para baches; `Planner(manifest=...)` para usar el manifiesto |
| `uld_planner/src/uld_planner/packing/follow.py` | Seguir un plan armado con el manifiesto (Algoritmo 3) |
| `uld_planner/scripts/trucks.py` | Los camiones de los vuelos de prueba |
| `uld_planner/research/batches/` | Corridas por camiones del 30-nov y sus resultados |
| `uld_planner/tests/test_rebuild.py`, `test_follow.py`, `test_trucks.py`, `test_batches.py` | 31, 8, 37 y 3 tests |
| `uld_planner/research/v2_design/checks.py` | Regenera los números de las secciones 6.2 a 6.4 (30 a 40 minutos) |
| `uld_planner/research/v2_design/resultados.md` y `resultados_*.json` | Salida de `checks.py` |
| `claude/baches-camiones-resultados.md` | Informe de las corridas por camiones |
| `claude/heuristico-v2-diseno.md` | Este archivo |

No se modificó ningún archivo del paquete que esté en git (`columns.py` sigue igual). Nada está commiteado.

Para correrlo, desde `uld_planner/`:

```
python -m pytest tests/test_rebuild.py tests/test_follow.py tests/test_trucks.py tests/test_batches.py
PYTHONPATH=src python research/v2_design/checks.py
```

Las corridas por camiones se regeneran como dice `claude/baches-camiones-resultados.md`, sección 11.
