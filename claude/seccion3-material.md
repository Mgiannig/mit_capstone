# Material para la Sección 3 del manuscrito

**Qué es.** El 6-dic Mariano decidió que todo lo que la auditoría propuso para la Sección 3 entra (`DECISIONES.md` 62): la tabla de restricciones, los ejes, el ejemplo B, la figura de las pilas lado a lado y la tabla de parámetros. Este documento lo deja en inglés, listo para adaptar. Se suman dos cosas que el manuscrito necesita y que salen de los mismos documentos: la tabla de tiempos de cómputo que pidió Mauricio y la oración que define el heurístico base por camiones. Armado por Claude el 7-dic-2026.

**Cómo usarlo.** Es material, no texto del manuscrito. La Sección 3 la escribe Mariano con sus palabras (`DECISIONES.md` 4 y 5). Cada bloque dice de dónde sale. No hay ningún dato nuevo: todo está traducido de `claude/auditoria-heuristicos.md` (secciones 3.2, 3.3, 4.4, 4.5, 4.6, 4.9 y 6.3) y de `claude/ampliacion-20-vuelos.md` (sección 6).

**Nombres en inglés (`DECISIONES.md` 56).** "Base heuristic" y "heuristic with improvement"; con el manifiesto, "heuristic with improvement and manifest". El sponsor no se nombra (`DECISIONES.md` 12).

**Dos avisos antes de copiar.**

- Lo que la auditoría daba como "pendiente de confirmar con Claudia" ya no se va a confirmar (`DECISIONES.md` 63). En el texto en inglés figura como supuesto del equipo.
- La tabla de restricciones es la del heurístico base. La auditoría no trae una tabla igual para el heurístico con mejora; lo que garantiza ese heurístico está en su sección 4.10.

---

## 1. Ejes y contorno

Fuente: `claude/auditoria-heuristicos.md`, 3.2.

> **Axes.** Each contour has a usable base of 303 × 210 cm. The x axis runs along the length (303 cm), the y axis runs across the width (210 cm), and z is the height. The edge y = 0 is the inner side of the pallet.
>
> **Shape of the contour.** The contour is stepped: the higher the load, the narrower the available width.
>
> | The top of the box reaches up to | Available width, measured from the inner side |
> |---|---|
> | 119 cm | 210 cm |
> | 157 cm | 187 cm |
> | 210 cm | 150 cm |
> | 254 cm | 107 cm |
>
> A box is inside the contour if its outer edge does not go beyond the width that corresponds to the height of its top. That the contour narrows only on the outer side is an assumption of the team.
>
> **Boxes.** All runs use five box types, and all of them are 100 cm long. The widths are 50 cm (full), 25 cm (half and quarter), 33 cm (third) and 12.5 cm (eighth). The height is fitted per flight in the calibration; in flight C1 it is 22.3 cm for full and half boxes and 11.15 cm for the other three.
>
> **Weight limits.** 6,804 kg per contour, and the payload of the flight, which in C1 to C4 goes from 38,079 to 39,816 kg. The tare of the contours is set to zero.
>
> **Positions.** 22 identical contours, filled in the given order.

Nota: el payload de cada vuelo sale de 52.480 kg menos el peso real de la carga que no va en las 22 posiciones (manuscrito del D3). El 6-dic quedó que se mantiene 52.480 kg y que el manuscrito aclara que se compara contra peso físico, no contra CHW (`DECISIONES.md` 57).

---

## 2. Tabla de restricciones

Fuente: `claude/auditoria-heuristicos.md`, 3.3. Es la del heurístico base.

