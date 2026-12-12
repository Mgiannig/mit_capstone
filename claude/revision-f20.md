# Revisión del vuelo F20: ¿queda entre los vuelos de la comparación?

Fecha: 9-dic-2026. Lo pidió Mariano ("creo que da números raros"). Lo analizó Claude. Original: `claude/revision-f20.md` en la carpeta del proyecto. Copia: doc `claude/revision-f20.md` del Project.

Resultados preliminares; no son ahorros. **Decidido el 9-dic a la noche (`DECISIONES.md` 75): F20 queda fuera de la comparación**, con la regla de carga mínima de la sección 5 (opción A). Las tablas, las figuras y el informe para los advisors ya están con 19 vuelos; qué se cambió está en la sección 7 y los números vigentes en `claude/resultados-19-vuelos.md`. Este documento conserva el análisis como se hizo, con los 20 vuelos: es el registro de cómo eran los números con F20.

## 0. Resumen

1. **F20 es el vuelo QT-3022 del 30-abr-2026: 4 guías, 2.028 cajas y 18.332 kg de CHW, el 28,3% del objetivo del avión.** El vuelo candidato que le sigue (F19) está en 55,2%. Entre los dos no hay ninguno.
2. **Los números raros no son de los heurísticos: son del vuelo.** Las medidas de la comparación (cajas extra, volumen usado, ganancia, pallets de arándano) miden cuánto más entra en las 22 posiciones. En un vuelo que usó la cuarta parte, casi todo lo que miden es el lugar que el vuelo dejó vacío, llenado con cajas que no existieron.
3. **Los registros muestran algo más: sus cuatro guías figuran con dos horas de salida separadas por 19,8 horas**, y una de las dos es, al minuto, la de las diez guías de otro vuelo (L72818, que es F09). Los archivos no dicen qué registra esa columna, así que no se puede afirmar que sean dos aviones.
4. **Sacarlo baja los números de nivel y no cambia la comparación entre los dos heurísticos.** La ganancia media del heurístico base pasa de 14,6 a 12,6 puntos; las cajas extra, de 816 a 661; los pallets de arándano, de "5 a 44" a "5 a 39". La diferencia entre los dos heurísticos queda igual (0,95 y 0,99 puntos) y los 151 órdenes en que el heurístico con mejora usa menos PAG son los mismos.
5. **Opinión de Claude: conviene sacarlo de los resúmenes, con una regla escrita y a la vista**, no borrarlo sin decirlo. La regla es de carga mínima (sección 5). Es una decisión posterior a ver los resultados y el manuscrito lo tiene que decir. **Mariano decidió sacarlo así el 9-dic.**
6. **Lo que no se sabe** está en la sección 6: qué registra la hora de salida, qué avión fue y si la carga del sponsor era la única del vuelo.
7. **No se sacó ningún otro vuelo.** Mariano lo preguntó y Claude revisó los otros 19: ninguno tiene un motivo en los datos de entrada (sección 5.1).

## 1. Qué tiene de distinto F20

Tabla generada por `uld_planner/research/batches/review_f20.py` desde los registros del sponsor y la tabla de vuelos de la calibración.

**Tabla R1.** Los 20 vuelos candidatos según los registros.

