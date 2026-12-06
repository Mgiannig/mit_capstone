# VNS y ALNS: qué dicen los papers y qué tomamos

Escrito el 30-nov-2026 por Claude, a pedido de Mariano (paso 0 del plan del 30-nov).
Original: `papers heuristics/RESUMEN_VNS_ALNS.md`. Copia: doc `claude/papers-vns-alns-resumen.md` del Project.

Los advisors los nombraron el 23-nov (`meetings/23-11-2026.txt`): Chris mencionó Variable Neighborhood Search (VNS) y Adaptive Large Neighborhood Search (ALNS) como fuentes de ideas, y Mauricio pidió revisarlos sin profundizar tanto que retrase el trabajo.

**Nombres (6-dic-2026).** "Heurístico base" es el heurístico del D3 y "heurístico con mejora" es el que le suma la fase de mejora (destruir y reconstruir). Hasta el 6-dic se llamaban "versión 0" y "versión 2" (`DECISIONES.md` 52); el código y los nombres de archivos conservan `v0` y `v2`.

## 0. Qué pude leer y cómo

**Aviso sobre el método de lectura.** Estos textos no están en la carpeta. Los leí con la herramienta de lectura web, que abre el PDF y me devuelve un informe técnico según las preguntas que le hago (algoritmos, fórmulas, secciones). No es lo mismo que tener el PDF abierto: antes de citar un detalle en el manuscrito conviene que alguien del equipo lo confirme contra el original. Los links están abajo para bajarlos a esta carpeta; yo no puedo descargarlos desde acá.

| Fuente | Qué leí | Dónde está |
|---|---|---|
| Pisinger y Røpke (2010), "Large neighborhood search", capítulo del Handbook of Metaheuristics | Texto completo (preprint abierto) | https://backend.orbit.dtu.dk/ws/portalfiles/portal/5293785/Pisinger.pdf |
| Ropke y Pisinger (2006), el paper original de ALNS | Texto completo (PDF de la revista). La herramienta avisó que algunas letras griegas y números salieron ilegibles | https://pubsonline.informs.org/stoken/default+domain/EC-trans/pdf/10.1287/trsc.1050.0135 |
| Brimberg, Salhi, Todosijević y Urošević (2023), revisión de VNS | Texto completo (repositorio de la Universidad de Kent) | https://kar.kent.ac.uk/id/document/3371718 |
| Mladenović y Hansen (1997), el paper original de VNS | **Solo el resumen.** El texto es de pago. Su esquema básico lo tomo de la revisión de 2023, que lo describe | https://doi.org/10.1016/S0305-0548(97)00031-2 |
| Schrimpf, Schneider, Stamm-Wilbrandt y Dueck (2000), "ruin and recreate" | **Solo el resumen.** El texto es de pago | https://doi.org/10.1006/jcph.1999.6413 |
| Hansen, Mladenović, Todosijević y Hanafi (2017), "VNS: basics and variants" | **No lo pude leer** (de pago; el preprint de GERAD no abrió) | https://doi.org/10.1007/s13675-016-0075-x |

No encontré el paper de Mauricio Gamez con el operador de desarme y reconstrucción (ya lo había buscado el 29-nov). Sigue pendiente pedírselo.

## 1. Large neighborhood search (LNS) y ALNS

### Qué es LNS (Pisinger y Røpke, 2010)

- Se parte de una solución y se la mejora repitiendo dos pasos: un método de **destrucción** saca una parte de la solución y un método de **reparación** la vuelve a completar. Se guarda la mejor solución encontrada.
- Una función de **aceptación** decide si la solución nueva reemplaza a la actual. La regla más simple acepta solo mejoras; es la que usó la propuesta original de LNS (Shaw). Otra opción es aceptar empeoramientos con una probabilidad que baja con el tiempo, como en recocido simulado.
- El **grado de destrucción** es, según el capítulo, la decisión de diseño más importante. Si se destruye muy poco, se pierde la ventaja de mirar lejos. Si se destruye casi todo, el método se convierte en volver a resolver desde cero.
- La **reparación** suele ser una heurística golosa del problema. El capítulo destaca como ventaja práctica que una heurística constructiva que ya existe se puede usar como método de reparación.
- El capítulo observa que las heurísticas que resuelven los subproblemas de a uno pueden dejar mal resuelto el último. Pone como ejemplo de problema con esa estructura el bin packing, donde los bins se llenan de a uno o todos a la vez. No trae resultados de empaque: las aplicaciones que revisa son ruteo y scheduling.
- El marco es muy parecido al principio de "ruin and recreate" de Schrimpf y otros (2000), según el mismo capítulo.

