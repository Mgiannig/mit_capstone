# Escenario con todas las cajas disponibles: órdenes de carga y modelo libre

Para el equipo. 21 de noviembre de 2026, para las reuniones con los advisors del 23 al 25 de noviembre. Versión corta del reporte completo, que está en Claude Docs: https://claude.ai/artifact/PQ6q86MB68WLdkF9LXy2By. Código y resultados en `uld_planner/research/order_scenarios/` (no se tocó el paquete). Estudio exploratorio: sirve para decidir, todavía no para citar en el manuscrito.

**Marco (Mariano, 21 de noviembre).** Por ahora se sigue solo el escenario de Mauro (advisors, 19 de noviembre): todas las cajas del vuelo están listas antes de armar y el orden lo elegimos nosotros. Es el escenario de los resultados principales del D3. El orden de llegada no elegido (lo que describió Claudia el 20 de noviembre) queda estacionado. El D4 vence el 15 de diciembre de 2026.

## 1. En pocas líneas

1. **"Grandes primero" es la familia correcta.** De diez órdenes fijos probados en C1 a C4 con cajas reales, chicas primero es lo peor en los dos motores y no carga todo lo que voló en C1 ni en C2. Medianas primero queda en el medio.
2. **Versión 0 (la que vieron los advisors): alcanza con cambiar la clave de orden.** "Más largas primero" (G3) en vez de "por volumen" (G1, regla del D3) carga los cuatro vuelos completos (G1 deja afuera el 3,9% de las cajas de C1) y suma 2,2, 1,7, 3,4 y 2,1 puntos de volumen en R2.
3. **Versión 1 (mapa de alturas): los cinco órdenes "grandes primero" cargan los cuatro vuelos.** El mejor en promedio es por área de base (G2): 86,4%, 87,5%, 90,1% y 89,8%. No gana siempre: en C1 gana "más altas primero" y en C2 "por volumen".
4. **El "modelo libre" (búsqueda sobre órdenes) suma entre 0,2 y 1,9 puntos sobre el mejor orden fijo de cada vuelo** y nunca resta. Versión 1 con búsqueda de 600 pasos: 87,6%, 89,5%, 90,5% y 90,4%. Depende de la semilla y no se estabilizó.
5. **Contra lo que voló, el recorrido completo suma 3,6, 6,5, 13,4 y 13,3 puntos de volumen** en las 22 PAG. Depende del reparto de 70,8% a las 22 PAG y de que haya flor extra para ofrecer (supuestos del D3 sin confirmar).
6. **Cero violaciones duras en 8.141 corridas** (validador independiente del paquete). El centro de gravedad queda fuera de tolerancia en algunas PAG y depende mucho del orden.

Lectura para la discusión del 19: el sorting de Mauro es el punto de partida y es casi todo el resultado; la búsqueda lo ajusta a cada vuelo sin poder empeorar. La propuesta es usar las dos cosas juntas.

## 2. Qué se corrió

* **Vuelos:** C1 a C4 del D3 con el catálogo real (`research/real_catalog`). R1 = lo que voló (todas obligatorias). R2 = lo que voló más flor extra de la misma mezcla; las obligatorias van siempre primero.
* **Motores:** versión 0 = `packing/columns.py` del paquete con la clave de orden reemplazada; versión 1 = `research/heuristic_v1/hm.py` en modo plan.
* **Un orden** es una lista de los tamaños de caja del vuelo (largo × ancho × alto); las cajas de un tamaño van juntas.
* **Medidas:** volumen cargado sobre 298,4 m³ (22 PAG); parte de las cajas reales cargadas; PAG usadas; PAG fuera de tolerancia de centro de gravedad (10%); violaciones duras.

| Vuelo | Tamaños | Cajas R1 | Cajas R2 | Volumen de lo que voló |
|---|---|---|---|---|
| C1 | 19 | 4.255 | 5.108 | 84,0% |
| C2 | 37 | 5.363 | 6.516 | 82,9% |
| C3 | 23 | 4.283 | 5.614 | 77,2% |
| C4 | 27 | 4.693 | 6.151 | 77,1% |

## 3. Los órdenes

