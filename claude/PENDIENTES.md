# Pendientes: lo que no se sabe y lo que hay que preguntar

Actualizado: 1-dic-2026. Original: `claude/PENDIENTES.md` en la carpeta del proyecto (git). Copia: doc `claude/PENDIENTES.md` del Project.

Regla: nada de esta lista se da por cierto ni se completa con un valor típico. Cuando un punto se resuelve, se anota la respuesta con fecha y fuente y se pasa a `DECISIONES.md` o a `ESTADO.md`. El checklist anterior al D3 sigue en `CAPSTONE_CONTEXT.md` §11 (CTX); acá va lo que está abierto hoy. M23 = `meetings/23-11-2026.txt`.

## 1. Datos que se contradicen entre fuentes

| # | Qué | Versiones | Qué falta |
|---|---|---|---|
| 1 | Payload del 767 | 52.480 kg (manuscrito D3, citado a la web de Boeing); 53.000 kg (sponsor, `ASSUMPTIONS.md`); 53.977 a 54.884 kg según motor (Boeing D6-58328, CTX §5.1) | Elegir una cifra con una fuente. Los reviewers lo marcaron (CHW contra peso físico) |
| 2 | Nota del D1 | 0 en `feedback.xlsx` (la celda "Use of AI?" tiene 1); 0,9 en la planilla anterior (CTX §2) | Consultar con Chris; el D1 pesa 0,1 |
| 3 | Fecha de la reunión con Elite de octubre | 15-oct (actas firmadas, CTX §6.1); 20-oct (`ASSUMPTIONS.md`, nombre del archivo `notes-elite-10-20.txt`) | Corregir `ASSUMPTIONS.md` |
| 4 | Quién arma los pallets | Un handler en el aeropuerto, ni Elite ni la aerolínea (acta 11); "airline staff" en el manuscrito D3 §3.1 y §4.2 | Corregir el manuscrito |
| 5 | Base del caso | Charter a costo fijo (datos del sponsor y manuscrito D3); bodega comercial con charter como excepción (advisors, acta 12) | Decidir y decirlo una sola vez |
| 6 | Lapso en que se llena un vuelo | 2 a 6 horas (Mariano, 30-nov, según Claudia; es también la estimación de Mariano que registra M23); "una ventana de 6 u 8 horas" (`meetings/20-11-2026.txt`) | Confirmar con Claudia. Solo afecta cómo se traduce un camión a minutos |

## 2. Datos que no están registrados en ningún archivo

1. **Variante exacta del 767.** El set de prueba de Pedro dice 767-300F, configuración CAO del `767.xlsx` del sponsor; ese archivo no está en la carpeta, y no está confirmado que los vuelos no 5Y sean 767 (`sets_prueba_heuristico_v1.md`).
2. **Fecha de la reunión en la que Elite dijo máximo 5% de arándano.** Mariano pidió tomarlo como cierto; falta la fecha para poder citarlo.
3. **Confirmación del 767 por el sponsor**: informada por Mariano el 11-oct, sin archivo (CTX §4).
4. **Con quién fue la conversación del 20-nov** (`meetings/20-11-2026.txt` no lo dice; Mariano indicó que fue Claudia). Anotarlo en la nota.
5. **Cuál es el segundo tipo de avión** del que Elite mandó información (CTX §5.2).
6. **Qué valores del pallet de arándano vienen de Claudia y cuáles de fuentes públicas** (CTX §5.2).
7. **Actas de las reuniones 1 a 5 y comentarios de los reviewers al D2**: no están en la carpeta (CTX §4A, §9.1).
8. **`meetings/notas 19-11.txt` está vacío.**

## 3. Preguntas para Claudia (Elite)

1. ¿Cuántas cajas trae un camión? ¿Cuántos camiones manda una poscosecha a un mismo vuelo? (M23. Que un bache es un camión quedó resuelto el 30-nov.) Es el dato que más mueve los resultados por camiones: `claude/baches-camiones-resultados.md`, sección 7.1.
2. ¿Cuántas PAG hay abiertas a la vez al final de la cinta? Planificando camión por camión hacen falta hasta 7; siguiendo un plan armado con el manifiesto, hasta 14 (`claude/baches-camiones-resultados.md`, secciones 4 a 6).
3. ¿El origen del camión es `PC_Despacho` o `PC_Empaque`? El modelo del 30-nov usa `PC_Despacho`.
3b. ¿El manifiesto que tiene quien arma las PAG es exacto antes de que llegue el primer camión? Las dos formas de usar el manifiesto lo suponen.
3c. ¿Hay registro de cuántas PAG se armaron en cada vuelo real y cuánto llevó cada una? Los datos solo traen el total del vuelo, así que "sin heurístico" se mide por el total y no por PAG (`claude/baches-camiones-resultados.md`, 5.3).
4. En líneas wet pack, ¿qué describe el código `tipowet`? ¿La caja que viaja es la del alias? ¿Medidas de FULL JUMBO en wet pack? ¿El wet pack lleva orientación fija? ¿Hay peso real por tipo de caja? (`claude/box-master-findings.md`)
5. ¿Cómo se angosta el contorno de la PAG (anclaje de las bandas)? Es interpretación del equipo (CTX §5.2).
6. El archivo `767.xlsx`, las restricciones de armado de ULD que ofreció (acta 8), las plantillas del A330 y un contacto en Elite Blue (CTX §11).
7. Respuesta a `data/Solicitud_medidas_cajas_Elite.xlsx` (sin responder al 17-nov, CTX §5).