### Qué agrega ALNS (Ropke y Pisinger, 2006; Pisinger y Røpke, 2010)

- En vez de un solo método de destrucción y uno de reparación, hay **varios de cada uno**. En cada iteración se elige uno de cada grupo por ruleta, con probabilidad proporcional a un **peso**.
- Los pesos se ajustan con el desempeño: cada método suma puntos cuando lo que produjo fue una nueva mejor solución, una mejora de la actual o una solución aceptada. En el paper de 2006 el ajuste se hace por tramos de 100 iteraciones.
- En el paper de 2006 los métodos de destrucción son tres (por parecido entre pedidos, al azar y los peores) y los de reparación son golosos (inserción más barata y variantes con "arrepentimiento"). La aceptación es de recocido simulado y cada corrida usa 25.000 iteraciones.
- **Resultado que nos importa.** En las instancias de ajuste, ALNS igualó a la mejor combinación fija de un método de destrucción con uno de reparación, sin superarla. En las instancias de prueba, más grandes y variadas, sí fue mejor que la combinación fija con la que lo compararon. Los autores lo presentan como robustez: no hace falta saber de antemano qué método conviene en cada instancia.
- El capítulo de 2010 aclara que en algunos problemas alcanza con elegir entre los métodos sin la capa adaptativa.

## 2. Variable neighborhood search (VNS)

Fuentes: resumen de Mladenović y Hansen (1997) y revisión de Brimberg y otros (2023).

- **Idea.** Cambiar de vecindario de forma sistemática dentro de una búsqueda local. El resumen de 1997 dice que eso da una metaheurística simple y efectiva, y que el esquema se puede armar con cualquier búsqueda local como subrutina.
- **En qué se apoya** (revisión de 2023): un óptimo local para un vecindario no tiene por qué serlo para otro; un óptimo global es óptimo local para todos los vecindarios; y en muchos problemas los óptimos locales quedan cerca unos de otros.
- **Esquema básico** (tres pasos por iteración): sacudida (tomar al azar una solución del vecindario k de la actual), búsqueda local desde ahí, y cambio de vecindario. Si la solución nueva es mejor, pasa a ser la actual y se vuelve al primer vecindario; si no, se pasa al vecindario siguiente.
- **Variable neighborhood descent (VND).** Es la versión determinista: no hay sacudida. Se recorren los vecindarios en orden, normalmente del más chico al más grande. En la forma básica, después de cada mejora se vuelve al primer vecindario, y se termina cuando ninguno mejora. La revisión dice que este cambio secuencial es, por lejos, el más usado. Menciona otras dos reglas: seguir en el mismo vecindario mientras mejore ("pipe") y pasar siempre al siguiente ("cyclic"). No trae una comparación de cuál rinde más.
- **Primera mejora o mejor mejora.** Primera mejora acepta el primer vecino mejor que encuentra; mejor mejora mira todo el vecindario y elige el mejor. La revisión dice que la primera suele ser más rápida y a menudo mejor cuando se parte de soluciones al azar, y cita un estudio de Hansen y Mladenović (2006) que sugiere lo contrario cuando la solución de partida ya es buena.
- **Menos es más.** La revisión propone medir también la simpleza: cuántos ingredientes usa un método. Un método con menos ingredientes que da resultados igual de buenos e igual de rápido se considera mejor.

## 3. Qué tomamos para el heurístico con mejora

