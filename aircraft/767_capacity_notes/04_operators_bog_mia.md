# 04. Operators on the Bogotá to Miami (BOG to MIA) flower corridor

Researched 29 October 2026 for the Elite Flower Group capstone. Scope: (1) identify the airline behind each flight code and air waybill (AWB) prefix in the shipment records (26 January to 30 April 2026); (2) fleet types of each operator and the type used on BOG to MIA; (3) published per flight volume or weight figures.

Reference keys such as [R3] point to Section 9, where every source has its URL. Source type: **Primary** = airline website, regulator, standards body, government statistics or fleet registry. **Secondary** = press, trade media, Wikipedia, directories, trackers (flagged each time). Confidence: High = a primary source states it directly; Medium = secondary sources that agree, or a primary source that is indirect; Low = one secondary source, or an unresolved conflict.

Nothing below says which aircraft flew a specific 2026 flight. Where the report gives aircraft types for BOG to MIA, they are carrier level counts from government statistics, not flight level facts.

---

## 1. Summary of findings

* **All flight codes resolve to a known operator except M2.** IATA lists two holders of M2 (a Miami based US carrier and a German business jet operator). No source ties either one to BOG to MIA freight. W8 is Cargojet, but no source shows Cargojet flying BOG to MIA.
* **"21" is very probably IATA designator 2I (21 Air LLC)**, with a digit 1 typed for the letter I. CSB is the same airline's ICAO designator (FAA list). IATA's own code search returns "21 Air LLC, United States, 2I". Check the raw records to see whether the field holds the digit or the letter.
* **5Y (Atlas Air) does not fly only 747s on BOG to MIA.** US DOT T-100 data show Atlas BOG to MIA departures in all three types: 747-400, 747-8 and 767-300/300ER (2025: 150, 61 and 148 departures; January to April 2026: 53, 24 and 59). Atlas's own blog posts say BOG flower flights use a 747 and that its 767 entered flower service on Medellín to Miami in January 2024. [R3, R5, R6, R7]
* **The corridor is not a single "767" corridor.** In T-100, QT (Avianca Cargo) flies only A330-200 on BOG to MIA, and mas (M7) lists only A330 freighters. The 767 is confirmed for L7 (LATAM Cargo Colombia), M6 (Amerijet) and part of Atlas. For 21 Air the 767 is confirmed by secondary sources only. [R3, R12, R20]
* **Carrier level average freight per BOG to MIA departure (T-100, 2025):** Atlas 747-400 about 89.4 t and 747-8 about 92.6 t; Atlas 767 about 41.3 t; LATAM Cargo Colombia 767 about 47.6 t; Amerijet 767 about 48.5 t; Avianca Cargo A330-200 about 59.2 t. These include every shipper and product, in gross weight. [R3, derived]
* **AWB prefixes:** 369 Atlas Air; 729 Tampa Cargo (Avianca Cargo); 985 LATAM Cargo Colombia (Lanco), not LAN Chile; 865 mas (MasAir); 810 Amerijet; 681 21 Air (company supplied profile only, Medium to Low); **592 could not be identified**. [R29, R30, R31, R33]
* **An AWB prefix is not the operating carrier.** Avianca Cargo's CEO says it leases aircraft from other airlines; FreightWaves reports Avianca books space on Amazon backhaul flights that 21 Air operates from BOG to MIA. A 729 waybill can therefore sit on a flight coded 2I. [R20, R26]

---

## 2. Table A: flight codes in the shipment records

