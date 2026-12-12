# Manuscrito del D4: versión ampliada del 10-dic-2026

Fecha: 10-dic-2026. Lo pidió Mariano; lo escribió Claude. Original: `claude/manuscrito-d4-10dic.md` en la carpeta del proyecto. Copia: doc `claude/manuscrito-d4-10dic.md` del Project.

**Qué es.** Mariano pidió una versión del entregable 4 que ampliara `deliverables/d4/Draft 4th  deliverable 14 dic.docx`, en un documento nuevo y sin tocar el existente, concentrada en metodología, resultados y conclusiones, con el capstone viejo (`PREVIOUS CAPSTONE AS EXAMPLE - ...docx`) como ejemplo. El resultado es `deliverables/d4/D4 manuscript - expanded version 10 dic.docx` (51 páginas; el draft tenía 28). El draft no se modificó.

**Es un borrador para reescribir.** El equipo reescribe con su voz lo que Claude redacta (`DECISIONES.md` 4 y 5). Está en inglés, con ortografía americana, sin nombrar al sponsor y sin presentar ahorros (`DECISIONES.md` 3, 12 y 13).

## 1. Qué cambió respecto del draft

| Parte | Qué se hizo |
|---|---|
| Portada, secciones 1, 2 y 4, lista de referencias | Sin cambios. Conservan los cambios con seguimiento de Adrian Cano y los comentarios de Mauricio que caen ahí (19, 63 y 66) |
| 3.1 y 3.2 | Solo se pasó a pasado lo que estaba en futuro, en cuatro párrafos sin cambios con seguimiento. El último párrafo de 3.2 se reescribió: decía que los vuelos de validación tenían la configuración del avión confirmada por el sponsor, y los registros no dicen qué avión voló |
| 3.3 | Los dos últimos párrafos se actualizaron: el manuscrito informa la etapa uno y la etapa dos queda como trabajo futuro |
| 3.4 a 3.6 | Reescritas y ampliadas. 3.5 ahora tiene 3.5.1 a 3.5.5 (definiciones y notación, heurístico base, carga por camiones, heurístico con mejora, arándanos) y 3.6 tiene 3.6.1 a 3.6.7 |
| 5 | Reemplazada entera. Pasa a llamarse "5. Results" (antes "Preliminary Results"), con 5.1 a 5.11 |
| 6 | Reemplazada: "6. Conclusions and future research" |
| Apéndice A | Nuevo, después de las referencias: tablas por vuelo (A.1 a A.4) y los números de F20 (A.5) |
| Referencias | Nueve agregadas en orden alfabético (ver sección 4) |

Tablas nuevas: 3.1 a 3.8, 5.1 a 5.9 y A.1 a A.5. Figuras: 3.1 (el diagrama de flujo del D3), 3.2 (`figura_pilas_en.png`), 5.1 (`figura_final_20_en.png`), 5.2 (`figura_gap_fila_en.png`), 5.3 (`figura_techo_vuelos_en.png`) y 5.4 (el gráfico de escenarios de arándanos del D3). Algoritmos 1 y 2, con la notación definida antes.

## 2. De dónde sale cada número

- Tablas por vuelo: se leyeron con un script desde `claude/resultados-19-vuelos.md` y `uld_planner/research/batches/tablas_calibracion_20_es.md` y se pasaron a formato de números en inglés; no se tipearon a mano.
- Números del texto de la comparación: comprobados contra `uld_planner/research/batches/resumen_final_20.json` (grupo de 19 vuelos) y `research/blueberries/resumen_20.json`.
- Comparación contra el óptimo y techo: `claude/comparacion-optimo.md`, secciones 3, 4, 5 y 9.4.
- Escenarios de arándanos del D3 con los dos heurísticos: `claude/arandanos-version2-resultados.md`, tablas 1 y 6.
- Método (pseudocódigos, restricciones, ejemplo, parámetros): `claude/heuristicos-pseudocodigos.md` y `claude/seccion3-material.md`.
- Sensibilidad, manifiesto y tiempos: `claude/resultados-19-vuelos.md`, sección 3, y `claude/ampliacion-20-vuelos.md`.

## 3. Decisiones que tomó Claude al escribir (se pueden cambiar)

