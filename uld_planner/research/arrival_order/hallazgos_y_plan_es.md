# Heurístico de la etapa 1 con cajas en orden de llegada: hallazgos y plan

Para el equipo. 19 de noviembre de 2026, segunda versión del mismo día. Estudio exploratorio para el entregable 4. No cambia nada del paquete `uld_planner`: todo lo de este estudio vive en `uld_planner/research/arrival_order/`.

**Marco (Mariano, 19 de noviembre).** Elite no tiene ningún control sobre quien arma las PAG en el aeropuerto: es personal de la aerolínea. La solución principal tiene que funcionar sin ese control. Lo que se podría hacer si lo hubiera va como recomendación académica. Esta versión reordena los hallazgos con ese criterio y agrega una prueba (sección 5.3).

## 1. En pocas líneas

1. **Sin control sobre el armado, el heurístico deja de ser una instrucción y pasa a ser un modelo.** Sirve para dos cosas: prever qué le pasa a un embarque cuando lo arma alguien que no sigue nuestro plan, y medir cuánto se ganaría si lo siguiera. Lo primero alimenta las decisiones que sí son de Elite; lo segundo es la recomendación académica.
2. **Lo que Elite sí decide y más pesa es qué cajas comparten un vuelo.** Con cajas de medidas reales, si el vuelo lleva una sola base de caja, cualquier forma de armar llega a 84%. Con 5 bases el resultado va de 46% a 72% según quién arme, y con 19, de 39% a 70%. Menos bases por vuelo (hoy, eligiendo qué pedidos van juntos; a futuro, estandarizando cajas) es la palanca que no depende de nadie más.
3. **La caída del D3 con cajas desordenadas la causa una regla, no el desorden.** En el modo de llegada de la versión 0, una caja angosta tapa una torre ancha y el ancho de al lado se pierde hasta el techo (27% a 30% del volumen). Nadie arma así, y los vuelos reales lo confirman: cargaron todo, y esa regla no lo logra. Hay que corregirla para que el modelo del armado sea creíble.
4. **Con control se llegaría a 84% a 86% sin importar el orden ni la mezcla** (planificar el piso de cada PAG con el manifiesto y que cada caja vaya a una torre de su base). La diferencia con lo que se logra sin control es el valor del control, y es un resultado académico en sí mismo.
5. **Falta saber cómo arma de verdad el personal.** No hace falta controlarlo, hace falta observarlo: sin eso solo se puede dar un rango. Y siguen faltando las medidas reales de las cajas.

Todo esto son corridas de un prototipo con supuestos (sección 7). Sirve para decidir qué construir, no para citar en el manuscrito todavía.

## 2. Qué decide Elite y qué no

| Decisión | Quién la toma | Fuente |
|---|---|---|
| Qué pedidos y cuántas cajas van en cada vuelo | Elite. Julie asigna prioridades y aerolínea; planifica unas 3,400 cajas full por vuelo y en charter manda 100 a 200 de comodín | Reunión con Elite, 15 de octubre (minuta 11 y transcripción) |
| En qué caja se despacha cada producto | Elite. Unas 200 referencias; el 86% de la producción sale en 15 | Misma reunión |
| En qué orden llegan los camiones al aeropuerto | Nadie lo controla | Advisors, 5 de octubre (minuta 9) |
| Cómo se arma cada PAG | El personal en el aeropuerto. Elite solo pide plástico contra el agua y recomienda las cajas pesadas abajo | Minuta 11; Mariano, 19 de noviembre |
| Dónde va cada PAG en el avión | La aerolínea (peso y balance) | Reunión con Elite, 15 de octubre |

Dos consecuencias para el manuscrito, para decidir con los advisors:

* El D2 y el D3 nombran tres variables controlables (la caja de cada producto, el arreglo dentro del contorno y la posición del contorno en el avión). Con este marco solo la primera es de Elite.
* La Sección 3.4 dice que la herramienta presenta instrucciones de estiba al personal que carga, y el D3 promete la etapa 2 (posiciones en el avión) para el D4. Las dos cosas dependen de un control que no existe. Pueden quedar, pero como cota académica, no como la solución que se entrega.

## 3. Qué se probó