| Vuelo | Fecha | Código | Carga sobre el objetivo del avión (CHW) | Guías | Cajas | Cajas H sobre el total | Horas de salida distintas registradas | Horas entre la primera y la última | Guías facturadas por peso bruto |
|---|---|---|---|---|---|---|---|---|---|
| F01 | 2026-01-30 | QT-4012 | 92,8% | 8 | 6.012 | 73% | 1 (01-02 11:27) | 0,0 | 0 |
| F02 | 2026-04-26 | M2-0252 | 92,0% | 6 | 7.575 | 32% | 1 (27-04 22:28) | 0,0 | 0 |
| F03 | 2026-04-11 | M2-0252 | 91,8% | 7 | 6.076 | 40% | 1 (13-04 21:15) | 0,0 | 0 |
| F04 | 2026-04-17 | M2-0252 | 88,2% | 7 | 6.412 | 34% | 1 (17-04 18:33) | 0,0 | 0 |
| F05 | 2026-04-24 | 21 7796 | 87,6% | 7 | 6.655 | 19% | 1 (25-04 09:31) | 0,0 | 0 |
| F06 | 2026-04-30 | W8-0252 | 87,1% | 7 | 5.434 | 45% | 1 (01-05 18:38) | 0,0 | 0 |
| F07 | 2026-03-31 | 21-7796 | 86,4% | 6 | 6.826 | 41% | 1 (01-04 00:00) | 0,0 | 0 |
| F08 | 2026-04-29 | W8-0244 | 85,9% | 11 | 5.849 | 35% | 2 (30-04 06:29; 30-04 22:46) | 16,3 | 0 |
| F09 | 2026-04-30 | L72818 | 85,3% | 10 | 6.053 | 39% | 1 (30-04 18:27) | 0,0 | 0 |
| F10 | 2026-01-28 | CSB7731 | 84,5% | 7 | 5.313 | 57% | 1 (30-01 02:50) | 0,0 | 0 |
| F11 | 2026-04-21 | 21 7792 | 81,8% | 6 | 6.629 | 30% | 1 (21-04 20:34) | 0,0 | 0 |
| F12 | 2026-04-27 | 21-7789 | 81,3% | 6 | 6.471 | 42% | 1 (28-04 19:15) | 0,0 | 0 |
| F13 | 2026-01-26 | CSB7731 | 81,0% | 6 | 5.380 | 29% | 1 (28-01 05:09) | 0,0 | 0 |
| F14 | 2026-04-24 | M2-0252 | 75,9% | 5 | 4.386 | 30% | 1 (25-04 09:31) | 0,0 | 1 |
| F15 | 2026-04-26 | 217755 | 71,6% | 7 | 5.482 | 27% | 1 (27-04 18:19) | 0,0 | 0 |
| F16 | 2026-04-19 | M2-0252 | 70,1% | 9 | 4.370 | 19% | 1 (19-04 19:11) | 0,0 | 1 |
| F17 | 2026-04-14 | QT4102 | 68,4% | 5 | 5.213 | 54% | 1 (14-04 18:10) | 0,0 | 0 |
| F18 | 2026-02-02 | QT4222 | 62,6% | 4 | 4.676 | 51% | 1 (03-02 23:25) | 0,0 | 0 |
| F19 | 2026-03-28 | M7-4716 | 55,2% | 4 | 4.424 | 47% | 3 (28-03 18:18; 28-03 18:20; 28-03 18:21) | 0,1 | 0 |
| F20 | 2026-04-30 | QT-3022 | 28,3% | 4 | 2.028 | 87% | 2 (30-04 18:27; 01-05 14:14) | 19,8 | 2 |

- F20 es QT-3022 del 2026-04-30: 4 guías, 2.028 cajas, 28,3% del objetivo del avión (18.332 de 64.707 kg). El vuelo candidato que le sigue (F19) está en 55,2%.
- 2 de sus 4 guías se facturan por peso bruto (bruto mayor que volumétrico): CHW 18.332 kg, volumétrico 17.571 kg, bruto 16.867 kg. Vuelos candidatos con alguna guía facturada por peso bruto: F14, F16, F20.
- De los 35 vuelos de la lista, los que están por debajo del 50% del objetivo del avión: QT-3022 del 2026-04-30 (28,3%, estado en `vuelos.csv`: candidate); QT3018 1PARTE MEDIO del 2026-01-27 (38,7%, estado en `vuelos.csv`: excluded: combined code or split load).

Además, de `tablas_final_20_es.md` (tabla N1):

- **Tiene 4 camiones**, que dan 18 órdenes de llegada distintos entre los 30 sorteados. Solo F17 tiene menos (2 camiones y 2 órdenes); los otros 18 vuelos tienen entre 10 y 22 camiones.
- **Está fuera del criterio 1 de la calibración**: `k_weight` 1,160 (el rango es 0,90 a 1,10): para igualar el peso del vuelo hay que subir 16% el peso de las cajas del catálogo supuesto. Es uno de los seis vuelos que ya van marcados (`DECISIONES.md` 47).
- **Las reglas de exclusión del D3 no lo alcanzan**: son tres (CHW por encima del objetivo del 767, destino distinto de Miami, y código combinado o carga partida, esta última marcada a mano en `scripts/calibration.py`, `SPLIT_FLIGHTS`). No hay regla de carga mínima.

