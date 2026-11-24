# Heurístico de la etapa 1, versión 1: propuesta con cajas y vuelos reales

Para el equipo. 19 de noviembre de 2026. Continúa `research/arrival_order/hallazgos_y_plan_es.md` (mismo marco: Elite no controla a quien arma las PAG). No cambia nada del paquete `uld_planner`: el prototipo vive en `uld_planner/research/heuristic_v1/` y el catálogo real en `uld_planner/research/real_catalog/`. Es un estudio exploratorio: sirve para decidir qué construir, todavía no para citar en el manuscrito.

## 1. En pocas líneas

1. **Con las cajas reales, la versión 0 queda corta incluso ordenada.** No logra cargar el vuelo real más lleno (C1: 96,1% de sus cajas) y en orden de llegada carga 56% a 74% de lo que voló.
2. **La versión 1 propuesta cambia la geometría, no solo la regla.** El contorno deja de armarse por filas y pasa a ser un mapa de alturas: una caja puede ir en cualquier lugar y en cualquiera de sus dos orientaciones planas, siempre que toda su base apoye en una superficie plana y quede dentro del contorno.
3. **Con control (plan), la versión 1 carga los cuatro vuelos reales completos y llega a 86% a 90% del volumen** cuando se le ofrece flor extra, contra 83% a 86% de la versión 0.
4. **Sin control (orden de llegada), un armador cuidadoso con 4 PAG abiertas llega a 71% a 76%**, contra 46% a 57% de la versión 0 y 64% a 69% de la mejor regla por filas. Si además puede dejar cajas en espera (200 cajas), llega a 74% a 82%.
5. **Lo que más mueve el resultado sin control sigue siendo cuántas bases de caja comparten el vuelo**, ahora medido con el catálogo real: con 1 base cualquier armador llega a 84% a 87%; con las 41 bases del catálogo, el resultado va de 26% a 78% según quién arme. Los vuelos reales llevan 17 a 29 bases.
6. **Los vuelos reales más llenos (83% a 84% del volumen del contorno) solo los reproduce el modo plan.** O el personal arma mejor de lo que supone el perfil cuidadoso, o falla alguno de los supuestos heredados del D3 (reparto de 70,8% a las 22 PAG, contorno). Hay que observarlo o preguntarlo.

## 2. Datos nuevos que usa este estudio

* **Catálogo real** (`research/real_catalog/build.py`): cruza `shipment_detail`, `shipment_typebox.xlsx`, `tipo_caja.xlsx` y los alias. Medidas reales para el 97,3% de las 243.446 cajas (maestro 51,4%; medidas en el alias 19,8%; alias llevado a su código seco 26,1%); el 2,7% restante usa una medida de baja confianza (2,6%, casi todo FULL JUMBO en wet pack) o el catálogo modular (0,1%). Validación: el peso volumétrico calculado con estas medidas contra el facturado da 1,012 en el total y entre 0,934 y 1,052 en los 35 vuelos.
* **Vuelos reales con medidas** (`instances.py`): los mismos C1 a C4 del D3 y la misma lógica (a las 22 PAG les toca el 70,8% de cada caja; R1 = lo que voló; R2 = lo que voló más flor extra de la misma mezcla), pero con las cajas reales y sin reescalar nada.

| Vuelo | Cajas en 22 PAG | Tamaños | Bases | Volumen real / volumen de las 22 PAG |
|---|---|---|---|---|
| C1 (30 ene, QT-4012) | 4.255 | 19 | 17 | 84,0% |
| C2 (26 abr, M2-0252) | 5.363 | 37 | 29 | 82,9% |
| C3 (30 abr, L72818) | 4.283 | 23 | 19 | 77,2% |
| C4 (21 abr, 21 7792) | 4.693 | 27 | 22 | 77,1% |

## 3. La versión 1 propuesta

**Un motor, dos usos.**

Motor (`hm.py`):

