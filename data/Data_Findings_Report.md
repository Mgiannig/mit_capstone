# Elite Flower data: findings report

**Files reviewed:** `flight_list.xlsx`, `awb_detail.xlsx`, `shipment_detail.xlsx`
**Coverage:** 26 January to 30 April 2026
**Date of analysis:** 16 September 2026

Every figure below was recomputed from the source files and then re-verified independently from the raw workbooks by a second pass. Where a claim rests on an assumption rather than on the data, the assumption is stated. Nothing here is estimated or filled in.

---

## 1. What we received

| | flight_list | awb_detail | shipment_detail |
|---|---|---|---|
| Rows | 264 | 483 | 84,082 |
| Columns | 3 | 24 | 70 |
| Grain | one air waybill | air waybill by customer | one packing line |

The three files describe the same 264 air waybills. Key integrity is perfect: every waybill appears in all three files and there are no orphan records in any direction. That is unusual and worth saying plainly, because it means the three tables can be joined without cleaning.

Within `awb_detail` the columns prefixed `AWB_` are the totals for the whole waybill and are constant across its rows, while the unprefixed columns are that customer's share. The shares sum back to the totals exactly for full boxes and gross weight on all 264 waybills, and for volumetric and chargeable weight on 263 of 264, the exception being waybill 369-99278244 which is out by 0.01 kg.

The material is the product of 25 shipping days, 35 flight instances and 264 waybills carrying 243,446 boxes.

---

## 2. The headline finding: this cargo is volume limited, and we can now say by how much

Chargeable weight equals the greater of gross weight and volumetric weight in all 483 rows, which confirms the standard air freight billing rule applies here.

Volumetric weight exceeds gross weight on **254 of the 264 waybills, or 96.2 per cent**. Only 9 waybills are weight limited. The median ratio of volumetric to gross weight is **1.216**.

Across the whole period:

| | kg |
|---|---|
| Gross weight actually flown | 1,829,396 |
| Volumetric weight | 2,218,790 |
| Chargeable weight | 2,220,556 |
| **Difference between chargeable and gross** | **391,160** |

**17.6 per cent of everything Elite pays to fly is air.** That is 391 tonnes of chargeable weight over three months that corresponds to no physical product. This is the quantified version of the premise in our introduction, and it is now measured rather than asserted.

Average cargo density is **137.4 kg per cubic metre**, against a break even of 166.7 kg per cubic metre at which gross weight would start to drive the charge instead of volume. To close that gap, average density would have to rise by **21 per cent**. The density distribution is tight, with an interquartile range of 130 to 146 kg per cubic metre, which means the problem is structural rather than driven by a few unusual shipments.

---

## 3. Physical volume can be derived, with one caveat

`awb_detail` gives volumetric weight but never gives volume. The two are related by the airline's volumetric divisor. The standard air freight divisor is 6,000 cubic centimetres per kilogram.

Roughly a third of the box variants in `shipment_detail` carry their physical dimensions inside the `Alias` text field, for example `ELITE 70X50X20 FB FLAT`. Parsing those and summing box volume per waybill gives a way to test the divisor. On the seven waybills where every single box has parseable dimensions, the ratio of parsed physical volume to declared volumetric weight is:

- median **6,000.0**
- mean 5,999.9, standard deviation 51.6
- range 5,938.9 to 6,101.7

**The caveat matters.** Those seven waybills represent only 1.66 per cent of boxes shipped and draw on just two flat box products. The divisor is therefore consistent with the standard, and the match on the clean subset is close to exact, but it is not confirmed across the fleet. One further waybill, 729-94370990, has complete dimensions yet produces a ratio of 2,263, meaning its billed volumetric weight is 2.7 times the physical volume of the boxes named on it. That single waybill is either mislabelled or priced on something other than these dimensions, and it should be raised with the sponsor.

Subject to that caveat, physical volume in cubic metres equals volumetric weight multiplied by 0.006, which gives:

**Total volume shipped over the period: 13,312.7 cubic metres.**

This should be confirmed with the airline or the freight agent before it is used as a published figure. It is the single most valuable number in the dataset and the cheapest to verify.

---

## 4. The box taxonomy is larger and looser than the project brief assumes

### There are seven denominations, not four

The brief records Full, Half, Quarter and Eighth. The data contains seven, each with an unambiguous full box equivalence in the `eqPorFull` column:

| Code | Equivalence | Boxes shipped | Share of full equivalents |
|---|---|---|---|
| F | 1.000 | 54,536 | 42.8% |
| H | 0.500 | 100,809 | 39.6% |
| Q | 0.250 | 75,865 | 14.9% |
| T | 0.333 | 9,578 | 2.5% |
| O | 0.125 | 2,409 | 0.2% |
| S | 0.167 | 241 | 0.0% |
| K | 0.200 | 8 | 0.0% |

Third boxes, sixth boxes and fifth boxes exist and are not in our glossary. Third boxes alone account for 2.5 per cent of full box equivalents. The glossary in the context brief needs correcting.

The identity `Full_Despachadas = PiezasDespachadas × eqPorFull` holds in all 84,082 rows without a single exception, so full box equivalents are a clean derived quantity.

### The full box equivalent is a commercial unit, not a measure of space

This is the most consequential finding for the model. Using only boxes whose dimensions are known, the volume actually occupied per full box equivalent is:

| Denomination | Litres per physical box | Litres per full box equivalent |
|---|---|---|
| F | 69.7 | 69.7 |
| H | 49.1 | 98.2 |
| Q | 36.9 | 147.7 |
| O | 12.2 | 97.8 |
| S | 21.3 | 127.3 |
| T | not available | not available |
| K | not available | not available |

A quarter box equivalent occupies **2.1 times** the aircraft volume of a full box equivalent. A half box is 70 per cent of a full box by volume, not 50 per cent.

Any plan built on full box equivalents therefore understates the space consumed by small boxes by up to 110 per cent. Since the denominations are the unit the commercial team plans in, and small boxes are 17.6 per cent of the equivalents shipped, this is a real and recurring source of error in the current process. It also means we cannot use `Full_Despachadas` as the capacity variable in the packing model.

Neither T nor K has a single dimensioned variant, so the two denominations covering 2.5 per cent of equivalents cannot be measured at all yet.

### The same physical box is billed two different ways

The carton measuring 70 by 50 by 13 centimetres is coded as a Half box on 29,021 pieces and as a Full box on 192 pieces. The carton measuring 70 by 50 by 20 centimetres is coded as Full on 17,499 pieces and as Half on 8. The same physical object is being charged at twice or half the equivalence depending on the record. The volumes involved are small, but it shows the denomination is assigned by hand and is not a property of the box.

### Dimensions exist for only a third of the boxes

Of 90 distinct box aliases, 35 embed dimensions in their name, covering **32.4 per cent** of boxes shipped. The remaining two thirds, including everything named in words only such as `HALF ELITE WHITE` or `FULL JUMBO`, have no dimensions anywhere in the dataset.

Two parsing traps are worth recording. The alias `(SJ) QK GL 970X240X105` states its dimensions in millimetres while every other alias uses centimetres. Two aliases use an asterisk instead of the letter x as the separator. A box dimension master file from the sponsor would remove all of this.

The attached `box_variants.csv` lists all 101 alias and denomination combinations with parsed dimensions, volumes, and the count of boxes shipped, and marks explicitly which ones have no dimensions available.

---

## 5. There are no blueberries in this data

Every one of the 53 values in `Producto` and 37 values in `ProductoMaestro` is a flower or a foliage. An exhaustive search across all 70 text columns of `shipment_detail` and all columns of `awb_detail`, covering 45 berry, fruit and produce terms in English and Spanish, returned no product record of any fruit. The apparent matches are all customer names such as Berry Direct Corp and Bonanza Produce, a farm name, the colour blue, variety names such as Raspberry Brulee, and bouquet names such as Strawberries and Roses.

The product mix by boxes shipped is bouquets 72.5 per cent, roses 14.5 per cent, alstroemeria 3.2 per cent, and a long tail of other flowers.

**Consequence.** The ballast hypothesis is the centrepiece of our introduction and it cannot be tested with what we have. We need either blueberry shipment records or a written statement from the sponsor giving the density and box formats of the blueberry product.

As a partial substitute we tested whether packing type moves density, since wet pack boxes carry water and should be heavier. It does not. The correlation between the wet pack share of a waybill and its density is +0.018 with a p value of 0.77, and the difference between the highest and lowest wet pack quartiles is 0.4 kg per cubic metre with a p value of 0.91. Within flowers there is no density lever. That is an argument for the ballast idea rather than against it, but it is not a test of it.