## 2. Por qué da números raros

La comparación le ofrece a cada heurístico, después del último camión, cajas extra con la misma mezcla del vuelo hasta que no entra ninguna más. En los vuelos casi llenos eso mide lo que el armado aprovecha mejor. En F20 mide otra cosa:

- **Cajas extra.** El vuelo usa 6 PAG de las 22. Las otras 16 se llenan con cajas inventadas: 3.760 de media, 2,62 veces las 1.435 cajas que volaron en las 22 posiciones. En los otros 19 vuelos las cajas extra son entre 4% y 64% de lo que voló (mediana 11%). F20 solo aporta el 23% de las cajas extra de los 20 vuelos.
- **Volumen usado (93,0% y 93,2%).** Es el más alto de los 20 con el heurístico base porque casi tres cuartos de lo que se carga son cajas extra de una mezcla muy pareja (87% de cajas H). En `claude/comparacion-optimo.md` (tabla R4), por camiones, el heurístico base alcanza el 99,7% del techo de ese vuelo y el heurístico con mejora y manifiesto el 100,0%: los dos llenan el avión casi tan bien como se puede, pero con una carga que no existió.
- **Ganancia (52,3 y 52,4 puntos).** Es la más alta de los 20 y la siguiente es 31,7 (F19). Mide el lugar vacío del vuelo, no el armado. Esto ya estaba dicho para los siete vuelos más vacíos (`DECISIONES.md` 58); F20 es el extremo.
- **PAG usadas.** Los dos heurísticos usan 6 PAG en los 30 órdenes: F20 no dice nada sobre la diferencia entre ellos. Es también el vuelo donde el heurístico con mejora y manifiesto suma menos ganancia sobre el base (0,17 puntos; en los otros 19, de 0,59 a 1,66).
- **Arándanos.** Los 44 pallets con información completa son el tope del modelo (44 pallets), no una medición: F20 es el único de los 20 vuelos en que frena el tope y no el espacio. Por camiones entran 32 en todos los casos; en los otros 19, de 2 a 18.

## 3. Qué dicen los registros sobre la salida

**Tabla R2.** Vuelos candidatos cuyas guías figuran con más de una hora de salida.

La columna es `Date_Departure` de `awb_detail.xlsx`. Los archivos no dicen si es la salida real del avión o el momento en que se registró el despacho.

| Vuelo | Código | Hora de salida registrada | Guías | CHW (kg) | Sobre el objetivo del avión | Otras guías de la lista con esa misma hora |
|---|---|---|---|---|---|---|
| F08 | W8-0244 | 30-04 06:29 | 3 | 5.436 | 8,4% | ninguna |
| F08 | W8-0244 | 30-04 22:46 | 8 | 50.137 | 77,5% | ninguna |
| F19 | M7-4716 | 28-03 18:18 | 1 | 13.282 | 20,5% | ninguna |
| F19 | M7-4716 | 28-03 18:20 | 2 | 19.305 | 29,8% | ninguna |
| F19 | M7-4716 | 28-03 18:21 | 1 | 3.100 | 4,8% | ninguna |
| F20 | QT-3022 | 30-04 18:27 | 2 | 7.235 | 11,2% | 10 de L72818 |
| F20 | QT-3022 | 01-05 14:14 | 2 | 11.097 | 17,1% | ninguna |

- Vuelos candidatos con más de 3 horas entre la primera y la última salida registrada: F08, F20.

Lo que se ve y lo que no:

- **F20:** dos guías (7.235 kg, las dos facturadas por peso bruto) figuran saliendo el 30-abr a las 18:27 y las otras dos (11.097 kg) el 1-may a las 14:14. La hora de las dos primeras es la misma, al minuto, que la de las diez guías de L72818 (F09 y C3), que son de otra aerolínea (prefijo 985; las de QT-3022 son 729).
- **F08** tiene lo mismo en menor medida: tres guías chicas (5.436 kg, 8,4% del objetivo del avión) figuran 16,3 horas antes que las otras ocho. Sus resultados no tienen nada raro (volumen real 79,1%).
- **F19** figura con tres horas, pero separadas por tres minutos.
- **No se puede concluir que F20 sean dos aviones.** Una misma hora en guías de dos aerolíneas distintas hace pensar que la columna registra el momento en que se cargó el despacho en el sistema y no la salida del avión, pero eso es una conjetura de Claude. Lo que sí se puede decir: lo que la lista de vuelos agrupa como QT-3022 suma, como mucho, el 28,3% del objetivo de un avión.

## 4. Qué cambia si F20 queda fuera

**Tabla R3.** Los números principales con los 20 vuelos y sin F20. No se volvió a correr nada: son los resultados guardados.

| Medida | Los 20 vuelos | Sin F20 (19 vuelos) |
|---|---|---|
| Volumen que usó el vuelo real: mínimo a máximo | 25,0% a 85,5% | 50,8% a 85,5% |
| Volumen que usó el vuelo real: media de los vuelos | 71,7% | 74,1% |
| Volumen usado con el heurístico base, por camiones: mínimo a máximo | 89,2% a 93,0% | 89,2% a 92,5% |
| Ganancia con el heurístico base, puntos: media de los vuelos (mínimo a máximo) | 14,6 (3,7 a 52,3) | 12,6 (3,7 a 31,7) |
| Ganancia con el heurístico base, puntos: mediana de los vuelos | 10,2 | 9,3 |
| Cajas extra con el heurístico base: media de los vuelos | 816 | 661 |
| Cajas extra con el heurístico base: mediana de los vuelos | 461 | 441 |
| Cajas extra con el heurístico base sobre las cajas que volaron: media, mediana y máximo | 30% ; 12% ; 262% | 18% ; 11% ; 64% |
| Volumen usado con el heurístico con mejora y manifiesto, por camiones: mínimo a máximo | 90,5% a 93,4% | 90,5% a 93,4% |
| Ganancia con el heurístico con mejora y manifiesto, puntos: media de los vuelos (mínimo a máximo) | 15,5 (4,3 a 52,4) | 13,6 (4,3 a 32,3) |
| Ganancia con el heurístico con mejora y manifiesto, puntos: mediana de los vuelos | 11,4 | 10,5 |
| Cajas extra con el heurístico con mejora y manifiesto: media de los vuelos | 899 | 747 |
| Cajas extra con el heurístico con mejora y manifiesto: mediana de los vuelos | 552 | 540 |
| Cajas extra con el heurístico con mejora y manifiesto sobre las cajas que volaron: media, mediana y máximo | 32% ; 14% ; 263% | 20% ; 13% ; 67% |
| Diferencia de ganancia entre los dos heurísticos, puntos: media de los vuelos (mínimo a máximo) | 0,95 (0,17 a 1,66) | 0,99 (0,59 a 1,66) |
| Órdenes de llegada en que el heurístico con mejora usa menos PAG | 151 de 600 | 151 de 570 |
| Órdenes en que usa más PAG | 0 de 600 | 0 de 570 |
| Vuelos con algún orden en que usa menos PAG | 10 de 20 | 10 de 19 |
| Órdenes en que deja entrar más cajas extra | 600 de 600 | 570 de 570 |
| Vuelos fuera del criterio 1 de la calibración | 6 de 20 | 5 de 19 |
| Vuelos que cumplen el criterio 4 (heurístico base, información completa) | 13 de 20 | 13 de 19 |
| Cajas extra, heurístico base, un camión por poscosecha: media de los vuelos | 815,9 | 660,9 |
| Cajas extra, heurístico con mejora sin manifiesto, un camión por poscosecha: media de los vuelos | 882,2 | 729,9 |
| Pallets de arándano con información completa, heurístico base: mínimo a máximo (mediana) | 5 a 44 (13,5) | 5 a 39 (12,0) |
| Pallets de arándano con información completa, heurístico con mejora: mínimo a máximo (mediana) | 5 a 44 (14,5) | 5 a 40 (13,0) |
| Vuelos en que entran 8 pallets de arándano o más (heurístico con mejora) | 18 de 20 | 17 de 19 |
| Vuelos en que lo que frena a los pallets de arándano es el tope de 44 y no el espacio | 1 de 20 | 0 de 19 |
| Pallets de arándano que entran en todos los casos, por camiones (heurístico base) | 2 a 32 | 2 a 18 |
| Casos en que entran N pallets o más, por camiones (heurístico base) | 20% a 92% | 37% a 92% |