1. El contorno es una grilla de 1 cm sobre la base útil (303 × 210 cm). Cada celda guarda la altura a la que llega la carga.
2. Una caja puede ir en una esquina libre (el borde de una caja ya puesta, o encima de una caja), en cualquiera de sus dos orientaciones planas, si: toda su base apoya en una superficie plana (el piso o tapas de cajas a la misma altura), no sobrepasa el largo ni el techo, y su lado exterior queda dentro de la banda del contorno a la altura que alcanza.
3. Entre los lugares posibles elige según un perfil. Perfil cuidadoso, en este orden: (a) encima de una torre de su misma base, la más baja primero; (b) en el piso, en una fila que ya existe o empezando una en el borde interior; (c) sobre una superficie plana que llena de borde a borde; (d) en otro lugar del piso; (e) sobre cualquier superficie plana. Perfil primer hueco: el primer lugar que encuentra desde el fondo.
4. Entre PAG abiertas elige el mejor lugar; si la caja no entra en ninguna, abre otra (si ya hay K abiertas, cierra la más llena).

Uso A, **sin control (línea principal):** las cajas llegan en un orden que no elegimos. Parámetros del armado que no conocemos: perfil, K (PAG abiertas a la vez) y B (cajas que pueden esperar a un lado). La salida es un rango, no una instrucción.

Uso B, **con control (línea académica):** el mismo motor con las cajas en el orden que elegiríamos (obligatorias primero, después por área de base de mayor a menor) y todas las PAG disponibles.

Qué cambia contra la versión 0: desaparecen las filas (una caja corta ya no pierde la franja de atrás), se mezclan orientaciones en un mismo piso (la base 70 × 50 entra exacta girada: 3 × 70 = 210 de ancho y 6 × 50 = 300 de largo) y una caja ancha puede apoyar sobre dos torres de la misma altura.

Tiempo de cómputo del prototipo por vuelo: plan 0,5 s; llegada 1 a 2 s; llegada con 200 cajas en espera, 5 a 20 s.

## 4. Resultados con vuelos reales

Volumen = volumen cargado sobre el volumen geométrico de las 22 PAG (298,4 m³). Llegada: promedio de 2 a 3 órdenes aleatorios por caso.

**Con control (plan).**

| | C1 | C2 | C3 | C4 |
|---|---|---|---|---|
| R1, cajas reales cargadas, versión 0 ordenada | 96,1% | 100% | 100% | 100% |
| R1, cajas reales cargadas, versión 1 plan | 100% | 100% | 100% | 100% |
| R2, volumen, versión 0 ordenada | 82,6% | 85,0% | 83,0% | 86,3% |
| R2, volumen, versión 1 plan | 86,4% | 87,5% | 90,1% | 89,8% |

**Sin control (orden de llegada aleatorio), R2, volumen.**

| Regla | C1 | C2 | C3 | C4 |
|---|---|---|---|---|
| Versión 0 en llegada (paquete) | 49,8% | 45,6% | 57,2% | 51,8% |
| Mejor regla por filas del estudio anterior (skyline), 4 PAG abiertas | 64,0% | 65,5% | 68,8% | 67,3% |
| Versión 1, primer hueco, 4 PAG abiertas | 60,7% | 55,2% | 70,1% | 68,2% |
| Versión 1, cuidadoso, 2 PAG abiertas | 65,7% | 65,5% | 69,1% | 68,3% |
| Versión 1, cuidadoso, 4 PAG abiertas | 71,4% | 71,0% | 74,8% | 76,2% |
| Versión 1, cuidadoso, 6 PAG abiertas | 72,8% | 72,2% | 76,2% | 76,6% |
| Versión 1, cuidadoso, 4 PAG abiertas, 50 cajas en espera | 74,1% | 71,4% | 80,4% | 78,2% |
| Versión 1, cuidadoso, 4 PAG abiertas, 200 cajas en espera | 77,7% | 74,4% | 81,3% | 81,9% |
| Versión 1, cuidadoso, 4 PAG abiertas, 1.000 cajas en espera | 78,4% | 75,9% | 83,8% | 83,1% |
| Versión 1, plan (con control) | 86,4% | 87,5% | 90,1% | 89,8% |

**Sin control, R1: qué parte de lo que realmente voló logra cargar.**

