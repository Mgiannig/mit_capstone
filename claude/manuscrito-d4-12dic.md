# Manuscrito del D4: versión del 12-dic-2026

Fecha: 12-dic-2026. Lo pidió Mariano; lo escribió Claude. Original: `claude/manuscrito-d4-12dic.md` en la carpeta del proyecto. Copia: doc `claude/manuscrito-d4-12dic.md` del Project.

**Qué es.** Mariano pidió reescribir `deliverables/d4/D4 manuscript - expanded version 10 dic.docx` con dos cambios: (1) la entrega final no incluye la optimización en dos etapas, queda solo el primer paso (`DECISIONES.md` 76); (2) el documento hablaba de dos heurísticos y en realidad es uno solo con dos fases; en los resultados se muestra lo que mejora la segunda fase (`DECISIONES.md` 77). El resultado es `deliverables/d4/D4 manuscript - expanded version 12 dic.docx` (51 páginas, igual que la del 10-dic). La versión del 10-dic no se modificó. Sigue siendo un borrador para que el equipo lo reescriba con su voz (`DECISIONES.md` 4 y 5).

**Ningún número cambió.** Se compararon los números de la versión del 10-dic y de esta, bloque por bloque (párrafos y tablas): cambiaron 109 de 376 bloques y las únicas diferencias numéricas son referencias cruzadas agregadas (números de sección y de algoritmo). Ninguna corrida se repitió.

## 1. Nombres (los propuso Claude; falta que Mariano los confirme, `DECISIONES.md` 78)

| Hasta el 10-dic | Desde el 12-dic, en el manuscrito |
|---|---|
| base heuristic / heuristic with improvement (dos heurísticos) | the heuristic (uno solo), con construction phase e improvement phase |
| base heuristic, como corrida | construction phase only: el heurístico con la fase de mejora apagada |
| heuristic with improvement and manifest | both phases (salvo aclaración, usa el manifiesto) |
| heuristic with improvement without manifest | both phases without the manifest |
| sorting phase, filling phase, centering phase (dentro del heurístico base) | sorting, filling, centering: "steps" de la fase de construcción |
| three alternatives | la comparación con el vuelo real, con el resultado del heurístico informado dos veces |

Tres aclaraciones que quedaron escritas en el texto:

- Por camiones las dos fases corren en cada camión. "Construction phase only" no es un estado intermedio de la misma corrida: es el heurístico corrido con la fase de mejora apagada (3.5.3 y 3.6.3).
- El manifiesto lo usa la fase de mejora. La Tabla 5.4 sigue separando la mejora sin el manifiesto y con el manifiesto.
- El Algoritmo 1 es la fase de construcción y el Algoritmo 2 es el heurístico completo por camiones (construcción y mejora en cada camión).

Los docs internos (`ESTADO.md`, `resultados-19-vuelos.md` y los demás) y el código conservan "heurístico base" y "heurístico con mejora". La equivalencia es: heurístico base = solo la fase de construcción; heurístico con mejora = las dos fases.

## 2. Cambio 1: solo el primer paso

La segunda decisión (asignar las ULD a posiciones, peso y balance) no se borró del todo: figura como fuera del alcance en la introducción, en 2.5, 3.3, 4.2 y 5.1, y como trabajo futuro en la sección 6. Motivo: la revisión de literatura separa las dos decisiones (Brandt y Nickel) y el D3 prometía la etapa dos por escrito.

**Secciones 3, 5 y 6 (de Mariano; editadas directo):**

- 3.3: se reescribieron los dos últimos párrafos. Ya no dice "a two-stage solution is proposed"; dice que Brandt y Nickel (2019) distinguen dos problemas, que Desai y otros (2023) modelan el segundo y que este trabajo aborda el primero. Se quitó la nota al equipo que preguntaba si la etapa dos entraba.
- 5 (primer párrafo): "the results of stage one" pasó a "the results of the heuristic". 5.1: "Stage two is not included" pasó a decir que la asignación a posiciones está fuera del alcance.
- 6: en los límites y en el trabajo futuro, "stage two" pasó a "the assignment of the contours to positions and the weight and balance of the aircraft".

