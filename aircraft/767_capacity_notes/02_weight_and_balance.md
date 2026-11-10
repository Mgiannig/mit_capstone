# Boeing 767 freighter weight and balance: what public sources support

Research note for the ULD planner (Elite Flower Group capstone). Prepared 29 October 2026. Scope: balance arms, mean aerodynamic chord, center of gravity (CG) limits, position weight limits and lateral imbalance for the 767-300F and the converted 767-300BCF and 767-300BDSF. Every number below carries its source. Numbers marked "derived" are unit conversions or arithmetic on published numbers, never estimates.

## Summary

1. **Reference frame and MAC (primary, high confidence).** The FAA type certificate data sheet A1NM (Rev. 41, 2024) states for all 767 models: datum Station 0.0 located 92.5 in (2.35 m) forward of the airplane nose, and MAC 237.5 in (6.03 m). It does not state the LEMAC station, and it refers CG range and maximum weights to the FAA approved Airplane Flight Manual, which is not public.
2. **Position balance arms (secondary, medium confidence).** The only public per position balance arms found are in a 2026 master's thesis from VSB Technical University of Ostrava (Wolfová), which copies them from a Boeing "Loading Schedule Substantiation" written for Uzbekistan's national airline and from 767-300BCF loading manuals. It gives arms for 24 main deck positions (A1, A2L/R to A12L/R, A13), 4 forward lower deck pallet positions and 7 aft lower deck LD-8 positions, LEMAC at balance arm 913.2 in and an index reference arm of 972.6 in (25% MAC). A primary operator loadsheet in the NTSB docket of Atlas Air flight 3591 (767-375BCF) is numerically consistent with these arms (our cross check, Section 7).
3. **CG limits (very little is public).** The Atlas 3591 loadsheet prints balance limits of 7% MAC forward and 35% MAC aft at that flight's zero fuel, takeoff and landing weights. The thesis gives the full takeoff, landing and zero fuel envelopes as linear inequalities in an index system whose additive constant is not stated, so they cannot be turned into %MAC from public data. The same thesis reports that the operator targets about 27% MAC at takeoff because it gives the lowest fuel burn. No Boeing or FAA document with the 767-300F envelope was found.
4. **Position weight limits (operator documents, medium confidence).** Two independent sets agree on the structure: side by side main deck positions carry about 3,429 kg (Amerijet BDSF, 7,560 lb) or 3,701 kg (thesis, Boeing LSS) each, with a row (left plus right) limit of 4,853 kg (10,700 lb) in both sources, heavier rows near the wing (6,803 kg per row), and lower deck limits of 5,102 kg per 96 x 125 in pallet and 2,448 to 2,449 kg per LD-8 position. The thesis also gives zone, cumulative, linear and area load limits.
5. **Lateral imbalance (primary plus secondary, agree).** The Atlas loadsheet prints a maximum imbalance of 2,000,000 in·lb; the thesis gives 907,184 kg·in. Both equal 23,042 kg·m (derived), about 7.7 times the tool's placeholder of 3,000 kg·m. The thesis adds a lateral arm of 44.8 in (1.138 m) for side by side main deck pallets.

## 1. Reference frame, datum, MAC

| Parameter | Value (metric) | Original value | Source | Source type | Confidence |
|---|---|---|---|---|---|
| Datum | Station 0.0, 2.3495 m forward of the airplane nose | "Sta 0.0, located 92.5 in forward of airplane nose (B.S. 92.5)" | FAA TCDS A1NM Rev. 41, "Data pertinent to all models" [FAA-A1NM] | Primary (regulator) | High |
| MAC length (W&B reference chord) | 6.0325 m | 237.5 in | FAA TCDS A1NM Rev. 41 [FAA-A1NM]; same value in the thesis, attributed to Boeing [WOL] | Primary | High |
| MAC length (geometric, textbook) | 6.98 m | 6.98 m | Jenkinson et al., Civil Jet Aircraft Design, Data A table 3 [JEN] | Secondary (textbook) | Low. Disagrees with the TCDS; probably a different chord definition. Use 237.5 in for %MAC |
| LEMAC | 23.195 m in the thesis balance arm frame | B.A. 913.2 in | Wolfová (2026), section 2.2.1, citing Boeing documents [WOL] | Secondary (thesis) | Medium. Consistent with the Atlas loadsheet (Section 7). Not stated in the TCDS |
| %MAC conversion | %MAC = (BA − 913.2) / 237.5 × 100 | same | [WOL] equation (A) | Secondary | Medium |
| Index reference arm ("Index Datum B.A.") | 24.704 m | 972.6 in, stated as 25% MAC | [WOL] section 2.2.1 | Secondary | Medium. 913.2 + 0.25 × 237.5 = 972.575, consistent |
| Leveling means | Two inclinometers, plumb bob support and target, left main gear well | same | [FAA-A1NM] | Primary | High |
| CG range | Not public: "See the appropriate FAA Approved Airplane Flight Manual" | same | [FAA-A1NM] model sections; EASA TCDS IM.A.035 adds "and Weight and Balance Manual" [EASA-TC] | Primary | High (that it is not in the TCDS) |
| Datum and MAC in EASA TCDS | "Refer to FAA TCDS A1NM" | same | [EASA-TC] sections 2 and 3 | Primary | High |