| ID | Orden | Definición |
|---|---|---|
| G1 | Grandes primero, por volumen | Largo × ancho × alto, de mayor a menor. Regla del D3 |
| G2 | Grandes primero, por área de base | Largo × ancho, de mayor a menor |
| G3 | Más largas primero | Por largo; a igual largo, la más ancha; después la más alta |
| G4 | Más altas primero | Por alto; a igual alto, la de mayor base |
| G5 | Más pesadas primero | Por peso de la caja |
| CH1 | Chicas primero, por volumen | G1 al revés |
| CH2 | Chicas primero, por área de base | G2 al revés |
| M1 | Medianas, después grandes, después chicas | Tamaños ordenados por volumen y partidos en tres grupos con la misma cantidad de tamaños |
| M2 | Medianas, después chicas, después grandes | Los mismos tres grupos |
| M3 | Desde el tamaño mediano hacia los extremos | Empieza por el tamaño mediano y alterna hacia los extremos |
| AZ | Tamaños en orden al azar | 40 sorteos por vuelo; las cajas de un tamaño siguen juntas |
| BUS | Búsqueda ("modelo libre") | Sección 6 |

"Medianas primero" no tiene definición acordada: M1 a M3 son lecturas propuestas por Claude, a confirmar con Mauro. Equivalencia con `v0-logic-and-test-scenarios.md`: A1 = G1, A2 = G2, A3 = CH1, A4 = M1 a M3, C = BUS.

## 4. Versión 0, R2: volumen cargado

Entre paréntesis, parte de lo que voló que se carga cuando no es 100%.

| ID | C1 | C2 | C3 | C4 | Puesto promedio |
|---|---|---|---|---|---|
| G3 | 84,8% | 86,7% | 86,4% | 88,4% | 1,00 |
| G2 | 84,4% | 84,2% | 85,9% | 87,4% | 2,25 |
| G5 | 83,4% (97,9%) | 83,9% | 85,2% | 85,1% | 4,00 |
| M3 | 82,4% (98,5%) | 84,0% (99,4%) | 84,3% | 83,8% | 5,25 |
| G1 | 82,6% (96,1%) | 85,0% | 83,0% | 86,3% | 5,50 |
| M2 | 83,0% (97,8%) | 83,8% (99,6%) | 83,5% | 84,5% | 5,75 |
| G4 | 83,6% (98,1%) | 84,0% (98,8%) | 83,2% | 83,0% | 6,50 |
| M1 | 82,6% (96,4%) | 83,8% | 82,8% | 85,1% | 6,75 |
| CH1 | 80,8% (96,1%) | 80,1% (97,0%) | 83,0% | 82,3% | 9,00 |
| CH2 | 83,3% (97,2%) | 81,3% (97,3%) | 82,7% | 81,9% | 9,00 |

* Solo G2 y G3 cargan los cuatro vuelos completos en R1.
* Por qué gana el largo: la versión 0 arma filas con la profundidad de su primera caja; una caja más corta deja muerta la franja de atrás. Cobertura de piso media: G1 87,5% a 92,0% (peor PAG 70,5% a 77,5%); G3 90,9% a 93,5% (peor PAG 86,9% a 88,3%). Explicación coherente con el código, no aislada con un experimento propio.
* Con tamaños al azar (AZ) la versión 0 no carga C1 en ninguno de 40 sorteos y C2 en 1 de 40.
* Centro de gravedad, PAG fuera de tolerancia en R1 / R2: G1 3/3, 4/3, 4/3, 4/5; G3 0/0, 0/0, 1/1, 2/2.

## 5. Versión 1, R2: volumen cargado

| ID | C1 | C2 | C3 | C4 | Puesto promedio |
|---|---|---|---|---|---|
| G2 | 86,4% | 87,5% | 90,1% | 89,8% | 1,50 |
| G3 | 86,3% | 87,1% | 88,7% | 89,5% | 3,00 |
| G1 | 86,2% | 87,6% | 89,0% | 87,6% | 3,50 |
| G5 | 86,1% | 87,0% | 89,1% | 88,1% | 3,50 |
| M1 | 85,8% | 86,0% | 87,9% | 88,0% | 6,00 |
| G4 | 86,6% | 86,1% | 87,3% | 86,8% | 6,25 |
| M2 | 85,7% (99,5%) | 86,5% | 87,9% | 87,3% | 6,25 |
| M3 | 86,0% | 85,9% (99,6%) | 87,7% | 87,7% | 6,75 |
| CH1 | 84,8% (98,1%) | 85,8% (99,6%) | 86,2% | 87,3% | 8,75 |
| CH2 | 85,1% (98,8%) | 83,8% (97,7%) | 85,8% | 87,1% | 9,50 |