**Secciones 1, 2 y 4 (no son de Mariano; con control de cambios, autor "Claude"):** 16 eliminaciones y 11 inserciones, para que el equipo las acepte o las rechace. Los cambios con seguimiento de Adrian Cano y los tres comentarios de Mauricio siguen como estaban.

| Dónde | Decía | Dice |
|---|---|---|
| Introducción, alcance | "Its scope covers two decisions: ... and how to assign the loaded ULDs to their positions on the aircraft" | "one decision"; la asignación a posiciones pasa a la lista de lo que queda fuera del alcance |
| Introducción, pregunta 2 | "... and how these ULDs must be distributed into the plane's cargo spaces" | Se quita esa parte |
| Introducción | "a two-stage deterministic optimization model: the first stage ..., and the second stage ..." | "a deterministic optimization model that addresses the proper arrangement of the boxes within the ULDs. How to position those ULDs inside the aircraft is outside the scope of this work." |
| Introducción, contribución | "in two different ways: the first one to build each ULD layer by layer properly, and the second one to distribute the ULD ..." | "by building each ULD properly; the distribution of the ULDs in the cargo area of the plane is outside its scope." (se fue "layer by layer": el heurístico arma columnas) |
| 2.1, último párrafo | "arrangement of boxes and loading decisions within the aircraft" | "arrangement of boxes within the ULDs" |
| 2.2, último párrafo | "which analyzes both stages" | "which analyzes the ULD loading decisions" |
| 2.3, último párrafo | "... and their subsequent assignment to positions on the aircraft" | Se quita esa parte |
| 2.5, último párrafo | "considers both the arrangement ... and the assignment of the loaded ULDs to positions within the aircraft" | "considers the arrangement of boxes inside the ULDs. The assignment ... is outside its scope." |
| Tabla comparativa, fila del equipo | "Two-stage constructive heuristic: contours first, aircraft positions second", con X en "Aircraft loading" | "Two-phase heuristic for ULD build-up: construction, then improvement"; se quita la X de "Aircraft loading" |
| 4.2 | "the decisions within its scope are the arrangement of boxes inside the ULDs and the assignment of ULDs to positions" | "the decision within its scope is the arrangement of boxes inside the ULDs", y la asignación a posiciones pasa a lo que queda fuera |

**No se tocó, y conviene que el equipo lo mire:**

- Introducción: "This approach is based on formulations ... (Paquay et al., 2016, 2018; Desai et al., 2023)". Desai y otros es el modelo de asignación a posiciones, o sea de la etapa que ya no va.
- 3.1: menciona la asignación de ULD a posiciones al describir el mapeo del proceso actual. Se dejó, porque describe lo que se relevó y no lo que hace el modelo.

## 3. Cambio 2: un heurístico con dos fases

Se editó directo en las secciones 3.4 a 3.6, 5, 6 y el Apéndice A: texto, títulos, encabezados y notas de tablas, títulos de los pseudocódigos y epígrafes.

- 3.4: "The model has two versions, and this manuscript compares them" pasó a "The heuristic works in two phases", con las dos fases definidas ahí.
- 3.5: 3.5.2 se llama "Construction phase" (antes "Base heuristic") y 3.5.4, "Improvement phase" (antes "Heuristic with improvement"). Algoritmo 1: "Construction phase (greedy columns)". Algoritmo 2: "The heuristic for a flight that arrives by trucks: construction phase and improvement phase (destroy and rebuild)". Tabla 3.6: "Building rules of the heuristic".
- 3.6.3 se llama "The comparison and the measures" (antes "The three alternatives and the measures") y define las dos formas de correr el heurístico.
- 5.3 se llama "Comparison with the real flights with the cargo arriving by trucks". Las tablas 5.2 a 5.9 y A.1 a A.5 dicen "construction only" o "construction phase only" y "both phases".
- 6: las conclusiones hablan de "the heuristic"; el resultado con solo la fase de construcción queda como referencia de lo que agrega la mejora.