**Caution on the arm frame.** The thesis does not say where its balance arm zero lies. Reading its arms as TCDS stations (zero 92.5 in ahead of the nose) does not match the door drawings: Boeing places the 767-300F main deck cargo door 39 ft 1.5 in (469.5 in) behind the nose [ACAPS 2.7.7], which would be station 562.0 and fall at thesis position A4 (566.5 in), while the ATI drawing shows the door opening at position A3 (438.5 in) [ATI]. We found no public document that ties the thesis frame to the TCDS datum. This does not affect the tool if all arms and limits are measured from LEMAC in the same frame (see "How to turn this into the tool's inputs").

### Body stations and fuselage locations published by Boeing (distance from the nose, not stations)

| Item (767-300F) | Value (metric) | Original value | Source | Source type | Confidence |
|---|---|---|---|---|---|
| Nose to main deck cargo door (as drawn, to door centerline) | 11.93 m | 39 ft 1.5 in | D6-58328 Rev K, fig. 2.7.7 [ACAPS] | Primary | High (dimension); door centerline reading is ours from the drawing |
| Main deck cargo door clear opening | 3.40 m wide; 2.56 m (powered system) or 2.63 m (manual system) high | 134 in; 100.7 in or 103.7 in | [ACAPS] 2.7.7 | Primary | High |
| Nose to large forward lower cargo door | 11.57 m | 37 ft 11.5 in | [ACAPS] 2.7.4 | Primary | High |
| Nose to aft lower cargo door (300 Freighter) | 37.29 m | 122 ft 4 in | [ACAPS] 2.7.5 | Primary | High |
| Nose to nose gear; nose gear to main gear | 4.55 m; 22.76 m | 14 ft 11 in; 74 ft 8 in | [ACAPS] 2.2.3 | Primary | High |
| Overall length | 54.94 m | 180 ft 3 in | [ACAPS] 2.2.3 | Primary | High |
| Body stations of compartment boundaries or of each position | Not public | | Searched D6-58328, TCDS A1NM, EASA TCDS, NTSB AAR-20/02 and docket | | Gap |

## 2. Position balance arms

Arms are from Wolfová (2026) Table 1, "Momentová ramena jednotlivých pozic letounu B767-300F", attributed to Boeing's Loading Schedule Substantiation for National Aviation Company of the Republic of Uzbekistan (2014) [WOL]. The table is a centroid arm per position. Metric values and the column "aft of LEMAC" are derived (in × 0.0254; BA − 913.2 in). Source type: secondary (thesis quoting Boeing). Confidence: medium, raised by the Atlas cross check in Section 7 for the positions marked ✓.

| Position | BA (in) | BA (m) | Aft of LEMAC (m) | Atlas cross check |
|---|---|---|---|---|
| A1 (transverse, centerline) | 203.0 | 5.156 | −18.039 | |
| A2L/R | 310.5 | 7.887 | −15.309 | ✓ (2L, coarse) |
| A3L/R | 438.5 | 11.138 | −12.057 | |
| A4L/R | 566.5 | 14.389 | −8.806 | |
| A5L/R | 692.5 | 17.590 | −5.606 | |
| A6L/R | 818.5 | 20.790 | −2.405 | |
| A7L/R | 944.5 | 23.990 | 0.795 | |
| A8L/R | 1,070.5 | 27.191 | 3.995 | |
| A9L/R | 1,196.5 | 30.391 | 7.196 | |
| A10L/R | 1,322.5 | 33.591 | 10.396 | ✓ |
| A11L/R | 1,448.5 | 36.792 | 13.597 | ✓ |
| A12L/R | 1,574.5 | 39.992 | 16.797 | ✓ |
| A13 (transverse, centerline) | 1,682.0 | 42.723 | 19.528 | ✓ |
| 11P (lower forward, 96 x 125 in pallet) | 298.5 | 7.582 | −15.613 | ✓ (as midpoint of LD rows 11 and 12) |
| 12P | 427.0 | 10.846 | −12.349 | ✓ (rows 13 and 14) |
| 21P | 553.2 | 14.051 | −9.144 | ✓ (rows 21 and 22) |
| 22P | 679.2 | 17.252 | −5.944 | ✓ (rows 23 and 24) |
| 31 (lower aft, LD-8/FQA) | 1,134.6 | 28.819 | 5.624 | ✓ |
| 32 | 1,195.2 | 30.358 | 7.163 | ✓ |
| 33 | 1,255.8 | 31.897 | 8.702 | ✓ |
| 34 | 1,316.4 | 33.437 | 10.241 | ✓ |
| 41 | 1,377.0 | 34.976 | 11.781 | ✓ |
| 42 | 1,440.0 | 36.576 | 13.381 | ✓ |
| 43 | 1,503.6 | 38.191 | 14.996 | ✓ |

