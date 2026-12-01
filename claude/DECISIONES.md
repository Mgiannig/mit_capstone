# Registro de decisiones del capstone

Actualizado: 1-dic-2026. Original: `claude/DECISIONES.md` en la carpeta del proyecto (git). Copia: doc `claude/DECISIONES.md` del Project.

Reglas del registro: se agrega al final, no se reescribe. Cada fila dice quién decidió y dónde consta. Una decisión que deja de valer no se borra: se marca "sin efecto" y se anota cuál la reemplaza. "Mariano (chat)" significa que Mariano lo dijo en una conversación con Claude y no consta en un archivo de la carpeta. CTX = `CAPSTONE_CONTEXT.md`; M23 = `meetings/23-11-2026.txt`.

## Vigentes

| # | Fecha | Decisión | Quién | Dónde consta |
|---|---|---|---|---|
| 1 | 8-oct-2026 | Decir "two stage", no "bilevel"; "deterministic" una sola vez; justificar optimización frente a simulación | Advisors | CTX §10.4 (acta 10) |
| 2 | 10-oct-2026 | No inventar nada: todo número y toda descripción de la operación sale de una fuente listada | Mariano | CTX §10.2 |
| 3 | 11-oct-2026 | Ortografía americana en los entregables (optimization, center) | Equipo | CTX §10.1 |
| 4 | Sin fecha | El equipo reescribe con su voz lo que Claude redacta; Claude propone cambios y no los aplica salvo pedido | Equipo | CTX §10.5 |
| 5 | Sin fecha | La Sección 3 del manuscrito es de Mariano | Mariano (chat) | Sin archivo |
| 6 | 15-oct-2026 | Heurística, no matheurística; el MIP solo en casos chicos como referencia | Advisors | CTX §2.1 |
| 7 | 22-oct-2026 | Un solo tipo de avión; empezar con un greedy simple (first fit decreasing) y refinar después | Advisors | CTX §6.2 (acta 13) |
| 8 | Sin fecha | Gurobi para la optimización exacta | Equipo; Mariano (chat) | Manuscrito D2/D3 §3.6 (CTX §3.4) |
| 9 | 7-nov-2026 | El porcentaje de arándano se mide sobre el CHW del avión completo | Pedro | `data_sets/sets_prueba_heuristico_v1.md` |
| 10 | 9-nov-2026 | Se eliminan los heurísticos anteriores; la versión 0 "greedy columns" es la base contra la que se miden las siguientes | Equipo | `uld_planner/README.md` |
| 11 | 12-nov-2026 | Nombres de los modos: flowers only, exclusive, mixed | Advisors | CTX §10.9 (acta 16) |
| 12 | 12-nov-2026 | El sponsor no se nombra en el manuscrito | Advisors | CTX §10.11 |
| 13 | 12-nov-2026 | Los resultados se presentan como preliminares, nunca como ahorros | Advisors; equipo | CTX §10.12 |
| 14 | Antes del 15-nov | El manuscrito no dice que el sponsor espera como máximo 5% de arándano; muestra el análisis de 5% a 30% | Equipo (preferencia de Pedro) | CTX §10.13 |
| 15 | Hacia el 15-nov-2026 | "Mostrar cómo luce el modelo" se refiere al modelo del heurístico, no a las ecuaciones; el foco es el heurístico | Mariano (chat) | Sin archivo |
| 16 | 19-nov-2026 | Elite no controla a quien arma las PAG: la solución principal funciona sin ese control; lo que requiere control va como recomendación académica | Mariano (chat) | Sin archivo; acta 11 dice que arma un handler |
| 17 | 19 y 20-nov-2026 | Se puede asumir que todas las cajas están listas para cargarlas en orden (Mauricio, 19-nov). El 20-nov Claudia dijo que no necesariamente es así, pero que se sabe cuántas cajas llegan y de qué tipo; según Mauricio no cambia el supuesto | Advisors; Mariano (chat) | `meetings/20-11-2026.txt` (la nota no dice con quién fue; Mariano indicó que fue Claudia) |
| 18 | 23-nov-2026 | Procesar la carga por baches: se optimiza el bache que llega teniendo en cuenta lo ya armado; la suma de los baches da el total de cajas | Advisors (Mauricio) | M23 |
| 19 | 23-nov-2026 | Fase de mejora por desarme y reconstrucción dentro del algoritmo, con una o dos reglas adicionales | Advisors (Mauricio, Chris) | M23 |
| 20 | 23-nov-2026 | No borrar el trabajo existente: si hay fase de mejora, el detalle anterior pasa a apéndice | Advisors (Chris, Mauricio) | M23 |
| 21 | 23-nov-2026 | La API no es el entregable central; el foco es la heurística, cómo funciona y la solución que produce. La API ya existe (Vercel) y queda como posibilidad futura; Mariano quería que el prototipo terminara siendo una API | Advisors (Mauricio) | M23; `FEEDBACK Third deliverable 15 nov_D3.docx`, comentario 13 |
| 22 | 24-nov-2026 | Estrategia del D4: versión 0 tal cual pero por baches, y versión 1 con desarme y reconstrucción; correr también el D3 por baches para comparar | Mariano (chat) | Sin archivo |
| 23 | 24-nov-2026 | Se borran los estudios hechos después del D3 (`research/arrival_order`, `heuristic_v1`, `order_scenarios` y sus tres docs del Project). Se conservan el catálogo real, el doc de la lógica de la versión 0 y la minuta del 19-nov. No se restaura nada | Mariano (chat) | `git status` (borrado sin commitear) |
| 24 | 24-nov-2026 | El orden al azar deja de ser un supuesto del algoritmo; la comparación es información completa contra baches | Mariano (chat) | Sin archivo |
| 25 | 27-nov-2026 | Reparto de las cajas de un vuelo entre baches: tipo camión | Mariano (chat) | Sin archivo |
| 26 | 28-nov-2026 | `ESTADO.md`, `DECISIONES.md` y `PENDIENTES.md` pasan a ser el contexto vigente; `CAPSTONE_CONTEXT.md` queda como histórico al 17-nov | Mariano (chat) | Estos archivos |
| 27 | 29-nov-2026 | La calibración contra vuelos reales se rehace por script desde `data/`, sin orden al azar. Los Excel de calibración del D3 no se restauran: se borraron porque incluían supuestos que ya no valen, como sortear el orden de las cajas | Mariano (chat) | `uld_planner/scripts/calibration.py`; `uld_planner/calibration/` |
| 28 | 29-nov-2026 | La versión con fase de mejora se llama versión 2 (reemplaza el nombre "versión 1" de la decisión 22) y la versión 0 queda como está. Por ahora solo se diseña el heurístico nuevo con su pseudocódigo, apoyado en la minuta con los advisors y en los papers; se puede validar con tests | Mariano (chat) | Sin archivo; el diseño está en `claude/heuristico-v2-diseno.md` |
| 29 | 30-nov-2026 | Un bache es un camión que llega al aeropuerto y deja sus cajas. Quienes arman las PAG tienen el manifiesto del vuelo: saben cuántas cajas grandes, medianas y chicas va a haber, pero no cuándo llegan. Los vuelos se van llenando en un lapso de 2 a 6 horas, según Claudia | Mariano (chat) | Sin archivo. La nota `meetings/20-11-2026.txt` dice "ventana de 6 u 8 horas": ver `PENDIENTES.md`, sección 1 |
| 30 | 30-nov-2026 | Plan de trabajo, por partes: buscar y leer los papers de VNS y ALNS; modelar los baches con los vuelos de prueba; volver a correr el heurístico del D3 con esos baches; diseñar el heurístico que construye y destruye y comparar sus resultados con el anterior y con los vuelos reales; mostrar los resultados y explicar lo hecho. Priorizar una respuesta y un proceso buenos sobre uno rápido | Mariano (chat) | Sin archivo; lo hecho está en `claude/baches-camiones-resultados.md` |
| 31 | 1-dic-2026 | Se confirma el modelo de baches del 30-nov: un camión es lo que una poscosecha despachó al vuelo | Mariano (chat) | Sin archivo; el modelo está en `claude/baches-camiones-resultados.md`, sección 2 |
| 32 | 1-dic-2026 | La entrega final compara tres alternativas: el heurístico versión 1, el heurístico versión 2 y no usar ningún heurístico. Es lo pedido el 30-nov (decisión 30) | Mariano (chat) | Sin archivo. Lectura de Claude, pendiente de confirmar: "versión 1" es el heurístico del D3 (versión 0 en el código y en la decisión 28) y "no usar ningún heurístico" son los vuelos reales. La comparación está en `claude/baches-camiones-resultados.md`, secciones 0 y 5.3 |
| 33 | 1-dic-2026 | "No usar ningún heurístico" son los vuelos reales. El heurístico del D3 se sigue llamando versión 0, como en el código y en los docs: la comparación de la entrega final es sin heurístico, versión 0 y versión 2 | Mariano (chat) | Sin archivo. Cierra la lectura que la decisión 32 dejaba pendiente de confirmar |
| 34 | 1-dic-2026 | La versión 2 de la entrega final usa el manifiesto. Supuesto: en un caso real, quienes arman las PAG siempre van a poder leer el manifiesto | Mariano (chat) | Sin archivo. Resultados con y sin el manifiesto: `claude/baches-camiones-resultados.md`, 5.3. Si el manifiesto es exacto antes del primer camión sigue siendo pregunta para Claudia (`PENDIENTES.md`, sección 3) |

## Sin efecto

| # | Fecha | Decisión | Por qué dejó de valer |
|---|---|---|---|
| S1 | 19 a 23-nov-2026 | Versión 1 con mapa de alturas y estudios de orden de llegada como camino para el D4 | Se pensó bajo el supuesto de orden al azar, que no aplica (decisiones 23 y 24) |

## Convención pendiente de decidir

- Sin guiones en la prosa (CTX §10.3): no se aplicó en el D3 (CTX §10.14). Falta decidir si se aplica al manuscrito final.