## 4. Figuras y tablas

- **Figuras 5.1, 5.2 y 5.3:** traían "Base heuristic" y "Heuristic with improvement" en la leyenda. Se redibujaron desde los mismos resultados guardados, con "Construction phase only" y "Both phases". Script y figuras: `deliverables/d4/figures/figuras_fases.py`, `fig_5_1_volume_used.png`, `fig_5_2_gap_row.png` y `fig_5_3_ceiling.png`. El script importa `final20_figure.py` y `gap_real_report.py` sin modificarlos; las figuras de `uld_planner/research/` no se tocaron.
- **Figura 5.1:** de paso se resolvió el punto 6 de `claude/manuscrito-d4-10dic.md`, sección 5. Ya no dice "Preliminary results" ni "Delivery 3": dice "Capacity under the assumptions of the model; not savings" y "* Flight flagged: k_vol or k_weight outside 0.90 to 1.10".
- **Figuras 3.1, 3.2 y 5.4:** no traen los nombres viejos; solo cambió el epígrafe de la 3.1 y de la 5.4.
- **Anchos de columna:** los rótulos nuevos son más largos. Se reacomodaron los anchos de las tablas 5.2, 5.6 y 5.7 sin cambiar el ancho total.
- **Tabla A.4:** el encabezado pasó a dos filas, con "Construction phase only" y "Both phases" agrupando las columnas, porque con diez columnas los rótulos largos no entraban.

## 5. Cómo se verificó

- El .docx pasó el validador de esquema contra el original.
- Comparación de números bloque por bloque (arriba).
- Búsqueda de los nombres viejos en el texto final: no queda "base heuristic", "heuristic with improvement", "both heuristics", "stage one", "stage two" ni "two-stage". Lo que queda con "heuristics" son citas de la literatura y referencias.
- Se convirtió a PDF con LibreOffice y se revisaron las páginas con cambios (introducción, tabla comparativa, 3.3 y 3.4, los dos algoritmos, las tablas y las figuras de resultados y el apéndice). No se abrió en Word.

## 6. Lo que falta

1. **Mariano:** confirmar los nombres en inglés de la sección 1.
2. **Equipo:** aceptar o rechazar los cambios con control de cambios de las secciones 1, 2 y 4 (en especial, la X de "Aircraft loading").
3. **Sigue pendiente del 10-dic** (`claude/manuscrito-d4-10dic.md`, sección 5): abstract y keywords; los números del D3 en las secciones 1 y 4 (la pregunta 3 de la introducción cita 99,1% a 100% contra 81,8% a 92,8% y habla de orden al azar; la introducción manda a "Section 5.4" por los escenarios de arándanos, que hoy son 5.6 y 5.7; 4.4 habla de 24 vuelos y de un "Appendix B" que no existe); la regla de centro de gravedad de Pedro (la nota al equipo de 5.10 sigue en el documento); no hay datos de costos; el largo.
4. **Confirmar citas contra el original** (`claude/manuscrito-d4-10dic.md`, sección 4): sin cambios.

## 7. Cómo se armó

Sobre una copia de la versión del 10-dic, editando el XML del .docx con scripts de Python en la sesión de Claude del 12-dic. Los scripts de edición no quedaron guardados en la carpeta; el de las figuras sí. Para ver todos los cambios de texto uno por uno sirve "Comparar documentos" de Word entre la versión del 10-dic y la del 12-dic. Al momento de copiar la versión del 10-dic, el archivo estaba abierto en Word en la computadora de Mariano: se trabajó sobre lo guardado en disco (10-dic, 17:18).
