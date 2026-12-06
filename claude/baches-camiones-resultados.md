# Baches por camión: modelo, corridas y resultados

Escrito el 30-nov-2026 por Claude, a pedido de Mariano. Actualizado el 1-dic-2026: la comparación de la entrega final (sin heurístico, heurístico base y heurístico con mejora), al principio de la sección 0 y en 5.3; el modelo de baches, los nombres de las alternativas y el uso del manifiesto en el heurístico con mejora quedaron confirmados (sección 10).
Original: `claude/baches-camiones-resultados.md` en la carpeta del proyecto. Copia en el Project, en tres docs por el tamaño: `claude/baches-camiones-resultados.md` (secciones 0 a 4), `claude/baches-camiones-resultados-parte2.md` (sección 5) y `claude/baches-camiones-resultados-parte3.md` (secciones 6 a 11).

**Qué es.** El informe del trabajo del 30-nov: cómo se modelaron los baches con los vuelos de prueba, qué da el heurístico del D3 (heurístico base) cuando la carga llega por camiones, qué da el heurístico nuevo que construye y destruye (heurístico con mejora), y cómo quedan los dos frente a los vuelos reales. No es texto para el manuscrito.

**Fuentes.** D3 = `deliverables/D3_analysis/Third deliverable 15 nov.docx`. M23 = `meetings/23-11-2026.txt`. Nota del 20-nov = `meetings/20-11-2026.txt`. Reunión con Elite = `meetings/notes-elite-10-20.txt` (resumida en `CAPSTONE_CONTEXT.md`, sección 6). Diseño del heurístico con mejora = `claude/heuristico-v2-diseno.md`. Papers = `papers heuristics/RESUMEN_VNS_ALNS.md`.

**De dónde salen los números.** Todas las tablas las escribe `uld_planner/research/batches/tablas_es.py` a partir de los resultados de `run.py` y `variants.py` (misma carpeta); la versión completa, en inglés, está en `resultados.md`. Ninguna cifra está escrita a mano. Cómo regenerarlas: sección 11.

**Nombres (6-dic-2026).** "Heurístico base" es el heurístico del D3 y "heurístico con mejora" es el que le suma la fase de mejora (destruir y reconstruir). Hasta el 6-dic se llamaban "versión 0" y "versión 2" (`DECISIONES.md` 52); el código y los nombres de archivos conservan `v0` y `v2`.

---

## 0. Resumen

**La comparación de la entrega final** (agregada el 1-dic). Mariano definió ese día que la entrega final compara tres alternativas (`DECISIONES.md` 32 y 33). Acá van con la carga llegando por camiones: un camión por poscosecha y 30 órdenes de llegada por vuelo.

- **Sin heurístico: el vuelo real.** Las cajas que volaron en las 22 posiciones. Los registros traen el total de cada vuelo; no dicen cuántas PAG se armaron ni cuánto llevó cada una.
- **Heurístico base: el del D3.**
- **Heurístico con mejora: construir, destruir y reconstruir**, usando el manifiesto (decisión del 1-dic, `DECISIONES.md` 34). Sin el manifiesto está en la tabla B (5.3).

Las medidas son las que usó el D3 contra los vuelos reales (tablas 5.2 y 5.4 del D3). Cómo se calcula cada una está en 5.3.

**Tabla A.** Comparación de la entrega final. Las cifras de los dos heurísticos son la media de los 30 órdenes de llegada; en PAG usadas se dice en cuántos órdenes salió cada cantidad.

| Vuelo | Alternativa | PAG usadas para lo que voló | Cajas extra que entran (media) | Volumen usado en las 22 posiciones (media) | Ganancia sobre el vuelo real (puntos, media) |
|---|---|---|---|---|---|
| C1 | Sin heurístico (vuelo real) | sin dato | 0 | 85,5% | 0 |
| C1 | Heurístico base (el del D3) | 21 en las 30 | 153 | 90,2% | 3,7 |
| C1 | Heurístico con mejora | 21 en las 30 | 198 | 91,1% | 4,3 |
| C2 | Sin heurístico (vuelo real) | sin dato | 0 | 84,8% | 0 |
| C2 | Heurístico base (el del D3) | 21 en las 30 | 305 | 92,5% | 5,9 |
| C2 | Heurístico con mejora | 20 en 17, 21 en 13 | 356 | 93,4% | 6,6 |
| C3 | Sin heurístico (vuelo real) | sin dato | 0 | 78,6% | 0 |
| C3 | Heurístico base (el del D3) | 20 en las 30 | 414 | 90,7% | 9,3 |
| C3 | Heurístico con mejora | 19 en las 30 | 524 | 92,3% | 10,5 |
| C4 | Sin heurístico (vuelo real) | sin dato | 0 | 75,3% | 0 |
| C4 | Heurístico base (el del D3) | 19 en las 30 | 628 | 90,9% | 12,0 |
| C4 | Heurístico con mejora | 18 en 17, 19 en 13 | 716 | 92,2% | 13,0 |

Cómo leerla:

1. **Los dos heurísticos cargan todas las cajas que volaron**, en los 30 órdenes de los cuatro vuelos.
2. **PAG usadas.** Para la misma carga, el heurístico base usa 21 PAG en C1 y en C2, 20 en C3 y 19 en C4. El heurístico con mejora usa 21 en C1, 20 o 21 en C2, 19 en C3 y 18 o 19 en C4. Del vuelo real no hay dato de PAG: el D3 supuso que su carga se repartió en las 22 posiciones.
3. **Lugar que queda.** Después del último camión todavía entran, en promedio, entre 153 y 628 cajas con el heurístico base y entre 198 y 716 con el heurístico con mejora, según el vuelo. Con el heurístico base son entre 3,6% y 13,4% más cajas que las que volaron; con el heurístico con mejora, entre 4,6% y 15,3%.
4. **Volumen usado.** Los vuelos reales usaron entre 75,3% y 85,5% del volumen de las 22 posiciones. Con las cajas extra, el heurístico base llega a entre 90,2% y 92,5% y el heurístico con mejora a entre 91,1% y 93,4%.
5. **Ganancia sobre el vuelo real.** Entre 3,7 y 12,0 puntos del objetivo del avión con el heurístico base y entre 4,3 y 13,0 con el heurístico con mejora. Con información completa el D3 había informado entre 4,3 y 12,8 puntos. Por camiones el heurístico base pierde entre 0,6 y 0,8 puntos de esa ganancia; el heurístico con mejora la recupera y queda entre 0,1 y 0,4 puntos por encima.

**No son ahorros.** Las cajas extra miden el lugar que queda bajo los supuestos del modelo. El vuelo real pudo no llevar más carga porque ese día no había más (D3, sección 5.2). Los demás límites de la comparación están en 5.3 y en la sección 9.

**Qué se hizo el 30-nov, en el orden que pediste.**

0. Busqué y leí los papers de VNS y ALNS (`papers heuristics/RESUMEN_VNS_ALNS.md`). Dos de las cinco fuentes las leí solo por el resumen, porque el texto es de pago.
1. Modelé los baches con los cuatro vuelos de prueba: un bache es un camión, y un camión es lo que una poscosecha despachó a ese vuelo. Son entre 11 y 17 camiones por vuelo. El orden de llegada no se conoce, así que cada corrida se repite con 30 órdenes sorteados.
2. Corrí el heurístico base del D3 con la carga llegando por camiones.
3. Rediseñé el heurístico con mejora (construir, destruir y reconstruir) para que use lo que ahora se sabe: llega por camiones y hay manifiesto. Lo corrí sobre los mismos camiones y los mismos órdenes, sin y con el manifiesto, y lo comparé contra el heurístico base, contra la información completa del D3 y contra los vuelos reales.
4. Además medí otra forma de usar el manifiesto (armar el plan antes y seguirlo), cuánto cambia el resultado con el tamaño del camión y cuánto aporta esperar.

**Resultados en detalle.**

1. **Las tres variantes cargan todo lo que voló, en todos los órdenes.** Son 320 corridas por camiones con el heurístico base, 320 con el heurístico con mejora y 160 con el heurístico con mejora y manifiesto. Ninguna dejó una caja afuera ni tuvo violaciones distintas del centro de gravedad.
2. **Al heurístico base, que la carga llegue por camiones le cuesta espacio.** Con un camión por poscosecha usa una PAG más que con información completa en C2 y en C3 (21 contra 20 y 20 contra 19), y en los cuatro vuelos queda menos lugar: entran entre 36 y 58 cajas extra menos (tabla 2).
3. **El heurístico con mejora recupera el lugar.** En los 240 órdenes principales nunca usó más PAG que el heurístico base y en 71 usó una menos. En los 240 dejó lugar para más cajas extra: entre 6 y 109 más, 59 en promedio.
4. **Con el manifiesto, el heurístico con mejora recupera también las PAG.** Si sabe cuántas cajas de cada tipo faltan llegar, juzga cada reconstrucción por cómo terminaría el vuelo. Con un camión por poscosecha usa las mismas PAG que con información completa en C1 y en C3 en los 30 órdenes, y en C2 y en C4 en 17 de 30. Sin el manifiesto lo lograba en 2 de 30 en C2 y en ninguno en C4. El lugar que queda está a entre 3 y 10 cajas extra del que deja el heurístico con mejora con información completa (tabla 2).
5. **Con camiones más chicos se pierde más, salvo con el manifiesto.** Con dos camiones por poscosecha el heurístico base pasa a usar 22 PAG en C1 en 29 de 30 órdenes, y ni el heurístico con mejora llega al lugar libre de la información completa (tabla 3). Con el manifiesto el resultado casi no cambia con el tamaño del camión (tabla 4).
6. **Contra los vuelos reales.** El criterio 3 de la calibración (no usar más PAG que las posiciones equivalentes del vuelo real más una) lo cumple el heurístico con mejora y manifiesto en C1, C2 y C3 en los 30 órdenes y en C4 en 17 de 30. El heurístico base por camiones no lo cumple nunca en C3 ni en C4 (tabla 7).
7. **Hay otra forma de usar el manifiesto.** Si el plan se arma antes de que llegue el primer camión y cada caja va al lugar que el plan guarda para su tipo, el resultado es el de información completa sea cual sea el orden de llegada. El costo: hay que tener entre 4 y 14 PAG en curso a la vez y algunas cajas esperan a que llegue la que va debajo (tabla 9).
8. **El cálculo no es una restricción.** El heurístico con mejora tarda entre 9 y 16 segundos por vuelo en total; con el manifiesto, entre 22 y 39. El camión más lento tardó 12 segundos (tabla 13).

