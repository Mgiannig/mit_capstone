# Estado del capstone (leer primero)

Actualizado: 1-dic-2026 (Claude, a pedido de Mariano).
Original: `claude/ESTADO.md` en la carpeta del proyecto (git). Copia: doc `claude/ESTADO.md` del Project. Si se cambia uno, se cambia el otro.

Cada dato lleva su fuente entre paréntesis. Si algo de acá contradice al archivo fuente, gana el archivo fuente y se corrige acá. Lo que no está registrado en ningún archivo va a `PENDIENTES.md`; no se completa de memoria.

Abreviaturas: **CTX** = `CAPSTONE_CONTEXT.md` (histórico, cerrado al 17-nov-2026). **M23** = `meetings/23-11-2026.txt`. **FB-x** = `feedback.xlsx` (planilla de notas, fila del equipo 10). **FB-d** = `FEEDBACK Third deliverable 15 nov_D3.docx` (comentarios de Mauricio Gamez sobre el manuscrito del D3).

## 1. Dónde estamos

- Entregables 1 a 3 presentados; el D3 se entregó para el 15-nov-2026 (CTX §2).
- Notas (FB-x): D2 0,857; D3 0,775 (manejo de datos 0,9; resultados 0,7; interpretación 0,5; póster 1). El D1 figura en 0: ver `PENDIENTES.md`.
- Sigue el D4, "Conclusions & Final". **Se entrega el 18-dic-2026** (Mariano, 29-nov; coincide con el encabezado de FB-x).
- El feedback del D3 está en dos archivos: FB-x (observaciones generales de los reviewers) y FB-d (19 comentarios de Mauricio Gamez, fechados 23-nov-2026).
- La Sección 3 del manuscrito (Methods and procedures) es de Mariano y la redacta con sus palabras (indicación de Mariano).

## 2. Plan vigente para el D4

**Objetivo según los advisors (M23).** Mostrar que el algoritmo llena el avión con flores igual o mejor que la práctica actual, y explorar cuánto arándano entra en lo que sobra sin dejar de cumplir la demanda. No hace falta demostrar un empaque óptimo.

**Comparación de la entrega final** (Mariano, 1-dic; `DECISIONES.md` 32 y 33). Tres alternativas, con la carga llegando por camiones: no usar ningún heurístico (los vuelos reales), la versión 0 (el heurístico del D3) y la versión 2, que usa el manifiesto (`DECISIONES.md` 34; supuesto: quienes arman las PAG siempre pueden leerlo). La tabla está en `claude/baches-camiones-resultados.md`, secciones 0 y 5.3, con las medidas que usó el D3 contra los vuelos reales (PAG usadas, cajas extra, volumen usado y ganancia en puntos); se regenera con `run.py final`. Los datos no dicen cuántas PAG armó cada vuelo real: "sin heurístico" se mide por el total del vuelo.

**Cómo se llega a esa comparación** (decisión de Mariano del 24-nov; el desglose en tres filas lo propuso Claude ese día para no mezclar dos efectos):

| Fila | Llegada de la carga | Algoritmo | Estado al 1-dic |
|---|---|---|---|
| A | Información completa | Versión 0 (la del D3) | Corrida en el D3; regenerada el 29-nov por script, idéntica (sección 3) |
| B | Por baches (camiones) | Versión 0, construyendo sobre lo ya armado | Corrida el 30-nov con los camiones de C1 a C4, 30 órdenes de llegada por vuelo (`claude/baches-camiones-resultados.md`, sección 4). Es la versión 2 con la mejora apagada (`rebuild.py`, `Planner(improve=False)`) |
| C | Por baches (camiones) | Versión 2 = versión 0 + destruir y reconstruir (hasta el 29-nov figuraba como "versión 1"). Con el manifiesto, juzga cada reconstrucción por el final proyectado del vuelo | Diseñada el 29-nov y ampliada el 30-nov (`claude/heuristico-v2-diseno.md`). Corrida el 30-nov sobre los mismos camiones y órdenes, con y sin manifiesto (`claude/baches-camiones-resultados.md`, sección 5). La versión 2 de la entrega final usa el manifiesto (Mariano, 1-dic; `DECISIONES.md` 34). Falta que Mariano confirme el resto del diseño |