Notes:

1. The thesis title says 767-300F but its sources include an AHM560 for a 767-300BCF and Boeing's 767-300BCF Weight and Balance Control and Loading Manual [WOL, refs 4 and 5]. The Atlas aircraft is a 767-375BCF. Applicability to the production 767-300F is likely but not confirmed by a public document.
2. Lateral arms: the thesis states that a PAJ/PAG (88 x 125 in) pallet in a side by side main deck position has its center 44.8 in (1.138 m, derived) from the airplane centerline [WOL section 2.3.5]. No lateral arms were found for lower deck LD-2 pairs.
3. Position naming differs by operator. ATI numbers the forward lower hold 11 to 34 and the aft hold 41 to 52 [ATI]; Atlas and the thesis use 31 to 43 for the aft hold [NTSB-W&B], [WOL]. Match positions by location, not by label.
4. Boeing describes the factory 767-300F lower hold as 4 + 3 pallets of 96 x 125 in plus 2 LD-2 and bulk [B2008]. Arms are public only for the 4 forward pallets; the 3 aft pallets and the 2 LD-2 have no published arms. The thesis and Atlas configurations use 7 LD-8 size rows aft instead.

## 3. Center of gravity envelope

| Parameter | Value (metric) | Original value | Source | Source type | Confidence |
|---|---|---|---|---|---|
| Certified CG range, 767-300F and BCF | Not public | "See the appropriate FAA Approved Airplane Flight Manual" | [FAA-A1NM]; [EASA-TC] | Primary | High (that it is not public) |
| Balance limits printed on an actual 767-3BCF loadsheet (ZFW 96,079 kg; TOW 113,180 kg; LDW 103,810 kg, derived) | Forward 7% MAC, aft 35% MAC at all three weights | "BALANCE CONDITIONS FWD 7 ... AFT 35" for ZFW MAC 21.9%, TOW MAC 20.7%, LDG MAC 20.8%; weights 211,819 lb, 249,519 lb, 228,861 lb | Atlas Air loadsheet, flight 5Y3591, 23 Feb 2019, NTSB docket DCA19MA086, Operations Attachment 4 [NTSB-W&B] | Primary (operator document in accident docket) | Medium. One flight, light weights (payload 11,763 kg, derived from 25,933 lb). Limits at heavier weights are not shown. Our reading that "7" and "35" are the limits in %MAC comes from the layout |
| Envelope as linear inequalities in mass and index (thesis model) | Takeoff: TOM ≥ −3,214.3·IND + 155,435; TOM ≤ 122,470·IND − 246,755; TOM ≤ 1,577.8·IND + 176,368; TOM ≤ 94.514·IND + 184,971; TOM ≤ 186,144; TOM ≤ −117.31·IND + 190,141; TOM ≥ 4,613.7·IND − 270,656; TOM ≥ 81,828. Landing and zero fuel sets in equations 95 and 96. Masses in kg | same | [WOL] section 5.3.11, from Boeing LSS (Uzbekistan) | Secondary | Low to medium. Index = mass·(BA − 972.6)/120,000 + K, but K is not given, so the lines cannot be converted to %MAC; the 186,144 kg cap already includes the thesis's lateral imbalance choice |
| Operator target CG for fuel economy | about 27% MAC at takeoff (24.824 m in the thesis frame, 1.629 m aft of LEMAC, derived) | "INDtarget = 62 ... přibližně 27 %MAC ... nejekonomičtější spotřebu" | [WOL] section 6.1.1 | Secondary (thesis reporting airline practice) | Low |
| Boeing or FAA figure for fuel burn versus CG on the 767 | Not found | | Searched Boeing AERO and ICAO workshop material; nothing 767 specific could be opened | | Gap |

Fuel index (thesis, from Boeing LSS): fuel density 0.8028 kg/L; index effect of fuel is tabulated every 1,000 kg, for example −3 at 10,000 kg, +10 at 35,000 kg, +12 at 36,537 kg, −18 at 72,709 kg (full) [WOL Table 15]. Secondary, in the thesis index system.

## 4. Position, zone and structural weight limits

### 4.1 Main deck, side by side configuration (24 positions)