* Entre G1 y G5 la diferencia es de 0,5, 1,5, 2,8 y 3,1 puntos por vuelo.
* AZ, mediana de R2: 85,7%, 86,4%, 87,9% y 87,9% (1,0 a 2,2 puntos bajo el mejor fijo; con la versión 0 son 2,2 a 4,1).
* Versión 1 (G2) contra versión 0 (G3): 1,59, 0,77, 3,75 y 1,45 puntos a favor de la versión 1.
* En R1, G2 carga C3 y C4 en 19 PAG (versión 0: 20).
* Centro de gravedad, R1 / R2: G2 1/0, 2/5, 1/0, 2/0; G3 8/7, 3/6, 1/0, 2/1.

## 6. Búsqueda ("modelo libre")

Parte del mejor orden fijo del vuelo. En cada paso mueve un tamaño a otro lugar del orden o intercambia dos, carga el vuelo entero con el mismo algoritmo y se queda con el orden nuevo si es al menos igual de bueno. "Mejor": más de lo que voló cargado; más volumen; menos PAG; menos PAG fuera de centro de gravedad. Nunca da menos que el sorting. Semillas fijas.

**Versión 1, R2.**

| Vuelo | Mejor fijo | 150 pasos (semillas 0 / 1 / 2) | 600 pasos | Ganancia sobre el mejor fijo | PAG fuera de CG |
|---|---|---|---|---|---|
| C1 | G4, 86,64% | 87,27% / 86,93% / 87,14% | 87,58% | 0,29 a 0,94 | 2 → 0 |
| C2 | G1, 87,61% | 89,46% / 88,38% / 88,34% | 89,47% | 0,73 a 1,86 | 3 → 1 |
| C3 | G2, 90,14% | 90,38% / 90,47% / 90,88% | 90,55% | 0,24 a 0,74 | 0 → 0 |
| C4 | G2, 89,83% | 90,06% / 90,50% / 90,49% | 90,40% | 0,22 a 0,67 | 0 → 0 |

**Versión 0, R2.**

| Vuelo | Mejor fijo | 150 pasos | 600 pasos | PAG fuera de CG |
|---|---|---|---|---|
| C1 | G3, 84,81% | 84,92% | 85,09% | 0 → 1 |
| C2 | G3, 86,69% | 86,72% | 87,69% | 0 → 3 |
| C3 | G3, 86,39% | 87,56% | 87,64% | 1 → 0 |
| C4 | G3, 88,39% | 88,70% | 88,71% | 2 → 1 |

* En R1 (150 pasos) deja cero PAG fuera de centro de gravedad en los cuatro vuelos con los dos motores; con la versión 1 libera una PAG en C2 (22 a 21).
* Los mejores órdenes no son un sorting por tamaño (en C2 adelanta un tamaño chico del puesto 30 al 3 de 37). No se encontró una regla simple.
* No convergió: con 600 pasos, en tres de cuatro vuelos la última mejora llegó después del paso 500. Sin cota contra Gurobi.
* Costo: 0,5 s por paso con la versión 1 (150 pasos, cerca de un minuto y medio por vuelo; 600 pasos, cinco a seis minutos).
* Volumen y FE no siempre van juntos: en C4 la búsqueda carga 129 cajas más y 1,8 FE menos que el mejor fijo. Hay que decidir qué se maximiza.
* Variante descartada: mezclar obligatorias y flor extra en un solo orden sube algo el volumen pero deja afuera entre 7% y 19% de las cajas que volaron (versión 1).

## 7. Resumen R2

| Vuelo | Lo que voló | V0, regla del D3 (G1) | V0, más largas (G3) | V0 con búsqueda (600) | V1, por área (G2) | V1 con búsqueda (600) |
|---|---|---|---|---|---|---|
| C1 | 84,0% | 82,6% (no carga todo) | 84,8% | 85,1% | 86,4% | 87,6% |
| C2 | 82,9% | 85,0% | 86,7% | 87,7% | 87,5% | 89,5% |
| C3 | 77,2% | 83,0% | 86,4% | 87,6% | 90,1% | 90,5% |
| C4 | 77,1% | 86,3% | 88,4% | 88,7% | 89,8% | 90,4% |

Contra lo que voló, la versión 1 con búsqueda carga 196, 555, 614 y 775 cajas más (83, 153, 442 y 413 FE).

## 8. Cómo decide la versión 0 (duda de Chris), con datos