La versión 2 también corre con información completa. Resultados del prototipo sobre las ocho corridas de calibración, y pruebas exploratorias con tamaños reales y baches sintéticos: `uld_planner/research/v2_design/resultados.md` (resumen y advertencias en `claude/heuristico-v2-diseno.md`, sección 6). Resultados por camiones: `uld_planner/research/batches/resultados.md` (explicados en `claude/baches-camiones-resultados.md`).

**Otra manera de usar el manifiesto, medida el 30-nov:** armar el plan completo antes del primer camión y que cada caja vaya al lugar que el plan guarda para su tipo (`uld_planner/src/uld_planner/packing/follow.py`). Da el resultado de información completa sea cual sea el orden de llegada, a cambio de tener más PAG en curso a la vez (`claude/baches-camiones-resultados.md`, sección 6). No entra en la comparación de la entrega final, que es camión por camión (`DECISIONES.md` 32, lectura de Claude); queda como alternativa medida.

**Baches.** Un bache es un camión que llega al aeropuerto y deja sus cajas. Quienes arman las PAG tienen el manifiesto del vuelo: saben cuántas cajas de cada tipo llegan, pero no cuándo llega cada camión. Los vuelos se llenan en un lapso de 2 a 6 horas (Mariano, 30-nov; `DECISIONES.md` 29). Modelo usado el 30-nov, propuesto por Claude y confirmado por Mariano el 1-dic (`DECISIONES.md` 31): un camión es lo que una poscosecha (campo `PC_Despacho` de `shipment_detail`) despachó a ese vuelo, entre 11 y 17 camiones por vuelo; a cada camión se le aplica el 70,8% del D3; el orden de llegada se sortea (30 órdenes por vuelo). Como no se sabe cuántas cajas trae un camión, hay tres variantes: dos camiones por poscosecha (la reunión con Elite dice que cada una manda uno o dos por día) y topes de 500 y de 250 cajas por camión, que no tienen fuente. Lo arma `uld_planner/scripts/trucks.py`; el detalle queda en `uld_planner/calibration/camiones.md`.

**Fase de mejora (M23).** Mauricio: conservar la mejor solución, desarmar dentro del algoritmo la asignación de un pallet o ULD y reconstruirla con otro orden o regla; una o dos reglas adicionales alcanzan; no es desarmar físicamente un pallet. Chris: por tiempo, mejora acotada a la ULD que se está armando. Si la fase de mejora se termina, las tablas principales muestran el resultado final y el detalle anterior pasa a apéndice; no se borra el trabajo existente.

**Marco.** Elite no controla a quien arma las PAG en el aeropuerto: la solución principal tiene que funcionar sin ese control y lo que requiera control va como recomendación académica (Mariano, 19-nov).

**Lo que piden los reviewers (FB-x).** Menos escenarios nuevos y más solidez en los que ya hay; aclarar qué peso se usa en cada cálculo (CHW contra peso físico y el payload de 52.480 kg); justificar el reparto 70,8% / 29,2%; separar calibración de validación independiente; explicar cómo se calcularon k_vol y k_weight y si se aplican igual a todos los tipos de caja; en el experimento al azar, decir cómo se resumen las repeticiones, usar más y reportar media y desvío; separar desempeño del modelo de mejora operativa; sumar una fase de mejora; dar acciones claras para el sponsor; entregar póster y documentos en las plantillas originales; revisar afiliaciones.

**Lo que pide Mauricio en el manuscrito (FB-d).** Definir ULD, contour, PAG, `qt` y toda la notación antes del pseudocódigo; describir brevemente qué es una heurística; citar el Algoritmo 1 en el texto; no justificar con "por consejo de los advisors" (dos comentarios), citar material publicado; decir de dónde salen los resultados de la comparación con Gurobi (3.6); una figura ilegible; Tabla 4.1 sin referencia en el texto; definir y explicar la Tabla 5.2; agregar una tabla de tiempos de cómputo; explicar el eje y de la Figura 5.1; duda sobre si la API es necesaria.

## 3. Estado del código y de la carpeta (revisado el 28, el 29 y el 30-nov; el 1-dic solo cambió lo de baches)