## 4. Preguntas para los advisors

1. **Función objetivo**: no quedó fijada (M23). Edgar planteó "empacar más cajas" como criterio posible.
2. **Etapa dos** (posiciones en el avión, peso y balance): el D3 la promete por escrito para la próxima entrega (§3.3 y §5.1) y M23 no la menciona. ¿Sigue o pasa a trabajo futuro?
3. **"Cuatro o cinco arquetipos entre los 22 tipos de ULD"** (Chris, M23): en el modelo las 22 posiciones tienen el mismo contorno. ¿Son arquetipos de carga?
4. **Tiempos de espera** (30 minutos, 2 horas): fueron propuestas para evaluar (M23). No hay horas de llegada en los datos, solo fechas. Lo que se pudo medir el 30-nov es cuánto aporta juntar camiones antes de planificar, sin traducirlo a minutos (`claude/baches-camiones-resultados.md`, 7.2).
5. **Tiempos de cómputo**: Mauricio pide una tabla en el feedback (comentario 40); en la reunión del 23-nov se dijo que el tiempo de ejecución no interesa mucho. Hay una tabla por camiones en `claude/baches-camiones-resultados.md`, 7.3.
6. **Versión 2** (`claude/heuristico-v2-diseno.md`, sección 8): el orden del criterio "mejor" (full box equivalents o cantidad de cajas; centro de gravedad antes o después de la cantidad de PAG); si alcanza con reconstruir la PAG y las que siguen o quieren una mejora limitada a una PAG; si se suma una regla para el centro de gravedad; cómo centrar la carga entre baches.
7. **Baches** (`claude/baches-camiones-resultados.md`, sección 10): la entrega final compara camión por camión (`DECISIONES.md` 32). Queda por preguntar si quieren ver también el escenario con anticipación (seguir un plan armado con el manifiesto) y qué medida va en las tablas principales cuando todas las cajas entran (PAG usadas, lugar que queda, o las dos).

## 5. Pendientes de archivos y de código

1. Commitear `uld_planner/scripts/calibration.py` y `uld_planner/calibration/` (calibración rehecha el 29-nov) y el borrado de los dos Excel viejos.
2. Los escenarios del D3 (flor sola y arándano, `uld_planner/outputs/scenarios/` y `scenario_5pct.json`) siguen fuera de git. Falta decidir si se guardan como la calibración.
3. Los tres docs del Project que citan estudios borrados (ver `ESTADO.md` §4): limpiarlos o marcarlos.
4. Falta en `papers heuristics/` el paper de Mauricio con el operador de desarme y reconstrucción (M23): se buscó en la web el 29 y el 30-nov y no apareció; pedírselo. VNS y ALNS: leídos el 30-nov por la web y resumidos en `papers heuristics/RESUMEN_VNS_ALNS.md`. Falta bajar los PDF a la carpeta (los links están en ese resumen), conseguir los dos que son de pago (Mladenović y Hansen 1997; Schrimpf y otros 2000), de los que solo se leyó el resumen, y confirmar contra el original cada detalle antes de citarlo.
5. `Vuelos calibración.xlsx` (24-nov): revisar con Pedro las medidas de wet pack.
6. Commitear o descartar lo que está sin commitear (`ESTADO.md` §3).
7. Versión 2: Mariano tiene que confirmar el resto del diseño (`claude/heuristico-v2-diseno.md`, sección 8, puntos 1, 3 y 4). Que usa el manifiesto quedó decidido el 1-dic (`DECISIONES.md` 34). Después: commitear lo nuevo (`ESTADO.md` §3), correr los tests en esta máquina y decidir si el prototipo queda como base de la implementación.

## 6. Cabos sueltos del manuscrito

La lista completa está en CTX §4 (D2) y §4A (D3). A eso se suma el feedback del D3 resumido en `ESTADO.md` §2.

- Visto el 1-dic en el manuscrito del D3: la tabla "CHW per ULD" está rotulada "Table 6.3" y el texto la cita como Table 5.3.

## 7. Resueltos

| Fecha | Qué | Respuesta | Fuente |
|---|---|---|---|
| 29-nov-2026 | Fecha del D4 | 18-dic-2026 | Mariano (chat); coincide con el encabezado de `feedback.xlsx` |
| 29-nov-2026 | Qué hacer con los Excel de calibración del D3 | No se restauran; la calibración se rehízo por script y reproduce el D3 | `DECISIONES.md` 27; `ESTADO.md` §3 |
| 30-nov-2026 | Qué es un bache | Un camión que llega al aeropuerto y deja sus cajas. Sigue sin saberse cuántas cajas trae | `DECISIONES.md` 29 |
| 1-dic-2026 | Modelo de baches | Confirmado: un camión es lo que una poscosecha despachó al vuelo | `DECISIONES.md` 31 |
| 1-dic-2026 | Qué va a la entrega final | La comparación de tres alternativas: sin heurístico, versión 0 y versión 2. Seguir el plan del manifiesto queda fuera de esa comparación (lectura de Claude) | `DECISIONES.md` 32 |
| 1-dic-2026 | Nombres de las alternativas de la entrega final | "Sin heurístico" son los vuelos reales. El heurístico del D3 se sigue llamando versión 0 (Mariano había dicho "versión 1") | `DECISIONES.md` 33 |
| 1-dic-2026 | Si la versión 2 de la entrega final usa el manifiesto | Sí. Supuesto: en un caso real siempre se puede leer el manifiesto. Si es exacto sigue abierto (sección 3, pregunta 3b) | `DECISIONES.md` 34 |