**Lo que falta para que estos números sean firmes** (sección 10): cuántas cajas trae un camión, cuántas PAG se pueden tener abiertas a la vez y si el manifiesto es exacto antes del primer camión. El modelo de baches y el uso del manifiesto en el heurístico con mejora los confirmaste el 1-dic.

---

## 1. Qué cambió en el planteo

- **En el D3:** el heurístico asume que todas las cajas están disponibles y las carga ordenadas por tamaño (información completa).
- **Ahora** (Mariano, 30-nov): las cajas llegan por baches. Un bache es un camión que llega al aeropuerto y deja sus cajas. Quienes arman las PAG tienen el manifiesto del vuelo, así que saben cuántas cajas de cada tipo va a haber, pero no saben cuándo llega cada camión. Los vuelos se van llenando en un lapso de entre 2 y 6 horas, según Claudia.
- La nota del 20-nov registra otra cifra para ese lapso ("una ventana de 6 u 8 horas"). Usé 2 a 6 horas, que es lo último que me indicaste. Solo se usa en la tabla 13.

Hay cuatro maneras de trabajar con los camiones. Cubren los tres escenarios que planteó Mauricio (M23):

| Manera | Qué se sabe al planificar | Escenario de Mauricio | Sección |
|---|---|---|---|
| **Información completa** | Toda la carga, desde el principio | 1 | Es el D3; acá sirve de referencia |
| **Camión por camión** | Lo que ya está armado y lo que trae el camión que llegó. No se usa lo que falta llegar | 2, llegadas sin anticipación | 4 y 5.1 |
| **Camión por camión, con el manifiesto** | Lo anterior, más cuántas cajas de cada tipo faltan llegar (no cuándo) | 3, llegadas con anticipación | 5.2 |
| **Seguir el plan del manifiesto** | El manifiesto completo. El plan se arma antes del primer camión y los camiones lo van llenando | 3, llegadas con anticipación (reservar lugar) | 6 |

---

## 2. Paso 1: el modelo de baches

### 2.1 Qué hay en los datos y qué no

- **Hay:** cada línea de `shipment_detail.xlsx` dice qué poscosecha la despachó (columna `PC_Despacho`), en qué guía aérea salió y qué tipo de caja es. La guía dice el vuelo (`flight_list.xlsx`).
- **Hay:** en la reunión con Elite dijeron que hay entre 36 y 40 poscosechas y que cada una manda uno o dos camiones por día.
- **No hay:** identificador de camión, hora de llegada, ni cuántas cajas trae un camión. En los cuatro vuelos todas las líneas tienen la misma fecha de despacho, así que tampoco se pueden separar camiones por día.
- `PC_Despacho` y `PC_Empaque` (dónde se empacó) coinciden en la mayoría de las cajas: entre el 82% y el 96% según el vuelo. Esa comparación la hice a mano, por el comienzo del nombre, y no quedó como script. Usé `PC_Despacho`. Cuál de las dos es el origen del camión sigue siendo una pregunta para Claudia (`PENDIENTES.md`).

### 2.2 Definición

- **Un camión** es lo que una poscosecha despachó a ese vuelo.
- **Cuántas cajas van a las 22 posiciones.** El D3 modela las 22 posiciones de la cubierta principal, que llevan el 70,8% de la carga del vuelo. Ese porcentaje se aplica a cada camión, tipo por tipo, con el método del resto mayor: así los camiones suman exactamente la demanda de la calibración del D3 (hay un test).
- **Dos variantes de tamaño,** porque no se sabe cuántas cajas trae un camión:
  - *Dos camiones por poscosecha:* cada poscosecha manda su carga en dos camiones con la misma mezcla de cajas. Es el otro extremo de "uno o dos camiones por día".
  - *Tope de 500 y de 250 cajas por camión:* una poscosecha se reparte en los camiones que haga falta para que ninguno pase el tope. **Los dos topes son valores míos, sin fuente,** puestos para ver cuánto cambia el resultado.
- **El orden de llegada** no se conoce. Cada corrida se repite con 30 órdenes sorteados (10 en las sensibilidades). Los órdenes son los mismos para todos los algoritmos, así que las comparaciones son apareadas: cada orden se compara contra sí mismo.

### 2.3 Los camiones de los cuatro vuelos

**Tabla 1.**

| Vuelo | Cajas en las 22 posiciones | Reparto | Camiones | Camión más grande | Mediana | Camión más chico | El más grande sobre el vuelo |
|---|---|---|---|---|---|---|---|
| C1 | 4.255 | un camión por poscosecha | 13 | 1.332 | 246 | 66 | 31,3% |
| C1 | 4.255 | dos camiones por poscosecha | 26 | 666 | 123 | 33 | 15,7% |
| C1 | 4.255 | tope de 500 cajas | 15 | 469 | 290 | 66 | 11,0% |
| C1 | 4.255 | tope de 250 cajas | 23 | 246 | 222 | 66 | 5,8% |
| C2 | 5.363 | un camión por poscosecha | 17 | 1.455 | 81 | 7 | 27,1% |
| C2 | 5.363 | dos camiones por poscosecha | 34 | 728 | 40 | 3 | 13,6% |
| C2 | 5.363 | tope de 500 cajas | 22 | 485 | 262 | 7 | 9,0% |
| C2 | 5.363 | tope de 250 cajas | 32 | 244 | 196 | 7 | 4,5% |
| C3 | 4.285 | un camión por poscosecha | 13 | 2.162 | 133 | 38 | 50,5% |
| C3 | 4.285 | dos camiones por poscosecha | 26 | 1.081 | 66 | 19 | 25,2% |
| C3 | 4.285 | tope de 500 cajas | 18 | 433 | 214 | 38 | 10,1% |
| C3 | 4.285 | tope de 250 cajas | 25 | 241 | 189 | 38 | 5,6% |
| C4 | 4.692 | un camión por poscosecha | 11 | 2.657 | 180 | 1 | 56,6% |
| C4 | 4.692 | dos camiones por poscosecha | 21 | 1.329 | 90 | 1 | 28,3% |
| C4 | 4.692 | tope de 500 cajas | 17 | 445 | 264 | 1 | 9,5% |
| C4 | 4.692 | tope de 250 cajas | 24 | 242 | 232 | 1 | 5,2% |

Lectura:

- Los camiones son muy desparejos. Con un camión por poscosecha, el más grande trae entre el 27% y el 57% de las cajas del vuelo, y el más chico entre 1 y 66 cajas.
- Por eso el tamaño del camión importa: con un solo camión que trae media carga, la mitad del vuelo se planifica casi con información completa.
- El detalle por camión (poscosecha y cajas de cada tipo) está en `uld_planner/calibration/camiones.md`.

### 2.4 Supuestos del modelo

| Supuesto | De dónde sale | Qué pasa si no se cumple |
|---|---|---|
| Un camión es una poscosecha | Datos (`PC_Despacho`) y reunión con Elite | Si una poscosecha manda más camiones, ver tablas 3, 4 y 11 |
| Los camiones de una misma poscosecha traen la misma mezcla de cajas | Supuesto mío; no hay dato | No medido |
| El orden de llegada es al azar | No se conoce (Mariano, 30-nov; nota del 20-nov) | Los resultados se dan como media, desvío y extremos sobre 30 órdenes |
| El 70,8% de cada camión va a las 22 posiciones | D3 | Es el mismo supuesto del D3 |
| Todas las cajas de un camión se arman cuando llega | Nota del 20-nov: las cajas bajan por una cinta y se arman en el momento | La sección 6 mide cuántas cajas tendrían que esperar si se sigue un plan; la tabla 12 mide qué aporta esperar |
| Cualquier PAG puede recibir cajas en cualquier momento | Supuesto mío; no hay dato de cuántas PAG hay abiertas | Las tablas dicen cuántas PAG quedan abiertas con cada manera de trabajar |

---

## 3. Cómo se corrió

- **Vuelos:** C1 a C4 de la calibración del D3, corrida R1 (las cajas que volaron), catálogo del D3 (cinco tipos de caja), 22 PAG. Entrada: `uld_planner/calibration/demanda_calibracion.csv`.
- **Algoritmos:** heurístico base (`columns.py`, el del D3) y heurístico con mejora (`rebuild.py`: el heurístico base más destruir y reconstruir, con las reglas V0, SPLIT y AREA y los vecindarios ONE y TAIL). El heurístico con mejora se corrió de dos formas: sin el manifiesto y con él (5.2). Por camiones, el heurístico base construye sobre lo ya armado: las cajas nuevas van arriba de columnas anteriores, en filas con lugar o en filas nuevas. Con un solo bache arma lo mismo que el D3, caja por caja (hay un test).
- **Lo ya armado no se mueve.** Cada corrida comprueba, camión por camión, que las cajas de camiones anteriores siguen en el mismo lugar.
- **Medidas:**
  - *Cajas cargadas* y *PAG usadas*.
  - *Cajas extra que todavía entran.* Después del último camión se ofrecen las cajas extra opcionales de la corrida R2 del D3 (764, 1.016, 1.227 y 1.618 cajas según el vuelo) y se cuenta cuántas entran. Mide el lugar que quedó. Con el heurístico base e información completa da las cifras de R2 del D3 (195, 341, 472 y 680).
  - *PAG fuera de centro de gravedad:* las que el validador marca fuera de la tolerancia del 10%.
  - *PAG abiertas entre camiones:* PAG que ya tienen cajas cuando un camión termina y que reciben más cajas de un camión posterior. Se informa el máximo. Las PAG que un mismo camión empieza y termina no cuentan: se arman una después de la otra.
- **Cómo se resumen las repeticiones.** Donde una celda trae varios números son: media ± desvío estándar (mínimo a máximo) sobre los órdenes. En PAG usadas se dice en cuántos órdenes salió cada cantidad.

---

## 4. Paso 2: el heurístico base del D3 con la carga por camiones

**Tabla 2.** Un camión por poscosecha.