**Formas de armar.** Todas respetan lo mismo que la versión 0: la caja apoya toda su base sobre el piso o sobre una superficie plana, queda dentro del contorno y no pasa los topes de peso. Sin control, las cuatro primeras son hipótesis sobre cómo arma el personal; la última necesita control.

| Regla | Qué hace cuando llega una caja | Cómo leerla |
|---|---|---|
| `v0` | Primera torre cuya base sea al menos tan grande como la caja. El ancho que sobra al lado se pierde | La de hoy en el paquete. Peor que el armado real |
| `split` | Como `v0`, pero el ancho que sobra al lado se sigue usando | Armador que pone la caja en el primer hueco |
| `same` | Solo sobre una torre de su misma base, o al piso | Armador que junta cajas iguales |
| `split_bf` | Primero una superficie de exactamente su base, en cualquier PAG abierta; si no, el mejor hueco | Armador cuidadoso |
| `skyline` | Como `split_bf`, y una caja ancha puede apoyar sobre dos angostas a la misma altura | Variante de `split_bf` |
| `plan` | El piso de cada PAG se decide antes con el manifiesto; la caja va a una torre reservada para su base | Necesita control |

**Dos características del armado que no conocemos.** K es la cantidad de PAG abiertas a la vez (una que se cierra no se reabre). B es un buffer: cajas que esperan en el piso de la bodega antes de subirse.

**Instancias.**

* Los cuatro vuelos de calibración del D3 (C1 a C4) con el catálogo modular: R1 (solo lo que voló) y R2 (lo que voló más cajas extra).
* **HET**, con medidas reales: las cajas de los 35 alias que traen sus medidas en el nombre (32.4% de las cajas de los registros), sorteadas en proporción a lo despachado hasta juntar 105% del volumen de las 22 PAG. Son 6,359 cajas de 22 tipos y 19 bases. La base 70 x 50 cm es el 64.6% del volumen, 62 x 26 el 17.7%, 101 x 32 el 7.3%, 107 x 31 el 4.1%. Sin tope de payload: mide solo geometría.
* **HET con menos bases**: la misma instancia limitada a las 1, 2, 3 o 5 bases que más volumen despachan, con el mismo volumen total. Representa un vuelo al que Elite le asigna menos clases de caja.

**Órdenes de llegada**, todos sintéticos porque no hay registro de llegadas: aleatorio (el del D3), chicas primero con probabilidad 0.7 (sugerencia de los advisors del 22 de octubre), chicas primero, y camiones (30 cargas, cada una dominada por uno o dos tipos de caja).

**Medidas.** Volumen usado sobre el volumen de las 22 PAG (298.4 m3, el denominador del D3) y porcentaje de las cajas reales cargadas. Cada celda es la mediana de 5 o 10 órdenes distintos por vuelo; el rango es entre vuelos. Fueron 5,155 corridas. Las de las secciones 5.1 y 5.2 con todas las PAG abiertas y las de `plan` sin buffer pasaron además por el validador independiente del paquete.

## 4. Por qué la versión 0 pierde con cajas desordenadas

En `packing/columns.py`, `_place_one` recorre las torres de la PAG y pone la caja en la primera donde `_can_put` dice que entra. `_can_put` solo pide que la caja quepa dentro de la base de la caja de arriba. Después `_put` achica la base de la torre a la de la caja nueva. Resultado: llega un cuarto (25 cm de ancho), cae sobre una torre de cajas full (50 cm), y los otros 25 cm quedan vacíos hasta el techo. Como el 78% de las cajas de los registros son más angostas que la full, casi todas las torres anchas se tapan enseguida.

Dónde queda el volumen de las 22 PAG con la versión 0 en orden aleatorio (mediana de 10 órdenes):

| Instancia | Usado | Perdido al lado de una caja más angosta | Perdido detrás de una caja más corta | Libre sobre las torres | Piso libre | Largo sin abrir |
|---|---|---|---|---|---|---|
| C1 (R1) | 62.3% | 30.5% | 0% | 1.9% | 2.6% | 1.0% |
| C2 (R1) | 64.5% | 29.8% | 0% | 0.7% | 1.7% | 1.0% |
| C3 (R1) | 66.4% | 27.4% | 0% | 1.2% | 2.1% | 1.0% |
| C4 (R1) | 64.6% | 29.0% | 0% | 1.3% | 1.9% | 1.0% |
| HET | 59.0% | 5.5% | 19.8% | 2.2% | 2.9% | 2.7% |

