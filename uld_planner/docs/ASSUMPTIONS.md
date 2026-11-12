# Assumptions register

Last updated: 10 November 2026.

This register lists every input of the ULD planner that the sponsor's data does not provide, the value the tool uses, where that value comes from, and what changes if it is wrong. It covers the data gaps listed in Section 5 of `CAPSTONE_CONTEXT.md` and the open questions to the sponsor. The research notes behind the aircraft and ULD values are in `research/767_capacity/` of the capstone folder (outside this repository):

* `01_deck_layout_and_capacity.md`: deck layouts, volumes and weights of the 767 freighter family.
* `02_weight_and_balance.md`: datum, mean aerodynamic chord, balance arms, position and zone limits, center of gravity and lateral limits.
* `03_uld_contours.md`: build heights, contour profiles and ULD specifications.
* `04_operators_bog_mia.md`: carriers behind the flight codes and air waybill prefixes in the sponsor's records.

**Status codes.**

* **Sponsor:** stated by the sponsor in a meeting.
* **Reference:** taken from a public primary source (manufacturer, regulator, airline manual or brochure).
* **Secondary:** taken from a thesis, a trade publication or a reproduction; usable with care.
* **Derived:** computed by the team from sourced values or from the sponsor's records.
* **Assumption:** chosen by the team where no source exists. Each one names what would replace it.

Values are in centimeters, kilograms and meters unless stated otherwise. Where two sources disagree on a weight limit, the tool uses the lower value.

## 1. Which aircraft

| Item | Value used | Status | Source and comment |
|---|---|---|---|
| Aircraft type | Boeing 767-300 freighter for every flight | Sponsor plus assumption | The sponsor confirmed the 767 (reported by M. Gianni, 11 October 2026). The records do not name the aircraft. |
| Carriers behind the flight codes | 5Y Atlas Air; QT Tampa Cargo (Avianca Cargo); L7 LATAM Cargo Colombia; CSB and "21" 21 Air; M7 mas; W8 Cargojet; M2 not identified | Reference | FAA JO 7340.2P and the IATA code search (note 04). In the records, every CSB and "21" waybill carries prefix 681 and every M2 and W8 waybill carries prefix 592, so each pair is one carrier (team analysis). |
| Aircraft actually flown | Not a single type. US DOT T-100 data show Atlas flying both 747 and 767 freighters from Bogotá to Miami in 2025 and 2026, and Avianca Cargo flying only the A330-200F on that route. LATAM Cargo Colombia, Amerijet and 21 Air fly 767s. | Reference (T-100); Secondary for 21 Air | Note 04. This explains why the flights coded 5Y carry about 567 m3 of Elite's cargo alone: they are probably 747s. |
| Consequence for planning historical flights | Every flight is rebuilt on the 767 layout. For flights coded 5Y and QT, the result measures what a 767 would take, not what flew. | Assumption | Replace with the type per flight once the sponsor or carrier confirms it. |
| Flights to Los Angeles | The two flights coded M7 8356 and M7 8372 carry the only waybills that arrive at LAX | Derived | Sponsor records; consistent with mas flying Bogotá to Los Angeles (note 04). Planned on the same 767 layout. |

## 2. Aircraft capacity and layout

