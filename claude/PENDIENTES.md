# Pendientes: lo que no se sabe y lo que hay que preguntar

Actualizado: 5-dic-2026. Original: `claude/PENDIENTES.md` en la carpeta del proyecto (git). Copia: doc `claude/PENDIENTES.md` del Project.

Regla: nada de esta lista se da por cierto ni se completa con un valor típico. Cuando un punto se resuelve, se anota la respuesta con fecha y fuente y se pasa a `DECISIONES.md` o a `ESTADO.md`. El checklist anterior al D3 sigue en `CAPSTONE_CONTEXT.md` §11 (CTX); acá va lo que está abierto hoy. M23 = `meetings/23-11-2026.txt`.

## 1. Datos que se contradicen entre fuentes

| # | Qué | Versiones | Qué falta |
|---|---|---|---|
| 1 | Payload del 767 | 52.480 kg (manuscrito D3, citado a la web de Boeing); 53.000 kg (sponsor, `ASSUMPTIONS.md`); 53.977 a 54.884 kg según motor (Boeing D6-58328, CTX §5.1) | Elegir una cifra con una fuente. Los reviewers lo marcaron (CHW contra peso físico). Con arándanos en PAG combinadas la cifra decide el resultado: con 52.480 y con 53.000 kg frena el peso y la versión 2 no suma flor; con las cifras de Boeing, en varios escenarios frena el espacio y sí suma (`claude/arandanos-version2-resultados.md`, sección 4) |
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
6. **Qué valores del pallet de arándano vienen de Claudia y cuáles de fuentes públicas** (CTX §5.2). Visto el 3-dic en el set de prueba (`data_sets/sets_prueba_heuristico_v1.xlsx`, hojas `Parametros` y `Pallets_arandano`): figuran como confirmados por el sponsor la altura máxima de 157 cm y el armado de 16 niveles de 15 cajas; la tarima, la base real del pallet y el tope de compresión figuran como supuestos o pendientes.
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
8. Arándanos en PAG combinadas (`DECISIONES.md` 36 y 43). Hoy la operación no lleva arándanos (`DECISIONES.md` 38), así que las preguntas son sobre lo que harían (`claude/arandanos-vuelos-reales.md`):
   - **Cuándo y cómo llegaría el arándano al aeropuerto:** ¿en qué camión, antes o después de la flor? Es lo que más mueve el resultado por camiones: si llega después de toda la flor entran entre 2 y 6 pallets en los cuatro vuelos de calibración, contra 4 a 14 si llega antes (sección 5 de ese doc). Mariano indicó el 3-dic que se le pide esta información y que no cree que Claudia pueda responder ahora; mientras tanto se asume que llega junto con la flor (`DECISIONES.md` 44). El set de prueba dice que llega armado en pallets desde empaque.
   - **Cuánto peso aguanta un pallet encima.** El set de prueba usa un tope supuesto con el que el pallet completo no admite nada. Si aguantara flor, entrarían entre 1 y 5 pallets más por vuelo (sección 6.2).
   - **Cómo se separa el arándano en Miami.** El set anota como hipótesis que se saca completo para fumigar. Si hubiera que sacarlo sin mover flor, habría que revisar el pallet en el centro de la PAG.
   - ¿Aceptan dos pallets en el centro de una PAG, a 25 cm o más de los bordes, con flor alrededor y nada encima? Sale del set de prueba y de la decisión 43.
   - ¿Cuánto arándano quieren llevar por vuelo? En los cuatro vuelos de calibración entran entre 5 y 16 pallets con toda la flor a bordo, y en los 20 vuelos candidatos entre 5 y 44.

## 4. Preguntas para los advisors

1. **Función objetivo**: no quedó fijada (M23). Edgar planteó "empacar más cajas" como criterio posible.
2. **Etapa dos** (posiciones en el avión, peso y balance): el D3 la promete por escrito para la próxima entrega (§3.3 y §5.1) y M23 no la menciona. ¿Sigue o pasa a trabajo futuro?
3. **"Cuatro o cinco arquetipos entre los 22 tipos de ULD"** (Chris, M23): en el modelo las 22 posiciones tienen el mismo contorno. ¿Son arquetipos de carga?
4. **Tiempos de espera** (30 minutos, 2 horas): fueron propuestas para evaluar (M23). No hay horas de llegada en los datos, solo fechas. Lo que se pudo medir el 30-nov es cuánto aporta juntar camiones antes de planificar, sin traducirlo a minutos (`claude/baches-camiones-resultados.md`, 7.2).
5. **Tiempos de cómputo**: Mauricio pide una tabla en el feedback (comentario 40); en la reunión del 23-nov se dijo que el tiempo de ejecución no interesa mucho. Hay una tabla por camiones en `claude/baches-camiones-resultados.md`, 7.3.
6. **Versión 2** (`claude/heuristico-v2-diseno.md`, sección 8): el orden del criterio "mejor" (full box equivalents o cantidad de cajas; centro de gravedad antes o después de la cantidad de PAG); si alcanza con reconstruir la PAG y las que siguen o quieren una mejora limitada a una PAG; si se suma una regla para el centro de gravedad; cómo centrar la carga entre baches. Sumado el 1-dic: cuando lo que se acaba es el peso, la última PAG queda casi vacía (3 cajas en un escenario con la versión 2), porque el criterio prefiere cargar más producto antes que usar menos PAG (`claude/arandanos-version2-resultados.md`, tabla 3).
7. **Baches** (`claude/baches-camiones-resultados.md`, sección 10): la entrega final compara camión por camión (`DECISIONES.md` 32). Queda por preguntar si quieren ver también el escenario con anticipación (seguir un plan armado con el manifiesto) y qué medida va en las tablas principales cuando todas las cajas entran (PAG usadas, lugar que queda, o las dos).