| Vuelo | Llegada y algoritmo | PAG usadas | Cajas extra que todavía entran | PAG fuera de centro de gravedad (media) | PAG abiertas entre camiones (máximo) |
|---|---|---|---|---|---|
| C1 | Información completa, heurístico base | 21 | 195 | 1 |  |
| C1 | Por camiones, heurístico base (30 órdenes) | 21 en las 30 | 153,2 ± 9,5 (135 a 176) | 1,00 | 3 |
| C1 | Por camiones, heurístico con mejora (30 órdenes) | 21 en las 30 | 193,4 ± 8,5 (174 a 207) | 0,63 | 3 |
| C1 | Por camiones, heurístico con mejora y manifiesto (30 órdenes) | 21 en las 30 | 197,8 ± 6,2 (181 a 209) | 0,43 | 3 |
| C1 | Información completa, heurístico con mejora | 21 | 208 | 1 |  |
| C2 | Información completa, heurístico base | 20 | 341 | 0 |  |
| C2 | Por camiones, heurístico base (30 órdenes) | 21 en las 30 | 304,8 ± 10,6 (283 a 335) | 0,97 | 6 |
| C2 | Por camiones, heurístico con mejora (30 órdenes) | 20 en 2, 21 en 28 | 345,6 ± 13,5 (321 a 366) | 0,13 | 5 |
| C2 | Por camiones, heurístico con mejora y manifiesto (30 órdenes) | 20 en 17, 21 en 13 | 356,1 ± 8,8 (340 a 369) | 0,07 | 6 |
| C2 | Información completa, heurístico con mejora | 20 | 359 | 0 |  |
| C3 | Información completa, heurístico base | 19 | 472 | 1 |  |
| C3 | Por camiones, heurístico base (30 órdenes) | 20 en las 30 | 414,5 ± 9,7 (395 a 438) | 0,37 | 4 |
| C3 | Por camiones, heurístico con mejora (30 órdenes) | 19 en 29, 20 en 1 | 497,2 ± 14,5 (466 a 525) | 0,93 | 6 |
| C3 | Por camiones, heurístico con mejora y manifiesto (30 órdenes) | 19 en las 30 | 523,7 ± 15,0 (466 a 547) | 0,97 | 6 |
| C3 | Información completa, heurístico con mejora | 19 | 531 | 1 |  |
| C4 | Información completa, heurístico base | 19 | 680 | 0 |  |
| C4 | Por camiones, heurístico base (30 órdenes) | 19 en las 30 | 628,2 ± 12,0 (610 a 652) | 0,80 | 6 |
| C4 | Por camiones, heurístico con mejora (30 órdenes) | 19 en las 30 | 693,7 ± 11,6 (666 a 715) | 0,07 | 6 |
| C4 | Por camiones, heurístico con mejora y manifiesto (30 órdenes) | 18 en 17, 19 en 13 | 715,7 ± 8,3 (692 a 729) | 0,03 | 7 |
| C4 | Información completa, heurístico con mejora | 18 | 722 | 0 |  |

**Tabla 3.** Dos camiones por poscosecha.

| Vuelo | Llegada y algoritmo | PAG usadas | Cajas extra que todavía entran | PAG fuera de centro de gravedad (media) | PAG abiertas entre camiones (máximo) |
|---|---|---|---|---|---|
| C1 | Información completa, heurístico base | 21 | 195 | 1 |  |
| C1 | Por camiones, heurístico base (30 órdenes) | 21 en 1, 22 en 29 | 120,7 ± 8,4 (105 a 135) | 0,37 | 4 |
| C1 | Por camiones, heurístico con mejora (30 órdenes) | 21 en 29, 22 en 1 | 149,5 ± 13,5 (126 a 175) | 0,83 | 3 |
| C1 | Información completa, heurístico con mejora | 21 | 208 | 1 |  |
| C2 | Información completa, heurístico base | 20 | 341 | 0 |  |
| C2 | Por camiones, heurístico base (30 órdenes) | 21 en las 30 | 264,4 ± 16,5 (233 a 292) | 0,97 | 7 |
| C2 | Por camiones, heurístico con mejora (30 órdenes) | 21 en las 30 | 322,6 ± 13,5 (286 a 340) | 0,70 | 7 |
| C2 | Información completa, heurístico con mejora | 20 | 359 | 0 |  |
| C3 | Información completa, heurístico base | 19 | 472 | 1 |  |
| C3 | Por camiones, heurístico base (30 órdenes) | 20 en las 30 | 370,4 ± 7,8 (357 a 385) | 1,20 | 4 |
| C3 | Por camiones, heurístico con mejora (30 órdenes) | 19 en 12, 20 en 18 | 456,6 ± 14,2 (414 a 485) | 0,47 | 4 |
| C3 | Información completa, heurístico con mejora | 19 | 531 | 1 |  |
| C4 | Información completa, heurístico base | 19 | 680 | 0 |  |
| C4 | Por camiones, heurístico base (30 órdenes) | 19 en las 30 | 583,9 ± 15,3 (550 a 613) | 1,03 | 7 |
| C4 | Por camiones, heurístico con mejora (30 órdenes) | 19 en las 30 | 654,9 ± 13,4 (631 a 682) | 0,90 | 7 |
| C4 | Información completa, heurístico con mejora | 18 | 722 | 0 |  |

**Tabla 4.** Dos camiones por poscosecha, los 10 primeros órdenes de cada vuelo, que son los que se corrieron también con el manifiesto.

| Vuelo | Algoritmo | Órdenes | PAG usadas | Cajas extra que todavía entran | PAG fuera de centro de gravedad (media) | Órdenes que cumplen el criterio 3 |
|---|---|---|---|---|---|---|
| C1 | Por camiones, heurístico base | 10 | 22 en las 10 | 120,4 ± 10,0 (105 a 133) | 0,40 | 0 de 10 |
| C1 | Por camiones, heurístico con mejora | 10 | 21 en las 10 | 145,1 ± 11,8 (129 a 166) | 0,90 | 10 de 10 |
| C1 | Por camiones, heurístico con mejora y manifiesto | 10 | 21 en las 10 | 188,1 ± 9,9 (167 a 201) | 0,60 | 10 de 10 |
| C2 | Por camiones, heurístico base | 10 | 21 en las 10 | 260,1 ± 17,2 (237 a 292) | 1,10 | 10 de 10 |
| C2 | Por camiones, heurístico con mejora | 10 | 21 en las 10 | 320,4 ± 19,5 (286 a 338) | 0,70 | 10 de 10 |
| C2 | Por camiones, heurístico con mejora y manifiesto | 10 | 20 en 3, 21 en 7 | 352,3 ± 9,0 (338 a 363) | 0,20 | 10 de 10 |
| C3 | Por camiones, heurístico base | 10 | 20 en las 10 | 368,0 ± 6,8 (359 a 379) | 1,30 | 0 de 10 |
| C3 | Por camiones, heurístico con mejora | 10 | 19 en 4, 20 en 6 | 452,7 ± 20,7 (414 a 485) | 0,60 | 4 de 10 |
| C3 | Por camiones, heurístico con mejora y manifiesto | 10 | 19 en las 10 | 525,8 ± 7,7 (511 a 536) | 1,00 | 10 de 10 |
| C4 | Por camiones, heurístico base | 10 | 19 en las 10 | 588,8 ± 13,0 (570 a 605) | 1,00 | 0 de 10 |
| C4 | Por camiones, heurístico con mejora | 10 | 19 en las 10 | 653,7 ± 12,2 (640 a 671) | 0,90 | 0 de 10 |
| C4 | Por camiones, heurístico con mejora y manifiesto | 10 | 18 en 5, 19 en 5 | 711,3 ± 8,3 (692 a 724) | 0,00 | 5 de 10 |

Lectura para el heurístico base (filas "Por camiones, heurístico base" contra "Información completa, heurístico base"):

- **Carga todo.** En los 30 órdenes de cada vuelo y de cada reparto entran todas las cajas que volaron.
- **PAG usadas.** Con un camión por poscosecha usa las mismas que con información completa en C1 y C4, y una más en C2 y C3, en los 30 órdenes. Con dos camiones por poscosecha, C1 también pasa a usar una más en 29 de los 30.
- **Lugar que queda.** Baja en los cuatro vuelos: con un camión por poscosecha entran en promedio 153, 305, 414 y 628 cajas extra contra 195, 341, 472 y 680 con información completa. Con dos camiones por poscosecha baja más: 121, 264, 370 y 584.
- **Por qué pierde.** Cada camión trae su propia mezcla de cajas. El heurístico base ordena por tamaño lo que trajo ese camión y lo apoya sobre lo que hay. Donde cambia el tipo de caja queda espacio sin usar (es el límite de una pila por columna que ya se veía en el D3), y por camiones hay un cambio de tipo en cada camión en vez de uno por vuelo.
- **PAG abiertas.** Entre un camión y el siguiente quedan abiertas a lo sumo entre 3 y 7 PAG, según el vuelo y el reparto.

---

## 5. Paso 3: el heurístico con mejora (construir, destruir y reconstruir)

El diseño y el pseudocódigo están en `claude/heuristico-v2-diseno.md`. En corto: cuando llega un camión se arma con el heurístico base sobre lo que ya está; después, para cada PAG a la que llegaron cajas de ese camión, se prueba reconstruirla con otra regla. Las cajas del camión que están en esa PAG y en las siguientes vuelven al stock, se reconstruye, y el plan nuevo queda solo si es mejor. Las cajas de camiones anteriores no se mueven.

### 5.1 Sin el manifiesto, contra el heurístico base

Las filas "Por camiones, heurístico con mejora" de las tablas 2 y 3. La comparación apareada, orden por orden:

**Tabla 5.** Heurístico con mejora contra heurístico base, mismos camiones y mismos órdenes.

| Vuelo | Reparto | Órdenes | Usa menos PAG | Igual | Usa más | Cajas extra, diferencia | PAG fuera de centro de gravedad: menos / igual / más |
|---|---|---|---|---|---|---|---|
| C1 | un camión por poscosecha | 30 | 0 | 30 | 0 | 40,1 ± 12,3 (10 a 70) | 11 / 19 / 0 |
| C1 | dos camiones por poscosecha | 30 | 28 | 2 | 0 | 28,8 ± 15,1 (6 a 65) | 2 / 12 / 16 |
| C2 | un camión por poscosecha | 30 | 2 | 28 | 0 | 40,8 ± 13,0 (21 a 75) | 25 / 5 / 0 |
| C2 | dos camiones por poscosecha | 30 | 0 | 30 | 0 | 58,2 ± 17,0 (34 a 98) | 6 / 24 / 0 |
| C3 | un camión por poscosecha | 30 | 29 | 1 | 0 | 82,8 ± 12,3 (59 a 109) | 1 / 11 / 18 |
| C3 | dos camiones por poscosecha | 30 | 12 | 18 | 0 | 86,2 ± 14,1 (42 a 106) | 18 / 11 / 1 |
| C4 | un camión por poscosecha | 30 | 0 | 30 | 0 | 65,5 ± 13,3 (38 a 85) | 22 / 8 / 0 |
| C4 | dos camiones por poscosecha | 30 | 0 | 30 | 0 | 71,0 ± 17,6 (32 a 108) | 5 / 24 / 1 |