* No hay regla especial para las cajas chicas ni umbral de llenado para abrir una PAG. Lógica paso a paso en `v0-logic-and-test-scenarios.md`, Sección 1.
* Con la regla del D3, en R1, las cajas chicas (tercio de tamaños de menor volumen) quedan: 77% a 90% en columnas de su mismo tamaño, 6% a 10% en el piso (la base de esas columnas) y 2% a 17% rematando columnas de cajas más grandes. Entre 64% y 94% de su volumen queda en las posiciones 16 a 22.
* En C1 las 164 cajas que la regla del D3 no carga son todas del grupo de chicas.
* Una PAG se deja cuando ninguna caja con stock entra en su piso. Llenado al dejarla (sin la última): mínimo 62,3% a 72,7%, mediana 81,3% a 87,3%, máximo 89,0% a 93,7%.

## 9. Lo que no permite afirmar

* Supone todas las cajas disponibles y orden elegido (control total); el caso sin control está estacionado.
* Reparto de 70,8% a las 22 PAG, flor extra disponible y contorno: supuestos del D3 sin confirmar.
* Medida real para 97,3% de las cajas; el wet pack solo gira acostado; sin límite de aplastamiento ni de altura de pila; centro de gravedad sin corregir al armar.
* El peso no limitó ninguna corrida, pero en C1 y C3 la mejor carga quedó a 1,1 y 1,2 toneladas del payload asignado a las 22 PAG.
* La versión 1 permite una caja sobre dos pilas; no se midió qué parte de su ventaja viene de ahí, y choca con el argumento de columnas del D3.
* Cuatro vuelos; búsqueda con una semilla a 600 pasos y tres a 150.
* Con cajas reales los números del D3 (91,0% a 93,2% con catálogo modular) bajan.

## 10. Decisiones para los advisors

1. ¿Aceptan "sorting como punto de partida y búsqueda que lo ajusta"? ¿La búsqueda entra en "refinar el greedy"?
2. Motor: versión 0 con G3 (cambio de una línea) o versión 1 (0,8 a 3,7 puntos más con orden fijo; motor nuevo; caja sobre dos pilas).
3. Definición de "mediana", o cerrar esos escenarios como evidencia.
4. Qué se maximiza (volumen, FE o peso cobrable) y si el centro de gravedad es restricción o desempate.
5. Si la etapa 2 sigue en pie para el D4.
6. Cómo se cuenta en el manuscrito que los números bajan con cajas reales.

Próximos pasos propuestos: medir la ventaja de la versión 1 cambio por cambio; más recorrido para la búsqueda; más vuelos de la planilla; semana del 30 de noviembre, llevar al paquete lo aprobado, brecha contra Gurobi, arándano y centro de gravedad; del 7 al 15 de diciembre, manuscrito, póster y resumen.

## 11. Cómo reproducir

Desde `uld_planner/`, con `PYTHONPATH=src:research/arrival_order:research/heuristic_v1:research/order_scenarios`:

```
python3 research/order_scenarios/run_orders.py v0 C1_R1 C1_R2 C2_R1 C2_R2 C3_R1 C3_R2 C4_R1 C4_R2
python3 research/order_scenarios/run_orders.py v1 C1_R1 C1_R2 C2_R1 C2_R2 C3_R1 C3_R2 C4_R1 C4_R2
N_ILS=600 TAG=_ils600 python3 research/order_scenarios/run_orders.py v0 C1_R2 C2_R2 C3_R2 C4_R2
N_ILS=600 TAG=_ils600 python3 research/order_scenarios/run_orders.py v1 C1_R2 C2_R2 C3_R2 C4_R2
SEED=1 TAG=_seed1 python3 research/order_scenarios/run_orders.py v1 C1_R2 C2_R2 C3_R2 C4_R2
SEED=2 TAG=_seed2 python3 research/order_scenarios/run_orders.py v1 C1_R2 C2_R2 C3_R2 C4_R2
python3 research/order_scenarios/explain.py figures
python3 research/order_scenarios/report_tables.py
python3 research/order_scenarios/fig_summary.py
```

`run_orders.py` se detiene solo a los 150 segundos por vuelo y avisa; repetir el comando continúa donde quedó. Archivos: `orders.py` (órdenes, corrida y medición), `run_orders.py`, `explain.py`, `report_tables.py`, `fig_summary.py`, `results/` (un `.jsonl` por motor y vuelo con todas las corridas, resúmenes `.json`, `tablas_reporte.md` y figuras). Los números de la versión 0 con G1 y de la versión 1 con G2 coinciden exactamente con los del estudio del 19 de noviembre.