| Position | Thesis limit, Boeing LSS (kg) | Thesis in lb (derived) | Amerijet 767-300BDSF config. A (lb) | Amerijet in kg (as printed) |
|---|---|---|---|---|
| A1 | 2,072 | 4,568 | 5,000 | 2,267.96 |
| A2L/R to A5L/R, each | 3,701 | 8,159 | 7,560 | 3,429.16 |
| A6L/R, each | 3,701 | 8,159 | 10,200 | 4,626.64 |
| A7L/R, each | 5,225 | 11,519 | 10,200 | 4,626.64 |
| A8L/R to A12L/R, each | 3,701 | 8,159 | 7,560 | 3,429.16 |
| A13 | 1,975 | 4,354 | 6,000 | 2,721.55 |
| Row limit L + R, rows 2 to 5 and 8 to 12 | 4,853 (row 6 also 4,853) | 10,699 | 10,700 combined | 4,853.44 |
| Row limit L + R, heavy rows | 6,803 (row 7 only) | 14,998 | 15,000 combined (rows 6 and 7) | 6,803.89 |

Sources: [WOL] Tables 4 and 13 (secondary, medium); [AMJ] configuration A (primary operator, medium; BDSF conversion, not 767-300F). Both sources give the same row limits (10,700 lb and 15,000 lb). They disagree on per position values and on which rows are heavy: the thesis itself lists row 7 as heavy in Tables 4 and 13 but rows 6 and 7 as heavy in Table 2 (linear load) and rows 6 to 8 in Table 6 (asymmetry). Amerijet lists rows 6 and 7. JAL's 767-300BCF dimension guide (PDF) was found but could not be opened; its web page states only "Main Deck: 32t, 24 pallets; Lower Deck: 16t, 3 pallets, 9 containers" [JAL].

**Asymmetric loading within a row (thesis Tables 5 and 6, from Boeing LSS; secondary).** For rows A2 to A5 and A9 to A12, if one side carries 2,426 kg the other may carry 2,426 kg, falling linearly to 1,152 kg when one side carries 3,701 kg. For rows A6 to A8, from 3,401/3,401 kg down to 1,578 kg opposite 5,225 kg. The thesis model simplifies this to |L − R| ≤ 2,549 kg (rows 2 to 5 and 9 to 12) and ≤ 3,647 kg (rows 6 to 8) [WOL section 5.3.3].

**Other main deck configurations (Amerijet BDSF, primary operator).** Config. C, 11 centerline 125 x 96 in positions: 2C to 5C and 8C to 12C 10,700 lb (4,853.44 kg), 6C and 7C 15,000 lb (6,803.89 kg). Config. D, 15 transverse 88 x 125: 7,585 lb (3,440.50 kg) except 7D to 9D 10,680 lb (4,844.37 kg). Config. E, 14 transverse 96 x 125: 8,245 lb (3,739.87 kg) except 7E to 9E 10,680 lb. Heavy zone can take one PRA at 23,500 lb (10,659.42 kg) [AMJ].

### 4.2 Lower deck

| Item | Value (metric) | Original value | Source | Source type | Confidence |
|---|---|---|---|---|---|
| Forward hold pallet positions 11P, 12P, 21P, 22P (96 x 125 in PMC) | 5,102 kg each | 5,102 kg | [WOL] Table 4 | Secondary | Medium |
| Same positions, BDSF | 5,102.91 kg each | 11,250 lb | [AMJ] belly chart | Primary (operator) | Medium |
| Aft hold positions 31 to 43 (LD-8/FQA) | 2,448 kg each | 2,448 kg | [WOL] Table 4 | Secondary | Medium |
| LD container positions fwd and aft, BDSF | 2,450 kg each | 5,400 lb | [AMJ] | Primary (operator) | Medium |
| Container ratings used by Amerijet | LD-4/LD-8 2,449.40 kg; LD-3 and LD-1 1,587.58 kg; LD-2 1,224.70 kg | 5,400 lb; 3,500 lb; 2,700 lb | [AMJ] | Primary (operator) | High |
| LD-2 loaded weight (Boeing) | 1,220 kg | 2,700 lb | [ACAPS] 2.6.3 | Primary | High |
| Lower compartment structural limits, 767-300/300ER/300F with LD-2 | Seven abreast row: fwd 20,412 kg, aft 17,146 kg, bulk 2,926 kg, total 40,483 kg. Eight abreast row: 13,063; 11,431; 2,926; 27,420 kg | 45,000; 37,800; 6,450; 89,250 lb and 28,800; 25,200; 6,450; 60,450 lb | [ACAPS] 2.6.3 | Primary | Medium. Rows are labeled by passenger seating; which applies to the freighter is not stated |
| ULD maximum gross (thesis) | PAJ/PAG and PMC 6,804 kg; FQA 2,449 kg | same | [WOL] section 2.3.3 | Secondary | Medium |

