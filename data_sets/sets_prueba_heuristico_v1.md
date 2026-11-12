# Sets de prueba para el heurístico (v1, revisado 7-nov-2026)

Entregable: `sets_prueba_heuristico_v1.xlsx` + `sets_prueba_heuristico_v1_csv.zip` (items, pallets_arandano, posiciones_767, contorno_pag, escenarios, demanda). Construido sobre `Arandano_cajas_pallets_heuristicos.xlsx`, `insumo_palletizado_v1.xlsx` y cruzado contra `analisis_buquets_guias_v1_2.xlsx`. Lo programa otro compañero; Pedro le pasa la data.

## Decisiones de diseño
- Avión: 767-300F, configuración CAO del 767.xlsx (64,707 kg CHW por suma de posiciones; el archivo dice 64,694). Único avión con datos del sponsor. No confirmado que los vuelos no-5Y sean 767 (Avianca opera también A330F).
- % de arándano sobre kg CHW del avión completo (decisión de Pedro). Arándano CHW = peso bruto.
- Alcance geométrico: solo 22 PAG de cubierta principal. Todo el arándano va ahí. Resto (18,903 kg CHW) = flor fija a su meta.
- Arándano = pallet armado rígido. Cajas fijas por formato, iguales entre modos.
- Flor = pool opcional = volumen utilizable según modo + 5%. Mix físico real (F 22.4%, H 41.4%, Q 31.2%, T 3.9%, O 1.1%).
- Escenarios: E00 100% flor; 10/20/30% × {SEG, NUC (núcleo rodeado de flor, margen 25 cm), BASE (pallets bajos + flor arriba)}; sensibilidad S20 18 oz y NUC con flor encima.

## Correcciones de la revisión (7-nov)
1. Las columnas de referencia (CHW y peso estimado) ignoraban el modo. Ahora: SEG solo cuenta flor en PAG no-arándano; NUC sin flor encima pierde la columna sobre cada pallet (aprox.). Cambió la conclusión de peso.
2. Contorno PAG: se modela asimétrico (anclado al borde interior), porque la cubierta del 767F (39.8 m, 24 pallets 88×125 longitudinales) obliga a 2 PAG a lo ancho. INTERPRETACIÓN a confirmar.
3. Utilización real: mediana 81% (no 83%) de 24 agrupaciones no-5Y; máx 93% (60.0 t CHW, 49.3 t brutas).
4. Payload: rango público 52.5 (Boeing) – 54 t.

## Hallazgo (CÁLCULO, a validar)
- 100% flor a meta CHW ≈ 53.4 t brutas: al límite del payload. Mejor vuelo real 49.3 t.
- SEG: cabe en peso, pero CHW de referencia cae a 54.5 / 46.4 / 38.3 t (10/20/30%). E30_SEG ocupa las 22 PAG con arándano.
- NUC: al límite de peso, CHW ~63-64 t (similar a solo flor).
- BASE y NUC con flor encima: exceden payload desde 20% aun con llenado real.
- Implicación: el heurístico necesita restricción de peso total; la hipótesis del "lastre" no aplica tal cual al 767.

## Supuestos clave
- Cajas de flor (SUPUESTO, calibradas a 104,440 cm³/FE): F 100×50×21, H 100×25×21, Q 100×25×10.5, T 100×33×10.5, O 100×12.5×10.5. Peso = factor × 14.35 kg/FE.
- 18 oz: 12 cajas/nivel (Expofresh). Compresión proxy 27 kg.
- Pendiente: payload real desde BOG, tara ULD, medidas reales de cajas, anclaje del contorno, tipo de avión por vuelo.