Las partes no suman 100% porque la altura libre se mide en el borde exterior de cada torre, que es conservador. Lo que importa es el orden de magnitud: con el catálogo modular casi todo lo perdido es ancho tapado (entre 230 y 370 torres tapadas por vuelo). Con medidas reales lo que domina es el largo: una caja de 62 cm en una fila de 101 cm deja 39 cm muertos detrás.

Cuando las cajas llegan ordenadas de menor a mayor la versión 0 no pierde nada (88% a 93%): cualquier orden por tamaño le sirve. El problema es la mezcla, no la dirección del orden.

## 5. Sin control: cuánto depende el resultado de quién arma

### 5.1 Con el catálogo del D3

Todas las PAG abiertas, sin buffer. La versión 0 ordenada del D3 da: R1 100% cargado en 21, 20, 19 y 19 PAG; R2 91.0% a 93.2% del volumen.

| Orden de llegada | Medida | `v0` | `split` | `same` | `split_bf` | `skyline` |
|---|---|---|---|---|---|---|
| Aleatorio | R1, cajas reales cargadas | 73.0% a 86.0% | 94.5% a 100% | 100% | 100% | 100% |
| Aleatorio | R2, volumen usado | 62.0% a 66.4% | 77.3% a 90.9% | 89.2% a 92.6% | 91.2% a 93.0% | 91.0% a 92.2% |
| Chicas primero con prob. 0.7 | R2, volumen usado | 63.0% a 64.7% | 78.1% a 90.8% | 88.5% a 92.3% | 90.2% a 92.4% | 89.7% a 91.3% |
| Camiones | R2, volumen usado | 68.9% a 72.1% | 81.9% a 91.0% | 89.0% a 92.3% | 91.2% a 92.9% | 90.6% a 91.7% |

Por PAG abiertas a la vez (`split_bf`, R2, aleatorio): 81.6% a 84.7% con una, 90.1% a 92.2% con dos, 91.1% a 92.9% con tres o más.

La única calibración que permiten los datos: los vuelos reales cargaron todas sus cajas. `v0` no lo logra (73% a 86%), así que el personal arma mejor que `v0`. `split` casi llega y las demás llegan. No hay forma de afinar más porque no existe registro de cómo quedó armada cada PAG.

### 5.2 Con medidas reales (HET, 19 bases)

Referencia: versión 0 ordenada 84.6%.

| Orden de llegada | `v0` | `split` | `same` | `split_bf` | `skyline` |
|---|---|---|---|---|---|
| Aleatorio | 59.0% | 59.0% | 67.9% | 75.2% | 76.1% |
| Chicas primero con prob. 0.7 | 50.5% | 50.2% | 69.5% | 73.6% | 73.7% |
| Camiones | 61.5% | 61.4% | 71.1% | 77.5% | 78.1% |

| `split_bf`, aleatorio | K = 1 | K = 2 | K = 3 | K = 4 | K = 6 | K = 8 | K = 12 | K = 22 |
|---|---|---|---|---|---|---|---|---|
| Volumen usado | 51.0% | 61.9% | 66.7% | 69.7% | 72.6% | 73.0% | 74.7% | 75.5% |

Con el catálogo modular casi da igual quién arma. Con medidas reales el resultado se mueve más de 20 puntos según el cuidado del armador y cuántas PAG tenga abiertas. Y aun ordenando, el 84.6% está lejos del 91% a 93% del catálogo modular: cuando lleguen las medidas reales los números del D3 van a bajar, con cualquier regla.

### 5.3 Cuántas bases de caja comparten el vuelo

HET limitada a las bases que más volumen despachan, orden aleatorio, sin buffer. `v0` y `split` dan lo mismo en esta instancia (el ancho que sobra al lado de una caja no le sirve a ninguna otra).