### 4.3 Zone, cumulative and floor limits (thesis, from Boeing LSS and the operator's manual; secondary, medium)

Zone and cumulative limits [WOL Tables 7 and 8]. Each zone combines main and lower deck positions: A2 = A2L + A2R + 11P; A3 = A3L + A3R + 12P; A4 = A4L + A4R + 21P; A5 = A5L + A5R + 22P; A9 = A9L + A9R + 31 + 32; A10 = A10L + A10R + 33 + 34 + 41; A11 = A11L + A11R + 42 + 43; A12 = A12L + A12R + bulk; A1, A6, A7, A8 and A13 are main deck only. Cumulative limits run from the nose and from the tail toward the middle.

| Zone | A1 | A2 | A3 | A4 | A5 | A6 | A7 | A8 | A9 | A10 | A11 | A12 | A13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Zone limit (kg) | 2,072 | 8,001 | 8,001 | 8,001 | 8,001 | 4,851 | 6,854 | 5,600 | 7,871 | 9,381 | 7,871 | 6,739 | 1,975 |
| Cumulative limit (kg) | 2,072 | 10,147 | 18,416 | 26,563 | 34,179 | 40,430 | 43,000 | 40,993 | 33,975 | 25,950 | 17,900 | 8,700 | 1,975 |

Linear and area floor limits [WOL Tables 2 and 3, from the operator's Ground Operations and Cargo Handling Manual]:

| Area | Linear limit (kg/m) | Area limit (kg/m²) |
|---|---|---|
| Main deck A1 | 925 | 1,219.5 (whole main deck) |
| Main deck A2 to A5 | 1,515 | 1,219.5 |
| Main deck A6 to A7 | 2,141 | 1,219.5 |
| Main deck A8 to A12 | 1,515 | 1,219.5 |
| Main deck A13 | 874 | 1,219.5 |
| Lower forward and aft holds | 1,606 | 976 |
| Bulk | 889 | 731 |

### 4.4 Airplane weights relevant to payload

| Parameter | Value (metric) | Original value | Source | Source type | Confidence |
|---|---|---|---|---|---|
| 767-300F max design taxi weight | 185,519 or 187,333 kg | 409,000 or 413,000 lb | [ACAPS] 2.1.5 | Primary | High |
| 767-300F max design takeoff weight | 185,065 or 186,880 kg | 408,000 or 412,000 lb | [ACAPS] 2.1.5 | Primary | High |
| 767-300F max design landing weight | 147,871 kg | 326,000 lb | [ACAPS]; [EASA-TC] | Primary | High |
| 767-300F max design zero fuel weight | 140,159 kg (Boeing) or 140,160 kg (EASA) | 309,000 lb | [ACAPS]; [EASA-TC] | Primary | High |
| 767-300F spec operating empty weight | 85,275 kg (CF6), 85,320 kg (PW4000), 86,182 kg (RB211) | 188,000; 188,100; 190,000 lb | [ACAPS] 2.1.5, note: typical, airline specific | Primary | Medium |
| 767-300F max structural payload | 54,884; 54,839; 53,977 kg | 121,000; 120,900; 119,000 lb | [ACAPS] 2.1.5 | Primary | Medium |
| Revenue payload (MZFW minus OEW), 767-300F / 767-300BCF | 53,660 kg / 52,625 kg | 118,300 / 116,020 lb | Boeing 2008 freighter deck, third party copy [B2008] | Primary content, unofficial host | Medium |
| 767-300BCF max revenue payload (Atlas) | 52,980 kg | 116,800 lb | [ATLAS1] | Primary (operator) | Medium |
| 767-300BCF and BDSF weights | MTOW 186,880 kg, MLW 147,871 kg, MZFW 140,160 kg | 412,000; 326,000; 309,000 lb | [EASA-TC] section 4; [EASA-BDSF] | Primary | High |
| Max payload in the thesis aircraft | 57,035 kg | 57,035 kg | [WOL] Table 9 | Secondary | Low (operator specific) |
| OEW and dry operating index in the thesis aircraft | 82,837 kg, DOI 29.58 (crew 2/1) | same | [WOL] Table 14, from AHM560 | Secondary | Low (one airframe, index constant unknown) |
| Atlas N1217A basic operating weight and index | 84,208 kg (derived), index 36.13 | 185,646 lb | [NTSB-W&B] | Primary | Medium (one airframe, Atlas index system) |
| Amerijet BDSF config. A payload | Gross 56,700 kg; net 52,160 kg | 125,000 lb; 115,000 lb | Amerijet load configurations web page [AMJ-WEB] | Primary (operator web page) | Medium |

## 5. Lateral imbalance

| Parameter | Value (metric) | Original value | Source | Source type | Confidence |
|---|---|---|---|---|---|
| Maximum lateral imbalance, 767-3BCF (Atlas) | 23,042 kg·m (derived) | "IMBALANCE −41830 INCH-LB (Max: 2000000 INCH-LB)" | [NTSB-W&B] | Primary | High (value as printed) |
| Certified maximum lateral imbalance, 767-300F (thesis) | 23,042 kg·m (derived) | 907,184 kg·in | [WOL] section 2.3.5, citing [1] and [3] | Secondary | Medium. Equals 2,000,000 in·lb, so it agrees with Atlas |
| Takeoff weight penalty for lateral asymmetry | about 246 kg of MTOM per 1,000 kg of side to side cargo difference; at the maximum imbalance MTOM falls to 181,891 kg (401,000 lb, derived) | same | [WOL] section 2.3.5 | Secondary | Low to medium |
| Lateral arm of a side by side main deck pallet | 1.138 m (derived) | 44.8 in | [WOL] section 2.3.5 | Secondary | Medium |
| Thesis modeling choice | |ΣL − ΣR| ≤ 2,000 kg on the main deck, with MTOM capped at 186,144 kg | same | [WOL] sections 5.3.4 and 5.3.11 | Secondary (model assumption, not a limit) | n/a |

## 6. Published 767 freighter load plans and load sheets

1. **Atlas Air flight 3591, 767-375BCF N1217A, Miami to Houston, 23 February 2019** (NTSB docket DCA19MA086, Operations Attachment 4) [NTSB-W&B]. Contains the Atlas "B767-3 BCF Weight and Balance" loadsheet, the main deck and lower deck load plan, and the Strat Air ramp verification sheet. Main deck positions A1, 2L/R to 12L/R, A13 (24 positions, with A1 and A13 on centerline); lower deck 11 to 14, 21 to 24 (forward), 31 to 34, 41 to 43 (aft), 5 (bulk). For each loaded position it prints weight (lb) and index. Totals: traffic load 25,933 lb, ZFW 211,819 lb (index 49.73, 21.9% MAC), takeoff 249,519 lb (46.55, 20.7%), landing 228,861 lb (47.46, 20.8%), stabilizer trim 2.3, limits 7 to 35% MAC, imbalance −41,830 in·lb against 2,000,000 in·lb. The NTSB report states the airplane was within weight and CG limits and that the cargo was loaded within the structural limits for each compartment [NTSB-AAR].
2. **Wolfová (2026)** tests a mixed integer model on six real 767-300F flights and reports takeoff indices of 30 to 40 under the airline's own load plans against a target of 62 (about 27% MAC) [WOL]. Secondary; useful as a closely related precedent for the capstone (the thesis also reviews Zhao, Dong and Zuo's 2023 integrated palletization and weight and balance models).
3. Operator configuration sheets with position limits but no arms: Amerijet 767-300BDSF [AMJ], ATI 767-300 R6 (diagrams only, no weights) [ATI].