Lectura:

- **Nunca usa más PAG que el heurístico base** en ninguno de los 240 órdenes, y usa una menos en 71. Los casos están concentrados: C3 con un camión por poscosecha (29 de 30), C1 con dos camiones (28 de 30), C3 con dos camiones (12 de 30) y C2 con un camión (2 de 30).
- **Siempre deja más lugar.** En los 240 órdenes entran más cajas extra que con el heurístico base: entre 6 y 109 más.
- **Frente a la información completa.** Con un camión por poscosecha, el heurístico con mejora por camiones deja lugar para 193, 346, 497 y 694 cajas extra en promedio. El heurístico base con información completa deja 195, 341, 472 y 680. Es decir: la mejora compensa lo que el heurístico base pierde por no tener toda la carga al principio. Con dos camiones por poscosecha no alcanza: 150, 323, 457 y 655.
- **Lo que no recupera son las PAG de C2 y C4.** En C2 termina con 21 PAG en 28 de los 30 órdenes y en C4 con 19 en los 30, una más que con información completa. En esos órdenes la última PAG lleva muy pocas cajas: la mediana es de 12,5 cajas en C2 y de 29,5 en C4. Cada camión se acomodó bien por separado, pero entre todos dejaron afuera un resto chico.
- **Centro de gravedad: resultado mixto.** En seis de las ocho combinaciones de vuelo y reparto el heurístico con mejora termina, en promedio, con menos PAG fuera de la tolerancia que el heurístico base. En dos termina con más: C3 con un camión por poscosecha y C1 con dos. Son justo las dos donde ahorra una PAG en casi todos los órdenes: la carga queda en una PAG menos y la última, a medio llenar, queda descentrada.

### 5.2 Con el manifiesto

**Qué cambia.** Quienes arman las PAG saben por el manifiesto cuántas cajas de cada tipo trae el vuelo. Entonces, cuando llega un camión, el planificador sabe qué falta llegar (aunque no cuándo). El heurístico con mejora usa ese dato al decidir si una reconstrucción es mejor: en vez de mirar cómo queda el plan después de este camión, mira cómo terminaría el vuelo si todo lo que falta llegara en un último camión y se armara con la regla base. Es una proyección, no un plan: lo que falta se vuelve a planificar cuando llega de verdad. El resto del algoritmo es el mismo (`heuristico-v2-diseno.md`, 2.5 y procedimiento BETTER).

Las filas "Por camiones, heurístico con mejora y manifiesto" de las tablas 2 y 4. Las comparaciones apareadas, con un camión por poscosecha:

**Tabla 6a.** Heurístico con mejora y manifiesto contra heurístico con mejora sin el manifiesto.

| Vuelo | Reparto | Órdenes | Usa menos PAG | Igual | Usa más | Cajas extra, diferencia | PAG fuera de centro de gravedad: menos / igual / más |
|---|---|---|---|---|---|---|---|
| C1 | un camión por poscosecha | 30 | 0 | 30 | 0 | 4,5 ± 9,5 (-13 a 25) | 11 / 14 / 5 |
| C2 | un camión por poscosecha | 30 | 15 | 15 | 0 | 10,5 ± 15,1 (-19 a 41) | 3 / 26 / 1 |
| C3 | un camión por poscosecha | 30 | 1 | 29 | 0 | 26,5 ± 15,4 (-18 a 63) | 2 / 25 / 3 |
| C4 | un camión por poscosecha | 30 | 17 | 13 | 0 | 22,0 ± 13,7 (0 a 52) | 1 / 29 / 0 |

**Tabla 6b.** Heurístico con mejora y manifiesto contra heurístico base.

| Vuelo | Reparto | Órdenes | Usa menos PAG | Igual | Usa más | Cajas extra, diferencia | PAG fuera de centro de gravedad: menos / igual / más |
|---|---|---|---|---|---|---|---|
| C1 | un camión por poscosecha | 30 | 0 | 30 | 0 | 44,6 ± 11,1 (22 a 67) | 17 / 13 / 0 |
| C2 | un camión por poscosecha | 30 | 17 | 13 | 0 | 51,3 ± 13,3 (7 a 77) | 26 / 4 / 0 |
| C3 | un camión por poscosecha | 30 | 30 | 0 | 0 | 109,3 ± 14,0 (57 a 132) | 0 / 12 / 18 |
| C4 | un camión por poscosecha | 30 | 17 | 13 | 0 | 87,5 ± 11,3 (66 a 111) | 23 / 7 / 0 |

Lectura:

- **Recupera las PAG.** Nunca usa más PAG que el heurístico con mejora sin el manifiesto y usa una menos en 33 de los 120 órdenes: 15 en C2, 1 en C3 y 17 en C4. Queda con las PAG de información completa en C1 y en C3 en los 30 órdenes (21 y 19), y en C2 y en C4 en 17 de 30 (20 y 18).
- **Deja más lugar en promedio, no en cada orden.** Frente al heurístico con mejora sin el manifiesto entran en promedio entre 4 y 27 cajas extra más según el vuelo, pero en 17 de los 120 órdenes entran menos (hasta 19 menos). Frente al heurístico base entran más en los 120: entre 7 y 132 más.
- **Queda cerca de la información completa.** Deja lugar para 198, 356, 524 y 716 cajas extra en promedio; el heurístico con mejora con información completa deja 208, 359, 531 y 722.
- **Aguanta camiones más chicos** (tabla 4). Con dos camiones por poscosecha usa 21 PAG en C1 y 19 en C3 en los 10 órdenes, 20 en C2 en 3 de 10 y 18 en C4 en 5 de 10. Deja lugar para 188, 352, 526 y 711 cajas extra en promedio, casi lo mismo que con un camión por poscosecha (198, 356, 524 y 716). En esos mismos órdenes el heurístico con mejora sin el manifiesto deja 145, 320, 453 y 654, y el heurístico base deja 120, 260, 368 y 589.
- **Centro de gravedad:** casi igual que sin el manifiesto (tabla 6a). Frente al heurístico base sigue habiendo un vuelo, C3, donde termina con más PAG fuera de la tolerancia (tabla 6b).
- **Cuesta más cálculo:** entre 22 y 39 segundos por vuelo en vez de 9 a 16 (tabla 13), porque cada prueba arma además lo que falta llegar.
- **Qué supone:** que el manifiesto es exacto. No medí qué pasa si falta o sobra carga respecto del manifiesto.

### 5.3 Contra los vuelos reales: la comparación de la entrega final

**Las tres alternativas** (Mariano, 1-dic; `DECISIONES.md` 32 y 33):

- **Sin heurístico.** Es el vuelo real: lo que la operación cargó sin el heurístico. De cada vuelo se conocen las cajas por tipo y el peso cobrable, bruto y volumétrico (`uld_planner/calibration/vuelos.csv`, armado desde `data/`). A las 22 posiciones se les asigna el 70,8% de cada tipo de caja, como en el D3. No hay registro de cuántas PAG se armaron ni de cuánto llevó cada una, así que el vuelo real se mide por su total y no PAG por PAG.
- **Heurístico base.** El heurístico del D3, planificando cada camión sobre lo ya armado (sección 4).
- **Heurístico con mejora.** Construir, destruir y reconstruir, sin el manifiesto (5.1) y con él (5.2).

**Las medidas** son las que usó el D3 para comparar contra los vuelos reales (D3, tablas 5.2 y 5.4):

- *PAG usadas para lo que voló.* Cuántas PAG necesita el heurístico para las cajas del vuelo real. Del vuelo real no hay dato. El D3 supuso que su carga se repartió en las 22 posiciones; por peso equivale a entre 18,0 y 20,4 posiciones llenas (peso cobrable de las 22 posiciones dividido por 2.082 kg).
- *Cajas extra que todavía entran.* Las cajas opcionales de la corrida R2 del D3 que entran después del último camión (sección 3). El vuelo real no las llevó.
- *Cajas en las 22 posiciones.* Las que volaron más las extra.
- *Volumen usado en las 22 posiciones.* Volumen de las cajas cargadas sobre los 298,397 m³ de las 22 posiciones. En el vuelo real son las cajas que volaron; con el heurístico, las que volaron más las extra.
- *Carga del avión sobre el objetivo.* Peso cobrable del vuelo sobre el objetivo de 64.707 kg del avión completo. Con el heurístico se le suma el peso cobrable de las cajas extra; lo que viajó fuera de las 22 posiciones queda como voló.
- *Ganancia sobre el vuelo real.* La diferencia entre la carga con el heurístico y la del vuelo real, en puntos del objetivo del avión. Es la medida del criterio 4 de la calibración del D3.

Con información completa estas medidas reproducen la corrida R2 del D3: mismas cajas extra, mismo volumen y mismo peso cobrable en los cuatro vuelos (hay un test). Las corridas son las de 5.1 y 5.2, repetidas el 1-dic para guardar además el volumen y el peso cobrable con las cajas extra (`run.py final`). El script que arma la tabla comprueba que cada orden da el mismo resultado que el 30-nov.

**Tabla B.** Comparación de la entrega final, con el detalle. Un camión por poscosecha, 30 órdenes de llegada. Donde una celda trae varios números son: media (mínimo a máximo) sobre los órdenes.