## 5. Pendientes de archivos y de código

1. Commitear `uld_planner/scripts/calibration.py` y `uld_planner/calibration/` (calibración rehecha el 29-nov) y el borrado de los dos Excel viejos.
2. Los escenarios del D3 (flor sola y arándano, `uld_planner/outputs/scenarios/` y `scenario_5pct.json`) siguen fuera de git. Falta decidir si se guardan como la calibración.
3. Los tres docs del Project que citan estudios borrados (ver `ESTADO.md` §4): limpiarlos o marcarlos.
4. Falta en `papers heuristics/` el paper de Mauricio con el operador de desarme y reconstrucción (M23): se buscó en la web el 29 y el 30-nov y no apareció; pedírselo. VNS y ALNS: leídos el 30-nov por la web y resumidos en `papers heuristics/RESUMEN_VNS_ALNS.md`. Falta bajar los PDF a la carpeta (los links están en ese resumen), conseguir los dos que son de pago (Mladenović y Hansen 1997; Schrimpf y otros 2000), de los que solo se leyó el resumen, y confirmar contra el original cada detalle antes de citarlo.
5. **Medidas de las cajas por código** (antes: "`Vuelos calibración.xlsx` (24-nov): revisar con Pedro las medidas de wet pack"). El 4-dic ese archivo ya no está en la carpeta; está `Vuelos calibración-todos.xlsx`, con los 35 vuelos. Con las dimensiones de catálogo por código que trae, el volumen de las cajas de cada vuelo da entre 0,95 y 2,03 veces el peso volumétrico facturado en los 20 vuelos elegibles (mediana 1,38; `claude/comparacion-20-vuelos.md`, sección 1.5). Falta revisar con Pedro de dónde salen esas medidas. El modelo no las usa: trabaja con cinco tipos de caja ajustados a lo facturado.
6. Commitear o descartar lo que está sin commitear (`ESTADO.md` §3).
7. Versión 2: Mariano tiene que confirmar el resto del diseño (`claude/heuristico-v2-diseno.md`, sección 8, puntos 1, 3 y 4). Que usa el manifiesto quedó decidido el 1-dic (`DECISIONES.md` 34). Después: commitear lo nuevo (`ESTADO.md` §3), correr los tests en esta máquina y decidir si el prototipo queda como base de la implementación.
8. Arándanos: los escenarios del D3 ya están corridos con la versión 2 e información completa (`claude/arandanos-version2-resultados.md`). Sobre los vuelos reales de la calibración se corrieron el 2-dic (`claude/arandanos-vuelos-reales.md`). El 3-dic Mariano confirmó dos lecturas de esa corrida (flor obligatoria y pallets completos; `DECISIONES.md` 39) y se amplió a los 20 vuelos candidatos y a camiones (`claude/arandanos-vuelos-reales.md`, secciones 4 y 5). El 3-dic a la tarde Mariano le dejó a Claude la decisión sobre lo que quedaba de la tercera lectura (quedó: pallets en el centro, nada encima y pallets antes que la flor; `DECISIONES.md` 42 y 43; sección 6.2 de ese doc) y fijó que el arándano llega junto con la flor (`DECISIONES.md` 44); se corrió así (sección 5.2). Falta que Mariano: confirme cómo se leyó ese supuesto (el arándano llega en un camión más, en cualquier momento de la ventana de la flor); y decida qué número se informa por camiones (el que entra en todos los casos probados, el de la mayoría de los casos con su porcentaje, o los dos; sección 10 de ese doc). No se probó: el arándano repartido en varios camiones; guardar PAG vacías para los pallets hasta que lleguen; las alternativas de la sección 6.2 con la versión 2.
9. **Comparación de la entrega final en los 20 vuelos** (4-dic; `claude/comparacion-20-vuelos.md`, sección 9). El 5-dic Mariano resolvió dos puntos: el Excel se rehízo (`DECISIONES.md` 46) y se muestran los 20 vuelos marcando los seis fuera del criterio 1 (`DECISIONES.md` 47). Falta que Mariano decida: (a) qué número encabeza las tablas y la figura del manuscrito: el volumen usado en las 22 posiciones o la ganancia en puntos, que depende de qué tan vacío voló el vuelo (Mariano no entendió la pregunta el 5-dic; Claude se la volvió a hacer ese día con un ejemplo y recomendó el volumen usado); (b) qué se hace con el criterio 4 de la calibración (ganancia entre 0 y 15 puntos), que no se cumple en los siete vuelos más vacíos; (c) si se amplía a los 20 vuelos algo más de lo que sigue con cuatro: versión 2 sin el manifiesto, seguir el plan, tamaño del camión, esperar, y arándanos por camiones; (d) con cuál de los dos Excel se queda: el original `Vuelos calibración-todos.xlsx` sigue en la carpeta, al lado de `Vuelos calibración-todos-corregido.xlsx`. Tampoco se corrieron en la máquina de Mariano los tests nuevos (`tests/test_final20.py`).