## 7. Cross check performed for this note (our calculation, not a source value)

Purpose: test whether the thesis arms and LEMAC apply to a real 767 freighter. From the Atlas loadsheet, index per 1,000 lb for each loaded position is index divided by weight (printed index rounded to 0.01). If Atlas's index is weight × (BA − 972.6) / 300,000 lb·in plus a constant (the reference arm is the thesis's; the 300,000 divisor is our assumption, it is not printed), the implied arms are:

| Atlas position | Weight (lb) | Index | Implied BA (in) | Thesis BA (in) |
|---|---|---|---|---|
| 10R | 2,350 | 2.74 | 1,322.4 ± 0.6 | 1,322.5 |
| 11L + 11R | 3,740 | 5.93 | 1,448.3 ± 0.4 | 1,448.5 |
| 12L + 12R | 3,810 | 7.64 | 1,574.2 ± 0.4 | 1,574.5 |
| A13 | 2,780 | 6.57 | 1,681.6 ± 0.5 | 1,682.0 |
| 2L | 220 | −0.49 | 304.4 ± 6.8 | 310.5 |
| 41 | 1,284 | 1.73 | 1,376.8 ± 1.2 | 1,377.0 |
| 43 | 850 | 1.50 | 1,502.0 ± 1.8 | 1,503.6 |
| 13 and 14 (LD rows) | 1,608; 1,788 | −3.09; −3.03 | 396.1; 464.2 | 12P = 427.0 (midpoint 430.1) |

All aft positions 31 to 43 and forward rows 11 to 24 agree within rounding. With LEMAC 913.2 in and MAC 237.5 in, the printed %MAC values (21.9, 20.7, 20.8) imply the same index constant (about 55) at all three weights, so the Atlas loadsheet is also consistent with the thesis LEMAC. Conclusion: the thesis arm table and LEMAC describe the same frame Atlas uses for its 767-300BCF. The divisor and constant are inferred and should not be used as inputs.