---

## 6. What the data cannot support

**There is no aircraft, no unit load device and no capacity anywhere.** `flight_list` has three columns: date, flight number, waybill. There is no aircraft type, no deck, no loading position, no pallet or container identifier, no capacity figure. This is the binding gap. We can measure what was shipped but we cannot express it as a percentage of anything, so no utilisation baseline can be computed from these files as they stand. Without a container to pack into there is no level two model.

**Flight numbers are free text and 3.8 per cent cannot be resolved.** The 264 waybills carry 28 distinct flight strings which collapse to roughly 26 real flights. `5Y074` and `5Y0074` are the same flight written two ways, as are `21-7796`, `21 7796` and `217755`. Worse, `QT3020 Y QT3018` records two flights in a single field and `QT3018 1PARTE MEDIO` records part of one. Those two strings cover 10 waybills that cannot be assigned to a single flight at all.

**The three files disagree about the departure date.** `flight_list.date`, `awb_detail.Date_Departure` and `shipment_detail.FechaSalida` give 25, 24 and 27 distinct dates. Comparing the first two waybill by waybill, they agree on only 61 of 264, differ by one day on 111 and by two days on 92. Which field we choose changes which waybills fall into which flight. Two waybills even carry two different departure times within the same waybill, which cannot be right.

**No weight at line level.** `shipment_detail` has no weight column at all. Gross weight exists only at waybill and customer level across 483 rows. Weight per box cannot be derived, and weight per full equivalent varies between 8.4 and 54.4 kg across waybills. Centre of gravity and floor loading constraints cannot be built from this.

**No prices.** `PrecioUnidad`, `PrecioTotal` and `Exprice` are zero in all 84,082 rows. There is no revenue or margin figure anywhere, so an objective expressed in value rather than volume cannot be built yet.

**The customer dimension does not join below waybill level.** `shipment_detail.Cliente` has 103 values and `awb_detail.Customer` has 24, and only two names match exactly. `Consignee` is a four letter code with no overlap at all. A waybill carries a median of 8 clients in one file against 1 customer in the other. We therefore cannot attribute box lines to the freight customers, which limits how far we can model customer segregation inside a pallet.

---

## 7. Corrections to our own assumptions

1. **The period is two peaks and nothing else.** There are 25 shipping days across a 94 day window, with a 49 day gap between 7 February and 28 March. The data covers the Valentine's Day cluster in weeks 4 to 7 and the Mother's Day cluster in weeks 13 to 19. There is no low season in this sample, so it cannot produce an annual baseline and it cannot be used to compare peak against normal operations.

2. **Not everything goes to Miami.** Ten waybills arrive at Los Angeles rather than Miami. A further 628 lines across 36 waybills are destined for Madrid, and those 36 waybills are recorded as arriving in Miami, so Madrid is presumably reached onward from there. Our stated scope of Bogota to Miami covers most but not all of the file.

3. **Almost a quarter of the volume is not Elite's own cargo.** By volumetric weight, Elite accounts for 77.2 per cent and third parties for 22.8 per cent, spread across 23 distinct consolidation customers. The largest, Bloomstar, is 11.2 per cent of all volume on its own. Any rearrangement the model proposes touches other shippers' freight, which is a commercial constraint we have not yet discussed with the sponsor.

4. **The airline is unknown for 37 per cent of the freight.** `Airline` is null on 181 of 483 rows, and the gaps are structural rather than random: every waybill under prefixes 592 and 681 is unnamed. Where the field is populated the prefixes map cleanly, with 369 to Atlas, 729 to Avianca, 985 to LAN, 865 to Mas Air and 810 to Amerijet.

---

## 8. What the data does support well

- **Instance size for the packing model.** A waybill carries a median of 9 distinct box variants, 4 denominations, 3 product families, 8 clients and 18 delivery stores, with a maximum of 32 variants. This is the few types repeated many times structure, which is the favourable case for constructive packing heuristics.

- **Demand is genuinely exogenous.** Ordered quantity columns are all zero, but shipped quantities are complete and reconcile to the waybill totals. The model takes demand as given, which matches the sponsor's stated policy.

- **Density is stable and predictable.** An interquartile range of 130 to 146 kg per cubic metre means volume can be estimated from weight and vice versa with useful precision once the divisor is confirmed.