| Vuelo | Alternativa | PAG usadas para lo que voló | Cajas extra que todavía entran | Cajas en las 22 posiciones | Volumen usado en las 22 posiciones | Carga del avión sobre el objetivo (CHW) | Ganancia sobre el vuelo real (puntos) |
|---|---|---|---|---|---|---|---|
| C1 | Sin heurístico (vuelo real) | sin dato (22 posiciones; 20,41 equivalentes por peso) | 0 | 4.255 | 85,5% | 92,8% | 0 |
| C1 | Heurístico base (el del D3), por camiones | 21 en las 30 | 153 (135 a 176) | 4.408 | 90,2% (89,9% a 90,6%) | 96,4% | 3,7 (3,4 a 3,9) |
| C1 | Heurístico con mejora sin el manifiesto, por camiones | 21 en las 30 | 193 (174 a 207) | 4.448 | 91,0% (90,5% a 91,2%) | 97,0% | 4,2 (3,9 a 4,4) |
| C1 | Heurístico con mejora y manifiesto, por camiones | 21 en las 30 | 198 (181 a 209) | 4.453 | 91,1% (90,9% a 91,2%) | 97,1% | 4,3 (4,2 a 4,4) |
| C1 | Referencia: heurístico base con información completa (resultado del D3) | 21 | 195 | 4.450 | 91,0% | 97,0% | 4,3 |
| C1 | Referencia: heurístico con mejora con información completa | 21 | 208 | 4.463 | 91,2% | 97,2% | 4,4 |
| C2 | Sin heurístico (vuelo real) | sin dato (22 posiciones; 20,25 equivalentes por peso) | 0 | 5.363 | 84,8% | 92,0% | 0 |
| C2 | Heurístico base (el del D3), por camiones | 21 en las 30 | 305 (283 a 335) | 5.668 | 92,5% (92,1% a 93,0%) | 97,9% | 5,9 (5,6 a 6,3) |
| C2 | Heurístico con mejora sin el manifiesto, por camiones | 20 en 2, 21 en 28 | 346 (321 a 366) | 5.709 | 93,2% (92,7% a 93,5%) | 98,5% | 6,5 (6,1 a 6,7) |
| C2 | Heurístico con mejora y manifiesto, por camiones | 20 en 17, 21 en 13 | 356 (340 a 369) | 5.719 | 93,4% (93,2% a 93,6%) | 98,7% | 6,6 (6,4 a 6,8) |
| C2 | Referencia: heurístico base con información completa (resultado del D3) | 20 | 341 | 5.704 | 93,2% | 98,5% | 6,5 |
| C2 | Referencia: heurístico con mejora con información completa | 20 | 359 | 5.722 | 93,5% | 98,7% | 6,7 |
| C3 | Sin heurístico (vuelo real) | sin dato (22 posiciones; 18,78 equivalentes por peso) | 0 | 4.285 | 78,6% | 85,3% | 0 |
| C3 | Heurístico base (el del D3), por camiones | 20 en las 30 | 414 (395 a 438) | 4.699 | 90,7% (90,4% a 91,0%) | 94,6% | 9,3 (9,1 a 9,5) |
| C3 | Heurístico con mejora sin el manifiesto, por camiones | 19 en 29, 20 en 1 | 497 (466 a 525) | 4.782 | 91,8% (91,3% a 92,2%) | 95,5% | 10,1 (9,8 a 10,4) |
| C3 | Heurístico con mejora y manifiesto, por camiones | 19 en las 30 | 524 (466 a 547) | 4.809 | 92,3% (91,4% a 92,5%) | 95,8% | 10,5 (9,8 a 10,7) |
| C3 | Referencia: heurístico base con información completa (resultado del D3) | 19 | 472 | 4.757 | 91,7% | 95,4% | 10,0 |
| C3 | Referencia: heurístico con mejora con información completa | 19 | 531 | 4.816 | 92,4% | 96,0% | 10,6 |
| C4 | Sin heurístico (vuelo real) | sin dato (22 posiciones; 17,99 equivalentes por peso) | 0 | 4.692 | 75,3% | 81,8% | 0 |
| C4 | Heurístico base (el del D3), por camiones | 19 en las 30 | 628 (610 a 652) | 5.320 | 90,9% (90,6% a 91,3%) | 93,8% | 12,0 (11,7 a 12,3) |
| C4 | Heurístico con mejora sin el manifiesto, por camiones | 19 en las 30 | 694 (666 a 715) | 5.386 | 91,9% (91,4% a 92,2%) | 94,5% | 12,7 (12,4 a 13,0) |
| C4 | Heurístico con mejora y manifiesto, por camiones | 18 en 17, 19 en 13 | 716 (692 a 729) | 5.408 | 92,2% (91,9% a 92,4%) | 94,8% | 13,0 (12,7 a 13,1) |
| C4 | Referencia: heurístico base con información completa (resultado del D3) | 19 | 680 | 5.372 | 92,0% | 94,6% | 12,8 |
| C4 | Referencia: heurístico con mejora con información completa | 18 | 722 | 5.414 | 92,3% | 94,9% | 13,1 |

Lectura:

- **Los dos heurísticos cargan todo lo que voló** en todos los órdenes, sin violaciones distintas del centro de gravedad.
- **Heurístico base contra el vuelo real.** Para las cajas que volaron usa 21, 21, 20 y 19 PAG de las 22 (C1 a C4). Después del último camión entran, en promedio, 153, 305, 414 y 628 cajas más. El volumen usado pasa de 85,5%, 84,8%, 78,6% y 75,3% en el vuelo real a 90,2%, 92,5%, 90,7% y 90,9%, y la ganancia es de 3,7, 5,9, 9,3 y 12,0 puntos.
- **Heurístico con mejora contra heurístico base.** Con el manifiesto, en los 120 órdenes (los mismos para los dos) nunca usa más PAG y usa una menos en 64. En todos deja lugar para más cajas extra (entre 7 y 132 más; 73 en promedio) y da más ganancia (entre 0,30 y 1,54 puntos más). Sin el manifiesto también es mejor que el heurístico base en los 120 órdenes: entre 10 y 109 cajas extra más y entre 0,23 y 1,16 puntos más.
- **Con el manifiesto o sin él.** Con el manifiesto el heurístico con mejora usa una PAG menos en 33 de los 120 órdenes y nunca una más. En cajas extra y en ganancia es mejor en promedio en los cuatro vuelos (entre 4,5 y 26,5 cajas extra más, según el vuelo), pero no en todos los órdenes: en 10 de los 120 la ganancia fue menor, hasta 0,22 puntos.
- **Contra el resultado del D3.** Con información completa, el D3 informó 4,3, 6,5, 10,0 y 12,8 puntos con el heurístico base. Por camiones el heurístico base queda entre 0,6 y 0,8 puntos por debajo. El heurístico con mejora y manifiesto queda, en promedio, entre 0,1 y 0,4 puntos por encima de ese resultado; sin el manifiesto queda prácticamente igual (diferencias de entre -0,07 y 0,10 puntos, según el vuelo).

**Lo que la comparación no dice:**

- **No son ahorros.** Las cajas extra miden el lugar que queda bajo los supuestos del modelo. El D3 ya decía que el vuelo real pudo no llevar más carga porque ese día no había más, y que la ganancia es una mejora posible y no un resultado esperable en la operación.
- **Del vuelo real no se sabe cuántas PAG se armaron** ni cómo se cargó cada una. La comparación con "sin heurístico" es contra el total del vuelo.
- **El reparto del 70,8%** entre las 22 posiciones y el resto del avión es un supuesto del D3 que los datos no permiten verificar.
- **Las cajas extra tienen la mezcla de tipos del propio vuelo.** Miden lugar, no demanda real.
- **Es con un camión por poscosecha.** Con camiones más chicos el heurístico base pierde más (7.1).

**Los criterios de la calibración.** La calibración del D3 compara contra el vuelo real con dos criterios que se pueden evaluar acá. Criterio 2: se cargan todas las cajas que volaron. Criterio 3: no se usan más PAG que las posiciones equivalentes del vuelo real más una (posiciones equivalentes: el peso cobrable de las 22 posiciones dividido por 2.082 kg).

El criterio 2 se cumple siempre, con las tres variantes. El criterio 3, en cuántos órdenes se cumple:

**Tabla 7.**

| Vuelo | Posiciones equivalentes del vuelo real | Límite (más una) | Información completa, heurístico base | Información completa, heurístico con mejora | Por camiones, heurístico base, uno por poscosecha | Por camiones, heurístico con mejora, uno por poscosecha | Por camiones, heurístico con mejora y manifiesto, uno por poscosecha | Por camiones, heurístico base, dos por poscosecha | Por camiones, heurístico con mejora, dos por poscosecha |
|---|---|---|---|---|---|---|---|---|---|
| C1 | 20,41 | 21,41 | 21 PAG: cumple | 21 PAG: cumple | 30 de 30 | 30 de 30 | 30 de 30 | 1 de 30 | 29 de 30 |
| C2 | 20,25 | 21,25 | 20 PAG: cumple | 20 PAG: cumple | 30 de 30 | 30 de 30 | 30 de 30 | 30 de 30 | 30 de 30 |
| C3 | 18,78 | 19,78 | 19 PAG: cumple | 19 PAG: cumple | 0 de 30 | 29 de 30 | 30 de 30 | 0 de 30 | 12 de 30 |
| C4 | 17,99 | 18,99 | 19 PAG: no cumple | 18 PAG: cumple | 0 de 30 | 0 de 30 | 17 de 30 | 0 de 30 | 0 de 30 |

Lectura:

- **C1 y C2:** con un camión por poscosecha cumplen las tres. Con dos camiones, en C1 el heurístico base deja de cumplir (1 de 30) y el heurístico con mejora cumple en 29 de 30.
- **C3:** el heurístico base por camiones no cumple en ningún orden. El heurístico con mejora cumple en 29 de 30 con un camión por poscosecha, y con el manifiesto en los 30.
- **C4:** es el vuelo más exigente (el límite es 18,99 PAG). El heurístico base no cumple ni con información completa. El heurístico con mejora sin el manifiesto tampoco cumple por camiones. Con el manifiesto cumple en 17 de 30 órdenes.
- La última columna de la tabla 4 da el mismo criterio para dos camiones por poscosecha con el manifiesto.

### 5.4 Qué hizo la fase de mejora

Es el informe por operador que pidió Mauricio: cuántas reconstrucciones se aceptaron con cada vecindario y cada regla, y con qué regla quedaron las PAG. Promedios por vuelo sobre los 30 órdenes.

**Tabla 8.**

