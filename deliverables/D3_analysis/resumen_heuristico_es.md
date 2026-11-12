# Heurístico de la etapa 1: qué se hizo y qué dio

Resumen para el equipo. 10 de noviembre de 2026.

Este documento explica en español el primer heurístico de la etapa 1 del proyecto: la regla que decide cómo acomodar las cajas en los pallets del avión. Incluye los resultados sobre el set de prueba de Pedro y lo que falta decidir. La documentación técnica completa está en inglés en `uld_planner/docs/DOCUMENTATION.md` y el borrador de la sección de resultados del D3 en `deliverables/D3_analysis/D3_results_draft.md`.

## Términos que se usan

| Término | Qué significa |
|---|---|
| **PAG** | Tipo de pallet aéreo (código IATA): una plancha de aluminio de 88 x 125 pulgadas (223.5 x 317.5 cm) sobre la que se apilan las cajas y que se asegura con una red. |
| **Contorno** | El PAG ya armado con sus cajas, con la forma que permite el fuselaje. Es la palabra que usa Elite. En este documento "un PAG" y "un contorno" son lo mismo. |
| **Cubierta principal** | El piso de arriba del avión carguero. En el 767 de este análisis tiene 22 posiciones que llevan un PAG cada una, de a dos a lo ancho. |
| **Peso bruto** | Lo que pesa la carga en la balanza. |
| **Peso volumétrico** | El peso que "le corresponde" a la carga por el espacio que ocupa: su volumen en cm³ dividido por 6,000. Un metro cúbico equivale a 166.7 kg. |
| **CHW (peso facturable)** | Del inglés *chargeable weight*. Es el peso por el que cobra la aerolínea: el mayor entre el peso bruto y el volumétrico. La flor es liviana para el espacio que ocupa, así que factura por volumen: una caja full pesa 14.35 kg pero factura 17.5 kg. El arándano es denso y factura por su peso bruto. |
| **Meta CHW** | El peso facturable que el archivo del 767 del sponsor fija como objetivo para cada posición: 2,082 kg por PAG y 45,804 kg para los 22. "% de la meta" es el CHW cargado dividido por esa meta. |
| **FE (full equivalente)** | Unidad comercial de Elite para contar cajas: una caja full vale 1, una media 0.5, un cuarto 0.25. No mide espacio. |
| **F, H, T, Q, O** | Los códigos de tipo de caja de flor en los registros de Elite, de la más grande a la más chica: **F** es la caja full (completa), **H** la media caja (half), **T** el tercio, **Q** el cuarto (quarter) y **O** el octavo. Las medidas de cada una están en la sección 2. |
| **Payload** | El peso máximo de carga que puede llevar el avión. |
| **Heurístico** | Una regla práctica que arma una buena solución rápido, sin garantizar que sea la mejor posible. |

## 1. En pocas líneas

* Ya hay un heurístico funcionando para la etapa 1. Es a propósito el más simple posible ("versión 0"), para tener una base contra la cual medir las mejoras, como pidieron los advisors.
* Con 100% flor llena el 98.2% de la meta de peso facturable (CHW) de cubierta principal. Lo que lo frena es el **payload** (el peso máximo del avión), no el espacio.
* Con arándano, armar los pallets **al centro del PAG con flor alrededor** (núcleo) rinde mucho más que ponerlos en PAG exclusivas (segregado): 95.1% contra 83.1% de la meta con 10% de arándano.
* Bajo el tope de peso, el arándano **le quita peso facturable al avión**: un kilo de arándano factura un kilo; un kilo de flor factura unos 1.21.
* Los números salen de **cajas con medidas supuestas**. Sirven para mostrar cómo se comporta el método, no para prometer un ahorro.

## 2. Con qué datos corre

Todo sale del archivo de Pedro, `data_sets/sets_prueba_heuristico_v1.xlsx`. El código lo lee directo; si se cambia un valor en el Excel, cambia el resultado.

