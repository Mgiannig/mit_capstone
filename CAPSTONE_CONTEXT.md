# Capstone Context File: Elite Flower Air Cargo Palletization

**Purpose of this file.** Standing context for any working session (human or Claude) on this capstone. Read it before touching the folder. It complements `contextcapstone-context-brief.md` (the sponsor side: process, glossary, open questions) and does not repeat it. Everything here comes from the submitted deliverables, the project files, the sponsor data, the signed minutes, the advisors' feedback or decisions taken by the team. Nothing is assumed; where a fact is missing it is marked as missing.

**Source of truth for the project narrative:** the submitted Delivery 3 manuscript (`deliverables/D3_analysis/Third deliverable 15 nov.docx`, 15 November 2026), which carries Sections 1 to 3 of Delivery 2 and adds Sections 3.5, 4, 5 and 6. Where this file and that manuscript disagree, the manuscript wins and this file must be corrected.

**Last updated:** 17 November 2026 (added Delivery 3 as submitted and its loose ends, the heuristic prototype, test sets and calibration files, meetings 11 to 16 from the signed minutes and the guidance on record for Delivery 4; previous update 9 November 2026).

---

## 1. Project identity

| Item | Value |
|---|---|
| Program | MIT GCLOG (Graduate Certificate in Logistics and Supply Chain Management), Capstone Project, Class of 2027 |
| Title (Delivery 2 and Delivery 3 manuscripts and posters, Delivery 3 executive summary) | Optimizing air cargo palletization for fresh flowers and blueberries on cargo aircraft |
| Earlier title (Delivery 1 and the executive summary) | Optimising Flower and Blueberry Palletisation for Air Cargo on the Bogotá Miami Corridor. The executive summary in the Delivery 2 package still carried this older title and British spelling; the Delivery 3 executive summary uses the current title |
| Team | Albo, P. (Universidad Iberoamericana, Mexico City); Cano, A. (Universidad Latinoamericana, Mexico City); Gianni, M. (Universidad Torcuato Di Tella, Buenos Aires). All three under MIT Center for Transportation and Logistics. Bios and affiliations as printed in the executive summary. The Delivery 3 manuscript header prints: Albo, Department of Industrial Engineering, Universidad Iberoamericana; Cano, Department of Industrial Engineering, Universidad Latinoamericana; Gianni, School of Business, Universidad Torcuato Di Tella; advisors, Center for Transportation and Logistics, MIT |
| Advisors | Edgar Gutierrez-Franco, PhD; Harol Mauricio Gamez-Alban, PhD; Christopher Mejia-Argueta, PhD (names as printed in the minutes and the executive summary) |
| Sponsor | The Elite Flower Group (Elite Group), Colombian floriculture; exports flowers and blueberries to the United States by air. Sponsor contact on record: Claudia Johana Herrera Torres, Chief Data Officer (meeting 8). Other sponsor contacts (met in the October sponsor meeting, Section 6): Nicolás Montoya, about ten years at Elite, in charge of packing, e commerce, Farm Direct and dispatch; Julie Marcela Herrera Cárdenas, assigns priorities to the postharvest sites and decides which airline each order flies with (the "Julies" of the minutes). Blueberries belong to a separate unit, Elite Blue |
| Route in scope | Bogotá to Miami |
| Working language | English for every deliverable; chat with Mariano in casual Spanish |
| Team ID in the feedback sheet | 10 |

## 2. Deliverables and status

1. **Delivery 1, Introduction.** Submitted (`deliverables/D1_introduction/Introduction_Capstone_D1.docx`, poster D1, executive summary v2). Score recorded 0.9. Advisors' feedback in Section 9.
2. **Delivery 2, Methodology.** **Submitted on 12 October 2026** as `2nd Capstone.zip`, which contains: the manuscript (`Second Deliverable GCLOG G8 VF.docx` and `Second Deliverable GCLOG G8.docx (1).pdf`; both are the same 8 page PDF despite the .docx name), the poster (`GCLOG_Poster_Elite_Flower_VF.pdf`), the signed minutes (`Minutes_Summary_Elite_Flower_VF.pdf`, meetings 6 to 10) and the executive summary (`Executive_Summary_TheEliteGroup_D1 v2 (1).pdf`, unchanged from Delivery 1). The editable Word source is `deliverables/D2_methodology/Second Deliverable GCLOG G8.docx` (last saved 12 October, 03:26, minutes before the PDF was produced; treat the PDF as final). Feedback: positive, the team was the best graded group (signed minutes, meeting 13); the reviewers' comments were to be corrected with the changes marked (meetings 13 and 14). A revised manuscript, `GCLOG Capstone Project manuscript 5 nov.docx`, was the base text for Delivery 3 (reported by Mariano); it is tracked in git but missing from the Windows copy of the folder (Section 8).
3. **Delivery 3, Analysis.** **Submitted for the deadline of 15 November 2026** (deadline in the signed minutes, meeting 12; the poster was last saved on 15 November at 23:32 Buenos Aires time; the exact time and the format of the upload are not recorded in the folder). Package in `deliverables/D3_analysis/`: manuscript `Third deliverable 15 nov.docx`, poster `Poster_CapstoneD3.pptx`, signed minutes `Minutes_summary_TheEliteGroup_Deliverable3.docx` (meetings 11 to 16) and executive summary `Executive_Summary_TheEliteGroup_D3.docx`. Content in Section 3A, loose ends in Section 4A. No score or feedback on file yet.
4. **Delivery 4, Conclusions and final manuscript.** Next. Not started. Guidance on record in Section 2.2. The due date is not on file.