| Code | Operator | Freighter types | Type on BOG to MIA | Source | Source type | Confidence |
|---|---|---|---|---|---|---|
| 5Y (5Y072, 5Y074, 5Y8569, 5Y8570, 5Y8572, 5Y8578, 5Y8735, 5Y8976) | Atlas Air, Inc. (IATA 5Y; ICAO GTI; callsign GIANT) | May 2025 investor deck: 17 747-8F, 39 747-400F, 4 747 Large Cargo Freighters, 13 777-200F, 5 767-300F (plus 5 passenger 747-400 and 5 passenger 767-300). A separate "Titan dry lease" column lists 5 777-200F and 20 767-300F. 113 aircraft in total. Deck also says its 747-8F and 747-400F fleet serves all high volume South American lanes and that 767 freighters mainly serve regional and domestic markets. | **Both 747 and 767.** T-100, BOG to MIA, class P (nonscheduled all cargo): 2025 = 150 departures coded 747-400, 61 coded 747-8, 148 coded 767-300/300ER. January to April 2026 = 53, 24 and 59. Atlas posts: all 40 BOG to MIA flights in the 2023 season were B747F; BOG flower flights use a 747 (2022 to 2024); first 767 flower flights were Medellín to Miami from 17 January 2024. | [R1], [R2], [R3], [R4], [R5], [R6], [R7] | Primary (FAA, IATA, DOT, Atlas) | High for the carrier level mix; none for any single flight. Fleet column reading: Medium (see note N1) |
| QT (QT3018, QT3020, QT3022, QT4012, QT4102, QT4222) | Tampa Cargo S.A.S., trading as Avianca Cargo (IATA QT; ICAO TPA; callsign TAMPA; FAA name Transportes Aereos Mercantiles Panamericanos S.A. (TAMPA)) | Avianca Cargo fleet page (undated): six A330-200F and one A330-300P2F. STAT Times (October 2025): nine A330 freighters, six A330F and three A330P2F, run with Avianca Cargo México. No 767 in its own fleet in any source read. | **A330-200 only.** T-100, class G (scheduled all cargo): 966 BOG to MIA departures in 2025; 304 in January to April 2026; no other type recorded. | [R1], [R2], [R3], [R14], [R23] | Primary (FAA, IATA, DOT, Avianca page); STAT Times is Secondary | High |
| M7 (M7 8356, M7 8372, M7 4716) | Aerotransportes Mas de Carga S.A. de C.V., now branded "mas", formerly MasAir (IATA M7; ICAO MAA; callsign MAS CARGA) | mas fleet page: A330-200P2F (payload 60,000 kg, total aircraft volume 570 m3) and A330-300P2F (60,000 kg, 669 m3). Wikipedia lists its 767s as retired in 2022 and 2023 (Secondary). | **No MIA leg is shown by any source.** mas's weekly schedule PDF (undated) lists BOG to NLU and BOG to LAX only: M7 6344 on Wednesdays (A330-300F) and M7 8372 on Saturdays (A330-200F, BOG 19:25, NLU 23:25, LAX 04:20 next day). M7 8356 and M7 4716 are not in that PDF. A Mexican carrier's BOG to MIA flights would not appear in T-100. | [R1], [R2], [R12], [R13], [R37] | Primary (FAA, IATA, mas); Wikipedia is Secondary | High for fleet; Low for route (see N4) |
| M2 (M2 0252) | **Unresolved.** IATA lists two holders: Sunrise Airlines Inc (United States, marked as a controlled duplicate) and MHS Aviation GmbH (Germany). The FAA lists ICAO MXS as Sunrise Airlines Inc. d/b/a Millon Express (Miami, FL). | Sunrise: no fleet source found. MHS Aviation: business jets and Dornier 328 types (Wikipedia, Secondary), so unsuitable for a 2,000 box freight flight. | No source. Not in T-100 (no M2 or MXS rows in 2025 or January to July 2026). | [R1], [R2], [R40] | Primary for holders; Secondary for MHS fleet | Low |
| 21 (21 7755, 21 7789, 21 7792, 21 7796) | Most probably IATA 2I = 21 Air LLC (Greensboro, NC; hubs Miami and Greensboro; FAA ICAO CSB; callsign CARGO SOUTH). IATA search: "21 Air LLC, United States, 2I" (controlled duplicate). | 21 Air's site says it provides the Boeing 767 (ACMI, CMI, charter); no counts. Secondary: FreightWaves (June 2025) 16 Boeing 767, six supplied by Amazon; Wikipedia (September 2026 text) 13 767 and 5 757. | **767 reported, not confirmed by primary data.** FreightWaves: 21 Air flies Amazon's daily MIA to BOG service (started 8 April 2025) with a 767-300 converted freighter; Avianca books northbound BOG to MIA backhaul space and said it would carry flowers. Aviation Week excerpt instead credits Avianca as operator (conflict, see N5). 21 Air has no rows in T-100. | [R1], [R2], [R8], [R20], [R21], [R34] | Primary (FAA, IATA, 21 Air); FreightWaves, Aviation Week, Wikipedia are Secondary | Medium for identity; Low to Medium for type |
| CSB (CSB7731) | 21 Air LLC (ICAO designator CSB; callsign CARGO SOUTH). | As above. | As above. | [R1] | Primary | High for identity (ICAO); type as above |
| W8 (W8 0244, W8 0252) | Cargojet Airways Ltd (IATA W8; FAA ICAO CJT, callsign CARGOJET; Canada) | Cargojet fleet page: 767-300ER, 767-200ER and 757-200ER (no counts). Wikipedia citing Transport Canada (June 2025, Secondary): 18 757-200PCF, 4 767-200ER/BDSF, 23 767-300ER/BDSF. | **No source shows Cargojet on BOG to MIA.** T-100: Cargojet had no BOG to MIA departures in 2025; its only Colombia or Ecuador flights in the data are 22 UIO to MIA departures in January 2025 (767-300/300ER, class P). Cargojet has no rows at all in the 2026 T-100 extract (January to July). Cargojet held a minority stake in 21 Air from 2021 until an April 2026 divestment agreement; no source links W8 flight numbers to 21 Air operations. | [R1], [R2], [R3], [R10], [R11], [R36] | Primary (FAA, IATA, DOT, Cargojet); Wikipedia is Secondary | High for identity; Low for route |
| L7 (L72818) | LATAM Cargo Colombia, legal name Linea Aerea Carguera de Colombia S.A. (IATA L7; ICAO LAE; callsign LANCO). BTS lists it as "Lan Colombia". | LATAM Cargo fleet page (footer 2023): 767-300F/BCF freighter block showing 20 units and 54,000 kg capacity, not labeled by operating subsidiary. STAT Times (October 2025): 20 767-300 freighters across LATAM Cargo Chile, Colombia and Brazil. Wikipedia (July 2026): 4 767-300ER/BCF and 2 767-300F for the Colombian subsidiary (Secondary). | **767-300/300ER.** T-100, class G: 1,373 BOG to MIA departures in 2025; 600 in January to April 2026 (926 to July); no other type recorded. | [R1], [R2], [R3], [R15], [R24], [R38] | Primary (FAA, IATA, DOT, LATAM Cargo page); STAT Times and Wikipedia are Secondary | High |
| M6 (not among the flight codes, but AWB prefix 810 appears) | Amerijet International (IATA M6; ICAO AJT; Miami hub) | All 767-300 dedicated freighter fleet (Amerijet, December 2025). Cargo Facts (February 2026, Secondary): eleven 767-300 freighters once the latest enters service. | **767-300/300ER.** T-100, class G: 730 BOG to MIA departures in 2025 (all scheduled); 238 in January to April 2026. Amerijet press (2019): three weekly scheduled B767-300 main deck flights MIA to BOG and B767 flower shipments from BOG. | [R3], [R16], [R17], [R18], [R41] | Primary (DOT, Amerijet); Cargo Facts is Secondary | High |