| Quién arma | 1 base (70 x 50) | 2 bases (+ 62 x 26) | 3 bases (+ 101 x 32) | 5 bases (+ 92 x 24 y 107 x 31) | 19 bases |
|---|---|---|---|---|---|
| Primer hueco (`split`), 1 PAG abierta | 84.1% | 68.2% | 53.4% | 46.3% | 38.5% |
| Primer hueco, 2 PAG | 84.1% | 69.9% | 57.5% | 55.5% | 53.0% |
| Primer hueco, 4 PAG | 84.1% | 70.9% | 60.4% | 56.3% | 55.5% |
| Cuidadoso (`split_bf`), 1 PAG | 84.1% | 80.7% | 75.8% | 60.9% | 51.2% |
| Cuidadoso, 2 PAG | 84.2% | 86.6% | 80.7% | 70.5% | 62.5% |
| Cuidadoso, 4 PAG | 84.2% | 86.7% | 81.4% | 72.4% | 70.4% |
| Con control (`plan`), 6 PAG | 84.1% | 85.6% | 85.2% | 85.7% | 83.6% |
| Referencia: versión 0 ordenada | 84.6% | 86.5% | 86.0% | 86.6% | 84.6% |

Lectura:

* Con una sola base, las seis formas de armar sin control dan 84%, lo mismo que con control. El resultado ya no depende de quien arma.
* Cada base que se suma abre la brecha: con 5 bases hay 26 puntos entre el peor y el mejor armador, con 19 hay 32.
* Esta es una decisión de Elite: qué pedidos comparten vuelo (dentro de lo que permitan los horarios de corte y los clientes) y, a más largo plazo, en cuántas bases de caja distintas despacha. La estandarización de cajas que promete el D2 tiene acá su argumento: no hace falta que nadie arme mejor.
* La columna de 19 bases es un sorteo distinto del de HET, por eso sus números difieren un poco de los de la sección 5.2.

## 6. Con control: lo que se podría ganar

Esta sección es la recomendación académica. Nada de esto se puede exigir hoy.

**Planificar primero (`plan`), volumen usado, sin buffer:**

| | K = 2 | K = 3 | K = 4 | K = 6 | K = 8 | K = 22 |
|---|---|---|---|---|---|---|
| HET, aleatorio | 61.1% | 74.9% | 81.0% | 83.6% | 83.7% | 83.7% |
| HET, camiones | 63.8% | 73.5% | 80.3% | 83.9% | 84.1% | 84.2% |
| HET, aleatorio, sin plan (`split_bf`) | 61.9% | 66.7% | 69.7% | 72.6% | 73.0% | 75.5% |
| Catálogo D3 (R2), aleatorio | 82.5% a 89.2% | 89.8% a 92.3% | 90.1% a 92.6% | 90.4% a 92.8% | 90.6% a 93.0% | 90.7% a 93.0% |

Con 6 PAG abiertas el plan llega al nivel de la regla ordenada sin importar el orden de llegada ni la cantidad de bases. Con 2 no ayuda: el plan que usé arma PAG de una sola base, y con 2 abiertas no hay dónde poner las demás.

**El valor del control**, con medidas reales y 19 bases: 83.6% con plan contra 39% a 70% sin control, según quién arme. Con 2 bases: 85.6% contra 68% a 87%. Con una: nada. Dicho de otro modo, con una sola base por vuelo se consigue sin control todo lo que el control daría; con dos ya depende de quién arme.

**Si lo que llega no coincide con el manifiesto** (HET, K = 6, cada tipo multiplicado por un factor al azar, mismo volumen total):

| Error por tipo | 0 | ±10% | ±20% | ±30% |
|---|---|---|---|---|
| `plan` | 83.6% | 83.5% | 83.2% | 81.6% |
| `split_bf` | 72.6% | 70.8% | 70.7% | 70.7% |

**Un lugar para apartar cajas** (HET, `split_bf`, aleatorio):

| | B = 0 | B = 10 | B = 25 | B = 50 | B = 100 | B = 200 |
|---|---|---|---|---|---|---|
| K = 2 | 61.9% | 66.9% | 69.7% | 71.4% | 72.4% | 74.0% |
| K = 4 | 69.7% | 71.6% | 72.0% | 74.7% | 74.7% | 74.5% |

**Tres niveles de control, de menos a más:**