| Regla | C1 | C2 | C3 | C4 |
|---|---|---|---|---|
| Versión 0 en llegada (paquete) | 60,2% | 56,2% | 74,3% | 68,8% |
| Versión 1, cuidadoso, 4 PAG abiertas | 86,7% | 85,7% | 95,7% | 97,3% |
| Versión 1, cuidadoso, 4 PAG abiertas, 50 en espera | 89,0% | 86,0% | 100% | 99,9% |
| Versión 1, cuidadoso, 4 PAG abiertas, 200 en espera | 91,1% | 87,9% | 100% | 100% |
| Versión 1, cuidadoso, 4 PAG abiertas, 1.000 en espera | 92,8% | 89,5% | 100% | 100% |
| Versión 1, plan (con control) | 100% | 100% | 100% | 100% |

Lectura:

* El orden por camiones (sintético) da lo mismo que el aleatorio: menos de un punto de diferencia con 2 o más PAG abiertas.
* Una sola PAG abierta es un caso extremo (36% a 49% con perfil cuidadoso): cada caja que no entra cierra la PAG. No parece un armado real; queda como piso.
* Los vuelos de 77% (C3, C4) los carga completos un armador cuidadoso con pocas cajas en espera. Los de 83% a 84% (C1, C2) solo los carga el modo plan.
* El valor del control, medido como plan menos llegada (cuidadoso, 4 PAG), en R2: 13,6 a 16,5 puntos sin cajas en espera y 7,9 a 13,1 con 200.
* El validador independiente del paquete no marca ninguna violación dura en las 496 corridas de llegada ni en las 24 de plan. Centro de gravedad fuera de tolerancia: en plan, 0 a 5 de 22 PAG; en llegada, unas 10 de 22.

## 5. Cuántas bases comparten el vuelo (catálogo real)

Vuelos sintéticos sacados de todo el catálogo real, quedándose solo con las n bases que más volumen mueven. Volumen cargado, solo geometría.

| Bases en el vuelo | 1 | 2 | 3 | 5 | 10 | 20 | 41 (todas) |
|---|---|---|---|---|---|---|---|
| Primer hueco, 1 PAG abierta | 83,7% | 76,3% | 70,3% | 56,8% | 37,0% | 25,8% | 26,0% |
| Cuidadoso, 4 PAG abiertas | 87,1% | 87,0% | 82,1% | 79,1% | 74,6% | 73,4% | 70,1% |
| Cuidadoso, 4 PAG, 200 en espera | 87,1% | 88,0% | 87,3% | 84,0% | 78,3% | 79,3% | 78,2% |
| Plan (con control) | 87,2% | 90,7% | 90,7% | 86,5% | 87,9% | 89,5% | 89,8% |
| Versión 0 ordenada | 83,4% | 84,6% | 84,5% | 82,5% | 85,3% | 85,0% | 84,8% |

Con una base, el resultado casi no depende de quién arma (84% a 87%). Con 5 bases la distancia entre el peor y el mejor armado sin control ya es de 27 puntos, y con 10 o más supera los 40. Es la misma conclusión del estudio anterior, ahora con el catálogo real y el motor nuevo: juntar pedidos por base de caja y estandarizar cajas son las palancas que no dependen de nadie fuera de Elite.

## 6. Lo que este estudio no permite afirmar

* **Cómo arma de verdad el personal.** Perfil, PAG abiertas y cajas en espera son supuestos. Los vuelos reales más llenos sugieren que el armado real se parece más al plan que al perfil cuidadoso sin espera, pero eso depende del reparto de 70,8% a las 22 PAG y del contorno, que tampoco están confirmados.
* **Que la versión 1 sea óptima.** No hay cota ni comparación con Gurobi todavía. La meta del sponsor por posición (2.082 kg) equivale a 92,1% del volumen geométrico del contorno; el plan llega a 86% a 90%.
* **Wet pack.** El motor gira las cajas en el plano y mantiene el alto vertical. Si el wet pack viaja parado o con orientación fija, cambia la geometría de casi la mitad de las cajas.
* **Arándano.** El prototipo es solo flor. El núcleo de arándano de la versión 0 no está llevado al motor nuevo.
* **Apoyo y aplastamiento.** El prototipo exige apoyo completo (el paquete acepta 80%); no limita el peso encima de una caja ni la altura de una torre.
* **Centro de gravedad.** No se corrige al armar; en llegada queda fuera de tolerancia en cerca de la mitad de las PAG.
* **Muestra.** 4 vuelos, 2 a 3 órdenes por caso, largo y ancho redondeados al centímetro, peso por caja repartido por FE.