---

## 3. Table B: AWB prefixes in the records

| Prefix | Airline | How established | Source | Source type | Confidence |
|---|---|---|---|---|---|
| 369 | Atlas Air (5Y) | Three current directories list 369 as Atlas Air. IATA code search confirms 5Y is Atlas Air, Inc. | [R2], [R29], [R30], [R31] | Directories are Secondary; IATA is Primary for 5Y | High |
| 729 | Tampa Cargo, i.e. Avianca Cargo (QT) | TraceAWB and Parcels list 729 as Avianca Cargo. Beacon lists 729 under "Avianca" with code AV (differs); an older undated list gives Tampa Air Cargo QT 729. IATA confirms QT is Tampa Cargo S.A.S. | [R2], [R29], [R30], [R31], [R32] | Secondary (directories) | Medium to High |
| 985 | LATAM Cargo Colombia (Lanco, L7), **not LAN Chile Cargo** | TraceAWB lists 985 as LATAM Cargo Colombia; Beacon lists "Lanco 985 L7" and puts LAN Chile Cargo at 145 (UC). An older undated list shows 985 as Servivensa (obsolete). | [R29], [R30], [R32] | Secondary (directories) | Medium |
| 865 | mas (MasAir, M7) | TraceAWB, Beacon and Parcels list MasAir 865. | [R29], [R30], [R31] | Secondary | Medium to High |
| 810 | Amerijet International (M6) | TraceAWB, Beacon and Parcels list Amerijet 810. | [R29], [R30], [R31] | Secondary | Medium to High |
| 681 | 21 Air LLC (2I) | A BuiltIn company profile (text written in 21 Air's own style) states "AOC 21GA896P, ICAO CSB, 2 letter code 2I, IATA prefix 681, call sign Cargo South". TraceAWB, Beacon and Parcels do not list 681. IATA's public search cannot query prefixes, so no primary confirmation. An older undated list assigns 681 to Hellas Jet (obsolete). | [R33], [R29], [R30], [R31], [R32] | Secondary (company supplied profile) | Low to Medium |
| 592 | **Not identified** | Absent from TraceAWB, Beacon and Parcels. IATA's public search cannot query prefixes. An undated third party list assigns 592 to Yunnan Airlines (3Q, China), which looks obsolete and cannot apply to this corridor. | [R29], [R30], [R31], [R32] | Secondary | None |

Both older undated lists (R32) disagree with the current directories on 681, 592 and 985, so IATA prefixes have been reassigned over time. Do not use R32 to resolve prefixes.

---

## 4. Carrier level aircraft types on BOG to MIA (US DOT T-100, primary)

Source: T-100 Segment (All Carriers), BTS TranStats, downloaded 29 October 2026 [R3]. Filter: origin BOG, destination MIA, service class G (scheduled all cargo) or P (nonscheduled all cargo), departures performed above zero. Aircraft type names are BTS lookup names. Weights converted from pounds. "Capacity" is the carrier reported available payload per departure.

| Carrier (BTS code) | BTS aircraft type (code) | Class | 2025 departures | 2025 avg freight per departure (kg) | 2025 avg reported capacity (kg) | Jan to Apr 2026 departures | Jan to Apr 2026 avg freight (kg) |
|---|---|---|---|---|---|---|---|
| Atlas Air (5Y) | Boeing 747-400 (819) | P | 150 | 89,436 | 124,974 | 53 | 89,488 |
| Atlas Air (5Y) | Boeing B747-8 (821) | P | 61 | 92,583 | 136,856 | 24 | 90,773 |
| Atlas Air (5Y) | Boeing 767-300/300ER (626) | P | 148 | 41,339 | 109,569 | 59 | 39,908 |
| Avianca Cargo / Tampa (QT) | Airbus A330-200 (696) | G | 966 | 59,222 | 66,338 | 304 | 54,827 |
| LATAM Cargo Colombia (L7) | Boeing 767-300/300ER (626) | G | 1,373 | 47,626 | 53,688 | 600 | 42,323 |
| Amerijet (M6) | Boeing 767-300/300ER (626) | G | 730 | 48,521 | 52,163 | 238 | 47,711 |

Atlas by month, 2026 (departures; avg freight in kg): January 747-400 15 (81,184), 747-8 10 (84,926), 767 8 (40,861); February 16 (90,231), 3 (82,241), 9 (40,963); March 8 (93,991), 7 (92,932), 13 (37,114); April 14 (94,963), 4 (108,011), 29 (40,571).

Totals for these four carriers on BOG to MIA in 2025: 3,428 departures. Other carriers on the same segment in 2025 (not among Elite's flight codes): UPS, ABX Air, FedEx, DHL Aero Expresso and ABSA on 767-300/300ER; Kalitta (747-400), Sky Lease Cargo (747-400F), National Airlines (747-400), Polar (747-8), Martinair (747-200/300 code), Western Global (MD-11).

Limits of this dataset:

* No flight numbers, so it cannot say which type flew any Elite waybill.
* 21 Air, mas and Cargojet (BOG) have no BOG to MIA rows; 21 Air and mas have no rows at all in 2025 or 2026 extracts.
* BTS code 626 covers 767-300 and 767-300ER without separating freighters, and code 819 is "747-400" without separating freighters. All carriers in this table are cargo operators on this segment, but the code itself does not say "freighter".
* Atlas 767 rows: freight averages about 40 t, consistent with a 767 class load, yet reported capacity averages about 110 to 115 t, far above the 52,480 kg Boeing lists as the 767F maximum payload [R19] and above what Amerijet or LATAM report for the same code. Treat the Atlas 626 capacity figure as unreliable; do not use it as a 767 payload.
* The 2026 extract covers January to July 2026 only. All figures are gross freight for all shippers and products, full year averages include off peak weeks.

---

## 5. Published volume or weight per flight on BOG to MIA flower flights

No operator publishes a per flight figure specific to BOG to MIA. What exists:

| Figure | Source | Derived? | Source type | Confidence |
|---|---|---|---|---|
| About 100,000 kg of flowers on an Atlas 747 (statement by an Atlas executive, 2022); at least 50 dedicated flower flights that Valentine's season; over 5,000,000 kg a year from Colombia and Ecuador to Miami | [R5] | No | Primary (company blog) | High (company statement; 747 variant not stated) |
| 5,370,146 kg on 74 flights to MIA (40 from BOG, 34 from UIO), 20 January to 8 February 2023, all B747F. Average about 72,600 kg per flight across both origins; no BOG only weight is given | [R6] | Average is my arithmetic | Primary (company blog) | High for totals; the average mixes origins |
| Avianca Cargo: about 18,000 t on about 300 freighter flights, Valentine's season 2025 (average about 60 t); more than 19,000 t on nearly 320 freighter flights over about three weeks, 2026 (average about 59 t). Origins Colombia and Ecuador, destinations including Miami and Los Angeles; no BOG only split | [R22], [R25] | Averages are my arithmetic | Secondary (trade press; [R25] reproduces a company press release) | Medium |
| Avianca Cargo normal operation about 45 weekly flights to Miami, rising to 120 to 130 weekly in the Valentine's season | [R26] | No | Secondary (interview in La República) | Medium |
| LATAM group: more than 24,000 t on about 430 flights from Bogotá, Medellín and Quito, season 2026 (about 12,300 t from Colombia, about 12,000 t from Ecuador); average about 56 t but this mixes freighters and passenger belly space | [R22], [R27] | Average is my arithmetic | Secondary | Medium to Low for any per flight reading |
| LATAM Cargo weekly flights from Bogotá and Medellín rose from 12 (2019) to 35 (2023) | [R28] | No | Secondary | Medium |
| Carrier level T-100 averages (Section 4) | [R3] | Averages are my arithmetic | Primary | High as carrier level averages |

Capacity reference points found along the way (type level, not corridor level): Boeing lists 52,480 kg maximum payload for the 767F [R19]; mas publishes 60,000 kg and 570 m3 (A330-200P2F) and 60,000 kg and 669 m3 (A330-300P2F) as total aircraft volume [R12]; STAT Times says Avianca Cargo's newest A330P2F carries more than 60 t [R23]; LATAM Cargo's fleet page shows 54,000 kg in a block under its 767 freighter images [R15]. Volumes in m3 for the 747 and 767 were not obtained from a primary source in this pass.

---

## 6. Notes by operator

* **Atlas Air (5Y).** Atlas's own statements place 747s on BOG flower flights and a 767 on Medellín flower flights (2024). T-100 shows 767 departures on BOG to MIA in 2025 and 2026 as well, so Atlas's own 2024 statement does not describe the full 2025 to 2026 picture. Atlas's 2026 season total (8,195 t of flowers from Colombia and Ecuador to the US and the Netherlands, up to five flights a day at peak, 747 freighters) comes from STAT Times only [R22]; I did not find an Atlas page for it.
* **Avianca Cargo (QT).** Primary data (T-100) show only A330-200 under QT on this segment. Avianca's CEO says volumes triple in season and the airline leases aircraft from other airlines and uses partners [R26], which is the main reason to keep the flight code and the AWB prefix apart.
* **mas (M7).** Fleet is A330 only. The schedule PDF suggests M7 flights leaving BOG route north through NLU to LAX. That is a lead for the team: if M7 records in the sponsor files were assigned to MIA, check the destination field (the team already notes ten waybills to Los Angeles).
* **21 Air (2I, CSB).** Two sets of reports: FreightWaves says 21 Air operates Amazon's daily MIA to BOG 767-300 freighter and that Avianca books backhaul space; Aviation Week's excerpt captions the aircraft "operated by Avianca". Both are secondary and conflict on the operator. After the data window, 21 Air's own site reports an accident involving its Flight 7598 at MIA on 6 September 2026 [R9]. Wikipedia text reports Amazon suspended 21 Air operations on 14 September 2026 [R34]; I did not verify that. If the sponsor plans around 21 Air capacity, check its current status.
* **Cargojet (W8).** A Canadian network, ACMI and charter carrier. T-100 shows it flying 767s on Latin American charters in 2025 (UIO to MIA in January 2025, plus San Pedro Sula to MIA and MIA to Lima and Santo Domingo), but not from BOG, and nothing in 2026. Cargojet's former stake in 21 Air is a fact [R11]. 21 Air's home page also shows three customer logo images, one of them in a file named cjt.png; I could not confirm the logo content or any commercial arrangement from the page [R8]. No source says W8 flights from BOG are flown by 21 Air.
* **LATAM Cargo Colombia (L7).** 767 freighters on BOG to MIA, the highest departure count of the four carriers in T-100 (1,373 in 2025).
* **Amerijet (M6).** Not in the flight code list, but AWB 810 is in the waybills. All 767.

---

## 7. Gaps and unresolved points

1. **AWB 592** unidentified. Resolution paths: ask the sponsor or its forwarder which airline issued 592 waybills; or query IATA's Airline Coding Database, which holds designators, accounting codes and prefixes but is a paid subscription [R2 page note].
2. **AWB 681** rests on a company supplied profile only. Confirm with the same route.
3. **M2** has two IATA holders and no operational evidence. Note that "M2 0252" and "W8 0252" share the flight number 0252; check the raw records for a keying error or a shared flight.
4. **W8 and 21 flight codes** are not backed by T-100 rows. Ask the sponsor whether these are charters, wet leases or flights sold under another airline's code.
5. **Which type flew which waybill** is not answerable from public sources. T-100 has no flight numbers. FlightAware or Cirium history by flight number would be the next step (not available in this pass; FlightStats pages for L7 flight numbers returned nothing).
6. **No primary 747 or 767 volume in m3** was collected. Operators' own ULD and fleet documents (LATAM and Avianca Cargo link to separate specification pages that I did not read) would supply them.
7. **Fleet counts are dated and differ by source** (Avianca Cargo one versus three A330P2F; LATAM Cargo Colombia 6 versus 20 depending on scope). Counts in this report are as stated by each source on its own date.
8. **Atlas deck columns** (N1 below) should be confirmed against the slide image.

### Notes on method and caveats

* **N1.** The Atlas deck is a PDF slide. I read the fleet slide from text extraction (layout mode). The extracted order is "Widebody Cargo", "Passenger" and "Titan Dry Lease" columns and the counts add to the 113 total the slide prints (17 + 39 + 4 + 13 + 5 + 5 + 5 + 5 + 20). The assignment of the 20 767-300F to the Titan dry lease column, and of the 5 767-300F to Atlas's own cargo fleet, is inferred from that layout and the sum. I could not render the page image in this session. The slide footnote says the fleet size is as of May 2025.
* **N2.** BTS data were fetched with a script that submits the public TranStats download form. Tables: T-100 Segment (All Carriers). Years 2025 (full) and 2026 (January to July). The row filter and arithmetic are mine.
* **N3.** The FAA ICAO designator list used is FAA Order JO 7340.2P, Change 3, effective 9 July 2026 [R1].
* **N4.** The mas schedule PDF has no issue date (one remark reads "Only mrar 27", so it is possibly March). Do not treat it as the 2026 schedule.
* **N5.** FreightWaves says the aircraft are Amazon Air 767s operated by 21 Air with Avianca as a customer; Aviation Week's paywalled excerpt names Avianca as operator. I could not read the full Aviation Week text.
* **N6.** Wikipedia fleet tables disagree with each other and with press on counts; I used Wikipedia only as a flagged secondary pointer, never alone for a key statement.
* **N7.** A browser save dialog may have opened on your screen when I tried to view the Atlas PDF in the browser pane; it can be dismissed.

---

## 8. Implications for the team (for discussion, not conclusions)

* The statement "the aircraft is a Boeing 767" cannot hold for all flights in the records: QT is A330-200, M7 is A330, and 5Y includes 747 types.
* At carrier level the corridor has at least three load classes in T-100 (about 89 to 93 t for Atlas 747s, about 55 to 59 t for the Avianca A330-200, about 40 to 48 t for 767s). This pattern is compatible with the team's two group observation, but T-100 weights cover all shippers, so the volumes of Elite's own cargo cannot be read off directly.
* If every 5Y flight in the records has the large volume (about 5,300 to 6,000 full box equivalents), either Elite's 5Y waybills were all on the 747 flights or the 767 flights are absent from the sample. Check by 5Y flight number before assuming one aircraft type per code.

---

## 9. References (APA 7)

Reference keys are in brackets. Wikipedia entries and directories are secondary and flagged. Access date for all web sources: 29 October 2026. Titles that contained dashes were rewritten with a colon.

[R1] Federal Aviation Administration. (2026). *FAA Order JO 7340.2P, Contractions*, Change 3 (effective July 9, 2026), Chapter 3, Section 3: Three letter designator, aircraft company, telephony decode. https://www.faa.gov/air_traffic/publications/atpubs/cnt_html/chap3_section_3.html

[R2] International Air Transport Association. (n.d.). *Airline and location code search* [Online database; queries run for 5Y, QT, M7, M2, W8, L7 and "21 Air"]. https://www.iata.org/en/publications/directories/code-search/ (Search pages: https://www.iata.org/en/publications/directories/code-search/?airline.search=M2 and equivalents.) Subscription product page: https://www.iata.org/en/publications/manuals/airline-airport-location-coding-databases/airline-coding-database/

[R3] U.S. Department of Transportation, Bureau of Transportation Statistics. (2026). *T-100 segment (all carriers)* [Data set; 2025 and January to July 2026]. TranStats. https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FMG&QO_fu146_anzr=Nv4%20Pn44vr45 (Aircraft type lookup: https://www.transtats.bts.gov/Download_Lookup.asp?Y11x72=Y_NVePeNSg_glcR ; service class lookup: https://www.transtats.bts.gov/Download_Lookup.asp?Y11x72=Y_fReiVPR_PYNff )

[R4] Atlas Air Worldwide. (2025, May). *Introduction to Atlas Air Worldwide* [Investor presentation, slides 6 and 7]. https://www.atlasairworldwide.com/wp-content/uploads/2025/05/Introduction-to-Atlas-Air-Worldwide-May-2025-1.pdf

[R5] Atlas Air Worldwide. (2022, February 14). *How Atlas Air transported hundreds of thousands of flowers this Valentine's Day*. https://www.atlasairworldwide.com/2022/02/how-atlas-air-transported-hundreds-of-thousands-of-flowers-this-valentines-day/

[R6] Atlas Air Worldwide. (2023, February). *How Atlas Air rose to the occasion this Valentine's Day*. https://www.atlasairworldwide.com/2023/02/how-atlas-air-rose-to-the-occasion-this-valentines-day/

[R7] Atlas Air Worldwide. (2024, February 13). *A new market to love: Atlas expands its flower business just in time for Valentine's Day*. https://www.atlasairworldwide.com/2024/02/a-new-market-to-love-atlas-expands-its-flower-business-just-in-time-for-valentines-day/

[R8] 21 Air. (2026). *Global air cargo solutions tailored to your needs* [Company home page]. https://21air.us/

[R9] 21 Air. (2026, October 1). *Information about Miami accident involving Flight 7598* [Company statements]. https://21air.us/news.html

[R10] Cargojet. (n.d.). *Fleet*. https://www.cargojet.com/fleet/

[R11] Cargojet Inc. (2026, April 2). *Cargojet exits 21 Air investment to strengthen focus on key operations*. https://cargojet.com/cargojet-exits-21-air-investment-to-strengthen-focus-on-key-operations/

[R12] mas (Aerotransportes Mas de Carga). (n.d.). *Our fleet*. https://www.masair.com/our-fleet/

[R13] mas (Aerotransportes Mas de Carga). (n.d.). *Our weekly route* [Schedule PDF, undated]. https://masair.com/MAS_Horario.pdf

[R14] Avianca Cargo. (n.d.). *Our fleet* [Company web page, undated]. https://www.aviancacargo.com/eng/com/fleet.aspx

[R15] LATAM Cargo. (n.d.). *Fleet and ULD* [Company web page, footer 2023]. https://www.latamcargo.com/en/fleetuld

[R16] Amerijet International. (2019, March 8). *Amerijet launches freighter service to Bogota*. https://www.amerijet.com/amerijet-launches-freighter-service-to-bogota

[R17] Amerijet International. (2019, June 20). *Fresh cut flowers from Colombia by air are big business for us*. https://www.amerijet.com/fresh-cut-flowers-from-colombia-by-air-are-big-business-for-us

[R18] Amerijet International. (2025, December 5). *Amerijet expands fleet with newly acquired Boeing B767-300BCF freighter* [Press release]. https://amerijet.com/blog/amerijet-expands-fleet-with-newly-acquired-boeing-b767-300bcf-freighter

[R19] Boeing. (n.d.). *767 Freighter* [Product page]. https://www.boeing.com/commercial/767

[R20] Kulisch, E. (2025, June 17). *Amazon uses 21 Air for new dedicated cargo service to Colombia*. FreightWaves. https://www.freightwaves.com/news/amazon-uses-21-air-for-new-dedicated-cargo-service-to-colombia (Secondary, trade press; also syndicated at https://finance.yahoo.com/news/amazon-uses-21-air-dedicated-123845936.html)

[R21] Karp, A. (2025, June 6). *Colombia's Avianca operating freighter flights for Amazon*. Air Transport World, Aviation Week. https://aviationweek.com/air-transport/airlines-lessors/colombias-avianca-operating-freighter-flights-amazon (Secondary; paywalled, excerpt only)

[R22] STAT Times. (2026, February 14). *Roses at 35,000 feet: The Valentine's cargo rush*. https://www.stattimes.com/amp/air-cargo/roses-at-35000-feet-the-valentines-cargo-rush-1358158 (Secondary, trade press)

[R23] STAT Times. (2025, October 7). *Avianca Cargo expands fleet with new A330P2F*. https://www.stattimes.com/amp/air-cargo/avianca-cargo-expands-fleet-with-new-a330p2f-1356721 (Secondary, trade press; page updated date)

[R24] STAT Times. (2025, October 6). *Last LATAM Cargo B767F gets new unified livery*. https://www.stattimes.com/amp/air-cargo/last-latam-cargo-b767f-gets-new-unified-livery-1356716 (Secondary, trade press; page updated date)

[R25] Aviation Pros. (2025, February 11). *Avianca Cargo becomes top flower carrier on key route* [Press release reproduced by a trade site]. https://www.aviationpros.com/airlines/press-release/55267404/avianca-cargo-becomes-top-flower-carrier-on-key-route (Secondary)

[R26] La República. (2026, February 7). *Entrevista con Diogo Elías, CEO de Avianca Cargo* [Interview]. https://www.larepublica.co/empresas/entrevista-con-diogo-elias-ceo-de-avianca-cargo-4321694 (Secondary, press; title reconstructed from the URL)

[R27] La República. (2026, February 11). *Grupo LATAM transportará más de 24.000 toneladas de flores durante San Valentín*. https://www.larepublica.co/empresas/grupo-latam-transportara-mas-de-24-000-toneladas-de-flores-durante-san-valentin-4324812 (Secondary, press; title reconstructed from the URL)

[R28] Air Cargo Week. (2023, June 28). *LATAM Group leads the cargo operation in South America for flower transportation*. https://www.aircargoweek.com/latam-group-leads-the-cargo-operation-in-south-america-for-flower-transportation/ (Secondary, trade press)

[R29] TraceAWB. (n.d.). *IATA AWB prefix directory (000 to 999)*. https://www.traceawb.com/awb-prefix/ (Secondary, directory)

[R30] Beacon. (n.d.). *Air waybill prefix codes*. https://beacon.com/resources/air-waybill-prefix-codes (Secondary, directory)

[R31] Parcels. (n.d.). *AWB prefix directory*. https://parcelsapp.com/en/awb-prefixes (Secondary, directory)

[R32] World Trans Logistics. (n.d.). *Worldwide airlines code* [PDF, undated, obsolete entries]. https://www.worldtranslogistics.com.hk/tools/Worldwide%20Airlines%20Code.pdf (Secondary; used only to show that older lists conflict)

[R33] BuiltIn. (n.d.). *21 Air* [Company profile]. https://builtin.com/company/21air (Secondary, company supplied text)

[R34] Wikipedia contributors. (2026). *21 Air*. In *Wikipedia*. https://en.wikipedia.org/wiki/21_Air (Secondary)

[R35] Wikipedia contributors. (2026). *Avianca Cargo*. In *Wikipedia*. https://en.wikipedia.org/wiki/Avianca_Cargo (Secondary; read, not relied on for key statements)

[R36] Wikipedia contributors. (2026). *Cargojet*. In *Wikipedia*. https://en.wikipedia.org/wiki/Cargojet (Secondary; fleet table cites the Transport Canada registry)

[R37] Wikipedia contributors. (2026). *MasAir*. In *Wikipedia*. https://en.wikipedia.org/wiki/MasAir (Secondary)

[R38] Wikipedia contributors. (2026). *LATAM Cargo Colombia*. In *Wikipedia*. https://en.wikipedia.org/wiki/LATAM_Cargo_Colombia (Secondary)

[R39] Wikipedia contributors. (2026). *Amerijet International*. In *Wikipedia*. https://en.wikipedia.org/wiki/Amerijet_International (Secondary; read, not relied on for key statements)

[R40] Wikipedia contributors. (2026). *MHS Aviation (Germany)*. In *Wikipedia*. https://en.wikipedia.org/wiki/MHS_Aviation_(Germany) (Secondary)

[R41] Cargo Facts Connect. (2026, February 6). *Amerijet bullish on Latin American market* [Podcast episode]. https://cargofactsconnect.transistor.fm/episodes/amerijet-bullish-on-latin-american-market (Secondary, trade media)