1. Una recomendación más, del mismo tipo que las dos que Elite ya hace: juntar las cajas de la misma base. Es la diferencia entre "primer hueco" y "cuidadoso" de la sección 5.3.
2. Una hoja de armado por PAG con el piso planificado (`plan`).
3. Que Elite o su agente entregue las PAG ya armadas. Existe como figura en la industria: el programa BUP de IATA, en el que el embarcador o el agente arma el ULD y lo entrega completo a la aerolínea, que suele trasladar parte del ahorro de armado a la tarifa (IATA, 2026; Air Cargo News, 2015). Si es viable para Elite en Bogotá no lo sé.

**Validador.** Ninguna PAG de ninguna corrida validada falló un chequeo duro (contorno, solapes, apoyo, peso). El centro de gravedad sí: con medidas reales las formas de armar sin plan dejan en promedio 8 a 10 de las 22 PAG fuera de la tolerancia de 10%; `plan` deja 0.3 y la versión 0 ordenada, 0.

## 7. Lo que este estudio no permite afirmar

* **No sabemos cómo arma el personal.** Las formas de armar de la sección 3 son hipótesis. Lo único que los datos descartan es `v0`.
* **Los órdenes de llegada son inventados.** No hay registro de cómo llegan las cajas. Son pruebas de estrés, no una simulación de la bodega.
* **HET es una muestra parcial.** Sale del 32.4% de las cajas que tienen medidas; del otro 68% no sabemos nada. Los alias sin medidas más despachados (HALF ELITE WHITE, HALF ELITE SMALL, QUARTER ELITE WHITE, FULL ELITE WHITE ROSAS) no están.
* **Juntar pocas bases por vuelo tiene restricciones que no modelé:** horarios de corte por aerolínea, pedidos de un mismo cliente con cajas distintas, guías que no conviene partir.
* **Es un prototipo.** Filas del largo de la primera caja, cajas acostadas con un solo giro, contorno según la interpretación del equipo.
* **`plan` usa como planificador la versión 0 ordenada.** Un plan mejor daría una cota más alta.
* **En R2 el orden de llegada no distingue cajas obligatorias de opcionales.**
* **Sin arándano y sin etapa 2.** Todo es solo flor en las 22 posiciones.

Dos consecuencias para el manuscrito. La Tabla 5.4 del D3 (62% a 66% en orden aleatorio) es correcta para la versión 0, pero mide esa regla, no el efecto del desorden. Y la comparación "heurístico contra armado actual" cambia de sentido: sin control, lo que se compara son decisiones de Elite (qué manda y en qué cajas) evaluadas con un mismo modelo del armado, no una forma de armar contra otra.

## 8. Qué dice la literatura