> | Constraint | How the base heuristic handles it | How it is verified |
> |---|---|---|
> | Inside the stepped contour | Tested before placing each box | Validator: 0 violations in the stored runs |
> | No overlap | By construction: rows and stacks do not intersect | Validator: 0 violations |
> | Support | Stricter than the rule. Each box rests its whole base on the floor or on a single box below. The rule of the validator asks for 80% | Validator: 0 violations |
> | Weight per contour and payload | Tested before placing each box | Validator: 0 violations of the weight per contour |
> | Orientation | Boxes lie flat and rotate only about the vertical axis | By construction |
> | Weight a box can bear on top | Tested, but no flower box type has that value loaded. Only the blueberry pallet has it | See the note below |
> | Center of gravity within 10% of the base | **Not enforced.** The load is centered at the end and the validator reports it | See the note below |
>
> The validator is a separate program that does not use the bookkeeping of the heuristic.

Notas para el texto:

- **Centro de gravedad.** El manuscrito no puede decir que los planes cumplen todas las restricciones sin aclarar esta (`claude/auditoria-heuristicos.md`, hallazgo 1; `PENDIENTES.md`, sección 6). El 6-dic Mariano dijo que el centro de gravedad va a ir en el D4, pero todavía no se trabajó en eso (`DECISIONES.md` 54).
- **Peso encima de una caja.** No hay dato para la flor (`claude/auditoria-heuristicos.md`, hallazgo 7). Es un supuesto a declarar.

---

## 3. Las tres reglas y la figura de las pilas lado a lado

Fuente: `claude/auditoria-heuristicos.md`, 4.4.

> | Rule | Order of the box types | How it stacks |
> |---|---|---|
> | r_0 | By volume, largest first | One stack per column. This is the base heuristic |
> | r_1 | The same | Side-by-side stacks: a box smaller than the surface it rests on leaves the rest of that surface free for another stack |
> | r_2 | By base area, largest first, and then by height | Side-by-side stacks, as r_1 |
>
> When a box does not cover the whole surface it rests on, the free part is split into two strips. The strip beside the box takes the full depth of the surface. The strip behind the box has only the width of the box. Boxes placed on a strip rest their whole base on the box below.
>
> With the box catalog of the runs the strip behind never appears, because every box is 100 cm long and covers the whole depth.

**Figura.** `uld_planner/research/pseudocode/figura_pilas_en.png` (en inglés) y `figura_pilas_es.png` (en castellano). Las genera `stacks_figure.py`, en la misma carpeta. Es un esquema: una columna vista de frente, con una caja full de 50 cm de ancho y cajas half de 25 cm. No calcula nada.

Epígrafe propuesto:

> **Figure X.** One column seen from the front. With rule r_0 a half box placed on a full box leaves the rest of the surface unused. With rules r_1 and r_2 a second stack is built beside it.

---

## 4. Ejemplo B

Fuente: `claude/auditoria-heuristicos.md`, 4.6. Corrido con `uld_planner/research/audit/ejemplo_v2.py`.

> **Example: a rebuild that is accepted.** One contour, 108 full boxes and 24 half boxes, with the box sizes of Table 4.1 of the third deliverable.
>
> - The base heuristic fills the floor with 13 stacks and leaves 4 half boxes out. It loads 128 boxes: 118 full box equivalents.
> - In the third row there is a stack of 6 full boxes with 4 half boxes on top. Those 4 half boxes take 25 of the 50 cm of width.
> - The improvement phase tries rule r_1 on that contour. With r_1, another stack of 4 half boxes fits beside them: exactly the ones that had been left out.
> - The comparison of the two plans is decided by its first criterion, the product loaded: 120 against 118 full box equivalents. The rebuild is accepted. Six rebuilds were tried in total and one was accepted.

Para que el ejemplo se entienda hace falta haber dicho antes cómo se comparan dos planes. Los cinco criterios, en orden (fuente: `claude/auditoria-heuristicos.md`, 4.5):

> | # | Criterion | Where it is measured | Better is |
> |---|---|---|---|
> | a | Product of this truck that was loaded | In the plan of the truck | More |
> | b | Product still to arrive that ends up loaded | In the projected end of the flight | More |
> | c | Contours with the center of gravity outside the tolerance | In the projected end of the flight | Fewer |
> | d | Contours in use | In the projected end of the flight | Fewer |
> | e | Volume loaded in the last contour in use | In the projected end of the flight | Less |
>
> Flowers are counted in full box equivalents: full 1, half 0.5, third 0.3333, quarter 0.25, eighth 0.125. The first criterion that does not tie decides.