| Idea del paper | Cómo queda en el heurístico con mejora |
|---|---|
| Destruir una parte y reparar con una heurística golosa que ya existe (LNS) | Destruir: las cajas del camión que acaba de llegar que están en una PAG y en las que siguen vuelven al stock. Reparar: el heurístico base del D3, con otra regla en esa PAG |
| Aceptar solo mejoras (regla más simple de LNS) | Igual. Es lo que pidió Mauricio: si la solución nueva es peor, se conserva la anterior. Además deja el método determinista |
| Grado de destrucción | Lo fija la PAG elegida: desde "solo la última PAG" hasta "todo lo que trajo el camión" |
| Varios métodos que compiten y cuyo desempeño se registra (ALNS) | Tres reglas (V0, SPLIT, AREA). Se registra cuántas reconstrucciones aceptadas dio cada una y con qué regla quedó cada PAG. Es el informe por operador que pidió Mauricio |
| Elegir los métodos por ruleta con pesos que se ajustan (ALNS) | **No se toma.** Con dos reglas nuevas se pueden probar todas en cada PAG; no hace falta sortear. El paper de 2006 muestra que la capa adaptativa rinde cuando hay muchas instancias distintas y muchas iteraciones, que no es nuestro caso |
| Vecindarios ordenados del más chico al más grande y vuelta al primero después de una mejora (VND básico) | Vecindarios ONE y TAIL, en ese orden, con esa regla de cambio |
| Sacudida al azar para escapar de óptimos locales (VNS) | **No se toma.** El método queda como un descenso (VND): no hay sorteos y no hace falta repetir corridas |
| Primera mejora o mejor mejora | Usamos primera mejora. Como partimos de una solución buena, probé también mejor mejora: da el mismo resultado en seis de las ocho corridas de calibración y cuesta más (`claude/baches-camiones-resultados.md`, sección 8) |
| Menos es más | Dos reglas nuevas y dos vecindarios, y se mide qué aporta cada pieza por separado (`claude/heuristico-v2-diseno.md`, 6.3, y el informe por operador de `claude/baches-camiones-resultados.md`, 5.4) |
| El último subproblema queda mal resuelto cuando se llenan de a uno (LNS) | Es lo que le pasa al heurístico base con la última PAG. El criterio "mejor" del heurístico con mejora incluye usar menos PAG y vaciar la última |

**Cómo nombrar el método.** El heurístico con mejora es una búsqueda por destrucción y reconstrucción (la familia de LNS y de "ruin and recreate") en la que los movimientos se recorren de forma sistemática, como en un descenso por vecindarios variables (VND). No es ALNS, porque no elige operadores por ruleta ni ajusta pesos, y no es VNS completo, porque no tiene sacudida.

## 4. Referencias

Datos bibliográficos verificados en la web el 29 y el 30-nov-2026.

- Brimberg, J., Salhi, S., Todosijević, R., & Urošević, D. (2023). Variable neighborhood search: The power of change and simplicity. *Computers & Operations Research, 155*. (No anoté el número de artículo ni el DOI: tomarlos del PDF.)
- Mladenović, N., & Hansen, P. (1997). Variable neighborhood search. *Computers & Operations Research, 24*(11), 1097–1100. https://doi.org/10.1016/S0305-0548(97)00031-2
- Pisinger, D., & Røpke, S. (2010). Large neighborhood search. In M. Gendreau & J.-Y. Potvin (Eds.), *Handbook of metaheuristics* (2nd ed., pp. 399–419). Springer. https://doi.org/10.1007/978-1-4419-1665-5_13 (El repositorio de DTU da las páginas 399–420; confirmar en el PDF.)
- Ropke, S., & Pisinger, D. (2006). An adaptive large neighborhood search heuristic for the pickup and delivery problem with time windows. *Transportation Science, 40*(4), 455–472. https://doi.org/10.1287/trsc.1050.0135
- Schrimpf, G., Schneider, J., Stamm-Wilbrandt, H., & Dueck, G. (2000). Record breaking optimization results using the ruin and recreate principle. *Journal of Computational Physics, 159*(2), 139–171. https://doi.org/10.1006/jcph.1999.6413