* **El problema tiene nombre.** Colocar cajas una por una sin conocer las que vienen es empaquetado 3D online; Ali et al. (2022) es la revisión de referencia. Cuando la lista completa se conoce de antemano pero igual hay que colocar en el orden de llegada, Ali et al. (2024) lo llaman semi-online con *full look-ahead*. Es nuestro caso si el manifiesto está antes que la carga.
* **Más contenedores abiertos, mejor llenado.** Zhao et al. (2021) reportan 67.4% de utilización con un contenedor abierto y 77.8% con 25, con la misma política. En empaquetado 1D la restricción se llama espacio acotado: solo K contenedores abiertos y uno cerrado no se reabre (Sgall, 2012). Csirik y Johnson (2001) muestran que con K acotado conviene elegir por mejor calce y no por primer calce. Es lo que da nuestra curva de K y la diferencia entre `split` y `split_bf`.
* **Mirar adelante o apartar cajas.** Ojha et al. (2021) adaptan heurísticos para usar un *look-ahead*: con 5 cajas a la vista, el primer calce pasa de 64.9% a 69.2% y el mejor calce de 62.7% a 66.7% en uno de sus contenedores. Zhang y Shuai (2024) agregan una zona de buffer, inspirada en que los operarios apartan la caja que no calza. Huertas Arango et al. (2024) encuentran que el buffer y el reempaque mejoran la utilización pero alargan el tiempo de armado. En paletizado de distribución el problema de *stack-up* se plantea justo con esos dos parámetros, capacidad de almacenamiento y lugares de armado (Rethmann y Wanke, 2001).
* **Por qué el catálogo modular es fácil.** Con tamaños divisibles (cada uno divide al siguiente) First Fit Decreasing da el óptimo (Coffman et al., 1987), y cuando la mezcla de tamaños discretos admite un empaquetado sin desperdicio hay reglas online cuyo desperdicio esperado crece apenas con el logaritmo de la cantidad de ítems (Csirik et al., 2006). La caja full, la media y el cuarto del D3 son exactamente ese caso.
* **Las filas son estantes.** Los primeros algoritmos online de empaquetado en tira arman estantes y los llenan con Next Fit o First Fit (Baker y Schwarz, 1983); después se clasifican los estantes por clases de tamaño, al estilo Harmonic (Han et al., 2006). Nuestras filas a lo largo de la PAG son eso, y también las "paredes" de George y Robinson que cita el D3. Clasificar filas por largo de caja es la extensión natural para las medidas reales.
* **Llegada aleatoria con pocos tipos de caja.** Abdou y Elmasry (1999) proponen un apilado sin patrón fijo para paletizado débilmente heterogéneo donde las cajas llegan de a una en orden aleatorio. Es el antecedente más cercano a nuestro caso.
* **Carga aérea.** Casi todo lo que encontré es fuera de línea. Heßler et al. (2024) cargan ULD con puntos extremos y una búsqueda aleatorizada sobre ordenamientos, con toda la carga conocida. Brandt y Nickel (2019) documentan que el 42% del volumen llega en las últimas 24 horas. De Gooijer (2026) programa el armado de ULD con carga que llega de a poco y espacio de trabajo limitado, pero decide cuándo y dónde se arma cada ULD, no dónde va cada caja. Lo más cercano es Pietersz (2025), una tesis con Air France KLM que da consejo a intervalos regulares sobre cuándo armar un ULD, qué meterle y dónde va cada ítem, con tiempos de llegada inciertos; solo leí su resumen. Vale la pena leerla entera antes de decir en el manuscrito que hay un hueco.
* **El riesgo conocido de planificar primero.** Un patrón de paletizado calculado de antemano fija una secuencia de cajas, y si la secuencia se rompe el patrón no se puede ejecutar (patente US 8,583,277). Nuestra variante lo esquiva porque reserva torres por base de caja, no una posición por caja: cualquier caja de esa base sirve, en cualquier orden.

## 9. Plan para modificar el código

**Línea principal: sin control sobre el armado.**

*Fase 1. Que el modo llegada sea un modelo creíble del armado* (chica; `packing/columns.py`, `tests/test_columns.py`).

* Corregir la regla que deja el hueco al lado de una caja angosta: en `_Column` y `_put`, el ancho que sobra queda como una torre hermana.
* Perfiles de armador como parámetro: primer hueco, junta cajas iguales, cuidadoso.
* Test: en orden aleatorio se carga el 100% de C1 a C4 (R1), como en los vuelos reales, y el validador no marca nada.

*Fase 2. El armado como supuesto, no como instrucción* (media; `columns.py`, `models.py`, `api.py`, `cli.py`).

* PAG abiertas a la vez y buffer en `PackingRules`, documentados como características del armado que no conocemos.
* El orden de llegada como dato de entrada o como sorteo.
* La respuesta deja de ser un plan de armado: es un rango. PAG necesarias, volumen usado y cajas que quedan afuera, por perfil de armador y sobre varios órdenes.

*Fase 3. Evaluar lo que Elite decide* (media; módulo nuevo, por ejemplo `planning/shipment.py`, y un endpoint).

* Entrada: la lista de cajas candidata para un vuelo. Salida: cuántas entran en el peor perfil razonable, cuántas en el mejor, y cuántas cajas de comodín tiene sentido mandar.
* Comparar formas de repartir los pedidos entre vuelos por base de caja, como en la sección 5.3.
* Criterio de salida: reproducir la tabla de la sección 5.3 desde la API.

*Fase 4. Estandarización de cajas* (grande, depende de las medidas de Elite).

* Con el maestro de cajas: cuántas bases distintas hay, cuánto volumen mueve cada una y qué pasa con el resultado sin control si se reducen.
* Es la recomendación de estandarizar que promete el D2, ahora con una medida: puntos de volumen ganados sin depender de quien arma.