| Item | Value used | Status | Source and comment |
|---|---|---|---|
| Payload | 53,000 kg, including ULD tare | Sponsor | N. Montoya, meeting of 20 October 2026. Boeing (2008) gives a revenue payload of 53,660 kg (767-300F) and 52,625 kg (767-300BCF). |
| Volumetric capacity | 57,000 kg volumetric, that is 342 m3 at 6,000 cm3/kg | Sponsor | Same meeting. Boeing (2008) and Atlas Air give 336.5 m3 for the main deck, close to this figure. |
| Main deck layout | 24 positions of 88 x 125 in: 22 side by side (A2L/R to A12L/R) and A1 and A13 loaded across the aircraft | Reference | Boeing (2008); Amerijet (2024, 767-300 BDSF, configuration A); Cargojet (2021). Amerijet also publishes a 26 position layout of 88 x 108 in; which layout Elite's carriers use is unknown. |
| Lower deck layout | 4 forward pallets of 96 x 125 in (11P, 12P, 21P, 22P) and 7 aft LD8 rows (31 to 34, 41 to 43); bulk hold not modeled | Secondary | Wolfová (2026) and the Atlas Air 767-300BCF loadsheet (NTSB docket DCA19MA086). Boeing (2008) gives 4 pallets plus 14 LD2 for the BCF, the same space. The factory 767-300F (7 pallets plus 2 LD2) is not modeled because its aft positions have no public balance arms. |
| Position height limits | 243.8 cm side by side; A1 193 cm; A13 200 cm (netted pallets) | Reference | Amerijet (2024); Boeing (2008) reduces the end positions to 79 in (200.7 cm). |
| Position weight limits (gross) | Side by side 3,429.16 kg; row 6 3,701 kg; row 7 4,626.64 kg; A1 2,072 kg; A13 1,975 kg; lower deck pallets 5,102 kg; LD8 rows 2,448 kg | Reference (Amerijet) and Secondary (Wolfová) | Lower of Amerijet (2024) and Wolfová (2026, from Boeing's Loading Schedule Substantiation). |
| Row limits, left plus right | 4,853 kg; 6,803 kg for row 7 | Reference and Secondary, in agreement | Both sources give 10,700 lb and 15,000 lb. Amerijet treats rows 6 and 7 as heavy; Wolfová only row 7; the tool uses row 7. |
| Zone and cumulative limits | Thirteen zones combining main and lower deck positions (for example A2 = A2L + A2R + 11P, 8,001 kg) and cumulative limits from the nose (2,072 to 40,430 kg) and from the tail (1,975 to 40,993 kg) | Secondary | Wolfová (2026) Tables 7 and 8, from Boeing's Loading Schedule Substantiation for one operator. The within row asymmetry table of the same document is not modeled. |
| Balance arms | Meters aft of the leading edge of the mean aerodynamic chord (LEMAC): A1 at minus 18.039 to A13 at 19.528; lower deck 11P at minus 15.613 to row 43 at 14.996 | Secondary, cross checked | Wolfová (2026) Table 1; consistent with the Atlas Air 3591 loadsheet (note 02, Section 7). |
| Mean aerodynamic chord | 6.0325 m (237.5 in) | Reference | FAA TCDS A1NM Rev. 41. LEMAC at balance arm 913.2 in in the thesis frame (secondary). |
| Lateral arms | Plus or minus 1.138 m for side by side pallets; 0 for A1, A13 and the lower deck | Secondary | Wolfová (2026). |
| Lateral imbalance limit | 23,042 kg·m | Reference | Atlas Air 3591 loadsheet, 2,000,000 in·lb; the same value in Wolfová (2026). The earlier placeholder was 3,000 kg·m. |
| Center of gravity limits | Cargo center of gravity between 7% MAC (0.422 m aft of LEMAC) and 35% MAC (2.111 m), steered to 27% MAC (1.629 m) | Reference for the limits on one flight; Secondary for the target; Assumption for applying them to cargo alone | The 7% and 35% limits are printed on one Atlas loadsheet at light weights; the certified envelope is not public. The 27% target is the operator practice reported by Wolfová (2026). Applying aircraft limits to the cargo alone treats the empty aircraft and fuel as balanced at the target, because their arms are not public. |
| Status of the aircraft file | Public sources, not the carrier's weight and balance manual | Assumption | Every plan carries a warning. Replace with the carrier's AHM560 values. |

## 3. ULDs and contours

| Item | Value used | Status | Source and comment |
|---|---|---|---|
| PAG base | 317.5 x 223.5 cm | Reference | Boeing (2003d); VRR (n.d.). |
| Main deck side by side contour | 243.8 cm high; only the outboard side tapers: full 223.5 cm width up to 108.4 cm, 200.9 cm at 157.5 cm, 162.3 cm at 207.7 cm, 116.3 cm at the top | Reference | Avianca Cargo (n.d.) drawing; Amerijet (2024) and ANA Cargo (2019) agree within 1 to 2 in. Usable volume 14.96 m3 per position in the tool. The earlier contour (205 cm, symmetric chamfers from 135 cm) is withdrawn. |
| Main deck side by side contour, sponsor file (`PAG_MD767_ELITE`) | Usable base 303 x 210 cm, 254 cm high, in four bands: 210 cm wide up to 119 cm, 187 cm up to 157 cm, 150 cm up to 210 cm, 107 cm up to the top; 13.56 m3 | Sponsor values through the team's test set; anchoring is an assumption | The sponsor's file `767.xlsx` as transcribed in `sets_prueba_heuristico_v1.xlsx` (sheet Contorno_PAG, 7 November 2026); the sponsor file itself was not read in this repository. The volume equals the sponsor's chargeable weight target per position (2,082 kg) with its 7.9% shape loss. Anchoring every band to the inboard edge, so that only the outboard side steps in, is the team's interpretation and must be confirmed. Used by the test scenarios; the aircraft file still uses the public contour above. |
| Nose and tail contour | 200.7 cm high; 311 cm usable along the 125 in side up to 109.2 cm, narrowing on both sides to 184 cm at the top | Reference, with a team simplification | Amerijet (2024). The drawn curve is replaced by a straight chamfer of 63.5 cm per side. |
| Height datum | Heights measured from the top of the pallet base | Assumption | No source says whether the 96 in starts at the floor or at the base (note 03, gap 2). If it starts at the floor, every contour loses about the base thickness. |
| Lashing rim | 2.5 cm per side of the base | Assumption | No source; Amerijet's drawings imply 1 to 3 cm (derived), ANA's internal dimensions about 8 cm. |
| PAG rating and tare | 6,804 kg; 105 kg | Reference | VRR (n.d.) A7 load case; Boeing (2003d). The position limit binds first on the 767. |
| Lower deck pallet | PMC 317.5 x 243.8 cm, rectangular build 162.6 cm high, tare 120 kg | Reference | Boeing (2008), ANA Cargo (2019); Boeing (2003f). The earlier 160 cm with chamfers is withdrawn. |
| LD8 container | Base 243.8 cm, overall 317.5 cm, depth 153.4 cm, height 162.6 cm, 2,450 kg, tare 127 kg | Reference | Boeing (2003h). |
| Height of the angled side of LD2 and LD8 | 42.2 cm | Assumption, low confidence | Not published. Derived from an unlabeled 47.4 in dimension on Cargojet's (2021) LD2 drawing. |
| Main deck PMC | Only on centerline or transverse layouts, not side by side | Reference | Amerijet (2024), Boeing (2008). Kept in the catalog as PMC_MD767 for other layouts. |

## 4. Boxes

| Item | Value used | Status | Source and comment |
|---|---|---|---|
| Dimensions of the 35 dimensioned aliases | Parsed from the alias name | Derived | Team analysis of `shipment_detail.xlsx`; covers 32.4% of boxes. |
| Dimensions of the other 55 aliases | Proxy shape per denomination (most shipped dimensioned alias), height calibrated per flight to the billed volume | Assumption | The calibration inflates the imputed boxes by a factor of 1.11 to 1.36 per flight. |
| Volume of the 13 most shipped aliases without dimensions | Estimated from billing (non negative least squares on 264 waybills; 90% intervals within 12.5%) | Derived, not yet used by default | `outputs/alias_estimates_from_billing.csv`. Full boxes without dimensions hold about 92 to 105 L against the 70 L proxy. The team asked the sponsor to measure these boxes first (`Solicitud_medidas_cajas_Elite.xlsx`). |
| Weight per box | Waybill gross weight spread over its boxes in proportion to volume | Assumption | No line level weight. A regression by alias gives 117 to 159 kg/m3 for the main boxes, so a uniform density per waybill is a fair approximation (error 6.0% against 4.75%). |
| Maximum weight of a flower box | 16 kg | Sponsor | Meeting of 20 October 2026. |
| Orientation | Upright: boxes turn around the vertical axis only | Assumption | To confirm with the box master (request 2 to the sponsor). |
| Load on top of a box | Not limited | Assumption | The parameter exists (`max_load_on_top`) but there is no crush data. |
| Wet and dry pack | Same treatment | Derived | Wet pack share does not change waybill density (data report, Section 5) and does not change weight per box consistently (regression, 29 October 2026). Whether wet boxes may travel on their side is a question for the sponsor. |

### Boxes and parameters of the test scenarios

The command `scenarios` reads every value from the team's workbook `sets_prueba_heuristico_v1.xlsx`, which flags its own assumptions. Those that shape the results:

| Item | Value used | Status | Source and comment |
|---|---|---|---|
| Flower boxes | F 100 x 50 x 21, H 100 x 25 x 21, Q 100 x 25 x 10.5, T 100 x 33 x 10.5, O 100 x 12.5 x 10.5 cm; weight 14.35 kg per full box equivalent | Assumption | Workbook, sheet Items: modular shapes calibrated to the volume per full box equivalent of the waybills. They stack without gaps, which favors any column rule; real dimensions are requested from the sponsor. |
| Flower pool | Physical mix of the records (F 22.4%, H 41.4%, Q 31.2%, T 3.9%, O 1.1%), sized to the free volume plus 5% | Derived and assumption | Workbook, sheet Escenarios. The pool is a ceiling: the heuristic loads what fits. |
| Blueberry pallet | Built pallet 120 x 103 x 151.6 cm, 452 kg (240 cartons of 12 x 125 g); a rigid unit on the floor, nothing stacked on it | Sponsor (height and carton count) and assumption | Workbook, sheet Pallets_arandano. |
| Blueberry core | At most 2 pallets per contour, side by side along the length, at least 25 cm of floor between the core and the usable edges, no flowers on top | Assumption | Workbook, sheets Parametros and Modos. The tool centers the core on the base. Whether the mode was asked for by the advisors, as the workbook says, is not in the meeting notes of the capstone folder; confirm before citing it that way. |
| Payload in the scenarios | 52,480 kg, no ULD tare counted against it; the rest of the aircraft (18,903 kg of chargeable weight) is taken full of flowers at 137.4 kg/m3, about 15,586 kg gross | Reference and assumption | Workbook, sheet Parametros. The aircraft file uses the sponsor's 53,000 kg with tare; `--payload` reruns a scenario with another value. |
| Real fill used for comparison | Median 81% and best 93% of the chargeable weight target, 24 groupings of flights not coded 5Y | Derived | Workbook, sheet Supuestos_pendientes; computed by the team from the sponsor's records. |

## 5. Blueberries

| Item | Value used | Status | Source and comment |
|---|---|---|---|
| Carton | 40 x 30 x 10 cm, 2.3 kg gross, 2.04 kg net (12 x 6 oz) | Reference for the net weight; Assumption for the rest | FreshPlaza (2024); the sponsor said standard fruit cartons. |
| Quantity on a flight | A scenario input (3,000 trays in the examples) | Assumption | No blueberry records. The sponsor's guidance is about 5% blueberries and 95% flowers (meeting 9). |
| Mixing with flowers | Allowed in the same contour, with whole layers of blueberries at the bottom | Assumption | Compatibility rules are request 4 to the sponsor. |
| Priority | Flowers first; blueberries take the space left (residual policy) | Sponsor and Delivery 2 | Section 3.3 of Delivery 2. Reserved and weighted policies are available as alternatives. |

## 6. Loading rules

| Item | Value used | Status | Source and comment |
|---|---|---|---|
| Support | At least 80% of the base of a box rests on the floor or on boxes below | Assumption | Team choice. |
| Center of gravity of a contour | Within 10% of the base length and width around the base center | Assumption | Paquay (2017) treats it as a hard constraint without a value. |
| Objective in fixed capacity | Full box equivalents loaded | Delivery 2 | Section 3.3; prices are not in the data. |
| Third party cargo | Mixed freely with Elite's boxes | Assumption | Third party boxes are inside the shipment lines (Bloomstar alone is 12% of the full box equivalents). Whether they may be rearranged is request 6 to the sponsor; the tool has no segregation rule yet. |
| Destinations | Boxes going on to Madrid share contours with boxes for Miami | Assumption | 0.6% of the full box equivalents. To confirm with the sponsor. |

## 7. Timing of information

| Item | Value used | Status | Source and comment |
|---|---|---|---|
| When the box list is known | The whole manifest is known before the build (offline plan); the online study simulates the opposite case | Assumption | `Fecha_Ingreso_Despachos` falls on or before the flight list date for 93% of the full box equivalents, which suggests the manifest exists the day before departure, if the field means what its name says (to confirm). |
| Arrival order at the airport | Random in the online study | Assumption | The sponsor said cargo does not arrive in order (meeting of 20 October 2026). No arrival timestamps exist in the data. |

## 8. Billing

| Item | Value used | Status | Source and comment |
|---|---|---|---|
| Volumetric divisor | 6,000 cm3/kg | Reference, supported by the data | Industry standard. Matches the seven fully dimensioned waybills, and the volume regression recovers the three most shipped dimensioned boxes within 0 to 5% on about 100 waybills each. |
| Consolidated billing of flowers and blueberries | Chargeable weight computed on the combined shipment | Assumption | Only applies if both are billed together; to confirm with the sponsor and the agencies. |

## 9. What would replace the assumptions, in order of impact

1. The weight and balance data of the carrier that flies the sponsor's cargo (positions, arms, limits, envelope, empty weight and fuel indices), and the aircraft type per flight.
2. The measurements of the 13 box aliases in the request workbook, then the rest of the box master.
3. Blueberry cartons, densities, quantities and the rule for mixing with flowers.
4. The build height datum and the lashing rim used by the handling agent in Bogotá.
5. Whether third party cargo and transfer cargo may be mixed.

## References

Amerijet International Airlines. (2024). *767-300 BDSF cargo loading configurations* [PDF]. https://amerijetprod.wpenginepowered.com/wp-content/uploads/2024/12/B767-300-load-configurations.pdf

ANA Cargo. (2019). *Dimension guide* [PDF]. https://www.anacargo.jp/en/int/specification/pdf/ANA_DG2019_06.pdf

Avianca Cargo. (n.d.). *Oversized and overweight cargo* [Brochure]. Retrieved October 29, 2026, from https://www.aviancacargo.com/downloads/oversize_eng.pdf

The Boeing Company. (2003a). *Pallets and containers: ULD specifications, LD-1 and LD-2* (TBC-LL-0033F). https://files.supersite.aruba.it/media/24307_0e011e62c8ab8a221bfb809efbd3a614d2e5b516.pdf

The Boeing Company. (2003d). *Pallets and containers: ULD specifications, LD-6 and LD-7 P1P pallet* (TBC-LL-0037F). https://files.supersite.aruba.it/media/24307_c1669514383f20232421ab3d35b3166e78e8119c.pdf

The Boeing Company. (2003f). *Pallets and containers: ULD specifications, LD-9 P6P pallet and Demi AYY* (TBC-LL-0043F). https://files.supersite.aruba.it/media/24307_14c67f236d64e59e49903227845fbe50a2153aca.pdf

The Boeing Company. (2003h). *Pallets and containers: ULD specifications, LD-8 and LD-9 AAP* (TBC-LL-0039F). https://files.supersite.aruba.it/media/24307_de7c6c00cbe78080762e0e6c70d4bd194b9184a5.pdf

The Boeing Company. (2008). *Boeing 767-200SF and 767-300F/-300BCF* [Presentation slides]. https://files.supersite.aruba.it/media/24307_d595b3b4d2275a7e2e52665375071b6e90ba5552.pdf

Cargojet. (2021). *Aircraft configuration and loading specifications: B767-300ER*. Retrieved October 29, 2026, from https://cargojet.com/containers/

Federal Aviation Administration. (2024). *Type certificate data sheet A1NM: Boeing 767-200, 767-300, 767-300F, 767-400ER, 767-2C* (Rev. 41). https://drs.faa.gov/browse/excelExternalWindow/DRSDOCID150834703020240822132731.0001

Federal Aviation Administration. (2026). *FAA Order JO 7340.2P, Contractions*, Change 3, Chapter 3, Section 3. https://www.faa.gov/air_traffic/publications/atpubs/cnt_html/chap3_section_3.html

National Transportation Safety Board. (2020). *Operational factors, attachment 4: Weight and balance information* (Docket DCA19MA086). https://data.ntsb.gov/Docket/Document/docBLOB?ID=8720539&FileExtension=pdf&FileName=DCA19MA086%20Attachment%204%20-%20Weight%20and%20Balance%20Information%20(FINAL)_Redacted-Rel.pdf

U.S. Department of Transportation, Bureau of Transportation Statistics. (2026). *T-100 segment (all carriers)* [Data set; 2025 and January to July 2026]. TranStats. https://www.transtats.bts.gov/

VRR. (n.d.). *PAG air cargo pallet: Dimensions and size*. Retrieved October 29, 2026, from https://vrr.aero/products/pag-pallet/

Wolfová, T. (2026). *Návrh optimálního rozmístění nákladu na ložné ploše letounu B767-300F* [Optimization of cargo load distribution on the cargo deck of the Boeing 767-300 Freighter] [Master's thesis, VŠB Technical University of Ostrava]. http://hdl.handle.net/10084/159793

Delivery 2 references used above (Paquay, 2017) and FreshPlaza (2024) are listed in `DOCUMENTATION.md`, Section 15. The full entries for the airline guides, Boeing documents and code registries are in the four research notes. The thesis repository lists Wolfová's work as issued in 2025; check the year before citing it in a deliverable.