| Dato | Valor | Origen |
|---|---|---|
| Avión | 767, 22 posiciones PAG de cubierta principal | Set de prueba |
| Contorno de cada PAG | Base útil 303 x 210 cm, alto 254 cm, en cuatro bandas (210 cm de ancho hasta 119 cm de alto, 187 hasta 157, 150 hasta 210, 107 hasta el techo). 13.56 m³ por PAG | Archivo 767 del sponsor, según lo transcribió Pedro |
| Meta CHW de cubierta principal | 45,804 kg (2,082 por PAG) | Archivo 767 del sponsor |
| Resto del avión | 18,903 kg CHW, se asume lleno de flor a su meta | Set de prueba |
| Cajas de flor (largo x ancho x alto, en cm) | Full (F) 100x50x21; media (H) 100x25x21; tercio (T) 100x33x10.5; cuarto (Q) 100x25x10.5; octavo (O) 100x12.5x10.5. Pesan 14.35 kg por FE | **Supuesto** (calibrado al volumen por FE de las guías) |
| Mix de cajas | Full 22.4%, media 41.4%, cuarto 31.2%, tercio 3.9%, octavo 1.1% | Registros del sponsor |
| Pallet de arándano | 120 x 103 x 151.6 cm, 452 kg, 240 cajas de 12 x 125 g | Set de prueba |
| Payload | 52,480 kg; el resto del avión usa unos 15,586 kg | Dato público (Elite dijo 53 toneladas) |
| Referencia real | Mediana 81% y mejor vuelo 93% de la meta CHW | Análisis del equipo sobre los registros |

El contorno se modela angostándose solo del lado de la pared del avión. Eso es una interpretación que falta confirmar con Elite.

## 3. Cómo funciona el heurístico

**La idea en una frase.** Llena un PAG por vez armando torres de cajas iguales, una al lado de la otra, empezando siempre por la caja más grande que entre.

### Paso a paso

1. **Ordenar las cajas.** Primero el producto con prioridad; dentro de cada producto, de la caja más grande a la más chica. Para la flor el orden queda: caja full (F), media caja (H), tercio (T), cuarto (Q) y octavo (O).
2. **Tomar el primer PAG vacío.**
3. **Elegir la caja.** Es la primera de la lista ordenada que todavía entra apoyada en el piso del PAG.
4. **Armar una torre.** Se apila esa misma caja, una encima de otra, hasta que pase una de tres cosas: se llega al techo permitido en ese lugar, se llega a un tope de peso, o se acaban las cajas de ese tipo.
5. **Rematar la torre.** Si arriba quedó un hueco, se completa con la primera caja de la lista que entre ahí.
6. **Pasar al lugar de al lado y repetir desde el paso 3.** Las torres se ponen una al lado de la otra a lo ancho del PAG, desde el borde interior hacia la pared del avión. Cuando se termina el ancho, se empieza otra fila de torres más adelante, a lo largo del PAG.
7. **Cerrar el PAG.** Cuando ya no entra ninguna caja en el piso, toda la carga se corre como un bloque hacia el centro de la base, para acercar el centro de gravedad al centro, y se pasa al PAG siguiente.
8. **Terminar.** El armado se detiene cuando se acaban los PAG, las cajas o el payload del avión.

### El mismo recorrido como diagrama de flujo

![Diagrama de flujo del heurístico](figures/fig_flowchart.png)

*Diagrama de flujo del heurístico. Los rombos son las dos preguntas que se repiten: si entra otra caja en el piso del PAG, y si quedan PAG, cajas y payload.*

### Por qué las torres tienen distinta altura

El fuselaje es curvo, así que el PAG no se puede cargar hasta la misma altura en todo su ancho. El contorno del sponsor lo describe como una escalera: cerca del borde interior se puede apilar hasta 254 cm, y hacia la pared del avión cada vez menos. Una torre puede subir hasta la altura que permite el escalón donde cae su borde exterior.

![Corte de un PAG](figures/fig_cross_section.png)

*Un PAG visto de frente, con una fila de torres. La línea negra es el contorno: hasta dónde se puede cargar. Debajo de cada torre, cuántas cajas lleva (F es caja full, H es media caja).*

### El mismo ejemplo con números

La caja full (F) mide 100 cm de largo, 50 de ancho y 21 de alto. En el ancho útil del PAG (210 cm) entran cuatro torres de 50 cm y sobran 10 cm.

| Torre | Ocupa a lo ancho | Altura permitida en su borde exterior | Cajas full que entran |
|---|---|---|---|
| 1 | de 0 a 50 cm | 254 cm | 12 (252 cm) |
| 2 | de 50 a 100 cm | 254 cm | 12 (252 cm) |
| 3 | de 100 a 150 cm | 210 cm | 10 (210 cm) |
| 4 | de 150 a 200 cm | 119 cm | 5 (105 cm) |

Son 39 cajas full por fila. La torre 4 queda baja y arriba le sobra lugar: se remata con 2 medias cajas (H), que son más angostas (25 cm) y por eso su borde cae en un escalón que permite más altura.

A lo largo, el PAG mide 303 cm y cada fila ocupa 100 cm (el largo de la caja), así que entran tres filas iguales. En total, **117 cajas full y 6 medias cajas por PAG**, que ocupan 12.6 de los 13.56 m³ (93%).