- **Flight size falls into two clear groups.** Volume on Elite's waybills per flight instance ranges from 105 to 643 cubic metres. Flights numbered 5Y average 567 cubic metres while every other prefix averages between 235 and 336. That is strong evidence of two aircraft families, though the data never names them. Note that this is total volume on Elite's waybills including consolidated third party cargo, not Elite's own volume, and it is not the flight's total load, since other shippers may be aboard.

- **Stem length drives box height.** `Grado` is dominated by 50, 55 and 60 centimetre grades, which is the natural driver of box dimensions and a sensible axis for any box standardisation proposal.

---

## 9. Data quality register

| Issue | Scale | Effect on the model |
|---|---|---|
| No aircraft, unit load device or capacity data | all 264 waybills | blocks the level two model entirely |
| Box dimensions missing | 67.6% of boxes | blocks the level one model for those variants |
| Duplicate rows with no unique key | 39,979 of 84,082 | see note below |
| Departure dates disagree between files | agree on 61 of 264 | flight assignment is ambiguous |
| Flight numbers as free text, two combined strings | 10 waybills unresolvable | those waybills cannot be assigned |
| Same carton coded under two denominations | 200 pieces | equivalence is unreliable as a unit |
| Millimetres in one alias, asterisks in two others | 3 aliases | parser traps, already handled |
| Airline unidentified | 181 of 483 rows | aircraft cannot be inferred |
| Full box equivalents disagree with waybill total | 52 of 264 waybills, 165.8 equivalents, 0.13% | small, but unexplained |
| `Destino` spelling variants and nulls | 694 null lines, 3 spellings of Miami | needs normalising |
| 15 constant columns, 1 fully null | includes all price fields | no revenue objective possible |

**A note on the duplicates, because the instinct is to remove them and that would be wrong.** 39,979 rows are exact duplicates across all 70 columns and no column is unique per row. We tested whether they are errors. Summing full box equivalents per waybill over all rows reconciles to the waybill totals with a median ratio of 1.000 and 212 of 264 waybills matching to within 0.01. Deduplicating first breaks the reconciliation completely: the median ratio falls to 0.828 and only 11 waybills match. The repeated rows are therefore real packing lines that happen to be identical in every recorded field. **This table must never be deduplicated.** It also means there is no way to distinguish a legitimate repeat from an ingestion error, which is a risk we carry.

---

## 10. What to ask the sponsor for next

In priority order.

1. **Aircraft type and configuration per flight**, with loading positions, position dimensions, maximum gross weight per position and the certified centre of gravity envelope. Without this there is no level two model. This is the one request that unblocks the project.

2. **A box dimension master file**: internal and external dimensions, tare weight and permitted orientations for all 90 aliases, not just the 35 that name their dimensions. Ask specifically for the T and K denominations, which have no dimensioned variant at all.

3. **Confirmation of the volumetric divisor** used by each carrier. One line of email. It converts our 13,312.7 cubic metres from an estimate into a measurement.

4. **Blueberry data**, or failing that a written statement of blueberry box formats and densities. Without it the ballast hypothesis stays a hypothesis.

5. **Low season shipment data**, ideally the same three files for a non peak month, so that a baseline can mean something.

6. **Clarification on three points**: which date field is authoritative for departure; how the two combined flight strings should be resolved; and whether the 22.8 per cent of third party consolidated volume is within the scope of what we are allowed to rearrange.

---

## Attachments

- `box_variants.csv`: all 101 alias and denomination combinations, with parsed dimensions where available, volume in litres, litres per full box equivalent, and boxes shipped. Rows with no dimensions are marked NOT AVAILABLE rather than left blank.
- `flight_summary.csv`: 35 flight instances with waybill count, boxes, full box equivalents, gross, volumetric and chargeable weight, estimated cubic metres, density and the share of chargeable weight that is air.

## Reproducibility note

All figures were computed with pandas from the three workbooks as delivered, with no manual edits. Derived volume uses a divisor of 6,000 cubic centimetres per kilogram, which is stated as an assumption wherever it is used. Every headline figure was recomputed independently from the raw workbooks in a separate verification pass, which corrected three errors in the first draft of this analysis: the count of fully dimensioned waybills, the labelling of flight volume as Elite only when it includes consolidated third party cargo, and the claim that all 264 waybills reconcile exactly when one differs by 0.01 kg.