- `uld_planner/`: versión 0 "greedy columns" en `src/uld_planner/packing/columns.py`, validador independiente en `packing/validate.py`; la etapa dos y el modelo exacto existen y no se reportaron (README; CTX §5.3).
- Baches y mejora: prototipo de la versión 2 en `src/uld_planner/packing/rebuild.py` (29-nov; el 30-nov se le agregó la opción `manifest`), con 31 tests en `tests/test_rebuild.py` y los chequeos en `research/v2_design/`. Del 30-nov: `scripts/trucks.py` (camiones de cada vuelo), `src/uld_planner/packing/follow.py` (seguir el plan del manifiesto), las corridas por camiones en `research/batches/` y los tests `test_trucks.py`, `test_follow.py` y `test_batches.py`. Del 1-dic: la corrida de la comparación de la entrega final (`research/batches/run.py final`, con sus resultados en `resultados_final.json` y `comparacion_final.json`) y un test más en `test_batches.py`; además `research/pseudocode/ejemplo_v0.py`, un ejemplo chico de la versión 0 para el doc de pseudocódigos. Nada de esto modifica `columns.py` ni está conectado a la API o a la línea de comandos. Antes de eso, desde el 19-nov lo único nuevo en `uld_planner/` era `research/real_catalog/` y la calibración rehecha.
- El estado inicial existe a medias: `ULDSlot.existing` conserva las cajas ya armadas, pero las filas nuevas arrancan después de lo existente y las columnas abiertas no se reconstruyen (`columns.py`, líneas 111 a 119). Para encadenar baches hay que resolverlo. El prototipo de la versión 2 lo resuelve de otra forma: guarda el estado del planificador entre baches; las PAG recibidas por `existing` siguen como en la versión 0.
- Git: último commit `137a8b9` "avances" (24-nov), rama `main` al día con `origin`. Sin commitear: el borrado de `research/arrival_order`, `heuristic_v1` y `order_scenarios` (a propósito, Mariano 24-nov); `meetings/23-11-2026.txt` modificado; sin seguimiento `feedback.xlsx`, `Vuelos calibración.xlsx`, `papers heuristics/`, `claude/` y, del 29 y el 30-nov, en `uld_planner/`: `src/uld_planner/packing/rebuild.py` y `follow.py`, `scripts/trucks.py`, `tests/test_rebuild.py`, `test_trucks.py`, `test_follow.py` y `test_batches.py`, `research/v2_design/`, `research/batches/`, `research/pseudocode/` (1-dic) y `calibration/camiones.csv` y `camiones.md`.
- **Calibración contra vuelos reales, rehecha el 29-nov.** `uld_planner/scripts/calibration.py` arma todo desde `data/` (tabla de 35 vuelos, C1 a C4, k_vol y k_weight, reparto del 70,8%, corridas R1 y R2) con las fórmulas del Excel del D3 y corre la versión 0 con información completa. No tiene orden al azar. Salidas en `uld_planner/calibration/`: `vuelos.csv`, `escenarios.json`, `demanda_calibracion.csv`, `resultados_v0_completa.json`, `resumen.md` y `cajas_por_guia.csv` (cajas por guía, poscosecha y tipo; sirve para armar los baches). Se corre con `PYTHONPATH=src python scripts/calibration.py` desde `uld_planner/`.
- Verificación del 29-nov: las 8 corridas dan lo mismo que el D3 (224 campos comparados contra `outputs/d3_calibration/calibration_size.json`, 0 diferencias); la demanda coincide con la del Excel viejo (60 filas) y la tabla de vuelos también (35 de 35, 20 candidatos). Criterios como en el D3: pasan 1, 2, 4 y 5; el 3 no pasa por C4 (19 PAG contra 18,99). El validador marca una PAG fuera de la tolerancia de centro de gravedad en C1_R1 y en C3_R1.
- Los Excel `calibracion_vuelos_reales_v1_1.xlsx` y `calibracion_resultados_v1.xlsx` se borraron a propósito (Mariano, 29-nov: incluían el orden al azar) y no se restauran; siguen en el historial de git (commit `8d2197e`). `scripts/d3_calibration.py` ya no se corre directo (lee ese Excel); `calibration.py` reutiliza su función `run`.
- `uld_planner/outputs/` está fuera de git (`.gitignore`): los escenarios del D3 (`outputs/scenarios/`, `outputs/d3_calibration/scenario_5pct.json`) existen solo en esta máquina. `uld_planner/calibration/` sí puede entrar a git; falta commitearlo junto con `scripts/calibration.py`.
- Tests: ocho archivos en `uld_planner/tests/` (`test_rebuild.py` es del 29-nov; `test_trucks.py`, `test_follow.py` y `test_batches.py`, del 30-nov). El 1-dic se corrieron en una copia del paquete en la sesión de Claude: 105 aprobados y 4 salteados (los que piden los Excel del sponsor o el workbook de escenarios, que no estaban en esa copia). En esta máquina no se corrieron.