| Vuelo | Reparto | Algoritmo | Reconstrucciones probadas | Aceptadas | ONE con SPLIT | ONE con AREA | ONE con V0 | TAIL (cualquier regla) | PAG que quedan con V0 | con SPLIT | con AREA |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | un camión por poscosecha | heurístico con mejora | 833 | 8,3 | 7,0 | 1,2 | 0,0 | 0,0 | 65% | 30% | 5% |
| C1 | un camión por poscosecha | heurístico con mejora y manifiesto | 872 | 9,0 | 8,4 | 0,4 | 0,0 | 0,1 | 72% | 26% | 2% |
| C1 | dos camiones por poscosecha | heurístico con mejora | 1.495 | 10,3 | 8,5 | 1,8 | 0,0 | 0,1 | 60% | 32% | 8% |
| C2 | un camión por poscosecha | heurístico con mejora | 1.013 | 10,3 | 6,9 | 3,2 | 0,0 | 0,2 | 67% | 22% | 11% |
| C2 | un camión por poscosecha | heurístico con mejora y manifiesto | 1.091 | 13,2 | 9,9 | 3,0 | 0,0 | 0,3 | 70% | 21% | 10% |
| C2 | dos camiones por poscosecha | heurístico con mejora | 1.857 | 14,4 | 11,4 | 2,9 | 0,0 | 0,1 | 59% | 33% | 8% |
| C3 | un camión por poscosecha | heurístico con mejora | 737 | 12,8 | 12,1 | 0,7 | 0,0 | 0,0 | 41% | 57% | 2% |
| C3 | un camión por poscosecha | heurístico con mejora y manifiesto | 817 | 16,1 | 15,3 | 0,3 | 0,2 | 0,4 | 45% | 54% | 1% |
| C3 | dos camiones por poscosecha | heurístico con mejora | 1.365 | 14,0 | 13,2 | 0,8 | 0,0 | 0,0 | 41% | 57% | 2% |
| C4 | un camión por poscosecha | heurístico con mejora | 647 | 13,3 | 10,7 | 2,3 | 0,0 | 0,3 | 45% | 36% | 19% |
| C4 | un camión por poscosecha | heurístico con mejora y manifiesto | 689 | 16,9 | 12,0 | 4,1 | 0,0 | 0,7 | 42% | 30% | 28% |
| C4 | dos camiones por poscosecha | heurístico con mejora | 1.144 | 15,3 | 12,2 | 2,8 | 0,0 | 0,4 | 48% | 36% | 16% |

Lectura:

- **Casi todo lo hace ONE con SPLIT** (pilas lado a lado): entre 7 y 15 reconstrucciones aceptadas por vuelo. AREA aporta hasta 4.
- **TAIL casi no se usa por camiones:** menos de una reconstrucción aceptada por vuelo. Con información completa sí aportaba (`heuristico-v2-diseno.md`, 6.3).
- **No hay una regla universal:** entre el 41% y el 72% de las PAG quedan con la regla del heurístico base y el resto con alguna de las dos nuevas.
- En todas las corridas, el plan después de la mejora nunca fue peor que el constructivo, camión por camión (con el manifiesto, según el final proyectado).

---

## 6. Otra forma de usar el manifiesto: planificar antes y seguir el plan

*Nota del 1-dic: esta forma de trabajar no entra en la comparación de la entrega final, que es camión por camión (secciones 0 y 5.3). Queda como alternativa medida.*

### 6.1 La idea

Quienes arman las PAG saben, por el manifiesto, cuántas cajas de cada tipo llegan. Eso alcanza para armar el plan completo **antes de que llegue el primer camión**: es el plan de información completa (heurístico base o heurístico con mejora). El plan le guarda a cada tipo de caja sus lugares. Cuando llega un camión, cada caja va a un lugar libre de su tipo:

- Un lugar está libre si está sobre el piso de la PAG o si la caja que va debajo, según el plan, ya está puesta.
- Entre los lugares libres de su tipo, la caja va a la primera PAG del plan que esté en curso o que se pueda empezar.
- Si no hay lugar libre para una caja, espera al costado hasta que un camión posterior traiga la que va debajo.

Como las cajas de un mismo tipo son intercambiables, cuando llegó el último camión las PAG quedan exactamente como el plan, **sea cual sea el orden de llegada**. Lo comprobé en las 2.400 simulaciones (4 vuelos, 2 planes, 2 repartos, 30 órdenes, con y sin límite de PAG): todas terminan con el plan completo. Entonces, siguiendo el plan, las cajas cargadas, las PAG usadas y el lugar que queda son los de las filas "Información completa" de la tabla 2.

Lo que el orden de llegada sí cambia es cuántas PAG están en curso a la vez y cuántas cajas esperan.

El código es `uld_planner/src/uld_planner/packing/follow.py`. No empaca nada: solo decide qué lugar del plan toma cada caja que llega. El pseudocódigo es el Algoritmo 3 de `heuristico-v2-diseno.md`.

Es distinto de lo de la sección 5.2. Allá el manifiesto se usa para decidir mejor camión por camión y todo se arma al llegar. Acá el plan entero se fija antes y las cajas pueden tener que esperar.

### 6.2 Qué pide seguir el plan

**Tabla 9.** Sin límite de PAG en curso.

| Vuelo | Plan | PAG del plan | Reparto | Órdenes | PAG en curso a la vez (máximo de cada orden) | Cajas en espera (máximo de cada orden) | Órdenes sin ninguna caja en espera |
|---|---|---|---|---|---|---|---|
| C1 | heurístico base | 21 | un camión por poscosecha | 30 | 4,9 ± 0,3 (4 a 5) | 0 | 30 |
| C1 | heurístico base | 21 | dos camiones por poscosecha | 30 | 5 | 0 | 30 |
| C1 | heurístico con mejora | 21 | un camión por poscosecha | 30 | 5,9 ± 0,3 (5 a 6) | 13,2 ± 6,4 (0 a 18) | 3 |
| C1 | heurístico con mejora | 21 | dos camiones por poscosecha | 30 | 6 | 13,5 ± 5,9 (0 a 18) | 1 |
| C2 | heurístico base | 20 | un camión por poscosecha | 30 | 6,3 ± 0,6 (5 a 7) | 9,0 ± 7,3 (0 a 22) | 4 |
| C2 | heurístico base | 20 | dos camiones por poscosecha | 30 | 6,6 ± 0,6 (6 a 8) | 11,5 ± 5,2 (0 a 21) | 1 |
| C2 | heurístico con mejora | 20 | un camión por poscosecha | 30 | 6,3 ± 0,6 (5 a 7) | 9,0 ± 7,3 (0 a 22) | 4 |
| C2 | heurístico con mejora | 20 | dos camiones por poscosecha | 30 | 6,6 ± 0,6 (6 a 8) | 11,5 ± 5,2 (0 a 21) | 1 |
| C3 | heurístico base | 19 | un camión por poscosecha | 30 | 9,9 ± 3,0 (5 a 14) | 29,6 ± 14,2 (6 a 55) | 0 |
| C3 | heurístico base | 19 | dos camiones por poscosecha | 30 | 9,0 ± 1,8 (6 a 12) | 24,2 ± 13,7 (4 a 48) | 0 |
| C3 | heurístico con mejora | 19 | un camión por poscosecha | 30 | 9,7 ± 3,0 (5 a 13) | 66,2 ± 56,9 (0 a 172) | 3 |
| C3 | heurístico con mejora | 19 | dos camiones por poscosecha | 30 | 8,5 ± 1,9 (6 a 12) | 60,6 ± 48,2 (0 a 148) | 2 |
| C4 | heurístico base | 19 | un camión por poscosecha | 30 | 5,7 ± 0,6 (5 a 7) | 8,7 ± 5,3 (0 a 24) | 3 |
| C4 | heurístico base | 19 | dos camiones por poscosecha | 30 | 5,7 ± 0,5 (5 a 7) | 7,4 ± 5,3 (0 a 21) | 5 |
| C4 | heurístico con mejora | 18 | un camión por poscosecha | 30 | 6,3 ± 0,8 (5 a 8) | 23,9 ± 6,3 (10 a 45) | 0 |
| C4 | heurístico con mejora | 18 | dos camiones por poscosecha | 30 | 6,5 ± 0,6 (5 a 8) | 21,6 ± 8,0 (1 a 38) | 0 |

Lectura:

- **PAG en curso a la vez.** En C1, C2 y C4 hacen falta entre 4 y 8. En C3, entre 5 y 14.
- **Por qué tantas.** En el plan, cada PAG lleva arriba de sus columnas algunas cajas chicas de otro tipo. Una PAG no se termina hasta que llegan esas cajas, así que varias quedan en curso al mismo tiempo.
- **Cajas en espera.** Pocas. Según el orden de llegada, el máximo va de 0 a 55 cajas con el plan del heurístico base y de 0 a 172 con el del heurístico con mejora (que apila más cajas chicas sobre grandes, y por eso tiene más cajas que dependen de otra).

Si hay menos lugar para PAG en curso del que el plan necesita, las cajas esperan. Cajas en espera con un límite, un camión por poscosecha: media del máximo de cada orden y, entre paréntesis, el peor orden:

**Tabla 10.**

| Vuelo | Plan | Sin límite | Hasta 8 PAG en curso | Hasta 6 | Hasta 4 | Hasta 3 |
|---|---|---|---|---|---|---|
| C1 | heurístico base | 0 (hasta 0) | 0 (hasta 0) | 0 (hasta 0) | 128 (hasta 221) | 327 (hasta 478) |
| C1 | heurístico con mejora | 13 (hasta 18) | 13 (hasta 18) | 15 (hasta 39) | 256 (hasta 440) | 477 (hasta 1.155) |
| C2 | heurístico base | 9 (hasta 22) | 9 (hasta 22) | 52 (hasta 312) | 712 (hasta 1.475) | 1.418 (hasta 2.117) |
| C2 | heurístico con mejora | 9 (hasta 22) | 9 (hasta 22) | 52 (hasta 312) | 712 (hasta 1.475) | 1.418 (hasta 2.117) |
| C3 | heurístico base | 30 (hasta 55) | 751 (hasta 2.506) | 1.198 (hasta 2.991) | 1.855 (hasta 3.318) | 2.152 (hasta 3.444) |
| C3 | heurístico con mejora | 66 (hasta 172) | 418 (hasta 1.356) | 805 (hasta 1.806) | 1.179 (hasta 2.815) | 1.466 (hasta 3.413) |
| C4 | heurístico base | 9 (hasta 24) | 8 (hasta 12) | 64 (hasta 395) | 626 (hasta 1.004) | 1.052 (hasta 1.482) |
| C4 | heurístico con mejora | 24 (hasta 45) | 22 (hasta 28) | 193 (hasta 480) | 691 (hasta 1.251) | 1.120 (hasta 1.812) |

Lectura: con un límite por debajo de lo que el plan necesita, esperan cientos o miles de cajas. Seguir el plan solo sirve si se pueden tener en curso las PAG que pide.