- En F20 el heurístico base suma 3.760 cajas extra de media por orden: 2,62 veces las 1.435 cajas que volaron en las 22 posiciones, y 23,0% de las cajas extra de los 20 vuelos.
- En F20 los dos heurísticos usan las mismas PAG en los 30 órdenes sorteados (18 distintos, con 4 camiones): 6 en 30 con el base y 6 en 30 con el de mejora.

Lectura:

- **El número principal del manuscrito casi no se mueve.** El volumen usado en las 22 posiciones va de 89,2% a 92,5% con el heurístico base (antes, hasta 93,0%) y sigue de 90,5% a 93,4% con el de mejora.
- **Bajan los números de nivel**: ganancia media, cajas extra medias y el máximo de arándanos. Las medianas se mueven menos que las medias.
- **La comparación entre heurísticos queda igual o apenas mejor**: 151 órdenes con menos PAG sobre 570 en vez de 600, ningún orden con más, y la diferencia de ganancia mínima sube de 0,17 a 0,59 puntos.
- **El rango del vuelo real** pasa de "25,0% a 85,5%" a "50,8% a 85,5%".
- **Quedan cinco vuelos fuera del criterio 1** en vez de seis, y el criterio 4 se cumple en 13 de 19.

### 4.1 Cuánto mueve cada vuelo las medias

**Tabla R4.** Cada fila dice cómo quedan las medias del heurístico base, por camiones, si se saca solo ese vuelo de los 20.

Cada fila dice cómo quedan las medias si se saca solo ese vuelo de los 20.

| Vuelo | Carga sobre el objetivo del avión | Volumen que usó el vuelo real | Camiones | Dentro del criterio 1 | Ganancia (puntos) | Cajas extra sobre lo que voló | Ganancia media de los otros 19 | Cajas extra medias de los otros 19 |
|---|---|---|---|---|---|---|---|---|
| F01 | 92,8% | 85,5% | 13 | sí | 3,7 | 4% | 15,2 | 851 |
| F02 | 92,0% | 84,8% | 17 | sí | 5,9 | 6% | 15,1 | 843 |
| F03 | 91,8% | 84,6% | 12 | sí | 4,4 | 4% | 15,1 | 850 |
| F04 | 88,2% | 81,2% | 15 | sí | 6,7 | 6% | 15,0 | 844 |
| F05 | 87,6% | 80,7% | 21 | no | 6,7 | 6% | 15,0 | 845 |
| F06 | 87,1% | 80,2% | 12 | sí | 8,0 | 8% | 14,9 | 842 |
| F07 | 86,4% | 79,5% | 17 | sí | 8,3 | 9% | 14,9 | 836 |
| F08 | 85,9% | 79,1% | 18 | sí | 8,5 | 8% | 14,9 | 841 |
| F09 | 85,3% | 78,6% | 13 | sí | 9,3 | 10% | 14,9 | 837 |
| F10 | 84,5% | 77,8% | 17 | sí | 8,8 | 11% | 14,9 | 838 |
| F11 | 81,8% | 75,3% | 11 | sí | 12,0 | 13% | 14,7 | 826 |
| F12 | 81,3% | 74,9% | 12 | sí | 11,2 | 14% | 14,8 | 825 |
| F13 | 81,0% | 74,6% | 21 | sí | 11,8 | 13% | 14,7 | 833 |
| F14 | 75,9% | 69,8% | 19 | sí | 15,4 | 22% | 14,6 | 822 |
| F15 | 71,6% | 66,0% | 22 | no | 19,4 | 28% | 14,3 | 803 |
| F16 | 70,1% | 64,5% | 13 | no | 19,8 | 32% | 14,3 | 806 |
| F17 | 68,4% | 63,0% | 2 | no | 21,8 | 37% | 14,2 | 787 |
| F18 | 62,6% | 57,7% | 15 | no | 26,4 | 48% | 14,0 | 775 |
| F19 | 55,2% | 50,8% | 10 | sí | 31,7 | 64% | 13,7 | 753 |
| F20 | 28,3% | 25,0% | 4 | no | 52,3 | 262% | 12,6 | 661 |