*Fase 5. Observar el armado* (sin código).

* Contar cajas por PAG y mirar cómo quedan en algunos vuelos, o usar las fotos y videos de la carpeta de Daynor y Jaume. Con eso se elige el perfil de armador que mejor describe la realidad y el rango se achica.

**Línea académica: si hubiera control.**

*Fase 6. La cota con control* (grande; módulo nuevo `packing/planned.py`).

* Planificar primero: el prototipo ya llega a 84% a 86%. Falta el caso de 2 a 4 PAG abiertas, que pide PAG mixtas en el plan.
* Reportar el valor del control como resultado: cota con control menos resultado sin control, por cantidad de bases.
* La etapa 2 (posiciones en el avión) va acá por la misma razón, si el equipo decide mantenerla.

**Lo que el D4 ya debe, en cualquier caso:** la brecha contra Gurobi en instancias de 10 a 100 cajas (Sección 3.6), el arándano sobre la regla corregida y el centro de gravedad.

Recomendación: fases 1 a 3 primero. Son las que convierten lo que hay en una solución que no depende de nadie fuera de Elite, y la fase 3 produce el resultado principal del D4. La fase 6 se apoya en el prototipo que ya existe y puede quedar más corta.

## 10. Preguntas para Elite

Ninguna pide control; piden información.

1. ¿Hay fotos, videos o conteos de PAG ya armadas de vuelos de Elite? Es lo que permite describir cómo arma el personal.
2. ¿Cuántas PAG se arman al mismo tiempo para un vuelo y dónde esperan las cajas?
3. ¿Con qué criterio se decide cuántas cajas mandar a un vuelo? ¿Con qué frecuencia sobra espacio o se queda carga afuera?
4. ¿Qué margen hay para elegir qué pedidos comparten vuelo según el tipo de caja? ¿Qué lo limita (cortes, clientes, guías)?
5. ¿Las dos recomendaciones que Elite ya le hace al personal (plástico, cajas pesadas abajo) se cumplen? Sirve para saber si una tercera tendría algún efecto.
6. ¿Alguna aerolínea le ofrece a Elite entregar PAG ya armadas (BUP)?
7. Las medidas de las cajas (pedido ya enviado, sin respuesta).

## 11. Cómo reproducir

Desde `uld_planner/`, con pandas y numpy instalados:

```bash
PYTHONPATH=src:research/arrival_order python research/arrival_order/run.py A C1_R1 C1_R2
PYTHONPATH=src:research/arrival_order python research/arrival_order/run.py K HET
PYTHONPATH=src:research/arrival_order python research/arrival_order/run.py F HET1 HET2 HET3
PYTHONPATH=src:research/arrival_order python research/arrival_order/summarize.py A
PYTHONPATH=src:research/arrival_order python research/arrival_order/summarize.py P
PYTHONPATH=src:research/arrival_order python research/arrival_order/diagnose.py
```

Experimentos: `A` formas de armar por orden de llegada, `K` PAG abiertas, `B` buffer, `P` planificar primero, `N` manifiesto con error, `F` cantidad de bases por vuelo. Instancias: `C1_R1` a `C4_R2`, `HET` y `HET1`, `HET2`, `HET3`, `HET5`, `HET19`. Archivos: `sim.py` (el simulador y las reglas), `run.py`, `summarize.py`, `diagnose.py` y `results/` (un JSON por corrida, solo indicadores agregados). Las semillas son fijas: repetir una corrida da el mismo número.

## 12. Referencias