## 7. Plan para el código

*Fase 1. Catálogo real en el paquete* (chica). Llevar `research/real_catalog` a un insumo del paquete y reemplazar el catálogo modular. Rehacer la calibración del D3 con cajas reales.

*Fase 2. Motor nuevo* (media; módulo nuevo `packing/heightmap.py`, la versión 0 queda para comparar). Modo plan y modo llegada. Tests: los cuatro R1 se cargan completos en modo plan y el validador no marca nada.

*Fase 3. El armado como supuesto* (media; `models.py`, `api.py`, `cli.py`). Perfil, PAG abiertas y cajas en espera como parámetros documentados. La respuesta en modo llegada es un rango sobre varios órdenes.

*Fase 4. Evaluar lo que Elite decide* (media; módulo nuevo y endpoint). Para una lista de cajas candidata: cuántas entran en el peor y en el mejor armado razonable, cuántas cajas de comodín mandar, y el efecto de repartir pedidos por base o de unificar bases casi iguales (97 × 25, 97 × 24, 100 × 25, 100 × 28).

*Fase 5. Observar el armado* (sin código). Cuántas PAG se arman a la vez, si la carga está toda en piso antes de empezar y cómo quedan las PAG. Con eso se elige el perfil y el rango se achica.

*Fase 6. Línea académica* (media). El modo plan como cota con control; el valor del control por cantidad de bases; arándano, centro de gravedad y límite de apilado en el motor nuevo; brecha contra Gurobi en instancias chicas.

## 8. Preguntas para Elite

1. ¿La carga de un vuelo está completa en el aeropuerto antes de que se empiece a armar, o se arma a medida que llegan los camiones?
2. ¿Cuántas PAG se arman a la vez?
3. ¿El wet pack viaja con orientación fija? ¿El alto del alias es el lado vertical?
4. ¿Qué avión voló C1 a C4 y qué parte de la carga de Elite fue en las 22 PAG de cubierta principal?
5. Las del maestro de cajas: qué describe `tipowet` en wet pack y las medidas de FULL JUMBO.

## 9. Cómo reproducir

Desde `uld_planner/`, con `PYTHONPATH=src:research/arrival_order:research/heuristic_v1`:

```
python3 research/real_catalog/build.py
python3 research/heuristic_v1/instances.py
python3 research/heuristic_v1/run_v1.py PLAN C1 C2 C3 C4
SEEDS=3 PROFS=careful TAG=_careful python3 research/heuristic_v1/run_v1.py ARR C1 C2
SEEDS=3 PROFS=careful TAG=_careful python3 research/heuristic_v1/run_v1.py ARR C3 C4
SEEDS=3 PROFS=first TAG=_first KS=1,2,4,22 python3 research/heuristic_v1/run_v1.py ARR C1 C2 C3 C4
SEEDS=2 PROFS=careful TAG=_buffer KS=4 BUF=50,200,1000 MODELS=random python3 research/heuristic_v1/run_v1.py ARR C1 C2
SEEDS=2 PROFS=careful TAG=_buffer KS=4 BUF=50,200,1000 MODELS=random python3 research/heuristic_v1/run_v1.py ARR C3 C4
SEEDS=2 PROFS=careful TAG=_buffer_K2 KS=2 BUF=200 MODELS=random python3 research/heuristic_v1/run_v1.py ARR C1 C2 C3 C4
python3 research/heuristic_v1/run_bases.py a
python3 research/heuristic_v1/run_bases.py b
python3 research/heuristic_v1/summarize.py
```

La línea de base por filas (`results/baseline_real.json`) sale de `research/arrival_order/sim.py` con las instancias de `instances.py`. Semillas fijas; las corridas son reproducibles.