Nota: el orden de los criterios lo propuso Claude y nunca lo confirmaron los advisors (`PENDIENTES.md`, sección 4, punto 6). El 6-dic el diseño quedó como está (`DECISIONES.md` 61).

---

## 5. Tabla de parámetros

Fuente: `claude/auditoria-heuristicos.md`, 6.3.

> | Parameter | Value | Source |
> |---|---|---|
> | Positions | 22 | Run scripts |
> | Usable base of the contour | 303 × 210 cm | File of the sponsor, transcribed by the team |
> | Maximum height of the contour | 254 cm | Same |
> | Weight limit per contour | 6,804 kg | Third deliverable, section 3.5 |
> | Tare of the contour | 0 | Run scripts |
> | Support required by the validator | 80% of the base | Assumption of the team |
> | Support given by the heuristics | 100% of the base | By construction |
> | Tolerance of the center of gravity | 10% of the length and of the width | Assumption of the team |
> | Rules of the heuristic with improvement | r_0, r_1, r_2 | Prototype |
> | Neighborhoods | ONE, TAIL | Prototype |
> | Maximum number of improvement sweeps | 50 | Prototype |
> | Arrival orders per flight | 30 | Run scripts |

En la auditoría las fuentes son archivos: `research/batches/run.py`, `rebuild.py` (`max_sweeps`), `research/batches/final20.py` y `uld_planner/docs/ASSUMPTIONS.md`.

---

## 6. Tabla de tiempos de cómputo

Fuente: `claude/ampliacion-20-vuelos.md`, sección 6 (`uld_planner/research/batches/tiempos_maquina.jsonl`). Es la tabla que pidió Mauricio (comentario 40 del feedback del D3).

> | Arrival of the load | Algorithm | Runs | Trucks per flight | Seconds of computing, whole flight: median (minimum to maximum) | Seconds, slowest truck: median (maximum) |
> |---|---|---|---|---|---|
> | Full information | Base heuristic | 20 | 1 | 0.08 (0.03 to 0.11) | |
> | Full information | Heuristic with improvement | 20 | 1 | 11.33 (1.19 to 22.20) | |
> | By trucks | Base heuristic | 60 | 2 to 22 | 0.13 (0.02 to 0.21) | 0.03 (0.07) |
> | By trucks | Heuristic with improvement and manifest | 60 | 2 to 22 | 46.54 (1.32 to 85.32) | 6.40 (16.17) |
>
> Measured on one machine: Intel Core i7-10700 at 2.90 GHz, in a Linux virtual machine with 4 processors, Python 3.10.12, one process. The 20 flights; by trucks, three arrival orders per flight. The times are those of the planner and do not include reading the data.

---

## 7. Qué es el heurístico base por camiones

Fuente: `claude/auditoria-heuristicos.md`, 4.9 y hallazgo 2. El Algoritmo 1 recibe todas las cajas juntas, así que el manuscrito tiene que decir qué se corre cuando la carga llega por camiones.

> When the load arrives by trucks, the base heuristic is the construction phase of Algorithm 2 with rule r_0 alone and without the improvement phase. It continues the stacks left by the earlier trucks, it centers only the contours built by a single truck, and it does not use the manifest, except to know which truck is the last one.

---

## 8. Lo que este documento no trae

- **El ejemplo A** (la mejora que se rechaza por el centro de gravedad). Está en `claude/auditoria-heuristicos.md`, 4.6. Mariano pidió el B.
- **El costo de cómputo en notación de complejidad.** Está en `claude/auditoria-heuristicos.md`, 3.7 y 4.8.
- **Una figura de los ejes.** La auditoría anota que los papers la traen y que acá falta; no está hecha.