## 4. Qué no usar como fuente

- **Números de los estudios borrados el 24-nov** (orden de llegada, versión 1 con mapa de alturas, escenarios de orden). Siguen citados en tres docs del Project: `claude/v0-logic-and-test-scenarios.md`, `claude/minuta-2026-11-19-calibracion.md` y `claude/box-master-findings.md`. No tienen fuente reproducible. De esos docs sí vale la descripción de la lógica de la versión 0, la minuta y el catálogo real.
- **Medidas del maestro para wet pack**: no son la caja que viaja (`claude/box-master-findings.md`, punto 2). `Vuelos calibración.xlsx` (24-nov) lista cajas wet pack con esas medidas; revisarlo con Pedro antes de usarlo como entrada.
- **`aircraft/767_capacity_notes/`**: escritas antes de tener los PDF, con valores a corregir (CTX §5.1).
- **`contextcapstone-context-brief.md`** (10-sep-2026): anterior a las reuniones de octubre con el sponsor. Varios puntos quedaron superados (por ejemplo, quién arma los pallets).
- **`uld_planner/docs/ASSUMPTIONS.md`** (10-nov-2026): vale como registro de supuestos de la versión 0, pero fecha la reunión con Elite el 20-oct; las actas firmadas dicen 15-oct (CTX §6.1).

## 5. Dónde está cada cosa

| Tema | Archivo |
|---|---|
| Decisiones con fecha y fuente | `claude/DECISIONES.md` |
| Lo que no se sabe y lo que hay que preguntar | `claude/PENDIENTES.md` |
| Historia y detalle de D1 a D3, datos del sponsor, actas 6 a 16, literatura, convenciones | `CAPSTONE_CONTEXT.md` (en el Project: `claude/CAPSTONE_CONTEXT.md` y `_part2`) |
| Reuniones posteriores al D3 | `meetings/Minuta_Calibracion_Modelo_2026-11-19-v2.docx`, `meetings/20-11-2026.txt`, `meetings/23-11-2026.txt` |
| Feedback del D3 | `feedback.xlsx`, `FEEDBACK Third deliverable 15 nov_D3.docx` |
| Manuscrito del D3 entregado | `deliverables/D3_analysis/Third deliverable 15 nov.docx` |
| Lógica de la versión 0 | `uld_planner/src/uld_planner/packing/columns.py`; `uld_planner/docs/DOCUMENTATION.md` §5.4 |
| Calibración contra vuelos reales (versión 0, información completa) | `uld_planner/scripts/calibration.py`; `uld_planner/calibration/resumen.md` |
| Supuestos del prototipo | `uld_planner/docs/ASSUMPTIONS.md` |
| Catálogo real de cajas | `uld_planner/research/real_catalog/`; `claude/box-master-findings.md` |
| Sets de prueba de Pedro | `data_sets/sets_prueba_heuristico_v1.xlsx` y `.md` |
| Pseudocódigos de los dos heurísticos (1-dic): versión 0, el del D3 con la explicación rehecha por las críticas del feedback, y versión 2, por camiones y con el manifiesto. Presentados con el estilo de los papers de `papers heuristics/` (fases antes de la caja, `Require` y `Ensure`, bloques cerrados, "fits" como función); qué se tomó de cada paper está en su sección 4 | `claude/heuristicos-pseudocodigos.md`; ejemplo corrido de la versión 0 en `uld_planner/research/pseudocode/ejemplo_v0.py` |
| Diseño y pseudocódigo de la versión 2 (construir, destruir y reconstruir) | `claude/heuristico-v2-diseno.md`; prototipo en `uld_planner/src/uld_planner/packing/rebuild.py`; números en `uld_planner/research/v2_design/resultados.md` |
| Baches por camión: modelo, corridas, resultados y comparación de la entrega final (30-nov y 1-dic) | `claude/baches-camiones-resultados.md`; camiones en `uld_planner/scripts/trucks.py` y `uld_planner/calibration/camiones.md`; números en `uld_planner/research/batches/resultados.md` |
| Papers de heurísticas para el D4 | `papers heuristics/` (tres PDF); resumen de los tres en `papers heuristics/RESUMEN_papers_heuristicas.md` (en el Project: `claude/papers-heuristicas-resumen.md`). VNS y ALNS (30-nov; los PDF no están en la carpeta): `papers heuristics/RESUMEN_VNS_ALNS.md` (en el Project: `claude/papers-vns-alns-resumen.md`) |