![PAG solo flor](figures/fig_contour_flowers_only.png)

*El mismo PAG completo, con sus tres filas. A la derecha, visto de arriba con la cantidad de cajas por torre.*

### Qué se controla

* **Antes de poner cada caja:** que quede dentro del contorno, que el PAG no pase su peso máximo y que el avión no pase su payload.
* **Apoyo:** cada caja va sobre el piso o sobre una caja igual o más grande, así que siempre queda apoyada en toda su base.
* **Al final:** un validador independiente vuelve a revisar cada PAG (dentro del contorno, sin solapes, apoyo, peso y centro de gravedad) y avisa si alguno falla.

### La misma regla en pseudocódigo

```
ordenar los tipos de caja: primero por prioridad de producto, después por volumen (de mayor a menor)
para cada PAG, en orden:
    repetir
        tomar el primer tipo de caja de la lista que entre en el piso,
            en la primera fila donde haya lugar; si no hay, abrir una fila nueva
        apilar esa misma caja hasta que la frene el contorno, un tope de peso o el stock
        completar la torre con el primer tipo de la lista que entre arriba
    hasta que no entre ninguna caja en el piso
    correr la carga terminada, como un bloque, hacia el centro de la base
```

### Los dos modos con arándano

* **Segregado (SEG).** Cada PAG lleva arándano o flor, nunca los dos. Entran dos pallets por PAG, porque a esa altura solo cabe uno a lo ancho.
* **Núcleo (NUC).** Hasta dos pallets al centro del PAG, a 25 cm o más de los bordes, y la misma regla de torres llena el piso alrededor: un carril a cada lado y un bolsillo en cada punta. No va nada encima del arándano.

![PAG segregado](figures/fig_contour_segregated.png)
![PAG núcleo](figures/fig_contour_core.png)

*Un PAG con dos pallets de arándano: segregado (primera imagen) y núcleo con flor alrededor (segunda).*

## 4. Resultados

| Arándano | Modo | Cajas de flor | FE de flor | Pallets | PAG con arándano | Volumen usado | CHW cubierta (kg) | % de la meta | Peso bruto avión (kg) |
|---|---|---|---|---|---|---|---|---|---|
| 0% | Solo flor | 4,022 | 2,570.6 | 0 | 0 | 90.4% | 44,973 | 98.2% | 52,478 |
| 10% | Segregado | 3,240 | 1,805.2 | 15 | 7 | 72.5% | 38,065 | 83.1% | 47,976 |
| 10% | Núcleo | 3,229 | 2,118.9 | 15 | 8 | 83.6% | 43,560 | 95.1% | 52,479 |
| 20% | Segregado | 1,817 | 951.0 | 29 | 14 | 51.5% | 29,584 | 64.6% | 42,180 |
| 20% | Núcleo | 2,476 | 1,668.6 | 29 | 15 | 76.7% | 42,147 | 92.0% | 52,479 |
| 30% | Segregado | 0 | 0 | 43 | 22 | 27.0% | 19,409 | 42.4% | 34,995 |
| 30% | Núcleo | 1,746 | 1,218.2 | 43 | 22 | 69.8% | 40,728 | 88.9% | 52,479 |

![Comparación de escenarios](figures/fig_share_of_target_es.png)

*Porcentaje de la meta CHW de cubierta principal en cada escenario. Las líneas punteadas son la mediana y el mejor vuelo real.*

## 5. Cómo leer los resultados

1. **Solo flor: manda el peso.** El avión llega a 52,478 kg con un payload de 52,480 y con 90.4% del volumen usado. Sin el tope de peso, la misma regla llenaría 93.1% del volumen y 101.1% de la meta, pero el avión pesaría 53,558 kg. Con las cajas supuestas, el 767 está casi balanceado entre peso y volumen.
2. **Segregado pierde mucho.** Un PAG con dos pallets pesa 904 kg y usa 27.6% de su volumen. Ese mismo PAG con flor pesaría unos 1,722 kg y facturaría unos 2,100 kg. Con 30% de arándano no queda flor en cubierta principal.
3. **Núcleo recupera casi todo.** Un PAG con dos pallets al centro todavía lleva 51 cajas full y 20 medias cajas alrededor. En los tres escenarios de núcleo el armado se corta por payload.
4. **El arándano compite por peso.** Como el payload ya está al tope, cada kilo de arándano reemplaza un kilo de flor y el avión factura menos. Con 10% de arándano en núcleo quedan 452 FE de flor abajo. La hipótesis del "lastre" no aplica tal cual al 767 con estos supuestos. Coincide con lo que dijo Elite en octubre: el arándano por aire está limitado por peso.
5. **Centro de gravedad.** Como mucho dos de los 22 PAG por escenario quedan fuera de la tolerancia de 10%: el PAG del pallet parcial en segregado y el último PAG que recibe flor cuando el armado se corta a medias. Ninguna otra restricción se viola.