`deliverables/Capstone feedback.xlsx` still holds only the Delivery 1 score (D2 to D4 show #DIV/0!). Its header gives the weights of the four deliveries (0.1, 0.2, 0.3, 0.4) and the criteria. Delivery 3: plagiarism, how the data was handled, what the results are, how to interpret the results, poster. Delivery 4: plagiarism, what the consequences of the results are, how those consequences can be applied, introduction, methodology, results, conclusion, poster. The dates in that header are template dates from 2023.

### 2.1 Guidance for Delivery 3 (historical; Delivery 3 is submitted)

From `meetings/notas capstone.txt` (Mariano's notes of the advisors' guidance; date and meeting not recorded in the file) and the advisors' meeting of 15 October:

- Present preliminary results, with a careful introduction that connects to the methodology and shows that the promised steps are being followed. Show the analysis, what the mathematical model looks like and what the heuristic returns, with an interpretation of how it was built and what it implies for the company. Results will be strengthened later, and it is acceptable to say that the next delivery will do more.
- Results of stage one (boxes into pallets) are enough for this delivery.
- Reviewers will look for why the proposed build is better than the current one: add a comparison with clear metrics, for example space utilization and number of boxes loaded, and a projection of how much could be reduced.
- Scenarios: what happens with a whole pallet of blueberries, where it goes and why (the priority is that the flowers arrive); scenarios that mix products.
- Method (15 October): choose a heuristic and do not build a matheuristic, there is no time for it. Formulate the MIP and solve only small cases in Gurobi as a reference or bound; the real case will be very hard for Gurobi. Start with simple, obvious greedy decisions and add complexity step by step; one heuristic for both stages or one per stage chained. VNS and ALNS were mentioned as more elaborate options. Read on heuristic design and bring a flow diagram and step by step pseudocode (sort boxes, take the largest, assign...) with numbers to each meeting. This is the third capstone with Elite (Gurobi first, simulation with machine learning second), so the heuristic is what distinguishes this one.
- Scope (15 October): model the belly of commercial aircraft (contracted space) as the base case and treat charter as an exception with an explicit trigger; capacity per aircraft type is a parameter.
- Product mix (15 October): avoid offering every combination to the sponsor. Options discussed: proportion bounds (for example at least 80% flowers), scenarios from the current state (least preferred) and, preferred, a relaxed model that chooses the best mix, to which Elite's conditions are then added, comparing ideal, current and restricted. Reusable ULD archetypes (flowers only, mixed) keep the combinations manageable.
- Every assumption is validated with Claudia before use; requests that need other teams go by email through her.

### 2.2 Guidance on record for Delivery 4

Nothing has been said yet about Delivery 4 as such. What bears on it, from the signed minutes (meetings 12 to 16), Mariano's notes of 12 November (`meetings/12-11.txt`) and the commitments printed in the Delivery 3 manuscript:

- **Stage two is committed in writing.** Sections 3.3 and 5.1 of Delivery 3 and the executive summary say that the assignment of ULDs to aircraft positions and the whole aircraft weight and balance come in the next deliverable. Meeting 16: pallet placement and left and right weight balancing are left for the final stage; savings at pallet level may be modest and larger differences are expected in stage two; a heuristic for the two end positions (nose and tail) is still missing.
- **The heuristic is expected to improve.** Section 3.5 says the solution starts with a simple greedy approach and that complexity will be added step by step; Section 3.4 says results are expected to improve upon further iterations. Advisors: refine the rules of the greedy algorithm later; VNS and ALNS only as reference reading; no matheuristic; avoid advanced three dimensional heuristics aimed at stability or dynamic shaking, since the scope is static with regular boxes (meetings 12 and 13). On 17 November Mariano set the next step: design a better stage one heuristic for Delivery 4. Starting material in Section 5.3.
- **Comparison with current practice.** Reviewers will look for evidence that the method beats current practice, with clear metrics: space utilization, number of boxes, cost, aircraft utilization, with a projected improvement if not yet validated (meeting 15). Calibrate against a historical baseline with the same aircraft and the same flower demand before using the algorithm for future operations (Gutierrez-Franco, meeting 16). The comparison is left open for the final delivery, and it does not matter if Delivery 3 shows no saving, because one more optimization step is still to come (notes of 12 November; the "7%" in those notes is the advisor's example of how to phrase a rough comparison, not a result).
- **Validation still owed.** Section 3.6 promises the gap against the Gurobi optimum on instances of 10 to 100 boxes; Delivery 3 reports no gap.
- **Document.** A clear strategy for how the algorithm is described and what inspired it; coherence of the new sections with the rest; every table and figure explained and justified; the instance design justified; what is preliminary stated as such; the work is evaluated against the literature review and how it matches what is done (notes of 12 November; meeting 16). The appendix on the concave cargo space (tower height) that the advisors asked for in meeting 16 is not in the submitted Delivery 3.
- **Limits set by the advisors.** Do not commit to Elite on deliverables or scope (meeting 12). Stay on the aircraft, with no maritime comparison; the phytosanitary limit on blueberries by air is only flagged to Claudia (meeting 15).
- **Criteria of the feedback workbook for Delivery 4:** consequences of the results, how they can be applied, and the full manuscript (introduction, methodology, results, conclusion) plus the poster.

## 3. What the submitted Delivery 2 commits to

This section records the positions the team has put in writing. Later work must either follow them or change them deliberately. The Delivery 3 manuscript carries Sections 1, 2 and 3.1 to 3.4 of Delivery 2, so what follows still stands in writing; what Delivery 3 adds is in Section 3A.

### 3.1 Research questions (Section 1 of the manuscript)

1. How can the palletization of flowers and blueberries be optimized to maximize the use of available air cargo capacity? The manuscript answers: the methodology will focus on increasing weight and volume to an optimal point for each shipment.
2. What packaging strategies can improve volumetric and weight efficiency while still complying with aircraft and product restrictions? Answer: a specific packing method for each ULD and how the ULDs must be distributed in the aircraft's cargo spaces.
3. What operational benefits could a decision support tool provide for daily load planning? Answer: cost reduction was identified as the sponsor's top priority, achieved by increasing weight and/or volume per shipment.

### 3.2 Scope and problem statement

- Scope: loading of the ULD and assignment of loaded ULDs to positions in the aircraft. Excludes first mile transport to the airport and anything after the ULD is loaded.
- Problem as stated by the team: box distribution, pallet assembly and ULD loading are done solely on staff experience, with no defined system or criteria, so the outcome varies with who loads; the company spends too much on shipping because it does not fully use the aircraft's capacity and/or volume.
- Contribution claimed: the sponsor's situation reverses standard packing formulations. Volume is fixed and contracted at a fixed cost, so the decision is which boxes to load, with flower demand served first and the remaining space allocated to blueberries.
- Managerial outputs promised: a baseline of volume and weight utilization on the route; a recommendation for standardizing box dimensions; a decision rule for assigning blueberries (today handled during shipment preparation rather than by policy). No improvement estimates before the baseline is computed.
- Model announced in the introduction: a two stage deterministic optimization model; stage one arranges the ULDs, stage two positions them in the aircraft. Delivered as a decision support prototype for the Boeing 767 "with a structure that can be extended to the Boeing 747 and the Airbus A330" (introduction wording; see Section 4 on this).

### 3.3 Literature review (Section 2)

Five subsections: 2.1 air cargo transport of perishables (Chaomuang and Jantapirak, 2026); 2.2 air cargo load planning (Brandt and Nickel, 2019; Tseremoglou et al., 2022; Desai et al., 2023); 2.3 ULD constraints and 3D packing (Brandt and Nickel; Paquay 2017 with 2016 and 2018 as the published versions; Tseremoglou); 2.4 cargo utilization and packaging design (Kim and Lee, 2026; Ikegaya et al., 2023); 2.5 application to fresh products and research gap. Gap stated: no reviewed study handles flowers and blueberries in the same ULDs with a priority between products; the challenge is to use fixed capacity while respecting each product's priority. A comparison table closes the section (eight rows: the team's own approach, Brandt and Nickel, Paquay et al. 2018, Chaomuang and Jantapirak, Desai et al., Ikegaya et al., Kim and Lee, Tseremoglou et al.; columns air cargo, ULD configuration, aircraft loading, packaging design, perishable goods, mixed cargo).

### 3.4 Methods and procedures (Section 3), five steps

1. **Mapping the current build up process.** From the trucks leaving the farms to the built contour at the airport in Bogotá. As described by the sponsor: airline personnel receive a manifest file and decide on the go how to build the contours box by box; a truckload may be split across flights, so contours are built as boxes arrive. Output: a process map (who acts, what information exists, which decision is taken) marking the three controllable variables: the box each product goes into, the arrangement within a contour, the contour's position in the aircraft.
2. **Analyzing the historical records.** 264 air waybills, 25 shipping days, 26 January to 30 April 2026, 35 flight instances, 243,446 boxes, 84,082 packing lines. Volumetric weight exceeds gross weight on most flights; average density 137.4 kg per cubic meter against a break even of 166.7. Uses: baseline per flight; initial box catalog of the 35 dimensioned aliases; typical waybill (median 9 box variants, 3 product families) for test instances; confirmed flights as the validation set.
3. **Formulating the problem and the case for optimization.** An air waybill carries on average more than 900 boxes of a median of 9 variants; up to six orientations per box (Paquay, 2017). Objective: value obtained from fixed capacity, measured as the quantity of demanded product loaded per flight in full box equivalents, framed as output maximization (Brandt and Nickel, 2019). Essential constraints (Paquay, 2017): inside the contour, no overlap, allowed orientations, support from below, contour weight limit and center of gravity. Project specific constraint: flower demand served before any blueberry. Preferences: column stacking (Kim and Lee, 2026) and box position for thermal effects (Chaomuang and Jantapirak, 2026). Solved in two stages: contours first (the deliverable), aircraft positions second (following Desai et al., 2023).
4. **Building the decision support model.** Python API: request carries the box list, contour and aircraft parameters and loading rules; response is the build plan; can be re sent as cargo arrives, keeping closed contours. Level one solved by a constructive heuristic placing boxes one at a time at extreme points (Paquay, 2017), boxes sorted by product priority and size, residual space to blueberries after flower demand. Desai et al. (2023) deployed tool is the reference.
5. **Validation, calibration and sensitivity analysis.** Stage one: synthetic instances of 10 to 100 boxes, heuristic compared with the Gurobi optimum (Gurobi Optimization, 2024) to measure the gap (Paquay et al. 2018 reported 3.9 to 4.5%). Stage two: contours rebuilt from historical waybills reviewed with the sponsor, then volume loaded by the model compared with volume actually flown.

### 3.5 Reference list as submitted (22 entries)

Becerra Elejalde (2026); Beranek (2026); Brandt and Nickel (2019); Chaomuang and Jantapirak (2026); Darras (2021); Desai et al. (2023); Fischer (2026); Grammarly (2026); Gurobi Optimization (2024); Ikegaya et al. (2023); IFPI (2026); IFPA (2024); Kim and Lee (2026); Martsynovska (2011); OEC (n.d.); Ospina Henao (2026); Paquay (2017); Paquay, Limbourg, Schyns and Oliveira (2018); Paquay, Schyns and Limbourg (2016); Tseremoglou, Bombelli and Santos (2022); Wäscher, Haußner and Schumann (2007). A footer note on page 1 reads "Grammarly was used for review grammar, spelling and clarity". Gutiérrez, Ballesteros and Torres (2012) is no longer cited anywhere.

## 3A. Delivery 3 as submitted (15 November 2026)

Read from the files in `deliverables/D3_analysis/` on 17 November 2026. Figures are quoted as printed in the manuscript unless another source is named. Later work must follow these positions or change them deliberately.

### 3A.1 Package

- **Manuscript:** `Third deliverable 15 nov.docx` (about 8,600 words; Sections 1 to 6 and references; no abstract and no appendix).
- **Poster:** `Poster_CapstoneD3.pptx` (one slide, 11 by 8.5 in).
- **Signed minutes:** `Minutes_summary_TheEliteGroup_Deliverable3.docx` (meetings 11 to 16, 15 October to 12 November; Section 6).
- **Executive summary:** `Executive_Summary_TheEliteGroup_D3.docx` (current title, a methodology of six steps and a Preliminary Results section).
- Working material in the same folder, not part of the submission: `D3_results_draft.md/.pdf` (English draft of the results with `[TEAM: ...]` marks, superseded by the submitted Section 5), `resumen_heuristico_es.md/.pdf` (team summary in Spanish, 10 November), `avance_etapa1_advisors_es.md/.pdf` (progress report for the advisors, 12 November), `build_pdf.py`, and `figures/` with the figures and the scripts that draw them.

### 3A.2 Structure

1 Introduction; 2 Literature review (2.1 to 2.5 and the comparison table); 3 Methods and procedures (3.1 Mapping the current build up process, 3.2 Analyzing the historical records, 3.3 Formulating the problem and the case for optimization, 3.4 Building the decision support model, 3.5 Algorithm, 3.6 Validation, Calibration, and Sensitivity Analysis); 4 Case study (4.1 to 4.4); 5 Preliminary Results (5.1 to 5.4); 6 Conclusion of the Preliminary Results; References.

Sections 1, 2 and 3.1 to 3.4 carry the Delivery 2 text (not compared line by line), so the research questions, scope, contribution and literature review of Section 3 of this file still stand. Statements in them that bear on what comes next: the introduction says the model "will be calibrated using the sponsor's historical charter flight records"; 3.3 says the sponsor "operates fixed-cost charter flights", and that "The present delivery develops and reports the first stage of the optimization process. The second stage will be presented in the next delivery"; 3.4 says "This delivery reports the first version of the heuristic that builds the contours. Results are expected to improve upon further iterations". The first row of the comparison table is "Gianni, Cano & Albo (2026)", a "Two-stage constructive heuristic: contours first, aircraft positions second".

### 3A.3 The algorithm (Section 3.5)

- **Framing.** On the advisors' advice the solution starts with a simple greedy approach, and complexity will be added step by step.
- **Sources of the design**, all cited through Paquay (2017): boxes of several types arranged in rows or columns, as in wall building (George and Robinson, 1980); a box order fixed in advance by a sorting criterion such as volume (Crainic et al., 2008); the first fit decreasing rule (Martello and Toth, 1990). Column stacking is preferred because vertically aligned boxes keep the compression strength of corrugated board (Kim and Lee, 2026). The test instances use five box types.
- **Algorithm 1, "Stage one heuristic: greedy columns".** Input: box types with dimensions, weight, product, priority and quantity available; contours in loading order, each with its stepped shape and weight limit; payload available to the contours. Output: position of every loaded box in every contour; boxes left unloaded. Line 1: sort the types by product priority, then by decreasing volume. Line 2: for each contour. Lines 3 to 5: while a type with stock fits on the free floor, within the weight limit of the contour and within the payload, take the first such type and place one box on the floor, in the first row with room for it, otherwise in a new row along the length; this box starts a column. Lines 6 to 9: while a type fits on the column, place the type already on top if one more box of it fits, otherwise the first type in the list that fits. Line 11: move the load of the contour as one block toward the center of the base, as far as the contour allows. Line 13: validate every contour (inside the contour, no overlap, support, weight limit, center of gravity) and report the indicators. With blueberries: before line 2 the pallets are placed in the first contours, as the build mode states, and lines 2 to 12 then load the flowers.
- **Figure 1** is the flow diagram (`figures/fig_flowchart_en.png`). Columns are placed across the width starting from the inboard edge; a new row opens along the length when the box has no room in the open rows.
- **Fit tests.** Shape: the fuselage is curved, so a column rises only to the height the contour allows. Support: a box goes on a column only if it stays inside the footprint of the box below, so every box rests over its whole base. Weight: the limit of the contour and the payload. The contour weight limit in these runs is 6,804 kg, a generic rating of the pallet (Cargolux, n.d.; VRR, n.d.), because the limit of each aircraft position is not available. Boxes lie flat and turn only around the vertical axis. The manuscript says these restrictions may change after the preliminary results are validated with the sponsor.
- **Build modes.** Flowers only. Exclusive: a contour holds blueberries or flowers, never both. Mixed: up to two blueberry pallets stand in the center of a contour, at least 25 cm from the edge of its base, and the algorithm fills the floor around them; justified by the middle of a ULD being where temperature varies least (Chaomuang and Jantapirak, 2026).

### 3A.4 Validation, calibration and sensitivity analysis (Section 3.6)

Four stages. (1) Instances of 10 to 100 boxes: the heuristic against the Gurobi optimum; the difference is the gap (Paquay et al., 2018, obtained 3.9% to 4.5%). (2) A validator runs on every contour against the constraints of 3.5; a contour that fails is reported. (3) Historical flights: the model rebuilds each load with the same boxes and the loaded volume is compared with the volume flown. (4) Sensitivity analysis on three inputs: the blueberry share (up to 30% of the chargeable weight of the aircraft), the payload, and the order of the boxes (sorted against a random arrival order). Box dimensions are assumed for now and will be replaced when the real measurements are available.

### 3A.5 Case study (Section 4)

- The sponsor is not identified by name and the figures are aggregated.
- **4.1 Company and operational context.** Charter flights contracted at a fixed cost per flight, mainly on Boeing 767 freighters; some dispatches fly on Boeing 747 and Airbus A330; only the 767 data are considered. The objective is to maximize the requested product shipped within a fixed capacity. Flowers have loading priority and blueberries fill the remaining capacity.
- **4.2 Current build up process and stakeholders.** States that the process was documented through three semi structured interviews held between August and September 2026 with the director of the logistics area and its operating staff. Three features: cargo arrives staggered and the full manifest is rarely available when the build up begins; airline staff arrange the boxes by experience, with no formal rules or loading plan, and weather changes the available payload; the result varies with who builds and the company often pays for unused capacity. Cost reduction through better use of the contracted capacity is the stated priority. A stakeholder map (printed as "Figure 4.1") sets the boundaries of the model.
- **4.3 Historical data and baseline.** The three files joined by waybill; 264 waybills, 35 flights, 25 days, 243,446 boxes, 84,082 packing lines; identical lines kept. Full box equivalents: full 1, half 0.5, third 0.333, quarter 0.25, eighth 0.125. Density 137.4 against 166.7 kg/m3. Baseline: median utilization of the aircraft 81% of chargeable weight and 93% at best.
- **4.4 Aircraft and ULD configuration** (the text is about the data and the boxes). Volumetric weight exceeds gross weight on 254 of 264 waybills. Box mix: full 22.4%, half 41.4%, quarter 31.2%, third 3.9%, eighth 1.1%. Per the sponsor: more than 200 box SKUs, 86% of the cargo in 15 of them, none above 16 kg. Dimensions are recorded for 32% of the boxes, so the model uses modular box dimensions defined by the team, with the volume of the full box set to match the volume billed on the waybills. The records hold no blueberry shipments and do not identify the aircraft. The baseline is computed on the 24 flights with loads equivalent to a Boeing 767.

**Table 4.1 of the manuscript, flower box types used in the model (assumed dimensions).**

| Box type | Length by width by height (cm) | Volume (L) | Weight (kg) | Full box equivalent | Share of boxes |
|---|---|---|---|---|---|
| Full (F) | 100 by 50 by 21 | 105.0 | 14.35 | 1.000 | 22.4% |
| Half (H) | 100 by 25 by 21 | 52.5 | 7.18 | 0.500 | 41.4% |
| Quarter (Q) | 100 by 25 by 10.5 | 26.3 | 3.59 | 0.250 | 31.2% |
| Third (T) | 100 by 33 by 10.5 | 34.7 | 4.78 | 0.333 | 3.9% |
| Eighth (O) | 100 by 12.5 by 10.5 | 13.1 | 1.79 | 0.125 | 1.1% |

### 3A.6 Preliminary results (Section 5)

**5.1 Test design.** The 22 PAG positions of the Boeing 767 main deck. Main metric: chargeable weight (CHW) against the sponsor's target of 2,082 kg per position, 45,804 kg for the 22 positions (cited as a personal communication of the sponsor's Chief Data Officer, 2026). Also reported: volume used, flower boxes loaded, their full box equivalents (FE) and the total gross weight of the aircraft, which cannot exceed a payload of 52,480 kg (Boeing, n.d.). Stage two is not developed, so every comparison is at ULD level; whole aircraft weight and balance is left for the next deliverable.