## How to turn this into the tool's inputs

Only what the sources support is listed. Recommended datum: **LEMAC** (balance arm 913.2 in in the thesis frame), so that arms and %MAC limits share one origin and the unresolved offset to the TCDS datum does not matter. Positive is aft.

1. **Longitudinal arms (m aft of LEMAC).** Main deck: A1 −18.039; A2 −15.309; A3 −12.057; A4 −8.806; A5 −5.606; A6 −2.405; A7 0.795; A8 3.995; A9 7.196; A10 10.396; A11 13.597; A12 16.797; A13 19.528 (L and R share the arm). Lower forward pallets: 11P −15.613; 12P −12.349; 21P −9.144; 22P −5.944. Lower aft LD-8 rows: 31 5.624; 32 7.163; 33 8.702; 34 10.241; 41 11.781; 42 13.381; 43 14.996. Source [WOL], derived to meters. The tool's present lower deck (7 pallets + 2 LD-2) matches Boeing's factory 767-300F description [B2008], but arms exist only for the 4 forward pallets; either switch the lower deck model to 4 pallets + 7 LD-8 positions (arms published) or keep the 3 aft pallets and 2 LD-2 as an open gap.
2. **Lateral arms.** ±1.138 m for L and R main deck positions (44.8 in) [WOL]; 0 for A1, A13 and the lower deck pallet and LD-8 positions (centerline in [WOL] and [ACAPS]). Lateral limit: 23,042 kg·m [NTSB-W&B], [WOL], in place of 3,000 kg·m. If the team wants a conservative operating rule, the thesis used |ΣL − ΣR| ≤ 2,000 kg as a model choice (not a limit).
3. **CG limits (m aft of LEMAC).** Public, weight specific values exist only for the Atlas flight: forward 7% MAC = 0.422 m, aft 35% MAC = 2.111 m (derived: %MAC/100 × 6.0325 m) [NTSB-W&B]. Operator target about 27% MAC = 1.629 m [WOL]. The full certified envelope varies with weight and is not public; the thesis inequalities could be used only after obtaining the index constant K from an operator's AHM560.
4. **CG constraint form.** With arms x_j from LEMAC, the constraint is linear without fixing total weight: Σ w(x − x_fwd) ≥ 0 and Σ w(x − x_aft) ≤ 0, summed over cargo, operating empty weight and fuel. The empty weight arm and fuel moments for the sponsor's airplanes are not public (gap); Atlas N1217A and the thesis airframe values are airframe specific and use index systems whose constants are not printed.
5. **Position limits (kg).** Main deck single position: A1 2,072 to 2,268; side by side 3,429 to 3,701 (heavy rows 4,627 to 5,225); A13 1,975 to 2,722; row L + R 4,853, heavy rows 6,803. Lower deck: 5,102 per 96 x 125 in pallet, 2,448 to 2,450 per LD-8 row, 1,220 to 1,225 per LD-2. Where sources disagree, the lower value is the safer placeholder; the team should ask the operating carrier for its own AHM560 values. Add zone and cumulative limits (Section 4.3) if the model keeps the lower deck positions of the thesis.

## Gaps

1. Certified 767-300F and BCF CG envelope in %MAC versus weight (AFM and Weight and Balance Manual are proprietary). Only one loadsheet's printed limits (7% and 35% MAC) are public.
2. LEMAC in TCDS body stations, and the offset between the thesis balance arm frame and the TCDS datum.
3. Arms for the aft lower deck pallet positions and LD-2 positions of the factory 767-300F configuration (3 pallets + 2 LD-2); lateral arms of lower deck LD-2 pairs.
4. Boeing factory 767-300F per position weight limits. Values above come from a Boeing loading schedule for one operator (via the thesis) and from a BDSF operator (Amerijet); JAL's 767-300BCF guide could not be read.
5. Operating empty weight, its arm, and fuel index tables for the airplanes that actually fly Bogotá to Miami for the sponsor.
6. A 767 specific, Boeing published figure for fuel burn versus CG.
7. D6-58328 figure 2.4.6 labels the 24 typical main deck pallets "88 x 108 x 96 in contoured Type A" plus 2 special controlled 88 x 108 in pallets, while its table 2.1.5 and the Boeing 2008 deck say 24 pallets of 88 x 125 in [ACAPS], [B2008]. Amerijet lists both a 24 x 88 x 125 layout (config. A, 22 + 2) and a 26 x 88 x 108 layout (config. B, 24 + 2) [AMJ]. Which layout Elite's carriers use is unknown.

## Conflicts between sources