* Abdou, G., & Elmasry, M. (1999). 3D random stacking of weakly heterogeneous palletization problems. *International Journal of Production Research, 37*(7), 1505–1524. https://doi.org/10.1080/002075499191102
* Air Cargo News FlyingTypers. (2015, June 18). *ULDs get no respect*. https://www.aircargonews.com/0615/150618/ULDs-Get-No-Respect.html
* Ali, S., Ramos, A. G., Carravilla, M. A., & Oliveira, J. F. (2022). On-line three-dimensional packing problems: A review of off-line and on-line solution approaches. *Computers & Industrial Engineering, 168*, Article 108122. https://doi.org/10.1016/j.cie.2022.108122
* Ali, S., Ramos, A. G., Carravilla, M. A., & Oliveira, J. F. (2024). Heuristics for online three-dimensional packing problems and algorithm selection framework for semi-online with full look-ahead. *Applied Soft Computing, 151*, Article 111168. https://doi.org/10.1016/j.asoc.2023.111168
* Baker, B. S., & Schwarz, J. S. (1983). Shelf algorithms for two-dimensional packing problems. *SIAM Journal on Computing, 12*(3). https://doi.org/10.1137/0212033
* Coffman, E. G., Jr., Garey, M. R., & Johnson, D. S. (1987). Bin packing with divisible item sizes. *Journal of Complexity, 3*(4), 406–428. https://doi.org/10.1016/0885-064X(87)90009-4
* Csirik, J., & Johnson, D. S. (2001). Bounded space on-line bin packing: Best is better than first. *Algorithmica, 31*(2), 115–138. https://doi.org/10.1007/s00453-001-0041-7
* Csirik, J., Johnson, D. S., Kenyon, C., Orlin, J. B., Shor, P. W., & Weber, R. R. (2006). On the sum-of-squares algorithm for bin packing. *Journal of the ACM*. https://doi.org/10.1145/1120582.1120583
* de Gooijer, M. R. (2026). *Online ULD build-up scheduling* [Master's thesis, TU Delft]. https://repository.tudelft.nl/record/uuid:5a2d80ef-0544-40fb-82fb-7af73c39224c
* Han, X., Iwama, K., Ye, D., & Zhang, G. (2006). *Strip packing vs. bin packing*. arXiv. https://arxiv.org/abs/cs/0607046
* Heßler, K., Hintsch, T., & Wienkamp, L. (2024). *A fast optimization approach for a complex real-life 3D multiple bin size bin packing problem*. arXiv. https://arxiv.org/abs/2410.01445
* Huertas Arango, J. M., Pantoja-Benavides, G., Valero, S., & Álvarez-Martínez, D. (2024). Approaches for the on-line three-dimensional knapsack problem with buffering and repacking. *Mathematics, 12*(20), Article 3223. https://doi.org/10.3390/math12203223
* International Air Transport Association. (2026). *IATA standards compliance: Bulk Unitization Program (BUP)* (Version 0.2). https://www.iata.org/contentassets/5db7bd93f76a45ae9ce5a47650f2a500/compliance-bup.pdf
* Ojha, A., Agarwal, M., Singhal, A., Sarkar, C., Ghosh, S., & Sinha, R. (2021). *A generalized algorithm and framework for online 3-dimensional bin packing in an automated sorting center*. arXiv. https://arxiv.org/abs/2111.01072
* Pietersz, A. A. A. (2025). *Optimizing warehouse scheduling and packing for air cargo operations with uncertainty in cargo influx* [Master's thesis, TU Delft]. https://repository.tudelft.nl/record/uuid:98f1702e-f0bd-4b80-b034-97b323312c21
* Rethmann, J., & Wanke, E. (2001). Stack-up algorithms for palletizing at delivery industry. *European Journal of Operational Research, 128*(1), 74–97.
* Sgall, J. (2012). *Online bin packing: Old algorithms and new results*. https://iuuk.mff.cuni.cz/~sgall/ps/cie.pdf
* U.S. Patent No. 8,583,277. *Method and automated manipulator system for palletizing packages dependent on a grip position of the packages*. https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8583277
* Zhang, J., & Shuai, T. (2024). Online three-dimensional bin packing: A DRL algorithm with the buffer zone. *Foundations of Computing and Decision Sciences, 49*(1), 63–74. https://doi.org/10.2478/fcds-2024-0005
* Zhao, H., She, Q., Zhu, C., Yang, Y., & Xu, K. (2021). *Online 3D bin packing with constrained deep reinforcement learning*. arXiv. https://arxiv.org/abs/2006.14978

Ya citados por el equipo: Brandt y Nickel (2019); George y Robinson (1980), a través de Paquay (2017).

Detalles por verificar antes de citar en el manuscrito: el año de Sgall (lo tomé de memoria; la fuente es el PDF del autor), el volumen y las páginas de Csirik et al. (2006) y las páginas de Baker y Schwarz (1983). De Ali et al. (2022) solo leí la ficha, no el texto.