## 6. Lo que todavía no se puede afirmar

* **No es un ahorro proyectado.** El 98% sale de cajas modulares que apilan sin huecos y de un pool que siempre tiene la caja que conviene. La diferencia con la mediana real (81%) equivale a unos 7,900 kg de CHW por vuelo en cubierta principal, pero es un techo, no una proyección.
* **La comparación con el armado actual es indirecta.** Se compara contra el llenado histórico, no contra un rearmado de esos mismos vuelos con sus cajas reales.
* **El "orden de llegada" no sirve como método actual.** Se probó alimentar las cajas en orden aleatorio, sin ordenar. Carga entre 71% y 73% de la meta, menos que el 81% real, así que la regla simulada es peor que los armadores de verdad y compararse contra ella inflaría la mejora.
* **Un solo peso por FE.** Todas las cajas de flor tienen la misma densidad. Como el payload es lo que manda, los pesos reales por producto pueden cambiar el resultado.

## 7. Diferencias con las columnas de referencia del Excel

Para Pedro, que armó el set:

| Escenario | CHW avión de referencia (Excel) | CHW avión del heurístico | Por qué difieren |
|---|---|---|---|
| E00_FLOR | 64,707 | 63,876 | El heurístico se corta por payload |
| E10_SEG | 54,534 | 56,968 | El heurístico usa 7 PAG de arándano, no 8, y llena más los PAG de flor |
| E10_NUC | 64,141 | 62,463 | Payload |
| E20_SEG | 46,423 | 48,487 | 14 PAG de arándano, no 15 |
| E20_NUC | 63,776 | 61,050 | Payload |
| E30_SEG | 38,312 | 38,312 | Coinciden |
| E30_NUC | 63,410 | 59,631 | Payload |

* **Un PAG menos de arándano en SEG.** El pallet parcial es bajo (57 cm) y entra al lado de un pallet completo, bajo la primera banda del contorno. Por eso 15 pallets entran en 7 PAG y no en 8.
* **El pool de flor quedó corto en E20_SEG.** Como sobra un PAG, el heurístico cargó todas las cajas del pool y el último PAG quedó al 87%. El 64.6% de ese escenario está apenas subestimado. Conviene subir la holgura del pool en los escenarios SEG.
* **No están cubiertos** los modos BASE (arándano abajo con flor encima) ni el núcleo con flor encima (S20_NUC_TOP).
* **Origen del modo núcleo.** El Excel dice que lo pidieron los advisors, pero no aparece en las notas ni en las transcripciones de las reuniones. Hay que confirmarlo antes de escribirlo así en el D3.

## 8. Cómo correrlo

Desde la carpeta `uld_planner`, con el entorno instalado (ver `README.md`):

```bash
.venv/bin/python -m uld_planner scenarios --png
```

En Windows el intérprete es `.venv\Scripts\python`. El comando corre todos los escenarios cubiertos y deja en `uld_planner/outputs/scenarios/`:

* `summary_size.md`: la tabla de resultados.
* `<escenario>_size.html`: reporte con la imagen de cada PAG.
* `<escenario>_size/PAGxx.png`: una imagen por PAG.

Opciones útiles: `--payload 53000` cambia el payload; `--core 1` prueba un pallet por PAG en modo núcleo; `--order arrival --seeds 10` corre el orden de llegada con diez sorteos. Los tests se corren con `.venv/bin/python -m pytest`.

## 9. Pendientes y decisiones del equipo

1. **Payload del manuscrito:** 52,480 kg (público) o 53,000 kg (lo que dijo Elite). Con 53,000, solo flor pasa de 98.2% a 99.6%.
2. **Confirmar con Elite** cómo se angosta el contorno y la configuración del pallet de arándano.
3. **Medidas reales de cajas.** Es lo que más cambia los resultados; el pedido a Elite sigue sin respuesta.
4. **Introducción del manuscrito:** el resultado matiza el argumento del "lastre" del D1.
5. **Paso 1 de la metodología:** falta decir en el D3 qué se mapeó del proceso actual después de la reunión de octubre.
6. **Próximos pasos técnicos:** gap contra el modelo exacto en instancias de 10 a 100 cajas, versión con puntos extremos, rearmar vuelos históricos con sus cajas reales, modo de arándano abajo y etapa 2 (posición de cada PAG en el avión).