- Con los 20 vuelos: ganancia media 14,6 puntos y 816 cajas extra de media.

F20 mueve las medias el doble que el vuelo que le sigue (F19), y es el único con un corte claro en la carga: de 28,3% salta a 55,2%.

## 5. Opciones y opinión

| Opción | Qué se hace | A favor | En contra |
|---|---|---|---|
| A. Regla de carga mínima | Se agrega a las reglas del D3: entra un vuelo si su carga registrada es al menos el 50% del objetivo del avión. Quedan 19 vuelos en tablas, figuras y resúmenes. F20 se nombra en el método con sus números | La regla mira un dato de entrada (la carga), no un resultado. Aplicada a los 35 vuelos deja fuera a dos: F20 y el vuelo que el D3 ya había sacado a mano por carga partida (38,7%). Cualquier umbral entre 29% y 55% da los mismos 19. Baja los números, así que nadie puede leerla como una elección a favor | Se decide después de ver los resultados y hay que decirlo. El umbral es arbitrario dentro de esa franja. Cambia "20 vuelos" en todos los documentos |
| B. Se queda, con resúmenes robustos | Siguen los 20. Los resúmenes pasan a mediana, y la media sin F20 va entre paréntesis | No cambia el conjunto acordado | Los rangos siguen mostrando 52,3 puntos y 44 pallets, y el gráfico sigue con una fila que se sale de la escala |
| C. Como está | Los 20, con F20 marcado fuera del criterio 1 | No hay que tocar nada | Casi una cuarta parte de las cajas extra y el máximo de cada rango salen de un vuelo que no se parece a los demás |

**Opinión de Claude: la A.** El motivo no es que el número sea incómodo, sino que la comparación supone que la carga del sponsor es la que llena las 22 posiciones, y con el 28% eso no se sostiene. Dos condiciones para que sea defendible: que la regla quede escrita en el método y se aplique a todos los vuelos, y que el manuscrito diga que se agregó después de la primera corrida, con los números de F20 a la vista (esta tabla R3 alcanza). Es el mismo cuidado de las decisiones 47 y 58: no cambiar un criterio después de ver los datos sin decirlo.

Dos cosas que la regla no arregla y conviene tener presentes:

- **La ganancia sigue midiendo, sobre todo, el lugar vacío.** Sin F20 el máximo pasa a ser F19 (31,7 puntos, con el vuelo al 55,2%). Por eso el número principal del manuscrito es el volumen usado (`DECISIONES.md` 49).
- **F08** queda como está. Si la hora de salida fuera la del avión, su carga real sería 77,5% y no 85,9%; no hay cómo saberlo con los archivos.

**Decisión de Mariano (9-dic, `DECISIONES.md` 75): la opción A.**

### 5.1 Los otros 19 vuelos

Mariano preguntó si convenía sacar algún vuelo más. Claude revisó los otros 19 con lo que hay en los archivos (carga, guías sin peso, hora de salida registrada, cantidad de camiones y criterio 1) y opinó que no:

- **F19 (55,2% de carga).** Sin F20 es el extremo (31,7 puntos de ganancia y cajas extra por el 64% de lo que voló), pero no tiene nada raro en los datos: está dentro del criterio 1 y sus tres horas de salida están separadas por tres minutos. Sacarlo sería sacarlo por el resultado.
- **F08.** Tres de sus once guías (5.436 kg, 8,4% del objetivo del avión) figuran 16,3 horas antes que las otras. Sus resultados son normales, y la columna no parece ser la salida del avión: F05 y F14 son vuelos distintos y figuran con la misma hora, al minuto (tabla R1). Por eso la regla es de carga y no de hora de salida.
- **F17.** Tiene 2 camiones, uno con 3.690 cajas y otro con 1: por camiones es casi información completa, y sus 30 órdenes son 2 distintos. No mueve las medias; está dicho en la tabla N1.
- **Los otros cinco fuera del criterio 1 (F05, F15, F16, F17 y F18).** Ya van marcados y con el resumen aparte de los 14 que lo cumplen (`DECISIONES.md` 47).
- Ninguno de los 20 candidatos tiene guías sin peso (`calibration/vuelos.csv`).

## 6. Lo que no se sabe

- **Qué registra `Date_Departure`**: la salida del avión o el momento del registro. No está en ningún archivo, y el 6-dic Mariano indicó que no se va a obtener más información de Claudia (`DECISIONES.md` 63).
- **Qué avión operó QT-3022** y si la carga del sponsor era toda la del vuelo. Los archivos no traen el tipo de avión por vuelo.
- **Cuántas PAG usó el vuelo real.** Los datos traen solo el total del vuelo (`PENDIENTES.md`, sección 3, punto 3c).
- **Por qué el D3 marcó a mano dos agrupaciones como carga partida y no esta.** Las dos marcadas lo dicen en el nombre ("QT3018 1PARTE MEDIO" y "QT3020 Y QT3018"); QT-3022 no.

## 7. Qué se cambió al sacarlo (9 y 10-dic)

No se volvió a correr ningún heurístico: las corridas guardadas son las mismas y los reportes las resumen de otra manera.

- **La regla.** `uld_planner/research/batches/flight_set.py` (`MIN_SHARE = 0.50`). La calibración del D3 (`scripts/calibration.py`, `calibration/vuelos.csv`) no cambia: F20 sigue siendo un candidato del D3 y la regla es de la entrega final.
- **Los reportes.** Cada uno separa los 19 vuelos de la comparación (`flights`) de F20 (`left_out`), resume los 19 y muestra a F20 en una tabla aparte: `final20_report.py` (tabla N7), `final20_figure.py`, `calibration20.py` (K3), `extend20_report.py` (G), `real_flights_20_report.py` (W2), `real_flights_trucks_together_20_report.py`, `real_flights_choices_report.py` (Z3) y, en `research/gap/`, `gap_flights.py` y `gap_real_report.py`. Los archivos conservan `_20` en el nombre.
- **Los tests.** `tests/test_flight_set.py` (nuevo), `tests/test_final20.py` y `tests/test_gap_real.py`. Las 132 pruebas pasan en la carpeta el 10-dic.
- **Los documentos.** Nuevo: `claude/resultados-19-vuelos.md`, con las tablas vigentes. Actualizados: `claude/ampliacion-20-vuelos.md`, `claude/comparacion-optimo.md` (el techo por vuelo) y el informe para los advisors (texto y los dos gráficos). Con un aviso arriba y el texto sin reescribir: `claude/comparacion-20-vuelos.md` y `claude/arandanos-vuelos-reales.md`. Sin tocar: `claude/auditoria-heuristicos.md`, que cita en tres lugares números de los 600 órdenes (151, 479 y 265 de 600; hoy son 151, 452 y 238 de 570).
- **Las decisiones.** `DECISIONES.md` 75, que cambia en parte la 47 (se muestran 19 vuelos y no 20).

Los códigos F01 a F19 no cambian.

## 8. Cómo reproducir

```
cd uld_planner
PYTHONPATH=src python research/batches/review_f20.py     # escribe research/batches/revision_f20.md
```

Lee `data/flight_list.xlsx`, `data/awb_detail.xlsx`, `calibration/vuelos.csv`, `research/batches/resumen_final_20.json`, `resumen_extra_20.json`, `research/blueberries/resumen_20.json` y `resumen_camiones_juntos_20.json`. No modifica ningún resultado ni toca `columns.py`, `rebuild.py` ni `exact/mip_packing.py`.