| Topic | Source A | Source B | Note |
|---|---|---|---|
| MAC length | 237.5 in (6.03 m), FAA TCDS A1NM and thesis | 6.98 m, Jenkinson et al. textbook | Use 237.5 in; it is the chord the loadsheets use (Section 7) |
| Heavy main deck rows | Row 7 only (thesis Tables 4 and 13) | Rows 6 and 7 (Amerijet; thesis Table 2); rows 6 to 8 (thesis Table 6) | Operator and airframe specific |
| Single side by side position limit | 3,701 kg (thesis) | 3,429 kg (Amerijet BDSF) | Row limit 4,853 kg identical in both |
| A1 and A13 | 2,072 kg and 1,975 kg (thesis) | 2,268 kg and 2,722 kg (Amerijet) | |
| Zero fuel weight rounding | 140,159 kg (Boeing D6-58328) | 140,160 kg (EASA) | Same 309,000 lb |

## References

Air Transport International. (2021). *ATI Boeing 767-300 cargo loading configurations and dimensions* (R6, current as of 9/1/2021) [ATI]. https://www.airtransport.cc/~/media/Files/A/ATSG/AIRTRANSPORT/our-fleet/767-300-ati-configurations.pdf

Amerijet International. (2024). *767-300 BDSF cargo loading configurations* [AMJ]. https://amerijetprod.wpenginepowered.com/wp-content/uploads/2024/12/B767-300-load-configurations.pdf

Amerijet International. (n.d.). *Load configurations* [AMJ-WEB]. Retrieved October 29, 2026, from https://www.amerijet.com/learn/load-configurations

Atlas Air Worldwide Holdings. (2016). *767-300BCF specifications: Dimensions and key data* [ATLAS1]. https://www.atlasairworldwide.com/wp-content/uploads/2018/02/767_300_BCF_One_Sheet.pdf

The Boeing Company. (2008). *Boeing 767-200SF and 767-300F/-300BCF freighter data* [Presentation slides; copy hosted by a third party] [B2008]. https://files.supersite.aruba.it/media/24307_d595b3b4d2275a7e2e52665375071b6e90ba5552.pdf

The Boeing Company. (2024). *767 airplane characteristics for airport planning* (Document D6-58328, Rev. K) [ACAPS]. https://www.boeing.com/content/dam/boeing/v2/airports/acaps/767_REV_K.pdf

European Union Aviation Safety Agency. (2011). *Supplemental type-certificate data sheet 10028430: IAI/Bedek Aviation Group Boeing 767-300 special freighter conversion* (Issue 02) [EASA-BDSF]. https://www.easa.europa.eu/sites/default/files/dfu/EASA-TCDS-10028430_IAI_767--300BDSF_(Special_Freighter_Conversion)-02-16042015.pdf

European Union Aviation Safety Agency. (2025). *Type-certificate data sheet EASA.IM.A.035: Boeing 767* (Issue 11) [EASA-TC]. https://www.easa.europa.eu/en/downloads/7454/en

Federal Aviation Administration. (2024). *Type certificate data sheet A1NM: Boeing 767-200, 767-300, 767-300F, 767-400ER, 767-2C* (Rev. 41) [FAA-A1NM]. https://drs.faa.gov/browse/excelExternalWindow/DRSDOCID150834703020240822132731.0001

Japan Airlines. (n.d.). *JAL fleet & ULD (JAL dimension guide)* [JAL]. Retrieved October 29, 2026, from https://www.jal.co.jp/jp/en/jalcargo/support/aircraft/

Jenkinson, L. R., Simpkin, P., & Rhodes, D. (1999). *Civil jet aircraft design*, Data A: Aircraft data file, Table 3: Boeing aircraft [Online appendix] [JEN]. Arnold. https://booksite.elsevier.com/9780340741528/appendices/data%2Da/table-3/table.htm

National Transportation Safety Board. (2020). *Rapid descent and crash into water, Atlas Air Inc. flight 3591, Boeing 767-375BCF, N1217A, Trinity Bay, Texas, February 23, 2019* (Aircraft Accident Report NTSB/AAR-20/02) [NTSB-AAR]. https://www.ntsb.gov/investigations/AccidentReports/Reports/AAR2002.pdf

National Transportation Safety Board. (2020). *Operational factors, attachment 4: Weight and balance information* (Docket DCA19MA086) [NTSB-W&B]. https://data.ntsb.gov/Docket/Document/docBLOB?ID=8720539&FileExtension=pdf&FileName=DCA19MA086%20Attachment%204%20-%20Weight%20and%20Balance%20Information%20(FINAL)_Redacted-Rel.pdf

Wolfová, T. (2026). *Návrh optimálního rozmístění nákladu na ložné ploše letounu B767-300F* [Optimization of cargo load distribution on the cargo deck of the Boeing 767-300 Freighter] [Master's thesis, VŠB Technical University of Ostrava]. DSpace VŠB-TUO (repository lists the item as issued in 2025) [WOL]. http://hdl.handle.net/10084/159793