1. **El experimento de orden al azar del D3 (su Tabla 5.4) no está.** Motivo: `DECISIONES.md` 24 y 27 (el orden al azar dejó de ser un supuesto y sus Excel se borraron).
2. **La calibración del D3 con cuatro vuelos se presenta rehecha con los 19** (sección 5.2 y tablas A.1 y A.2), no como tabla aparte de cuatro filas.
3. **La etapa dos figura como trabajo futuro**, porque no hay resultados en la carpeta. Hay una nota resaltada en 3.3 para que el equipo lo confirme (`PENDIENTES.md`, sección 4, punto 2).
4. **El centro de gravedad figura como verificado e informado, no impuesto** (sección 5.10 y Tabla 3.4). Hay una nota resaltada: la regla que trabaja Pedro no está incluida (`DECISIONES.md` 66).
5. **La API no se describe**: una oración dice que ofrecer el prototipo como servicio es posible y no es parte del trabajo (`DECISIONES.md` 21; comentario 46 de Mauricio).
6. **No se menciona el tope de 5% de arándano del sponsor** (`DECISIONES.md` 14). El texto dice "eight pallets or more, the number of pallets of the 5% scenario".
7. **Vuelos nuevos = "validation flights"**, con el límite escrito: `k_vol` y `k_weight` se calculan con los datos de cada vuelo.
8. **Sección 5.11 con seis acciones para el sponsor**, separadas en las que puede tomar solo y las que necesitan a quien arma las PAG (`DECISIONES.md` 16). Responde al pedido de los reviewers de acciones claras.
9. **La justificación de la fase de mejora cita literatura publicada** (LNS, ruin and recreate, VND) y no a los advisors (comentario 50 de Mauricio).
10. **Se sacaron del documento nuevo 16 comentarios de Mauricio** (46, 47, 49 a 55, 59, 71, 73, 74, 75, 78 y 79), porque estaban anclados a texto que se reemplazó. Siguen en el draft original.

## 4. Referencias agregadas y qué falta confirmar

Datos bibliográficos comprobados por búsqueda web el 10-dic-2026: Beasley (1985), Brimberg y otros (2023, artículo 106221), Christofides y Whitlock (1977), Herz (1972), Huangfu y Hall (2018, la referencia de HiGHS), Martí, Pardalos y Resende (2018, Handbook of Heuristics), Mladenović y Hansen (1997), Pisinger y Røpke (2010) y Schrimpf y otros (2000).

**Falta que alguien del equipo confirme contra el original** lo que el texto les atribuye: de Mladenović y Hansen (1997) y Schrimpf y otros (2000) solo se leyó el resumen (`papers heuristics/RESUMEN_VNS_ALNS.md`); Herz, Christofides y Whitlock y Beasley no se leyeron (`claude/comparacion-optimo.md`, 9.5); la definición de heurística se apoya en la descripción del Handbook of Heuristics en el sitio de Springer.

## 5. Lo que falta y Claude no pudo completar

1. **Abstract y keywords.** El capstone de ejemplo los tiene; el draft no, y no se escribieron.
2. **Secciones 1 y 4 con números del D3.** La introducción (pregunta 3) cita 99,1% a 100% contra 81,8% a 92,8% y habla de orden al azar; hoy son 97,0% a 101,6% contra 55,2% a 92,8% con 19 vuelos. La sección 4.4 habla de 24 vuelos y de un "Appendix B" que no existe; 4.2 dice "airline's staff" (`PENDIENTES.md`, sección 1, punto 4). No se tocaron porque el pedido era metodología, resultados y conclusiones.
3. **Etapa dos y regla de centro de gravedad de Pedro:** sin resultados.
4. **Ahorros o costos:** no hay datos de costo en la carpeta; el capstone de ejemplo tiene una sección de ahorros y este no.
5. **Largo:** 51 páginas. Si hay límite, lo primero para recortar es el Apéndice A, las tablas 3.1 y 3.2 y las funciones de los algoritmos.
6. **La Figura 5.1** dice en su propio texto "Preliminary results; not savings" y "Delivery 3"; sale de `final20_figure.py`.

## 6. Cómo se armó

Con scripts de Python (python-docx) sobre una copia del draft, en la sesión de Claude del 10-dic; se validó el .docx y se revisó convertido a PDF. Los scripts no quedaron guardados en la carpeta: los cambios siguientes se hacen sobre el .docx.