## 6. Cabos sueltos del manuscrito

La lista completa está en CTX §4 (D2) y §4A (D3). A eso se suma el feedback del D3 resumido en `ESTADO.md` §2.

- Visto el 1-dic en el manuscrito del D3: la tabla "CHW per ULD" está rotulada "Table 6.3" y el texto la cita como Table 5.3.
- Visto el 1-dic en el manuscrito del D3, sección 5.4: la nota de la tabla de arándanos dice que cada ULD lleva hasta dos pallets. En PAG exclusivas la primera PAG lleva tres en 5, 10 y 20%: dos completos y el parcial (`claude/arandanos-version2-resultados.md`, sección 5). En PAG combinadas son dos como máximo. Además, esa tabla está rotulada "Table 6.5" y está en la sección 5.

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
| 1-dic-2026 | Cómo entran los arándanos en lo hecho con la versión 2 | Se corrieron los escenarios de arándanos del D3 con la versión 2 e información completa. Sobre vuelos reales y por camiones sigue abierto (sección 5, punto 8) | `DECISIONES.md` 35; `claude/arandanos-version2-resultados.md` |
| 1-dic-2026 | Qué modo de armado con arándanos se usa | PAG combinadas: los arándanos en el centro de la PAG (modo "mixed" del D3) | `DECISIONES.md` 36 |
| 2-dic-2026 | Si se corren arándanos sobre los vuelos reales | Sí. Corrido el 2-dic con información completa; por camiones sigue abierto (sección 5, punto 8) | `DECISIONES.md` 37; `claude/arandanos-vuelos-reales.md` |
| 2-dic-2026 | Cuántos pallets de arándano van por PAG en la operación real | No hay operación real con arándanos: hoy no se llevan y el sponsor pregunta si se puede. Es una decisión de diseño del equipo | `DECISIONES.md` 38 |
| 3-dic-2026 | Por qué hasta dos pallets por PAG | Es el máximo que entra físicamente con ese pallet y ese contorno; el margen de 25 cm no cambia el resultado. Con un pallet por PAG entran menos en los 20 vuelos | `claude/arandanos-vuelos-reales.md`, sección 6 |
| 3-dic-2026 | Si se amplía a más vuelos y si se corre por camiones | Sí a las dos. Corridos el 3-dic: los 20 vuelos candidatos con información completa, y los cuatro de calibración por camiones | `DECISIONES.md` 40 y 41 |
| 3-dic-2026 | Lo que quedaba de la tercera lectura de arándanos | Lo decidió Claude por delegación de Mariano: pallets en el centro de la PAG, nada encima y pallets antes que la flor | `DECISIONES.md` 42 y 43; `claude/arandanos-vuelos-reales.md`, sección 6.2 |
| 3-dic-2026 | Si vale que los pallets están en el aeropuerto antes que la flor | No se sabe. Mariano fijó asumir que el arándano llega junto con la flor, y se le pide el dato a Claudia (sección 3, pregunta 8) | `DECISIONES.md` 44; `claude/arandanos-vuelos-reales.md`, sección 5.2 |
| 5-dic-2026 | Quién criticó que se usaran solo cuatro vuelos y dónde consta | Los reviewers, en las observaciones al D3: los cuatro vuelos son casos útiles de calibración pero no alcanzan para establecer el desempeño general del heurístico; piden distinguir calibración de validación independiente | `feedback.xlsx`, hoja `Sheet3`, celda AT4; `DECISIONES.md` 48 |
| 5-dic-2026 | Si se rehace el Excel de los 35 vuelos sin el daño de formato | Sí. Hecho: `Vuelos calibración-todos-corregido.xlsx`, al lado del original, que no se tocó | `DECISIONES.md` 46; `uld_planner/research/batches/rebuild_flights_workbook.py` |
| 5-dic-2026 | Cómo se presentan los seis vuelos fuera del criterio 1 de la calibración | Se muestran los 20 vuelos, marcando esos seis | `DECISIONES.md` 47 |