**5.2 Calibration against actual flights.** Of the 35 flight records, 15 were excluded (11 whose cargo exceeds the capacity of the 767, two not bound for Miami, two partial loads transferred between aircraft). From the remaining 20, four were chosen with criteria defined before running the model. Whole aircraft target: 64,707 kg. Preparation of each flight: count the real boxes by type; scale the height of the model boxes by k_vol and their weight by k_weight until total volume and weight match the shipping records; assign 70.8% of each box type to the 22 positions (45,804 / 64,707) and keep the other 29.2% as flown, counted only against the payload. The even split across positions is an assumption the data cannot verify. Payload of each run: 52,480 kg minus the real weight of the 29.2%.

| Flight | Date and reason | Actual CHW (kg) | Share of aircraft target | Boxes assigned to the 22 positions | CHW of those boxes (kg) | k_vol | k_weight |
|---|---|---|---|---|---|---|---|
| C1 | 30 January; fullest (Valentine's Day) | 60,042 | 92.8% | 4,255 | 42,499 | 1.062 | 1.063 |
| C2 | 26 April; second fullest (Mother's Day) | 59,550 | 92.0% | 5,363 | 42,161 | 1.096 | 1.051 |
| C3 | 30 April; printed as "flight 767" | 55,226 | 85.3% | 4,285 | 39,092 | 0.960 | 0.949 |
| C4 | 21 April; closest to the median | 52,933 | 81.8% | 4,692 | 37,463 | 0.981 | 0.979 |

R1 gives the heuristic only the boxes that flew, all mandatory. R2 adds optional boxes in the same mix, equal to the unused volume of the real flight plus 5%.

| Flight | R1: ULDs used (of 22) | R1: ULDs equivalent to target | R1: remaining payload (kg) | R2: extra boxes offered | R2: extra boxes loaded | R2: volume used | R2: remaining payload (kg) | R2: gain (points of the aircraft target) |
|---|---|---|---|---|---|---|---|---|
| C1 | 21 | 20.4 | 3,190 | 764 | 195 | 91.0% | 930 | 4.3 |
| C2 | 20 | 20.3 | 5,638 | 1,016 | 341 | 93.2% | 2,328 | 6.5 |
| C3 | 19 | 18.8 | 7,717 | 1,227 | 472 | 91.7% | 2,452 | 10.0 |
| C4 | 19 | 18.0 | 9,147 | 1,618 | 680 | 92.0% | 2,376 | 12.8 |

Reading in the manuscript: in R1 the heuristic loaded every box that flew, in 19 to 21 ULDs, with payload to spare; in R2 it filled the 22 positions and space was the limit on every flight. The calibration shows plausible results and unused space on those flights; it does not say why the space was left (the build, or not enough cargo that day).

Comparison per ULD (printed as "Table 6.3"), asked for by the advisors:

| Flight | Full ULD packed by the heuristic (kg CHW) | Share of the target per position | Actual average per position (kg CHW) | Share of the target per position |
|---|---|---|---|---|
| C1 | 2,063 | 99.1% | 1,932 | 92.8% |
| C2 | 2,115 | 101.6% | 1,916 | 92.0% |
| C3 | 2,063 | 99.1% | 1,777 | 85.3% |
| C4 | 2,086 | 100.2% | 1,703 | 81.8% |

The actual average is main deck CHW divided by 22 positions under the even split, not a measured ULD. A full ULD of the heuristic uses 91% to 94% of the available volume.

Random order (Table 5.4): the real boxes of each flight shuffled ten times and loaded with the same rule, each box in the first ULD and first column where it fits. Range over the four flights:

| Loading method | Volume used | Actual boxes loaded |
|---|---|---|
| Heuristic, random order | 62% to 66% | 72.8% to 86.1% |
| Actual flights | 75% to 85% | 100% |
| Heuristic, sorted (R2) | 91% to 93% | 100% |

**5.3 Flower only scenario.** With the sponsor's average box mix the heuristic loads 2,570.6 FE in the 22 ULDs, 98.2% of the main deck target. Weight is the limit: the 52,480 kg payload is reached with about 90% of the volume used. With the 53 tonnes mentioned by the sponsor the result is 99.6%. With these box sizes the 767 runs out of weight and space almost together, leaving little weight for another product.

**5.4 Blueberry scenarios.** Shares of 5%, 10%, 20% and 30% of the total CHW of the aircraft. Blueberries arrive on pallets of 240 boxes, 452 kg and 151.6 cm high, with nothing stacked on top. All blueberries must be loaded; flower boxes are optional. Printed as "Table 6.5"; the shares of the target for the intermediate scenarios are in Figure 5.1 and in the table of the poster.

| Scenario | Blueberry pallets | ULDs with blueberries (of 22) | Flower FE carried | Limiting factor | Share of the main deck CHW target |
|---|---|---|---|---|---|
| Flower only | 0 | 0 | 2,570.6 | Weight | 98.2% |
| 5% exclusive | 8 | 4 | 2,165.6 | Space | 89.8% |
| 5% mixed | 8 | 4 | 2,343.1 | Weight | 96.6% |
| 10% exclusive | 15 | 7 | 1,805.2 | Space | 83.1% |
| 10% mixed | 15 | 8 | 2,118.9 | Weight | 95.1% |
| 20% exclusive | 29 | 14 | 951.0 | Space (flower pool ran out before the last ULD was full; slightly understated) | 64.6% |
| 20% mixed | 29 | 15 | 1,668.6 | Weight | 92.0% |
| 30% exclusive | 43 | 22 | 0 | Space | 42.4% |
| 30% mixed | 43 | 22 | 1,218.2 | Weight | 88.9% |

Reading in the manuscript: blueberries always lower the load a little, and how much depends on the build. Mixed ULDs stay between 88.9% and 96.6% of the target and stop at the weight. Exclusive ULDs fall from 89.8% at 5% to 42.4% at 30% and stop at the space: only two pallets fit in a ULD because of their height, they use a little over a quarter of its volume and the rest travels empty; at 30% the 43 pallets take the 22 positions and no flowers travel on the main deck.

### 3A.7 Conclusion of the preliminary results (Section 6)

The results show how the method works and which limit is reached first; they are not savings for the sponsor. The headroom of 4 to 13 points found in the calibration is a potential under the current assumptions. Reasons given: flower box dimensions are assumed and modular, which favors the column rule; real dimensions may differ; the heuristic chooses the box that fits best while the airport team works with boxes as they arrive; the real ULD builds of past flights are not available, only totals, so 767 aircraft and an even split were assumed; R1 is not a demanding test because modular boxes are easy to fit.

### 3A.8 Executive summary and poster

- **Executive summary.** Summary and introduction as in Delivery 1 and 2 (the goal is still worded as reducing transportation costs). Methodology in six steps (process mapping, historical data, two stage formulation, Python decision support tool, constructive heuristic for stage one, validation). Preliminary Results repeat the manuscript: calibration (19 to 21 of 22 positions; gain of 4.3 to 12.8 points), results per ULD (99.1% to 101.6% of the 2,082 kg target; 91% to 94% of the volume; actual flights 81.8% to 92.8%; random order 62% to 66% of the volume against 75% to 85% on the actual flights), flower only (98.2%), blueberry scenarios (mixed 88.9% to 96.6%; single product ULDs from 89.8% to 42.4%) and limitations, with stage two announced for the next deliverable.
- **Poster.** Sections: Motivation / Background, Key Question / Hypothesis, Relevant Literature, The Problem, Methodology (five chevrons), Initial Results, Expected Contribution. Initial Results: "81%" median main deck use on actual 767 flights (best 93%) as today's baseline; "~100%" of the CHW target per ULD built by the heuristic (99% to 102%); "4-13 pts" of the aircraft target left unused on four actual flights; the blueberry table (mixed 96.6%, 95.1%, 92.0%, 88.9%; exclusive 89.8%, 83.1%, 64.6%, 42.4% at 5%, 10%, 20% and 30%). Expected Contribution: a benchmark of volume and weight use on the route, a decision support prototype for the Boeing 767 delivered as an API, and a decision rule for allocating blueberries.

### 3A.9 Reference list as submitted (24 entries)

Becerra Elejalde (2026); Beranek (2026); Boeing (n.d.); Brandt and Nickel (2019); Cargolux (n.d.); Chaomuang and Jantapirak (2026); Darras (2021); Desai et al. (2023); Fischer (2026); Grammarly (2026); Gurobi Optimization (2024); Ikegaya et al. (2023); IFPI (2026); IFPA (2024); Kim and Lee (2026); Martsynovska (2011); OEC (n.d.); Ospina Henao (2026); Paquay (2017); Paquay, Limbourg, Schyns and Oliveira (2018); Paquay, Schyns and Limbourg (2016); Tseremoglou, Bombelli and Santos (2022); VRR (n.d.); Wäscher, Haußner and Schumann (2007). New against Delivery 2: Boeing, Cargolux and VRR.

## 4. Loose ends inside the submitted Delivery 2 (most carried into Delivery 3)

**Status after Delivery 3 (read on 17 November 2026).** Only three of the points below changed. The sensitivity analysis now has its paragraph in Section 3.6 (blueberry share, payload, box order) and results for the three inputs in Section 5. "Analysing" in heading 3.2 became "Analyzing". The header now ties each author to one affiliation. Everything else was carried into the Delivery 3 manuscript unchanged and is still open for the final manuscript: no abstract (the heading itself is gone), the 747 and A330 extension, the objective wording, the Brandt and Nickel citation, the trucks and manifest wording of 3.1, the hyphens, the Grammarly entry (the footer note is gone too), the Paquay table row, the missing references, the editors of the Elsevier chapters, the orphan sentence and the blueberry premise.

Observed by reading the submitted PDF; none of these has been discussed with the advisors unless the 15 October transcript says otherwise.

- **Abstract** is an empty heading.
- **Aircraft.** The introduction promises extension to the Boeing 747 and the Airbus A330; the poster says "other aircraft". The sponsor has confirmed the Boeing 767 (reported by Mariano, 11 October; variant unknown; the confirmation is not recorded in any file). Daynor's former capstone modeled an Airbus A330-200F for Elite (minutes, meeting 9). Record the 767 confirmation with date and source in the brief and align the two documents.
- **Objective wording.** The introduction and the executive summary still say the goal is to "reduce transportation costs" and RQ1's answer says "increasing weight and volume"; Section 3.3 reframes the objective as value from fixed capacity in full box equivalents. The advisors flagged this contradiction in Delivery 1. Prices are not in the data, so the value objective is measured in full box equivalents until the sponsor supplies prices.
- **Brandt and Nickel citation in the introduction** supports "minimization of inputs" while Section 3.3 cites the same paper for "output maximization". Both are in the paper, but the introduction should say which case applies to the sponsor.
- **Sensitivity analysis** is in the title of Section 3.5 and on the poster ("sensitivity analysis on the uncertain inputs"), but the submitted text of 3.5 contains no sensitivity paragraph. The 11 October draft (`literature/drafts/Literature review/06_Methodology_D2.md`) has the three families of inputs to vary (data uncertainty: divisor, missing dimensions, weight limit; rules not yet stated: compatibility, blueberry share and density; scenarios of RQ2: box standardization, second aircraft, low season).
- **Section 3.1 still says "from the trucks leaving the farms"** and "the airline personnel receives a manifest file". Keep only if the sponsor confirmed it; the brief's open question 3 is about arrival visibility.
- **Hyphens and British spelling** survive in the introduction and literature review ("cut-flower", "second-largest", "decision-support", "two-stage", "Analysing" in heading 3.2) while Section 3 was written without them. Decide one convention for Delivery 3 (Section 10).
- **Grammarly entry** is not in APA form; should read Grammarly, Inc. (2026). *Grammarly* (Version X) [Computer software]. https://www.grammarly.com, with the use described in a footnote (the advisors asked for a footnote, meeting 10).
- **Table row "Paquay et al. (2018)"** should also cover Paquay (2017) and Paquay et al. (2016) now that Section 2.3 cites the three.
- **Missing references:** the GCLOG (2026) project brief is quoted on the poster ("three research questions from the official project brief") but has no entry; "Global Floriculture Industry Value Chain, n.d." in the first sentence is Martsynovska (2011) and should be cited by author.
- **Elsevier chapter entries** (Chaomuang and Jantapirak; Kim and Lee) lack editors; could not be verified online from the session (publisher pages blocked).
- **Orphan sentence.** "This supports the idea that combining both products..." has no antecedent since the ballast explanation of Delivery 1 was removed.
- **Affiliations** list four universities without linking each to an author; the references are formatted with the "Heading 1" style in the Word source.
- **Blueberry premise.** The sponsor said in October that blueberries fly almost never from Bogotá and are weight limited (Section 6.1); the problem statement, contribution and RQ wording around blueberries need revisiting.

## 4A. Loose ends inside the submitted Delivery 3 (to resolve in Delivery 4, not to repeat)

Observed by reading the submitted files on 17 November 2026; none has been discussed with the advisors. They come on top of the Delivery 2 points still open (Section 4).

**Structure and numbering**

- Tables are printed as 4.1, 5.1, 5.2, "6.3", 5.4 and "6.5"; the text refers to "Table 5.3" and "Table 6.5". Figures are "Figure 1" (Section 3.5), "Figure 4.1" and "Figure 5.1"; Section 5.3 points to Figure 5.1, which sits in 5.4. The title and the note of Table 4.1 are formatted as headings.
- Section 4.4 cites "Appendix B" for the box calibration, and there is no appendix. The appendix on the concave cargo space that the advisors asked for (meeting 16) is not there either.
- Section 5.1 says the 22 PAG positions were "described in the previous sections", but no section gives the positions or the stepped contour (usable base, bands, volume per position; values in Section 5.2 of this file).
- Section 4.4 is titled "Aircraft and ULD configuration" but holds data findings and the box catalog; it opens with "Three findings" and then counts "First, second, third, Second, Third".
- No abstract; Section 6 is a short paragraph on limitations and there are no conclusions yet.

**Numbers and sources**

- **Payload.** 52,480 kg is cited to the Boeing 767 web page as the published figure for the 767F. Boeing's D6-58328 in the folder gives a maximum structural payload of 54,884, 54,839 or 53,977 kg depending on the engine (Section 5.1), the sponsor said 53 tonnes, and the prototype's assumptions register uses 53,000 kg from the sponsor. One figure with one source has to be chosen; the web page was not checked from the session.
- **Chargeable weight target.** Cited as a personal communication of the Chief Data Officer in 5.1 and as the "sponsor's 767 capacity file" under Table 6.3. The file (`767.xlsx`) is not in the folder.
- **Baseline of 81% and 93%.** Section 4.3 attributes it to "occupancy data shared by the sponsor's team". It is the team's calculation: the chargeable weight of each flight in the sponsor's records divided by the 767 target of 64,707 kg (test set notes; calibration workbook).
- **Flight counts.** 4.4 computes the baseline on "24 flights" (the groupings not coded 5Y) and 5.2 calibrates on 20 (35 minus 15 excluded); the manuscript does not connect the two. 5.2 names three reasons for four flights: C3 was chosen because LATAM is the carrier publicly reported to operate the 767 freighter (calibration workbook), which the table prints only as "flight 767".
- **Main deck.** The manuscript calls the 22 positions "the main deck" and the other 29.2% of the target "outside the main deck". Per meeting 16 the 22 positions are the central section, excluding nose and tail, so the remainder includes the two end positions of the main deck as well as the lower deck.
- **Objective and metric.** Section 3.3 states the objective in full box equivalents; Section 5 measures against the chargeable weight target and reports full box equivalents as a secondary figure. "FB" (4.3) and "FE" (elsewhere) name the same unit. Section 4.3 lists five denominations (S and K are folded into O in the catalog, 0.1% of the boxes).
- **Validation promised and not reported.** The gap against Gurobi on 10 to 100 boxes (3.6, also on the poster) has no result. The validator's outcome is not reported either (prototype documentation: at most two of the 22 contours per scenario fall outside the 10% center of gravity tolerance, no other violation).
- **Calibration criteria.** The manuscript says the criteria were defined before running the model but does not list them. `calibracion_resultados_v1.xlsx` lists five and records that C4 misses criterion 3 by the letter (19 contours used against a limit of 18.99).
- Section 4.3 says "Identical waybills were not removed"; what was kept are identical packing lines (Section 5 of this file, convention 7).

**Description of the operation**

- Sections 3.1 and 4.2 say airline staff receive the manifest and arrange the boxes. The signed minutes of meeting 11 say the pallets are built by a handler at the airport, neither Elite nor the airline.
- Section 4.2 says the process was documented through three semi structured interviews held between August and September 2026 with the director of the logistics area. The minutes in the folder (meetings 6 to 16) record sponsor meetings on 2 October and 15 October with the Chief Data Officer and her team; the minutes of meetings 1 to 5 are not in the folder, so the statement cannot be checked here.
- Section 4.1 has statements with no source on file: that the route "concentrates the majority" of the weekly export volume; that blueberry boxes are "smaller and more sensitive to compression and temperature"; and that "The main objective is that both product families share each flight", against the sponsor's October statement that blueberries almost never fly from Bogotá (Section 6.1).

**Text of Sections 3.5 and 3.6**

- "(sponsor specification)" for the nine box variants: it is the team's analysis of the records (median of nine variants per waybill). Typos: "first decreasing rule" (first fit decreasing), "peach one", "eedge", "besides".
- Section 2.3 attributes the 3.9% to 4.5% deviations to the matheuristics of Paquay (2017); 3.6 attributes the same range to Paquay et al. (2018), written out with four names against convention 1. Section 7 of this file has the verified wording.
- The first row of the comparison table marks aircraft loading and packaging design for the team's own work, which Delivery 3 does not deliver yet.

**References**

- Boeing is dated "(nd)". The Grammarly entry is still not in APA form and its footnote is gone (Section 4).
- The DOIs of Tseremoglou et al. (2022) and Wäscher et al. (2007) are printed ending in "1025798" and "12.0479"; each seems to carry one extra final digit. Check against the publisher.

**Executive summary**

- Says the records run "between January 20 and April 30, 2026" (manuscript: 26 January). Still states the goal as reducing transportation costs and keeps "from the moment the trucks leave the farms".

**Poster**

- "Miami Airport receives about 80%" of the imported fresh cut flowers; the manuscript says around ninety percent (Fischer, 2026). "More than 330,000 metric tons"; the manuscript says more than 338,000.
- Relevant Literature lists Chao and Li (2017), which is not in the reference list.
- Five methodology steps against six subsections in the manuscript; the calibration and flowers only paragraph appears in two text boxes; "Staff at other companies calculate the dimensions (ULD)" and "264 delivery notes" are unclear wordings; the Sponsor field is blank.
- Slide size 11 by 8.5 in, against 41 by 23 in for the Delivery 2 poster.

**Confidentiality.** The manuscript says the sponsor is not named, while the file names of the executive summary and the minutes carry "TheEliteGroup" and the minutes name Elite and its staff.

## 5. Sponsor data: what we have and what it supports

Source: `data/Data_Findings_Report.md` (team analysis, 16 September 2026) and the three workbooks in `data/` (`awb_detail.xlsx`, `flight_list.xlsx`, `shipment_detail.xlsx`), which join on waybill.

Usable findings (attribute to "the team's analysis of the sponsor's records"):

- Volumetric weight exceeds gross weight on 254 of 264 waybills (96.2%). Average density 137.4 kg/m3 against a break even of 166.7 kg/m3 (6,000 cm3/kg divisor, confirmed on only seven waybills). Chargeable minus gross weight is 391,160 kg, 17.6% of the chargeable total. Total derived volume about 13,312.7 m3.
- Seven box denominations: F (1.000), H (0.500), Q (0.250), T (0.333), O (0.125), S (0.167), K (0.200). Full box equivalents are a commercial unit, not space: a quarter box equivalent occupies about 2.1 times the volume of a full box equivalent. Dimensions exist for 32.4% of boxes (35 of 90 aliases); none for T and K.
- Product mix by boxes: bouquets 72.5%, roses 14.5%, alstroemeria 3.2%. No blueberries in the data.
- Median waybill: 9 box variants, 4 denominations, 3 product families, 8 clients. Shipped quantities are complete; ordered quantities are zero (demand is exogenous).
- Two flight size groups by volume (5Y prefix about 567 m3; others 235 to 336 m3), consistent with two aircraft families; no aircraft type named in the files. Waybill prefixes map to airlines where the field is populated: 369 Atlas, 729 Avianca, 985 LAN, 865 Mas Air, 810 Amerijet; the airline is unknown for 37% of the freight (prefixes 592 and 681 unnamed).
- 22.8% of volume is third party consolidated cargo (Bloomstar 11.2%). Ten waybills go to Los Angeles; 36 carry Madrid bound lines. Only two peaks (Valentine's and Mother's Day); no low season.

What the data cannot support: aircraft, ULD, position or capacity data (blocks level 2 and any utilization baseline); weight below waybill level (blocks CG and floor loading); prices (blocks a value objective); 10 waybills cannot be assigned to a flight; departure dates disagree across files. The 39,979 exact duplicate rows in `shipment_detail.xlsx` are real packing lines; never deduplicate.

Guidance received that bears on the data (minutes, meeting 9): blueberries are about 5% of cargo against 95% flowers; limit the analysis to 3 to 5 pallet arrangements; state reasonable assumptions; pallet positions are already defined per aircraft; truck arrival order is not controllable; pallet building is empirical and done by an external airline side company.

Requests to the sponsor, in priority order: (1) aircraft type and configuration per flight with positions, weight limits and CG envelope; (2) box dimension master for all 90 aliases with tare weight and permitted orientations; (3) volumetric divisor per carrier; (4) blueberry records or box formats and densities, plus flower and blueberry compatibility rules; (5) low season month; (6) authoritative departure date field and whether third party cargo may be rearranged. Claudia committed to send pallet construction restrictions tied to the aircraft ULDs (meeting 8); no file in the folder contains them.

**Box measurement request** (`Solicitud_medidas_cajas_Elite.xlsx`, in Spanish). Sheet "Medidas" asks for outer dimensions, full and empty weight, whether the box may lie flat, maximum boxes on top and whether it equals another alias, for 13 priority 1 aliases and 9 priority 2 aliases (with the 35 aliases already dimensioned, coverage would reach about 98% of boxes). Sheet "Referencia equipo" holds the team's own estimates of volume and weight per alias (non negative least squares over the 264 waybills, 90% bootstrap intervals; for example HALF ELITE WHITE about 52.1 L and 7.15 kg) and formulas to compare them with the measured values. **Not filled in:** every answer cell is empty.

**`Concat Elite.xlsx`** is Pedro's analysis workbook (seven sheets: Insights, Concat, Flight_List, Shipment_Detail, Ship_Detail_Pivot, Awb_Detail, Awb _ Detail Pivot). Its data match `data/` exactly; it adds pivots and reconciliations (for example 18.08 kg per box, bouquets 75.5% and roses 14.2% of full box equivalents) and a note to check what the 10 weight limited waybills carried. No new data.

**What the sponsor said in October** (Section 6.1) changes three assumptions: blueberries travel mostly by sea and are weight limited by air; the sponsor's data are charter flights while most annual volume flies in contracted space on scheduled airlines; and Elite imposes no build rules on the handler beyond plastic against water and heavy boxes at the bottom.

## 5.1 Aircraft and ULD reference data (Boeing 767)

Public sources in the folder, read on 9 November 2026. None says which variant or configuration the sponsor's flights use; that is still a sponsor request. Values checked against the PDFs:

- **Boeing D6-58328 Rev K, "767 Airplane Characteristics for Airport Planning", December 2024 (`aircraft/767_REV_K.pdf`).** 767-300 Freighter, table 2.1.5: main deck "up to 24 Type A pallets and 2 special contoured pallets" (General Market Freighter with powered cargo system: "up to 14 M-1 pallets and 2 special contoured pallets"); maximum structural payload 54,884 / 54,839 / 53,977 kg depending on engine; lower deck 4,030 ft3 (1,920 forward, 1,680 aft, 430 bulk, about 114 m3). Figure 2.4.6 shows the Type A main deck pallets as 88 by 108 in. Main deck door 134 in wide, clear height about 100 to 104 in depending on cargo system. No per position weight limits, CG envelope or IATA contour codes.
- **JAL Cargo dimension guide, 767-300BCF (`aircraft/DG_767-300BCF.pdf`, two pages, converted passenger aircraft).** Main deck configuration AS: A1, A2 to A12 left and right side by side, A17 (24 positions). Side by side positions 224 cm (88 in) wide by 244 cm (96 in) high; A1 and A17 318 cm (125 in) base, 201 cm (79 in) high. Maximum gross weight per position (AS): A1 2,073 kg; A2 to A5 3,701 kg; A6 to A7 5,225 kg; A8 to A12 3,701 kg; A17 2,721 kg. Configuration MG (centerline, 96 in wide): M1 to M4 4,819 kg, M5 to M6 6,803 kg, M7 to M11 4,819 kg. Doors (cm): main 340 by 261, front 340 by 167, rear 178 by 167, bulk 97 by 109. Lower deck height 163 cm (64 in). Page 2 lists a main deck "PERISHABLE" position with 2, 12 or 22 °C and states that the lower compartments have no temperature control.
- **Avianca Cargo oversize brochure (`aircraft/oversize_eng.pdf`, metadata 2013).** 767-300 position 88 by 125 in; side by side contour applying to 18 positions: full 88 in width up to 42.7 in height, 79.1 in at 62 in, 63.8 in at 81.8 in, 45.8 in at the 96 in top. Internal inconsistencies: door given as "102×132 in = 259.08×340.3 cm" (340.3 cm is 134 in) and the 16 ft pallet as "96×196 in or 244×318 cm". The T 100 data in `aircraft/767_capacity_notes/` show QT (Avianca Cargo) flying only A330-200 now, so this contour may not describe current QT flights.
- **Atlas Air corporate presentation, May 2025 (`aircraft/Introduction-to-Atlas-Air-Worldwide-May-2025-1.pdf`).** No loading data. Fleet of 113 aircraft, including 5 767-300F operated (20 more 767-300F in Titan dry lease); page 6 says the 767F "primarily serve regional and domestic markets" and page 7 that South America is served with 747-8F and 747-400F.

**`aircraft/767_capacity_notes/`** (01 deck layout and capacity, 02 weight and balance, 03 ULD contours, 04 operators on BOG to MIA) were written before the PDFs above were in the folder and need correcting before use: notes 01 and 03 say D6-58328 and the JAL guide could not be read (both are now here) and mark as gaps values those documents give; main deck door height (105 in from a 2008 Boeing document against 100 to 104 in D6-58328 and 103 in JAL) and lower deck door height (69 in against 66 to 67 in) disagree; note 02 says table 2.1.5 gives 24 pallets of 88 by 125 in, but the table gives no dimensions and figure 2.4.6 shows 88 by 108; lower deck volume (101.5 or 117.5 m3 in note 01 against 114.1 in D6-58328); OEW and structural payload figures from web pages disagree with D6-58328; LD 2 tare 92 kg against 68 kg in D6-58328. Unsourced in the folder: the CG envelope and arms taken from a thesis, the 7% and 35% MAC from a single loadsheet, figures from search result snippets and a third party copy of a Boeing document. The sponsor's "53 toneladas físicas" for the 767 (Section 6.1) is close to the D6-58328 structural payload.

## 5.2 Sponsor inputs and data findings since 9 November

- **Sponsor's 767 capacity file (`767.xlsx`).** Elite's team shared information on two aircraft types after the meeting of 15 October (signed minutes, meetings 11 and 13). The file is not in the folder; its values are known through Pedro's test set (`data_sets/sets_prueba_heuristico_v1.xlsx` and its notes): Boeing 767-300F in the cargo only configuration; chargeable weight target of 2,082 kg per PAG position; 45,804 kg for the 22 side by side main deck positions; 64,707 kg for the whole aircraft as the sum of positions (the file itself states 64,694); 18,903 kg for the rest of the aircraft. Contour of a position as transcribed by Pedro: usable base 303 by 210 cm, 254 cm high, in four bands (210 cm wide up to 119 cm of height, 187 cm up to 157, 150 cm up to 210, 107 cm up to the top), 13.56 m3 per position and 298.4 m3 for the 22. Anchoring every band to the inboard edge, so that only the fuselage side steps in, is the team's interpretation and has to be confirmed with Elite. Which the second aircraft type is, is not recorded in the files read (the sponsor mentioned templates for the A330 in October).
- **Blueberries.** Claudia provided blueberry data and the team complemented it with public information from large Florida suppliers (meeting 15). The test set uses a built pallet of 120 by 103 by 151.6 cm, 452 kg and 240 boxes of 12 by 125 g, with nothing stacked on top, and a sensitivity case with 18 oz cartons. The files read do not separate which values come from Claudia and which from public sources. Pedro raised a phytosanitary limit on Colombian blueberries by air (meeting 15).
- **Baseline of real flights** (test set notes, revision of 7 November; calibration workbook). The 24 flight groupings not coded 5Y reached a median of 81% of the 767 chargeable weight target (not 83%, corrected on 7 November) and 93% at best (60.0 t chargeable, 49.3 t gross). The 11 flights coded 5Y carry 79.6 to 107.2 t of chargeable weight of Elite's cargo alone, above the 767 target, so they flew on another aircraft, probably a 747 freighter. Two flights are not bound for Miami and two carry partial loads moved between aircraft, which leaves 20 candidates for calibration; four were used and the workbook marks the others as available to widen the sample.
- **No pallet level history.** ULDs are built empirically and no manifests are kept (meetings 13 and 14), so any comparison with the current build is indirect.
- **Box sizes implied by the billing** (calibration workbook, sheet Regresion_cajas; non negative regression of the volumetric and gross weight of the 264 waybills on the physical boxes by type, R2 0.97, exploratory). Volumetric kilograms per box, catalog against regression: F 17.5 against 14.26 (the full box would be about 18% smaller than assumed); H 8.75 against 8.76; Q 4.375 against 5.78 (about 32% larger, so not half of an H); T 5.775 against 7.35 (small sample); O not reliable. The total matches the catalog but the proportions between types do not: the full box equivalent factor is not proportional to physical size. The sheet proposes a sensitivity run with F at 100 by 50 by 17.1 cm, Q at 100 by 25 by 13.9 cm and T at 100 by 33 by 13.4 cm.
- **Box measurement request.** Still unanswered when Delivery 3 was written (note to Table 4.1 of the manuscript).
- **Other figures from the minutes.** About 90% of full boxes are bouquets (about 80%) and roses (about 10%); bouquets travel as closed boxes, mixed at the postharvest plant (meeting 13). About 490 full box equivalents per waybill and about 7 waybills per aircraft (Pedro, rough averages, meeting 14). Elite's main revenue now comes from its distribution chain, so a model that integrates flowers with other food products has value and the tool would help it negotiate with airlines (meeting 14).
- **Carriers behind the flight codes** (prototype's assumptions register, from FAA and IATA code lists and the team's analysis): 5Y Atlas Air; QT Avianca Cargo; L7 LATAM Cargo Colombia; CSB and "21" 21 Air (prefix 681); M7 mas; W8 Cargojet; M2 not identified (M2 and W8 share prefix 592).

## 5.3 Heuristic prototype, test sets and results on file

**The prototype (`uld_planner/`).** A Python package with an HTTP API (FastAPI), a command line and an HTML report with a three dimensional view per contour; it can be deployed on Vercel. Its documentation is `docs/DOCUMENTATION.md` (15 sections) and `docs/ASSUMPTIONS.md` (the assumptions register: every value with its status and source). What it holds:

- Stage one, version 0, "greedy columns" (`src/uld_planner/packing/columns.py`). The earlier heuristics were removed on 9 November to start again from this simpler design; later versions are to be measured against it.
- An independent validator of every contour (`packing/validate.py`): inside the contour, no overlap, support, weight, center of gravity.
- Stage two code: assignment of built contours to positions by mixed integer programming after Desai et al. (2023), with a greedy fallback (`loading/aircraft.py`). Not reported in Delivery 3; its aircraft file rests on public sources, not on the carrier's weight and balance manual.
- An exact mixed integer model with a knapsack bound for small instances (`exact/mip_packing.py`). No gap against it has been reported.
- Speed on record: about 15 seconds for about 900 boxes in an early test with invented dimensions (meeting 14, earlier version of the heuristic).

**Inputs.** Pedro's test set `data_sets/sets_prueba_heuristico_v1.xlsx` (v1.1, revised 7 November; notes in the `.md` beside it): the 22 positions with the sponsor contour, the assumed flower boxes of Table 4.1 at 14.35 kg per full box equivalent, the physical mix of the records, the blueberry pallet, a payload of 52,480 kg of which the rest of the aircraft (taken full of flowers at its target) uses about 15,586 kg, and the scenarios. The blueberry share is measured on the chargeable weight of the whole aircraft (Pedro's decision); blueberries bill by gross weight. The flower pool is optional and equals the usable volume plus 5%.

**Calibration files** (root of the folder): `calibracion_vuelos_reales_v1_1.xlsx` (Pedro, 12 November: the 35 flights, the four chosen, the demand per run and five criteria fixed before running) and `calibracion_resultados_v1.xlsx` (13 November: results per run, criteria evaluated, comparison per pallet, random arrival order and the 5% scenario). Scripts in `uld_planner/scripts/` (`d3_calibration.py`, `d3_scenario_5pct.py`); outputs in `uld_planner/outputs/d3_calibration/`.

**Scenario results, full table** (`uld_planner/outputs/scenarios/summary_size.md`, run of 14 November; the 5% rows are in the manuscript, Section 3A.6). Old labels: SEG is exclusive, NUC is mixed.

| Scenario | Flower boxes | Flower FE | Blueberry pallets | Contours with blueberries | Volume used | CHW main deck (kg) | Share of target | Gross weight of the aircraft (kg) |
|---|---|---|---|---|---|---|---|---|
| E00_FLOR | 4,022 | 2,570.6 | 0 | 0 | 90.4% | 44,973 | 98.2% | 52,478 |
| E10_SEG | 3,240 | 1,805.2 | 15 | 7 | 72.5% | 38,065 | 83.1% | 47,976 |
| E10_NUC | 3,229 | 2,118.9 | 15 | 8 | 83.6% | 43,560 | 95.1% | 52,479 |
| E20_SEG | 1,817 | 951.0 | 29 | 14 | 51.5% | 29,584 | 64.6% | 42,180 |
| E20_NUC | 2,476 | 1,668.6 | 29 | 15 | 76.7% | 42,147 | 92.0% | 52,479 |
| E30_SEG | 0 | 0 | 43 | 22 | 27.0% | 19,409 | 42.4% | 34,995 |
| E30_NUC | 1,746 | 1,218.2 | 43 | 22 | 69.8% | 40,728 | 88.9% | 52,479 |
| S20_SEG_18OZ | 1,966 | 1,201.7 | 24 | 12 | 57.3% | 33,977 | 74.2% | 45,785 |
| S20_NUC_18OZ | 2,385 | 1,668.1 | 24 | 12 | 73.8% | 42,145 | 92.0% | 52,478 |

**Results on file that the manuscript does not print** (`uld_planner/docs/DOCUMENTATION.md`, Section 9.3; `resumen_heuristico_es.md`; `calibracion_resultados_v1.xlsx`):

- Flowers only with no payload limit: 101.1% of the target (46,290 kg, 93.1% of the volume) and an aircraft of 53,558 kg. Mixed scenarios with no payload limit: 97.7%, 96.1% and 94.5% of the target at 10%, 20% and 30%, with the aircraft at 53,452 to 54,569 kg.
- A contour with two pallets weighs 904 kg and uses 27.6% of its volume; the same contour with flowers would weigh about 1,722 kg and bill about 2,100 kg. A mixed contour with two pallets still takes 51 full boxes and 20 half boxes. One pallet per mixed contour is worse: 89.6% at 10%, and it cannot take the 29 or 43 pallets of the other scenarios.
- Under the payload a kilogram of blueberries bills one kilogram and a kilogram of flowers about 1.21, so once the payload binds blueberries replace flowers and the aircraft bills less. Under the assumed boxes and payload the ballast idea of Delivery 1 does not hold as stated for the 767.
- Center of gravity: at most two of the 22 contours per scenario stay outside the 10% tolerance (the contour with the partial pallet in the exclusive mode and the last contour that takes flowers when the build stops midway).
- Random arrival order, flowers only scenario, ten draws: 71% to 73% of the target (mean 71.8%; 1,858 to 1,905 FE against 2,571 sorted). On the four calibration flights: 62.0% to 66.3% of the volume (median per flight) and 72.8% to 86.1% of the real boxes loaded. Both are below what the real flights carried, so the rule is weaker than the handlers and cannot stand for the current build; comparing against it would overstate the improvement.
- Calibration criteria: factors k between 0.949 and 1.096 (pass, C2 at the edge); every real box loaded in R1 (pass); contours used no more than the equivalent contours plus one (C1 to C3 pass, C4 misses by 0.006); gain between 0 and 15 points (pass); more headroom on the emptier flights (the order of the gains agrees).
- The mixed mode is on the record as the advisors' idea: blueberries at the center of the pallet surrounded by flower boxes (meeting 13), to balance the weight center and protect them from tarmac exposure, pending literature support (meeting 14).

**Known limits of version 0** (documentation, Section 14; `resumen_heuristico_es.md`; Section 6 of the manuscript): one stack on top of each column; rows keep the depth of their first box; no steering of the center of gravity beyond centering the finished load; nothing on top of blueberry pallets; the blueberry core is always centered, not placed where the boxes around it fit best; no improvement phase; modular assumed boxes that stack without gaps; a pool that always offers a box that fits; one density for every flower box; sorted input while cargo arrives in no order; the 20% exclusive scenario is slightly understated because the flower pool ran out.

**Next technical steps already listed in those files:** the gap against the exact model on instances of 10 to 100 boxes; a version with extreme points (the constructive rule named in Delivery 2); real box dimensions, or the regression sizes as a sensitivity; rebuilding historical flights with their real boxes; the build modes of the test set not covered yet (low blueberry pallets under the flowers, and flowers on top of the core); stage two.

## 6. Meeting log (from the signed minutes in the Delivery 2 and Delivery 3 packages)

| No. | Date | With | Content |
|---|---|---|---|
| 6 | 17 Sep 2026 | Gamez-Alban | Heuristics and metaheuristics; task split; review of Elite's initial dataset |
| 7 | 1 Oct 2026 | Gamez-Alban, Gutierrez-Franco | Feedback on Delivery 1; questions for Claudia; literature review not yet drafted |
| 8 | 2 Oct 2026 | Mejia-Argueta, Claudia Herrera Torres (sponsor CDO) | Q&A: ULDs, wet and dry pack, blueberries, third party cargo, cost of inefficiency, pallet construction; scope clarified. Actions: Claudia to send pallet construction restrictions; meet Nicolás and Julies on pallet building; investigate the concave shape of the aircraft |
| 9 | 5 Oct 2026 | Gutierrez-Franco, Mejia-Argueta, alumni Daynor Bautista and Jaume Pescas | Former teams' work with Elite (integer model for an A330-200F; pallet cubing simulation with heuristics and deep learning); operational facts and guidance listed in Section 5; alumni available as occasional support; review their folder of videos and photos |
| 10 | 8 Oct 2026 | Mejia-Argueta, Gamez-Alban, Gutierrez-Franco | Introduction: add industry context with figures, position the problem, strengthen contributions, add outline. Use "two stage" not "bilevel"; say "deterministic" once; justify optimization over simulation. Literature review: narrative from general to specific with similarities, differences and gaps, plus a comparison table; focus on logistics, not temperature or algorithm detail; APA. Methodology: about four steps, each justified in at least two paragraphs. Grammarly allowed with care, noted in a footnote; share one complete document. Submit by Sunday |
| 11 | 15 Oct 2026 | Claudia Herrera Torres, Nicolás Montoya, Julie Herrera (Elite) | How pallets are built; scope; handler; cargo arrival; 767 and payload; planning; blueberries. Elite's team shared information on two aircraft types afterwards. Detail in Section 6.1 |
| 12 | 15 Oct 2026 | Mejia-Argueta, Gamez-Alban | Blueberry assumptions; charter against commercial scope and objectives; product mix; ULD archetypes; heuristic approach. Detail in Sections 6.1 and 2.1 |
| 13 | 22 Oct 2026 | Mejia-Argueta | Delivery 2 feedback; single aircraft type; no pallet level history; simple greedy heuristic; blueberries at the center; instances. Section 6.2 |
| 14 | 29 Oct 2026 | Gamez-Alban, Gutierrez-Franco | First skeleton of the software; two phases; Delivery 3 content; blueberry placeholders. Section 6.2 |
| 15 | 5 Nov 2026 | Mejia-Argueta, Gamez-Alban, Gutierrez-Franco | Structure of Delivery 3; evidence against current practice; blueberry comparison; timeline. Section 6.2 |
| 16 | 12 Nov 2026 (Google Meet) | Mejia-Argueta, Gamez-Alban, Gutierrez-Franco | Preliminary results presented; calibration; comparison at pallet level; terminology; case study section; pseudocode. Section 6.2 |

### 6.1 October meetings (from the raw transcripts in `meetings/`)

Both transcripts are auto transcribed in Spanish, speakers appear only as "Speaker N" and both stop mid sentence (advisors at about 19:40, Elite at about 17:40), so the end of each meeting is missing. Identifications come from context. Figures below are as transcribed; where the audio is ambiguous it is said.

**Date of the sponsor meeting.** Settled as 15 October 2026 by the signed minutes of Delivery 3 (meeting 11); the prototype's assumptions register still says 20 October. The reasoning before the minutes existed: the file is named `notes-elite-10-20.txt`, but in the advisors' meeting of 15 October (starting about 19:00) Mariano says the team met Elite "hoy" with the person in charge of packing, and Pedro then summarizes content that matches the Elite transcript (which starts at 17:01). The sponsor meeting was therefore most likely held on 15 October. Mariano also says he expanded the questions document for Claudia with all the answers; that document is not in the folder.

**Sponsor meeting** (Claudia opens; Nicolás Montoya and Julie Herrera Cárdenas answer; Mariano, Adrián and Pedro for the team):

- Scope: Claudia stated the focus is "única y exclusivamente" palletization on the aircraft, not how product is packed inside the box. The aim is to add blueberries where no more flower fits by weight.
- Boxes: about 200 references in total; 86% of production ships in 15 references (the remainder is transcribed once as "285" and once as "185" references, inconsistent). Specific boxes for roses, bouquets and arrangements; fan bouquets go flat in lower boxes. A box holds at most 16 kg and is over specified to bear 1.5 to 2 m of stacking, humidity, cold and many transfers. Stems per box vary (for example 400 roses in a full box, depending on stem length 50, 60 or 70 cm and head size). Elite's indicator is stems per volumetric kilogram; freight is paid per kilogram except on charter or sea, where payment depends on the negotiation (sometimes per kilogram, sometimes fixed).
- Aircraft: Elite has templates ("plantillas") for a couple of aircraft, not the whole fleet; most dispatches fly on the 767, there are templates for the A330 operated by Avianca, and some dispatches fly on the 747. For the 767 the capacity was given as "53 toneladas físicas" and "57 volumétricas" (the second figure is spoken by another voice and is unclear). Whether the templates will be shared was not agreed in the recorded part. Optimizing box dimensions for the 767 could open a rate negotiation.
- Who builds: neither Elite nor the airline but the handler at the airport, who palletizes as cargo is received, in an airline temporary warehouse. There are 36 to 40 postharvest sites, each sending one or two trucks a day; cargo arrives mixed, with no order by size and no room to sort. Palletization is immediate; the six hours to a day before departure are paperwork, documentation and crew, followed by weight and balance by position. Waybills should not be split across flights, although it sometimes happens.
- Payload depends on the takeoff time at El Dorado (temperature and pressure) and changes daily.
- Planning (Julie): weekly and monthly space allotments per airline that vary daily; the schedule goes to the postharvest sites at noon and assigns cargo by each airline's cut off time and warehouse. To fill one flight (airline transcribed as "la lund", possibly LATAM, unconfirmed) Julie plans 3,400 full boxes, which can weigh 40 or 60 tonnes depending on the box type; sometimes space is left and sometimes cargo has to be offloaded. About 6,000 full boxes are delivered per day and the airline decides how many flights carry them.
- Charter: used in peaks (Mother's Day, Valentine's Day), where kilograms are optimized; 100 to 200 extra full boxes are sent as a buffer ("comodín").
- Other: damage is not a relevant problem; airline choice depends on reliability (delays of 48 hours were mentioned).
- Blueberries: standard fruit boxes, the same as in Chile and Peru; their logistics is mostly maritime and there are almost no air shipments from Bogotá; being much heavier, they are weight limited, so palletization optimization "no va a ser un plus" for them. They never arrive in the same truck as flowers but may share a ULD, although that is not regular. Nicolás proposed involving someone from Elite Blue.
- Restrictions: Elite imposes none on the handler; restrictions come from the aircraft and air traffic control. Elite only asks for plastic against water and recommends heavy boxes at the bottom.
- Nicolás recommended reviewing the previous team's work and conclusions. The team will work with assumptions and validate them with Elite. Julie was starting to describe a test with airlines begun one or two months earlier when the recording stops.

**Advisors' meeting** (Gamez-Alban and Mejia-Argueta; Mariano, Pedro and Adrián): guidance recorded in Section 2.1. Facts reported by the team: blueberries and flowers are separate chains (Elite Blue mostly by sea, Elite Flowers almost all by air); the data Claudia supplied are charter flights, while much of the annual volume flies in airline contracted space; Mariano corrected that charters happen all year as negotiated, not only in peaks; two objectives were discussed (charter at a fixed rate: maximize boxes; commercial: bring volumetric weight closer to gross weight). Commitments: Elite to email ULD restrictions and Elite Blue information; Claudia to check a meeting with someone from Elite Blue; the team to fix blueberry assumptions (available while the flower pallet is built, generic market packaging), validate priority and proportions with Elite, and bring pseudocode or a flow diagram. Four reviews remain before Delivery 3 (the answer about what is expected "next Thursday" is cut off).

### 6.2 Meetings 13 to 16 (from the signed minutes of Delivery 3)

Advisors are listed as printed in the minutes. Meetings 11 and 12 are the two meetings of 15 October summarized in Section 6.1; the minutes add for meeting 12 that contract driven constraints (guaranteed against last minute space) must be separated from operators' habits, only the first being true constraints, that the guaranteed minimum capacity per flight is to be validated with Claudia, and that the team should not commit to Elite on deliverables or scope.

**Meeting 13, 22 October (Mejia-Argueta).**

- Delivery 2: positive feedback, best graded group; start correcting the reviewers' comments with tracked changes or in red.
- Data (Pedro): after talking with Nicolás the team received information on two aircraft types. Elite's data are all charter; Elite also wants to cover commercial flights but Claudia has no commercial data. The team treats the charter data as if they were commercial, noting that costs come from charter negotiations.
- Aircraft: choose a single type, as earlier capstone teams did; if identifiable, the one Elite already uses for blueberries; check routes on flight tracking platforms, validate with Claudia, and consult Daynor and Jaume without biasing the team's own modeling.
- No pallet level history exists: ULDs are built empirically and no manifests are kept.
- Heuristic: start with a simple greedy algorithm (first fit decreasing: largest boxes first, base layers with full boxes) and refine its rules later. Avoid advanced three dimensional heuristics aimed at stability or dynamic shaking: the scope is static, with regular boxes only.
- Blueberries at the center of the pallet, surrounded by flower boxes, is advisable; consistent with Pedro's finding that in about 96% of cases Elite was charged volumetric over real weight.
- Weight balancing: combine Daynor's weight and volume balance with Jaume's pallet construction, with no more than 7 pallet archetypes balanced left, center and right and nose and tail.
- Instances: two or three with the available data, with box types and quantities as input (for example large boxes arriving first; small boxes first with 70% probability) to challenge the algorithm; run and interpret them.

**Meeting 14, 29 October (Gamez-Alban, Gutierrez-Franco).**

- Mariano presented the first skeleton of the heuristic software, flexible in aircraft dimensions, box types and quantities and product policy (charter against commercial objective; blueberries as a minimum percentage or as leftover space). Initial test with invented dimensions: about 15 seconds with about 900 boxes.
- Run first with all box types, without clustering, and reduce only if it does not scale (the earlier Gurobi capstone reduced to 10 types).
- Two phases: pallet building (phase 1, the priority) and pallet placement in the aircraft (phase 2), simple rules first, one week per phase.
- Delivery 3: clear problem definition, methodology and preliminary results, using public data where Elite's is missing; flow diagram and, if possible, pseudocode in the methodology.
- Blueberries: no data, everything is an assumption; ask Claudia and Chris again for box types and dimensions; meanwhile the three most common standard boxes from public sources (Adrian's contact at a large United States blueberry company said box specifications are defined by the customer).
- Phase 2 idea recorded as Chris's: blueberries at the center of the ULD with flowers around, to balance the weight center and protect them from tarmac exposure; needs literature support.
- Pedro had asked Elite for ULD manifests; nothing more is available.

**Meeting 15, 5 November (Mejia-Argueta, Gamez-Alban, Gutierrez-Franco).**

- Mariano: pseudocode in progress; test instance sets being built; the output of the application is a JSON with pallet positions, available pallets or ULDs, boxes demanded and boxes loaded.
- Structure advised for Delivery 3: methodology (two stage heuristic, flow diagram, pseudocode if time allows), then data and instance description with summary tables, then preliminary results with a careful introduction tied to the methodology. Results may cover stage one only, each one interpreted: how it was built, how to read it, what it means for Elite.
- Reviewers will look for evidence that the method beats current practice: clear metrics (space utilization, number of boxes, cost, aircraft utilization), with projected improvement if not yet validated.
- Blueberry comparison (Elite has no blueberry baseline): stay on the aircraft, no maritime comparison. Proposed: flowers only against Elite's current practice with real flight data, and scenarios splitting capacity between flowers and blueberries (90/10, 80/20, 70/30) with assumed blueberry data. Adrian proposed computing the space and weight left after the best flower arrangement and filling it with blueberries; Gutierrez-Franco supported it.
- Blueberry assumptions: Claudia provided blueberry data, complemented with public information from large Florida suppliers. Phytosanitary limit raised by Pedro: scope stays on aircraft optimization, flag it to Claudia.
- The advisors had expected preliminary results in this meeting and asked for partial results during the week, presented creatively (for example a rendering of the pallet distribution).

**Meeting 16, 12 November (Mejia-Argueta, Gamez-Alban, Gutierrez-Franco; Google Meet).** Raw notes also in `meetings/12-11.txt` (Mariano) and `meetings/Capstone - 2026_11_12 16_03 CST - Notas de Gemini.docx`.

- Mariano presented the team's internal document of preliminary results (algorithm, flow diagram). Code and API working, with independent and stable runs.
- The heuristic follows the Boeing 767 and solves the PAG positions: 22 positions in the central section, excluding nose and tail (Pedro). A heuristic for the two ends is still missing.
- Two blueberry modes evaluated, from 0% to 30%: segregated and core.
- Document the concave cargo space (tower height) in an appendix and refer to it from the main text.
- Calibration: Elite's historical median occupancy is 81% of chargeable weight. Gutierrez-Franco stressed calibrating against a historical baseline (same aircraft, same flower demand) before using the algorithm for future operations.
- Scope of the delivery: stage one only. Pallet placement and left and right weight balancing are left for the final stage. Comparison limited to pallet level: a pallet optimized by the algorithm against one configured in practice by Elite, with the Boeing 767 manual as baseline. Savings at pallet level may be modest; larger differences are expected in stage two.
- Tables: replace the segregated and core labels with flowers only, blueberries only and mixed; fix anomalous rows, clarify column titles, include the total number of pallets.
- Document: add a case study section before methodology and results (company context, interviews, data, route, tied to process mapping, stakeholder mapping and data); justify the instance design; state that results and algorithm are preliminary; explain and justify every table and figure.
- Algorithm: numbered pseudocode with one or two references that inspired the steps, cited where the algorithm is introduced.
- From Mariano's notes: explain how many times an arrangement could repeat; compare an optimized pallet with a pallet as built today, at least in rough numbers per aircraft; no saving now is acceptable because one more optimization step remains; leave the comparison open for the final one.

## 7. Literature base

**Cited in Delivery 2** (PDFs in the folder unless noted): Brandt and Nickel (2019); Paquay (2017); Paquay et al. (2018); Desai et al. (2023); Chaomuang and Jantapirak (2026); Kim and Lee (2026); Ikegaya et al. (2023) (all in `literature/papers/`). Not in the folder: Paquay et al. (2016, ITOR, open access on ORBi), Tseremoglou et al. (2022, open at TU Delft), Wäscher et al. (2007), Darras (2021), Martsynovska (2011) and the press and statistics sources of the introduction. Crainic, Perboli and Tadei (2008) is cited through Paquay (2017) and has no entry, correctly.

Verified facts to reuse without rechecking: Paquay et al. (2018) branch and bound failed on 3 of 30 instances of 10 boxes within one hour, heuristic gaps 3.9 to 4.5% on the 16 instances solved optimally; Paquay (2017) tailored two phase constructive heuristic, extreme points from Crainic et al. (2008), instances of 10 to 100 boxes from a real world box set, available online; Brandt and Nickel (2019) 42% of standard volume arrives in the last 24 hours, 60 to 70% volume utilization on most flights, integration of all steps "will most likely make it intractable", practice is "strictly sequential", solution speed critical, plans must be embedded in interactive tools and shown per ULD.

**Added in Delivery 3.** Cited through Paquay (2017), with no entry of their own, correctly: George and Robinson (1980, wall building), Crainic et al. (2008, sorting and extreme points) and Martello and Toth (1990, first fit decreasing). New entries: Boeing (n.d.), the 767 web page, for the 52,480 kg payload; Cargolux (n.d.) and VRR (n.d.) for the 6,804 kg rating of the PAG pallet. "Research and Markets" is cited through IFPA (2024). The chargeable weight target is cited as a personal communication of the sponsor's Chief Data Officer (2026). The poster of Delivery 3 lists Chao and Li (2017), "Cargo types and load efficiency on airline cargo revenues", which is neither in the reference list nor in the folder. None of the three web sources was checked from the session.

**In the folder, reviewed, not cited:** Hoffmann et al. (2025), Nkwocha et al. (2026), Lukasse et al. (2026) (`literature/papers/`). **Excluded by decision** (`literature/papers/out of scope/`): Schmähl and Hornung (2026), Feng et al. (2026), Balakrishnan (2016).

**Candidates not yet downloaded** (`literature/candidates/00_New_papers_to_download.docx`, 18 entries): Brandt (2017) KIT dissertation; Heßler, Hintsch and Wienkamp (2025, EJOR); Castellucci, Toledo and Costa (2019, output maximization with time availability); Vancroonenburg et al. (2014); Paquay et al. (2016). Downloads must be done by hand; the session network blocks repositories.

**Models for the manuscript:** seven GCLOG capstones in `literature/capstone examples/` with `00_Methodology_examples_review.md`; Monsalve et al. (2023) is the closest template (same advisors, heading "Methods and procedures", opening flow figure, one to two pages).

## 8. Folder map (git repository; `C:\Users\Mariano\Documents\MIT\Capstone project` on the Windows machine, `/Users/mariano/Desktop/capstone/mit_capstone` on the Mac)

Reorganized on 9 November 2026 with `git mv` (history kept). Removed then: the duplicate Brandt and Nickel PDF (byte identical) and two Excel lock files in `data/`. `first_delivery.docx` (identical text to `Introduction_Capstone_D1.docx`) and the empty `notas_extra.txt` were deleted on 9 November outside the Claude session (by the team, not confirmed). `2nd Capstone.zip` is not in this copy of the folder.

**State of the Windows copy on 17 November 2026.** Last commit: 15 November ("pusheando archivos para Pedro"). Not committed yet: the four Delivery 3 files and `Claude outputs/`. Tracked in git but missing from this working copy (not deleted by a Claude session): `GCLOG Capstone Project manuscript 5 nov.docx`, `GCLOG D3 Section 3 working draft 15 nov.docx` and its `SHORT` version, `Guia completa heuristico calibracion y arandano.pdf`, `Guion de narracion video para Elite.pdf`, `Video Elite paletizado resultados preliminares.mp4` and `deliverables/D3_analysis/video/build_video.py`. They were not read for this update.

- `CAPSTONE_CONTEXT.md`: this file. Also stored in the Claude project, in two docs because of its size: `claude/CAPSTONE_CONTEXT.md` (Sections 1 to 4A) and `claude/CAPSTONE_CONTEXT_part2.md` (Sections 5 to 11).
- `contextcapstone-context-brief.md`: sponsor process, glossary, decision variables, open questions. Read together with this file. The only permitted source for statements about how the sponsor operates.
- `deliverables/`
  - `D1_introduction/`: `Introduction_Capstone_D1.docx` (Delivery 1 as submitted) and `GCLOG_Poster_Elite_Flower_D1.pptx`.
  - `D2_methodology/`: `Second Deliverable GCLOG G8.docx` (editable source of the Delivery 2 manuscript), `Minutes_summary_TheEliteGroup_Deliverable2.docx` (editable source of the minutes), `GCLOG_Poster_Elite_Flower_D2.pptx`. The D2 poster was built from the D1 template (three columns, 41 by 23 in): Motivation, The Problem, Key Question, Methodology (five chevrons), Initial Results (left empty on purpose), Expected Contribution, Relevant Literature. Mariano edited it by hand after the build.
  - `D3_analysis/`: the Delivery 3 package (`Third deliverable 15 nov.docx`, `Poster_CapstoneD3.pptx`, `Minutes_summary_TheEliteGroup_Deliverable3.docx`, `Executive_Summary_TheEliteGroup_D3.docx`; Section 3A) and its working material: `D3_results_draft.md/.pdf`, `resumen_heuristico_es.md/.pdf`, `avance_etapa1_advisors_es.md/.pdf`, `build_pdf.py` (builds the PDFs from the markdown files) and `figures/` (flow diagram, cross section, contours in the three build modes, share of target and calibration charts, in English and Spanish, with their `make_fig*.py` scripts).
  - `templates/`: `GCLOG Template_updated.pptx`.
  - `Capstone feedback.xlsx`: advisors' scoring and comments on Delivery 1.
- `meetings/`: `advisors 15-10.txt` and `notes-elite-10-20.txt`, raw meeting transcripts (timestamped, "Speaker N" labels, Spanish with transcription noise), summarized in Section 6.1; `notas capstone.txt`, Mariano's notes in Spanish of the advisors' guidance for Delivery 3 (Section 2.1); `12-11.txt`, Mariano's notes of the advisors' meeting of 12 November, and `Capstone - 2026_11_12 16_03 CST - Notas de Gemini.docx`, the automatic notes of the same meeting (meeting 16, Section 6.2).
- `data/`: sponsor workbooks (`awb_detail.xlsx`, `flight_list.xlsx`, `shipment_detail.xlsx`), `Data_Findings_Report.md`, `box_variants.csv`, `flight_summary.csv`; `Concat Elite.xlsx`, Pedro's analysis workbook with the same data (Section 5); `Solicitud_medidas_cajas_Elite.xlsx`, box measurement request to the sponsor, unanswered (Section 5).
- `uld_planner/`: the decision support prototype (Section 5.3): `README.md`, `docs/DOCUMENTATION.md`, `docs/ASSUMPTIONS.md`, `src/uld_planner/` (packing, loading, exact, data, API, command line, visualization), `scripts/` (Delivery 3 calibration and 5% scenario), `tests/`, `config/ulds.json`, `examples/`, `outputs/` (baseline tables, `scenarios/`, `d3_calibration/`), `app.py` and `vercel.json` for deployment.
- `data_sets/`: `sets_prueba_heuristico_v1.xlsx` and `.md`, Pedro's test set for the heuristic (Section 5.3).
- `calibracion_vuelos_reales_v1_1.xlsx` and `calibracion_resultados_v1.xlsx` (root): design and results of the calibration against real flights (Section 5.3).
- `para_compartir/`: copies made on 12 November to share (progress report, test set and chart for the advisors; team summary and results draft for the team only), with `LEEME.txt`.
- `Claude outputs/`: `Entregable 3 - 15 Nov draft - Sec 3 corregida.docx`, a draft of Delivery 3 with Section 3 corrected (saved 15 November; not read for this update).
- `aircraft/`: `767_REV_K.pdf`, `DG_767-300BCF.pdf`, `oversize_eng.pdf`, `Introduction-to-Atlas-Air-Worldwide-May-2025-1.pdf` (Section 5.1); `767_capacity_notes/`, four notes on the 767 that need correcting (Section 5.1).
- `literature/`
  - `papers/`: reviewed PDFs, including Paquay et al. (2018) and Brandt and Nickel (2019); `out of scope/` holds the excluded ones.
  - `candidates/`: `00_New_papers_to_download.docx/.md`, the candidate list.
  - `capstone examples/`: seven GCLOG manuscripts and `00_Methodology_examples_review.md`.
  - `drafts/Literature review/`: `01` outline, `02` paper summaries, `03` synthesis, `04_Second_Deliverable.docx/.md` (1 October draft, superseded), `05_Zotero_Setup_Guide.docx`, `06_Methodology_D2.md` (11 October three page draft with the sensitivity paragraph and Table 1 of inputs and outputs), `06_Methodology_D2_long_version.md`, `06_Methodology_D2_team_version.md` (Mariano's rewrite, the basis of the submitted Section 3), `07_References_Section3.md` (APA entries verified against the PDFs, with citation forms), `capstone_references.ris`.
  - `drafts/Claude outputs/`: markdown sources of the `Literature review/` files.
  - `drafts/second deliverable AI output methodology.md` (10 October): an AI drafted methodology kept for reference; superseded by the submitted Section 3.
  - `Literature Review Elite.xlsx`: team's paper matrix. `papers-review-human.docx`: team's own summaries of four papers.
- Google Docs still live: "06_Methodology_D2.md" (ID 1nZ4MtG7O4fSuqnkA2l9tYysL3wFFlAjgI1LQbZax3dU, Mariano's version with references) and "Capstone D2 - Section 3 Methods and procedures" (ID 1XIMAkkh5v2c5eh0oTmPHxNtpVOPM9fwy0sWKJQ1UmY0, the 11 October draft). Both superseded by the submitted PDF.

## 9. Advisors' feedback on Delivery 1 (from the workbook) and how Delivery 2 answered it

- Headshots from July; poster too crowded; affiliations and advisors' names must be correct and in the manuscript; manuscript template not used. Delivery 2: affiliations added to the header, poster rebuilt with less text; headshots and the template remain team actions.
- The two level MIP may be more complex than necessary. Delivery 2: level one (packing into contours) is the deliverable; level two runs only if the aircraft configuration is supplied; Brandt and Nickel (2019) cited for sequential practice.
- Needs a section on who will use the findings and how; justify two levels, essential constraints, what the objective represents, computational feasibility, use of historical records. Delivery 2: Sections 3.3 to 3.5.
- If capacity cost is fixed, better utilization does not automatically reduce transport cost. Delivery 2: objective reframed in 3.3 as value from fixed capacity; the introduction still says cost reduction (Section 4).
- AI usage flagged above 35%. Delivery 2: text rewritten by the team; Grammarly declared in a footer note.

### 9.1 Feedback on Delivery 2 and Delivery 3

- Delivery 2: the advisors' feedback was positive, the team was the best graded group and was asked to keep the pace (signed minutes, meeting 13). The team was to correct the reviewers' comments with tracked changes or in red (meeting 13); the advisors were to review the final version in the Drive and Mejia-Argueta's feedback was pending (meeting 14). The comments themselves and the score are not in the folder.
- Delivery 3: nothing on file yet.

## 10. Conventions (binding for every deliverable)

1. English. American spelling decided on 11 October (optimization, palletization, center, meter, analyzing, catalog); the submitted Section 3 follows it, the rest of Delivery 2 only partly (Section 4). Titles of cited works keep their original spelling. APA 7: "et al." from the first citation for three or more authors; secondary sources "as cited in" without their own entry. With one Paquay 2018 entry in the list, "Paquay et al. (2018)" is the correct form; the written out form in 3.5 can be shortened.
2. **No invented data, no invented description of the operation.** Every number traces to a listed source or to the team's analysis of the sponsor's files. Unsourced figures are flagged as gaps, never filled. Statements about how the sponsor works come only from the brief (Section 3, as is process), the signed minutes or a confirmed sponsor statement. Mariano's rule of 10 October: "no inventar absolutamente nada".
3. **No hyphen character in prose** (it reads as AI generated). Dashes in original titles, DOIs and URLs stay. No em dashes. Write "three dimensional", "mixed integer", "build up", "two stage", "real time", "decision support".
4. Vocabulary fixed by the advisors (meeting 10): "two stage", not "bilevel"; say "deterministic" once; justify optimization over simulation. Avoid the colloquial "feasible"; "intractable" means it cannot be solved in useful time, "infeasible" means no solution satisfies the constraints.
5. The team rewrites drafted text in its own voice before submission (AI usage flag). Claude drafts, reviews and checks sources; content changes to the team's text are proposed, not applied, unless asked.
6. Terminology: "contour" is the sponsor's word for a built ULD; "ULD" in the literature review; "admissible contour" in the literature is the permitted build profile; "full box equivalent" is a commercial unit, not space; "waybill" means air waybill (AWB, 11 digits, prefix identifies the airline).
7. Never deduplicate `shipment_detail.xlsx`.
8. Poster rule: Initial Results stays empty until there are results (it is filled since Delivery 3); citations on the poster only where the cited work supports the exact sentence.
9. **Names of the build modes** (advisors, meeting 16: "segregated" makes little sense). The manuscript uses **flowers only**, **exclusive** (earlier "segregated", SEG, "segregado") and **mixed** (earlier "core", NUC, "núcleo"). The code, the test set and the Spanish documents still use the old labels.
10. **Units of the results.** CHW is chargeable weight, the larger of gross and volumetric weight (volume in cm3 divided by 6,000). "Target" is the sponsor's chargeable weight target for the 767: 2,082 kg per PAG position, 45,804 kg for the 22 side by side positions, 64,707 kg for the whole aircraft. FE is the full box equivalent in the manuscript (the prototype prints FBE; "FB" appears once in Section 4.3). "Points" are percentage points of the whole aircraft target.
11. **The sponsor is not named in the manuscript** (advisors, 12 November: present the company in the case study without saying it is Elite). The minutes and the file names do name it.
12. **Results are labeled preliminary** and never presented as savings (Section 6 of Delivery 3; advisors, 12 November). A potential under assumptions is called that.
13. **Blueberry share.** Team decision (Pedro's preference, reported by Mariano): the manuscript does not state that the sponsor expects at most 5% blueberries per flight and shows the analysis from 5% to 30%, which lets it show that 30% does not pay. The 5% is recorded in `calibracion_resultados_v1.xlsx` (sheet Escenario_5pct: "Máximo que Elite espera por vuelo", team data from a sponsor meeting; the date of that meeting is not recorded; the minutes of meeting 9 record about 5% blueberries against 95% flowers).
14. **Hyphens in the submitted text.** Convention 3 was not applied to Delivery 3 ("decision-support", "full-box", "main-deck", "build-up" are printed with hyphens). Decide for the final manuscript whether to apply it throughout.

## 11. Open items checklist

**Closed since 9 November**

- [x] Summarize the two transcripts in `meetings/` (done 9 November, Section 6.1).
- [x] Date of the sponsor meeting: 15 October, per the signed minutes of Delivery 3 (meeting 11).
- [x] Delivery 3 submitted (15 November): stage one heuristic version 0 with flow diagram and pseudocode, calibration on four real flights, flower only and blueberry scenarios (Section 3A).
- [x] Sensitivity analysis paragraph written (Section 3.6 of Delivery 3).
- [x] Housekeeping: folder reorganized on 9 November (Section 8).

**Delivery 4: model**

- [ ] Design the next version of the stage one heuristic (Mariano, 17 November). Material: limits of version 0 and next steps in Section 5.3; advisors' guidance in Section 2.2.
- [ ] Measure the gap against the Gurobi optimum on instances of 10 to 100 boxes, promised in Section 3.6.
- [ ] Stage two: contours to aircraft positions, weight and balance, left and right; a rule for the two end positions (nose and tail). It needs position limits and balance data from the carrier; only public sources are on file.
- [ ] Comparison with the current build: widen the calibration beyond four flights (16 more candidates in the workbook), rebuild flights with their real boxes when dimensions arrive, and find a fair stand in for the handlers' practice (the random arrival rule loads less than the real flights).
- [ ] Sensitivity with the box sizes implied by the billing regression while the real measurements are missing (Section 5.2).
- [ ] Choose and source one payload figure (52,480 kg, 53,000 kg or the D6-58328 values).
- [ ] Build modes of the test set not covered by the code: low blueberry pallets under the flowers, flowers on top of the core.
- [ ] Decide the base case: commercial belly space with charter as exception (advisors, meeting 12) against the charter data supplied; Delivery 3 treats the sponsor as a fixed cost charter operation.

**Delivery 4: manuscript, executive summary and poster**

- [ ] Resolve the loose ends of Delivery 3 (Section 4A) and the Delivery 2 ones still open (Section 4): abstract, conclusions, objective wording, aircraft named in the introduction, blueberry premise, who builds the pallets, numbering of tables and figures, the missing appendix, references.
- [ ] Write the appendix on the concave cargo space and the contour (advisors, meeting 16) and the one on the box calibration that Section 4.4 cites.
- [ ] Correct the reviewers' comments on Delivery 2 with the changes marked (meetings 13 and 14); the comments are not in the folder.
- [ ] Decide whether convention 3 (no hyphens) applies to the final manuscript.
- [ ] Align the executive summary and the poster with the manuscript (dates, percentages, cost wording, literature list).
- [ ] Headshots and the program's manuscript template.

**Sponsor and data**

- [ ] Get answers to `Solicitud_medidas_cajas_Elite.xlsx` (real box dimensions change the results the most).
- [ ] Save the sponsor's `767.xlsx` and the blueberry data Claudia provided in the folder; record which the second aircraft type is.
- [ ] Confirm with Elite: how the contour narrows (anchoring of the bands), the blueberry pallet, the aircraft type per flight, the 5% maximum of blueberries and its date, the phytosanitary limit on blueberries by air.
- [ ] Chase the ULD restrictions Claudia offered (meeting 8, repeated 15 October), the A330 templates and a contact at Elite Blue; review Daynor and Jaume's folder and the previous team's conclusions.
- [ ] Unclear figures of the October transcript ("57 volumétricas", "185" or "285" references, airline "la lund").
- [ ] Record the Boeing 767 confirmation in the brief; the brief (`contextcapstone-context-brief.md`, 10 September) predates every sponsor meeting of October and the Delivery 3 work.

**Files and references**

- [ ] Correct `aircraft/767_capacity_notes/` against D6-58328 and the JAL guide (Section 5.1); correct "20 October" to 15 October in `uld_planner/docs/ASSUMPTIONS.md`.
- [ ] Commit the Delivery 3 files; restore the tracked files missing from the Windows copy or commit their removal (Section 8).
- [ ] Download and summarize the Tier 1 candidate papers; download Paquay et al. (2016) and Tseremoglou et al. (2022); locate Chao and Li (2017) or drop it from the poster.
- [ ] Fix reference details: Grammarly entry and footnote; GCLOG (2026) brief entry; Martsynovska cited by author; editors of the Elsevier chapters; Gurobi version; Boeing date; the two DOIs.
- [ ] Record the scores and feedback of Delivery 2 and Delivery 3 when they arrive; confirm the due date of Delivery 4 (the dates in the feedback workbook are template dates from a previous year).