### 6.3 Las dos formas de usar el manifiesto, lado a lado

| | Camión por camión, heurístico con mejora y manifiesto (5.2) | Seguir el plan del manifiesto (esta sección) |
|---|---|---|
| Cuándo se decide dónde va cada caja | Al llegar cada camión | Antes del primer camión |
| Resultado | Depende del orden de llegada. Queda con las PAG de información completa en la mayoría de los órdenes | El de información completa, sea cual sea el orden |
| PAG abiertas o en curso a la vez | Entre 1 y 7 | Entre 4 y 14 |
| Cajas que esperan | Ninguna: todo se arma al llegar | Algunas, hasta que llega la que va debajo |
| Hoja de armado | Se calcula al llegar cada camión | Completa antes de empezar |
| Si el manifiesto está mal | La proyección se equivoca, pero cada camión se arma con lo que trajo. No lo medí | El plan deja de valer. No lo medí |

El 30-nov no elegí una de las dos: depende de cuántas PAG se pueden tener abiertas y de si el manifiesto es confiable, y ninguna de las dos cosas está en los datos (sección 10). El 1-dic quedó que la comparación de la entrega final es camión por camión; en la tabla A, el heurístico con mejora es el de la primera columna de esta tabla.

---

## 7. Sensibilidades

### 7.1 Tamaño del camión

Los topes de 500 y 250 cajas no tienen fuente. Son 30 órdenes con uno y con dos camiones por poscosecha, y 10 con cada tope.

**Tabla 11.** Heurístico base y heurístico con mejora sin el manifiesto; los repartos de cada vuelo van de menos a más camiones.

| Vuelo | Reparto | Camiones | Órdenes | PAG usadas, base | PAG usadas, con mejora | Cajas extra que entran, base (media) | Cajas extra que entran, con mejora (media) |
|---|---|---|---|---|---|---|---|
| C1 | un camión por poscosecha | 13 | 30 | 21 en las 30 | 21 en las 30 | 153,2 | 193,4 |
| C1 | tope de 500 cajas | 15 | 10 | 21 en las 10 | 21 en las 10 | 148,2 | 193,9 |
| C1 | tope de 250 cajas | 23 | 10 | 21 en 1, 22 en 9 | 21 en las 10 | 126,0 | 163,3 |
| C1 | dos camiones por poscosecha | 26 | 30 | 21 en 1, 22 en 29 | 21 en 29, 22 en 1 | 120,7 | 149,5 |
| C2 | un camión por poscosecha | 17 | 30 | 21 en las 30 | 20 en 2, 21 en 28 | 304,8 | 345,6 |
| C2 | tope de 500 cajas | 22 | 10 | 21 en las 10 | 20 en 1, 21 en 9 | 281,7 | 346,2 |
| C2 | tope de 250 cajas | 32 | 10 | 21 en las 10 | 21 en las 10 | 231,5 | 304,3 |
| C2 | dos camiones por poscosecha | 34 | 30 | 21 en las 30 | 21 en las 30 | 264,4 | 322,6 |
| C3 | un camión por poscosecha | 13 | 30 | 20 en las 30 | 19 en 29, 20 en 1 | 414,5 | 497,2 |
| C3 | tope de 500 cajas | 18 | 10 | 20 en las 10 | 19 en las 10 | 391,2 | 493,9 |
| C3 | tope de 250 cajas | 25 | 10 | 20 en las 10 | 19 en 6, 20 en 4 | 376,7 | 463,4 |
| C3 | dos camiones por poscosecha | 26 | 30 | 20 en las 30 | 19 en 12, 20 en 18 | 370,4 | 456,6 |
| C4 | un camión por poscosecha | 11 | 30 | 19 en las 30 | 19 en las 30 | 628,2 | 693,7 |
| C4 | tope de 500 cajas | 17 | 10 | 19 en las 10 | 19 en las 10 | 595,9 | 690,7 |
| C4 | dos camiones por poscosecha | 21 | 30 | 19 en las 30 | 19 en las 30 | 583,9 | 654,9 |
| C4 | tope de 250 cajas | 24 | 10 | 19 en las 10 | 19 en las 10 | 572,0 | 641,0 |

Lectura:

- En los cuatro vuelos, cualquier reparto con más camiones le deja menos lugar al heurístico base que un camión por poscosecha. En C1, con 23 camiones o más, usa además una PAG más.
- El heurístico con mejora pierde menos: en los 80 órdenes con tope nunca usó más PAG que el heurístico base y siempre dejó más lugar (entre 8 y 154 cajas extra más).
- Que el heurístico con mejora es igual o mejor que el heurístico base no depende del tamaño del camión. Lo que sí depende es cuánto se pierde frente a la información completa. Con el manifiesto esa pérdida casi desaparece (tabla 4).

### 7.2 Esperar: juntar camiones antes de planificar

Es el tercer escenario de Mauricio visto por el lado de la espera (M23: "shipping consolidation"). En vez de planificar cada camión cuando llega, se juntan los que llegan seguidos, de a 2 o de a 4, y se planifican juntos. Un camión por poscosecha, los mismos 10 órdenes en las tres filas.

**Tabla 12.** Sin el manifiesto.

| Vuelo | Camiones que se juntan antes de planificar | Órdenes | PAG usadas, base | Cajas extra que entran, base (media) | PAG usadas, con mejora | Cajas extra que entran, con mejora (media) |
|---|---|---|---|---|---|---|
| C1 | 1 | 10 | 21 en las 10 | 150,9 | 21 en las 10 | 192,1 |
| C1 | 2 | 10 | 21 en las 10 | 163,3 | 21 en las 10 | 205,2 |
| C1 | 4 | 10 | 21 en las 10 | 181,1 | 21 en las 10 | 203,6 |
| C1 | todos (información completa) | 1 | 21 | 195 | 21 | 208 |
| C2 | 1 | 10 | 21 en las 10 | 306,4 | 20 en 1, 21 en 9 | 347,4 |
| C2 | 2 | 10 | 21 en las 10 | 312,6 | 20 en 5, 21 en 5 | 358,5 |
| C2 | 4 | 10 | 21 en las 10 | 327,2 | 20 en 8, 21 en 2 | 367,8 |
| C2 | todos (información completa) | 1 | 20 | 341 | 20 | 359 |
| C3 | 1 | 10 | 20 en las 10 | 417,9 | 19 en 9, 20 en 1 | 501,7 |
| C3 | 2 | 10 | 19 en 2, 20 en 8 | 422,8 | 19 en las 10 | 513,8 |
| C3 | 4 | 10 | 19 en 5, 20 en 5 | 443,6 | 19 en las 10 | 529,9 |
| C3 | todos (información completa) | 1 | 19 | 472 | 19 | 531 |
| C4 | 1 | 10 | 19 en las 10 | 633,0 | 19 en las 10 | 700,3 |
| C4 | 2 | 10 | 19 en las 10 | 648,7 | 18 en 5, 19 en 5 | 707,8 |
| C4 | 4 | 10 | 19 en las 10 | 662,5 | 18 en 9, 19 en 1 | 717,8 |
| C4 | todos (información completa) | 1 | 19 | 680 | 18 | 722 |

Lectura:

- **A los dos heurísticos les sirve esperar.** El heurístico base recupera lugar (en C1, de 151 a 181 cajas extra juntando de a 4) y en C3 baja a 19 PAG en la mitad de los órdenes.
- **El heurístico con mejora llega a las PAG de información completa juntando de a 4:** 20 PAG en C2 en 8 de 10 órdenes y 18 en C4 en 9 de 10.
- **Esperar y usar el manifiesto consiguen algo parecido** por caminos distintos: los dos le dan al planificador más información antes de decidir. Con el manifiesto nadie espera: el heurístico con mejora llega a 20 PAG en C2 y a 18 en C4 en 17 de 30 órdenes planificando camión por camión (tabla 2).

### 7.3 Tiempos de cálculo

**Tabla 13.**

| Vuelo | Reparto | Algoritmo | Camiones | Segundos de cálculo, vuelo entero (media) | Segundos, camión más lento (máximo) | Minutos entre camiones si llegan parejo en 2 horas | en 6 horas |
|---|---|---|---|---|---|---|---|
| C1 | un camión por poscosecha | heurístico con mejora | 13 | 9,7 | 8,9 | 9,2 | 27,7 |
| C1 | un camión por poscosecha | heurístico con mejora y manifiesto | 13 | 28,1 | 7,0 | 9,2 | 27,7 |
| C1 | dos camiones por poscosecha | heurístico con mejora | 26 | 13,6 | 6,7 | 4,6 | 13,8 |
| C2 | un camión por poscosecha | heurístico con mejora | 17 | 11,5 | 5,1 | 7,1 | 21,2 |
| C2 | un camión por poscosecha | heurístico con mejora y manifiesto | 17 | 39,0 | 6,9 | 7,1 | 21,2 |
| C2 | dos camiones por poscosecha | heurístico con mejora | 34 | 15,7 | 4,3 | 3,5 | 10,6 |
| C3 | un camión por poscosecha | heurístico con mejora | 13 | 9,0 | 5,5 | 9,2 | 27,7 |
| C3 | un camión por poscosecha | heurístico con mejora y manifiesto | 13 | 27,1 | 7,7 | 9,2 | 27,7 |
| C3 | dos camiones por poscosecha | heurístico con mejora | 26 | 12,1 | 7,2 | 4,6 | 13,8 |
| C4 | un camión por poscosecha | heurístico con mejora | 11 | 9,6 | 9,0 | 10,9 | 32,7 |
| C4 | un camión por poscosecha | heurístico con mejora y manifiesto | 11 | 21,8 | 12,3 | 10,9 | 32,7 |
| C4 | dos camiones por poscosecha | heurístico con mejora | 21 | 10,7 | 4,9 | 5,7 | 17,1 |

Las dos últimas columnas son una cuenta, no un dato: si los camiones llegaran repartidos parejo en el lapso de 2 a 6 horas, llegaría uno cada tantos minutos. Sirve para comparar órdenes de magnitud: el heurístico con mejora necesita segundos por camión, con o sin el manifiesto, y los camiones llegan con minutos de diferencia. El heurístico base tarda menos de un segundo por vuelo.

---

## 8. Una variante que probé y no adopté: mejor mejora

La literatura de VNS discute dos formas de recorrer un vecindario (`papers heuristics/RESUMEN_VNS_ALNS.md`). El heurístico con mejora usa primera mejora: acepta la primera reconstrucción que mejora el plan. Con mejor mejora se prueban todas las PAG y reglas del vecindario y se acepta la mejor. Como la revisión de VNS cita un estudio según el cual mejor mejora puede rendir más cuando se parte de una solución buena, la probé. Información completa, las ocho corridas de calibración; en cada celda, primera mejora / mejor mejora:

**Tabla 14.**

| Corrida | PAG usadas | Cajas extra cargadas | PAG fuera de centro de gravedad | Reconstrucciones probadas | Segundos | Mismo puntaje final |
|---|---|---|---|---|---|---|
| C1_R1 | 21 / 21 | 0 / 0 | 1 / 0 | 132 / 133 | 7,8 / 8,8 | no |
| C1_R2 | 22 / 22 | 215 / 215 | 0 / 0 | 197 / 284 | 16,0 / 24,1 | sí |
| C2_R1 | 20 / 20 | 0 / 0 | 0 / 0 | 80 / 80 | 6,8 / 8,3 | sí |
| C2_R2 | 22 / 22 | 371 / 371 | 0 / 0 | 243 / 482 | 27,7 / 55,5 | sí |
| C3_R1 | 19 / 19 | 0 / 0 | 1 / 1 | 191 / 542 | 15,0 / 41,1 | sí |
| C3_R2 | 22 / 22 | 531 / 531 | 0 / 0 | 265 / 813 | 24,0 / 77,2 | sí |
| C4_R1 | 18 / 18 | 0 / 0 | 0 / 0 | 193 / 450 | 17,7 / 33,1 | sí |
| C4_R2 | 22 / 22 | 750 / 732 | 0 / 0 | 243 / 526 | 22,5 / 48,0 | no |

Lectura:

- Dan el mismo puntaje final en seis de las ocho corridas.
- En las otras dos gana una vez cada una: mejor mejora deja una PAG menos fuera de centro de gravedad en C1_R1, y primera mejora carga 18 cajas extra más en C4_R2.
- Mejor mejora prueba hasta tres veces más reconstrucciones.
- Me quedé con primera mejora: da lo mismo en casi todos los casos y cuesta menos. El código de la variante está en `uld_planner/research/batches/variants.py`, fuera del módulo del heurístico con mejora.

Lo que se había probado el 29-nov (otros órdenes de las cajas y una regla para el centro de gravedad) está en `heuristico-v2-diseno.md`, 6.3.

---

## 9. Qué se puede decir y qué no

**Se puede decir:**

- Con los cuatro vuelos de prueba y el catálogo del D3, los dos heurísticos (el de mejora, con y sin el manifiesto) cargan todo lo que voló cuando la carga llega por camiones, en todos los órdenes probados.
- El heurístico con mejora es igual o mejor que el heurístico base en PAG usadas y mejor en lugar libre, en los 320 órdenes probados.
- Con un camión por poscosecha, el heurístico con mejora por camiones deja prácticamente el mismo lugar que el heurístico base con información completa, o más.
- Con el manifiesto y un camión por poscosecha, el heurístico con mejora por camiones termina con las PAG de información completa en los 30 órdenes en dos vuelos y en 17 de 30 en los otros dos.

**No se puede decir:**

- **Cuánto se pierde en la operación real por los baches.** Depende del tamaño del camión, que no se conoce, y de si se usa el manifiesto. Los resultados van desde "casi nada" (heurístico con mejora y manifiesto) hasta una PAG más y bastante menos lugar (camiones chicos, heurístico base).
- **Que el orden real de llegada se parezca a un sorteo.** Si los camiones llegan siempre en un orden parecido, el resultado sería uno de los 30 casos, no el promedio.
- **Nada sobre arándanos.** Todo esto es con flores solas. Lo que importa para los arándanos es el lugar que queda, y eso es lo que miden las PAG usadas y las cajas extra.
- **Nada sobre los tamaños reales de caja.** Estas corridas usan el catálogo modular del D3. Con tamaños reales la diferencia entre heurísticos era mayor en las pruebas exploratorias del 29-nov (`heuristico-v2-diseno.md`, 6.4), pero esas no se hicieron con camiones.

**Límites del modelo:**

- No hay tiempos: no se simula cuándo llega cada camión ni cuánto se tarda en armar.
- Las cajas de un tipo se tratan como iguales. En la operación real cada caja tiene cliente y destino.
- Las dos formas de usar el manifiesto suponen que es exacto. No medí qué pasa si falta o sobra carga.
- El heurístico con mejora sigue sin dirigir el centro de gravedad (`heuristico-v2-diseno.md`, sección 7).

---

## 10. Decisiones y datos que faltan

**Para Mariano**

1. Modelo de baches: **confirmado el 1-dic.** Un camión es lo que una poscosecha despachó al vuelo (`DECISIONES.md` 31).
2. Qué va a la entrega final: **resuelto el 1-dic.** La comparación de tres alternativas (sin heurístico, heurístico base y heurístico con mejora), que está en la sección 0 y en 5.3 (`DECISIONES.md` 32). Seguir el plan del manifiesto (sección 6) queda fuera de esa comparación.
3. El heurístico con mejora de la entrega final usa el manifiesto: **decidido el 1-dic** (`DECISIONES.md` 34). El supuesto es que, en un caso real, quienes arman las PAG siempre pueden leer el manifiesto. La variante sin el manifiesto queda en la tabla B como referencia. Con el manifiesto el resultado es igual o mejor en PAG en todos los órdenes y mejor en promedio en lugar y en ganancia, pero no en cada orden de llegada (5.3).
4. Nombres: **confirmado el 1-dic.** "Sin heurístico" son los vuelos reales y el heurístico del D3 se siguió llamando "versión 0", como en el código (`DECISIONES.md` 33). Desde el 6-dic se llama heurístico base, y la "versión 2", heurístico con mejora (`DECISIONES.md` 52).
5. Siguen abiertas las del diseño del heurístico con mejora (`heuristico-v2-diseno.md`, sección 8). Una se puede cerrar con estos resultados: por camiones, el vecindario TAIL casi no aporta.

**Para Claudia**

6. ¿Cuántas cajas trae un camión? ¿Cuántos camiones manda una poscosecha a un mismo vuelo? Con eso se elige el reparto de la tabla 11.
7. ¿Cuántas PAG se pueden tener abiertas a la vez al final de la cinta? Camión por camión hacen falta hasta 7; siguiendo el plan, hasta 14.
8. ¿El manifiesto que tiene quien arma las PAG es exacto antes de que llegue el primer camión?
9. ¿El lapso en que se llena un vuelo es de 2 a 6 horas o de 6 a 8?
10. ¿Hay registro de cuántas PAG se armaron en cada vuelo real y cuánto llevó cada una? Con eso "sin heurístico" se podría comparar PAG por PAG y no solo por el total del vuelo (5.3).

**Para los advisors**

11. Si alcanza con mostrar camión por camión o quieren ver también el escenario con anticipación completa (seguir el plan del manifiesto, sección 6).
12. Qué medida va en las tablas principales cuando todas las cajas entran: PAG usadas, lugar que queda, o las dos. La tabla A trae las del D3.

---

## 11. Cómo reproducir y archivos

Desde `uld_planner/`:

```
python scripts/trucks.py                                             # camiones de los cuatro vuelos
PYTHONPATH=src python research/batches/run.py trucks --seeds 30      # heurístico base y heurístico con mejora, camión por camión
PYTHONPATH=src python research/batches/run.py trucks --scenarios cap500 cap250 --seeds 10
PYTHONPATH=src python research/batches/run.py manifest --scenarios one --seeds 30    # heurístico con mejora y manifiesto
PYTHONPATH=src python research/batches/run.py manifest --scenarios two --seeds 10
PYTHONPATH=src python research/batches/run.py follow --seeds 30      # seguir el plan del manifiesto
PYTHONPATH=src python research/batches/run.py blocks --seeds 10      # juntar camiones
PYTHONPATH=src python research/batches/run.py final --seeds 30       # comparación de la entrega final (tablas A y B)
PYTHONPATH=src python research/batches/variants.py                   # primera mejora contra mejor mejora
PYTHONPATH=src python research/batches/report.py                     # resultados.md
PYTHONPATH=src python research/batches/tablas_es.py                  # tablas de este archivo
python -m pytest tests/test_rebuild.py tests/test_trucks.py tests/test_follow.py tests/test_batches.py
```

Todo junto son alrededor de cinco horas de cálculo en un solo núcleo; yo lo repartí en dos procesos. Las corridas `trucks`, `manifest` y `blocks` guardan lo hecho en su JSON y saltean lo que ya está, así que se pueden cortar y retomar; con los JSON que quedaron en la carpeta no vuelven a calcular nada salvo que se borren. `final` repite las corridas de un camión por poscosecha (heurístico base, heurístico con mejora y heurístico con mejora y manifiesto) guardando además el volumen y el peso cobrable con las cajas extra; funciona igual y, sola, tardó unos 45 minutos repartida en dos procesos. `follow` y `variants.py` se recalculan enteras cada vez (unos minutos cada una).

| Archivo | Qué es |
|---|---|
| `uld_planner/scripts/trucks.py` | Arma los camiones de cada vuelo |
| `uld_planner/calibration/camiones.csv` y `camiones.md` | Los camiones, con sus cajas por tipo |
| `uld_planner/src/uld_planner/packing/rebuild.py` | Heurístico con mejora. El 30-nov se le agregó la opción `manifest` |
| `uld_planner/src/uld_planner/packing/follow.py` | Seguir el plan del manifiesto |
| `uld_planner/research/batches/run.py`, `variants.py`, `report.py`, `tablas_es.py` | Corridas y tablas |
| `uld_planner/research/batches/resultados.md` y `resultados_*.json` | Resultados. `resultados_final.json` y `comparacion_final.json` son los de la comparación de la entrega final (1-dic) |
| `uld_planner/tests/test_trucks.py`, `test_follow.py`, `test_batches.py` | Tests nuevos. `test_rebuild.py` suma tres tests del manifiesto. El 1-dic `test_batches.py` sumó uno: el lugar que queda con información completa es la corrida R2 del D3 |
| `papers heuristics/RESUMEN_VNS_ALNS.md` | Paso 0 |
| `claude/baches-camiones-resultados.md` | Este archivo |

No se modificó `columns.py`. A `rebuild.py` se le agregó la opción `manifest`; sin ella se comporta como el 29-nov (los 28 tests de ese día siguen pasando). Nada está commiteado.
