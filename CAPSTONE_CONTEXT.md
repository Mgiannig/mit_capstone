# Capstone Context File: Elite Flower Air Cargo Palletization

**Purpose of this file.** Standing context for any working session (human or Claude) on this capstone. Read it before touching the folder. It complements `contextcapstone-context-brief.md` (the sponsor side: process, glossary, open questions) and does not repeat it. Everything here comes from the submitted deliverables, the project files, the sponsor data, the signed minutes, the advisors' feedback or decisions taken by the team. Nothing is assumed; where a fact is missing it is marked as missing.

**Source of truth for the project narrative:** the submitted Delivery 2 manuscript (`2nd Capstone.zip`, 12 October 2026). Where this file and that manuscript disagree, the manuscript wins and this file must be corrected.

**Last updated:** 27 October 2026 (rebuilt from scratch on the Delivery 2 package).

---

## 1. Project identity

| Item | Value |
|---|---|
| Program | MIT GCLOG (Graduate Certificate in Logistics and Supply Chain Management), Capstone Project, Class of 2027 |
| Title (Delivery 2 manuscript and poster) | Optimizing air cargo palletization for fresh flowers and blueberries on cargo aircraft |
| Earlier title (Delivery 1 and the executive summary) | Optimising Flower and Blueberry Palletisation for Air Cargo on the Bogotá Miami Corridor. The executive summary in the Delivery 2 package still carries this older title and British spelling |
| Team | Albo, P. (Universidad Iberoamericana, Mexico City); Cano, A. (Universidad Latinoamericana, Mexico City); Gianni, M. (Universidad Torcuato Di Tella, Buenos Aires). All three under MIT Center for Transportation and Logistics. Bios and affiliations as printed in the executive summary |
| Advisors | Edgar Gutierrez-Franco, PhD; Harol Mauricio Gamez-Alban, PhD; Christopher Mejia-Argueta, PhD (names as printed in the minutes and the executive summary) |
| Sponsor | The Elite Flower Group (Elite Group), Colombian floriculture; exports flowers and blueberries to the United States by air. Sponsor contact on record: Claudia Johana Herrera Torres, Chief Data Officer (meeting 8). Other sponsor names mentioned in the minutes: Nicolás and Julies (pallet building for flowers and blueberries) |
| Route in scope | Bogotá to Miami |
| Working language | English for every deliverable; chat with Mariano in casual Spanish |
| Team ID in the feedback sheet | 10 |

## 2. Deliverables and status

1. **Delivery 1, Introduction.** Submitted (`first_delivery.docx`, `Introduction_Capstone_D1.docx`, poster D1, executive summary v2). Score recorded 0.9. Advisors' feedback in Section 9.
2. **Delivery 2, Methodology.** **Submitted on 12 October 2026** as `2nd Capstone.zip`, which contains: the manuscript (`Second Deliverable GCLOG G8 VF.docx` and `Second Deliverable GCLOG G8.docx (1).pdf`; both are the same 8 page PDF despite the .docx name), the poster (`GCLOG_Poster_Elite_Flower_VF.pdf`), the signed minutes (`Minutes_Summary_Elite_Flower_VF.pdf`, meetings 6 to 10) and the executive summary (`Executive_Summary_TheEliteGroup_D1 v2 (1).pdf`, unchanged from Delivery 1). The editable Word source is `Second Deliverable GCLOG G8.docx` in the root (last saved 12 October, 03:26, minutes before the PDF was produced; treat the PDF as final).
3. **Delivery 3, Analysis** (how data was handled, results, interpretation, poster). Not started.
4. **Delivery 4, Conclusions and final manuscript.** Not started.

The advisors' meeting of 15 October (after the submission) and a sponsor meeting of 20 October are recorded only as raw transcripts in `Notes/` (see Section 8). Their content has not been summarized into this file; any feedback on Delivery 2 lives there.

## 3. What the submitted Delivery 2 commits to

This section records the positions the team has put in writing. Later work must either follow them or change them deliberately.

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

## 4. Loose ends inside the submitted Delivery 2 (to resolve in Delivery 3, not to repeat)

Observed by reading the submitted PDF; none of these has been discussed with the advisors unless the 15 October transcript says otherwise.

- **Abstract** is an empty heading.
- **Aircraft.** The introduction promises extension to the Boeing 747 and the Airbus A330; the poster says "other aircraft". The sponsor has confirmed the Boeing 767 (reported by Mariano, 11 October; variant unknown; the confirmation is not recorded in any file). Daynor's former capstone modeled an Airbus A330-200F for Elite (minutes, meeting 9). Record the 767 confirmation with date and source in the brief and align the two documents.
- **Objective wording.** The introduction and the executive summary still say the goal is to "reduce transportation costs" and RQ1's answer says "increasing weight and volume"; Section 3.3 reframes the objective as value from fixed capacity in full box equivalents. The advisors flagged this contradiction in Delivery 1. Prices are not in the data, so the value objective is measured in full box equivalents until the sponsor supplies prices.
- **Brandt and Nickel citation in the introduction** supports "minimization of inputs" while Section 3.3 cites the same paper for "output maximization". Both are in the paper, but the introduction should say which case applies to the sponsor.
- **Sensitivity analysis** is in the title of Section 3.5 and on the poster ("sensitivity analysis on the uncertain inputs"), but the submitted text of 3.5 contains no sensitivity paragraph. The 11 October draft (`Literature review/06_Methodology_D2.md`) has the three families of inputs to vary (data uncertainty: divisor, missing dimensions, weight limit; rules not yet stated: compatibility, blueberry share and density; scenarios of RQ2: box standardization, second aircraft, low season).
- **Section 3.1 still says "from the trucks leaving the farms"** and "the airline personnel receives a manifest file". Keep only if the sponsor confirmed it; the brief's open question 3 is about arrival visibility.
- **Hyphens and British spelling** survive in the introduction and literature review ("cut-flower", "second-largest", "decision-support", "two-stage", "Analysing" in heading 3.2) while Section 3 was written without them. Decide one convention for Delivery 3 (Section 10).
- **Grammarly entry** is not in APA form; should read Grammarly, Inc. (2026). *Grammarly* (Version X) [Computer software]. https://www.grammarly.com, with the use described in a footnote (the advisors asked for a footnote, meeting 10).
- **Table row "Paquay et al. (2018)"** should also cover Paquay (2017) and Paquay et al. (2016) now that Section 2.3 cites the three.
- **Missing references:** the GCLOG (2026) project brief is quoted on the poster ("three research questions from the official project brief") but has no entry; "Global Floriculture Industry Value Chain, n.d." in the first sentence is Martsynovska (2011) and should be cited by author.
- **Elsevier chapter entries** (Chaomuang and Jantapirak; Kim and Lee) lack editors; could not be verified online from the session (publisher pages blocked).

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

Requests to the sponsor, in priority order: (1) aircraft type and configuration per flight with positions, weight limits and CG envelope; (2) box dimension master for all 90 aliases with tare weight and permitted orientations; (3) volumetric divisor per carrier; (4) blueberry records or box formats and densities, plus flower and blueberry compatibility rules; (5) low season month; (6) authoritative departure date field and whether third party cargo may be rearranged. Claudia committed to send pallet construction restrictions tied to the aircraft ULDs (meeting 8); whether they arrived is not recorded.

## 6. Meeting log (from the signed minutes in the Delivery 2 package)

| No. | Date | With | Content |
|---|---|---|---|
| 6 | 17 Sep 2026 | Gamez-Alban | Heuristics and metaheuristics; task split; review of Elite's initial dataset |
| 7 | 1 Oct 2026 | Gamez-Alban, Gutierrez-Franco | Feedback on Delivery 1; questions for Claudia; literature review not yet drafted |
| 8 | 2 Oct 2026 | Mejia-Argueta, Claudia Herrera Torres (sponsor CDO) | Q&A: ULDs, wet and dry pack, blueberries, third party cargo, cost of inefficiency, pallet construction; scope clarified. Actions: Claudia to send pallet construction restrictions; meet Nicolás and Julies on pallet building; investigate the concave shape of the aircraft |
| 9 | 5 Oct 2026 | Gutierrez-Franco, Mejia-Argueta, alumni Daynor Bautista and Jaume Pescas | Former teams' work with Elite (integer model for an A330-200F; pallet cubing simulation with heuristics and deep learning); operational facts and guidance listed in Section 5; alumni available as occasional support; review their folder of videos and photos |
| 10 | 8 Oct 2026 | Mejia-Argueta, Gamez-Alban, Gutierrez-Franco | Introduction: add industry context with figures, position the problem, strengthen contributions, add outline. Use "two stage" not "bilevel"; say "deterministic" once; justify optimization over simulation. Literature review: narrative from general to specific with similarities, differences and gaps, plus a comparison table; focus on logistics, not temperature or algorithm detail; APA. Methodology: about four steps, each justified in at least two paragraphs. Grammarly allowed with care, noted in a footnote; share one complete document. Submit by Sunday |
| — | 15 Oct 2026 | Advisors | Raw transcript only (`Notes/advisors 15-10.txt`, auto transcribed, speakers unlabeled). Not summarized |
| — | 20 Oct 2026 | Elite (sponsor) | Raw transcript only (`Notes/notes-elite-10-20.txt`; opens with introductions of Pedro and Mariano to a sponsor contact and questions on box sizes and the palletization process at the airport). Not summarized |

## 7. Literature base

**Cited in Delivery 2** (PDFs in the folder unless noted): Brandt and Nickel (2019, `new papers/`, present twice); Paquay (2017, `papers/`); Paquay et al. (2018, loose in the root); Desai et al. (2023); Chaomuang and Jantapirak (2026); Kim and Lee (2026); Ikegaya et al. (2023) (all in `papers/`). Not in the folder: Paquay et al. (2016, ITOR, open access on ORBi), Tseremoglou et al. (2022, open at TU Delft), Wäscher et al. (2007), Darras (2021), Martsynovska (2011) and the press and statistics sources of the introduction. Crainic, Perboli and Tadei (2008) is cited through Paquay (2017) and has no entry, correctly.

Verified facts to reuse without rechecking: Paquay et al. (2018) branch and bound failed on 3 of 30 instances of 10 boxes within one hour, heuristic gaps 3.9 to 4.5% on the 16 instances solved optimally; Paquay (2017) tailored two phase constructive heuristic, extreme points from Crainic et al. (2008), instances of 10 to 100 boxes from a real world box set, available online; Brandt and Nickel (2019) 42% of standard volume arrives in the last 24 hours, 60 to 70% volume utilization on most flights, integration of all steps "will most likely make it intractable", practice is "strictly sequential", solution speed critical, plans must be embedded in interactive tools and shown per ULD.

**In the folder, reviewed, not cited:** Hoffmann et al. (2025), Nkwocha et al. (2026), Lukasse et al. (2026) (`papers/`). **Excluded by decision** (`papers/out of scope/`): Schmähl and Hornung (2026), Feng et al. (2026), Balakrishnan (2016).

**Candidates not yet downloaded** (`new papers/00_New_papers_to_download.docx`, 18 entries): Brandt (2017) KIT dissertation; Heßler, Hintsch and Wienkamp (2025, EJOR); Castellucci, Toledo and Costa (2019, output maximization with time availability); Vancroonenburg et al. (2014); Paquay et al. (2016). Downloads must be done by hand; the session network blocks repositories.

**Models for the manuscript:** seven GCLOG capstones in `capstone examples/` with `00_Methodology_examples_review.md`; Monsalve et al. (2023) is the closest template (same advisors, heading "Methods and procedures", opening flow figure, one to two pages).

## 8. Folder map (`C:\Users\Mariano\Documents\MIT\Capstone project`)

- `CAPSTONE_CONTEXT.md`: this file. Also stored as the project doc `claude/CAPSTONE_CONTEXT.md`.
- `contextcapstone-context-brief.md`: sponsor process, glossary, decision variables, open questions. Read together with this file. The only permitted source for statements about how the sponsor operates.
- `2nd Capstone.zip`: the Delivery 2 package as submitted (Section 2).
- `Second Deliverable GCLOG G8.docx`: editable source of the Delivery 2 manuscript.
- `Minutes_summary_TheEliteGroup_Deliverable2.docx`: editable source of the minutes.
- `GCLOG_Poster_Elite_Flower_D1.pptx`, `GCLOG_Poster_Elite_Flower_D2.pptx`, `GCLOG Template_updated.pptx`: posters. D2 poster built from the D1 template (three columns, 41 by 23 in): Motivation, The Problem, Key Question, Methodology (five chevrons), Initial Results (left empty on purpose), Expected Contribution, Relevant Literature. Mariano edited it by hand after the build.
- `first_delivery.docx`, `Introduction_Capstone_D1.docx`: Delivery 1 as submitted.
- `Capstone feedback.xlsx`: advisors' scoring and comments on Delivery 1.
- `Literature Review Elite.xlsx`: team's paper matrix.
- `Notes/`: `advisors 15-10.txt` and `notes-elite-10-20.txt`, raw meeting transcripts (timestamped, mostly "Unknown" speaker, Spanish with transcription noise). Unprocessed.
- `second deliverable AI output methodology.md` (10 October): an AI drafted methodology kept for reference; superseded by the submitted Section 3.
- `data/`: sponsor workbooks, `Data_Findings_Report.md`, `box_variants.csv`, `flight_summary.csv`.
- `papers/`: reviewed PDFs, `out of scope/`, `papers-review-human.docx` (team's own summaries).
- `new papers/`: candidate list and the Brandt and Nickel PDF (twice).
- `Literature review/`: `01` outline, `02` paper summaries, `03` synthesis, `04_Second_Deliverable.docx/.md` (1 October draft, superseded), `05_Zotero_Setup_Guide.docx`, `06_Methodology_D2.md` (11 October three page draft with the sensitivity paragraph and Table 1 of inputs and outputs), `06_Methodology_D2_long_version.md`, `06_Methodology_D2_team_version.md` (Mariano's rewrite, the basis of the submitted Section 3), `07_References_Section3.md` (APA entries verified against the PDFs, with citation forms), `capstone_references.ris`.
- `capstone examples/`: seven GCLOG manuscripts and the review file.
- `Claude outputs/`: markdown sources of the `Literature review/` files.
- Google Docs still live: "06_Methodology_D2.md" (ID 1nZ4MtG7O4fSuqnkA2l9tYysL3wFFlAjgI1LQbZax3dU, Mariano's version with references) and "Capstone D2 - Section 3 Methods and procedures" (ID 1XIMAkkh5v2c5eh0oTmPHxNtpVOPM9fwy0sWKJQ1UmY0, the 11 October draft). Both superseded by the submitted PDF.

## 9. Advisors' feedback on Delivery 1 (from the workbook) and how Delivery 2 answered it

- Headshots from July; poster too crowded; affiliations and advisors' names must be correct and in the manuscript; manuscript template not used. Delivery 2: affiliations added to the header, poster rebuilt with less text; headshots and the template remain team actions.
- The two level MIP may be more complex than necessary. Delivery 2: level one (packing into contours) is the deliverable; level two runs only if the aircraft configuration is supplied; Brandt and Nickel (2019) cited for sequential practice.
- Needs a section on who will use the findings and how; justify two levels, essential constraints, what the objective represents, computational feasibility, use of historical records. Delivery 2: Sections 3.3 to 3.5.
- If capacity cost is fixed, better utilization does not automatically reduce transport cost. Delivery 2: objective reframed in 3.3 as value from fixed capacity; the introduction still says cost reduction (Section 4).
- AI usage flagged above 35%. Delivery 2: text rewritten by the team; Grammarly declared in a footer note.

## 10. Conventions (binding for every deliverable)

1. English. American spelling decided on 11 October (optimization, palletization, center, meter, analyzing, catalog); the submitted Section 3 follows it, the rest of Delivery 2 only partly (Section 4). Titles of cited works keep their original spelling. APA 7: "et al." from the first citation for three or more authors; secondary sources "as cited in" without their own entry. With one Paquay 2018 entry in the list, "Paquay et al. (2018)" is the correct form; the written out form in 3.5 can be shortened.
2. **No invented data, no invented description of the operation.** Every number traces to a listed source or to the team's analysis of the sponsor's files. Unsourced figures are flagged as gaps, never filled. Statements about how the sponsor works come only from the brief (Section 3, as is process), the signed minutes or a confirmed sponsor statement. Mariano's rule of 10 October: "no inventar absolutamente nada".
3. **No hyphen character in prose** (it reads as AI generated). Dashes in original titles, DOIs and URLs stay. No em dashes. Write "three dimensional", "mixed integer", "build up", "two stage", "real time", "decision support".
4. Vocabulary fixed by the advisors (meeting 10): "two stage", not "bilevel"; say "deterministic" once; justify optimization over simulation. Avoid the colloquial "feasible"; "intractable" means it cannot be solved in useful time, "infeasible" means no solution satisfies the constraints.
5. The team rewrites drafted text in its own voice before submission (AI usage flag). Claude drafts, reviews and checks sources; content changes to the team's text are proposed, not applied, unless asked.
6. Terminology: "contour" is the sponsor's word for a built ULD; "ULD" in the literature review; "admissible contour" in the literature is the permitted build profile; "full box equivalent" is a commercial unit, not space; "waybill" means air waybill (AWB, 11 digits, prefix identifies the airline).
7. Never deduplicate `shipment_detail.xlsx`.
8. Poster rule: Initial Results stays empty until there are results; citations on the poster only where the cited work supports the exact sentence.

## 11. Open items checklist

- [ ] Summarize the two transcripts in `Notes/` (advisors 15 October, Elite 20 October) and add any Delivery 2 feedback and sponsor answers to this file.
- [ ] Record the Boeing 767 confirmation (date, source, variant) in the brief; align the introduction (747, A330) with the poster.
- [ ] Decide the objective wording for Delivery 3 and make the introduction, the executive summary and RQ1 consistent with Section 3.3.
- [ ] Write the sensitivity analysis paragraph that Section 3.5's title promises (material in `06_Methodology_D2.md`).
- [ ] Fill the Abstract.
- [ ] Chase the sponsor data requests, above all aircraft configuration and the pallet construction restrictions Claudia offered (meeting 8); meet Nicolás and Julies; review Daynor and Jaume's folder of videos and photos.
- [ ] Download and summarize the Tier 1 candidate papers; download Paquay et al. (2016) and Tseremoglou et al. (2022), both cited without a PDF in the folder.
- [ ] Fix reference details: Grammarly entry and footnote; GCLOG (2026) brief entry; Martsynovska cited by author; editors of the Elsevier chapters; Gurobi version.
- [ ] Headshots, affiliations and the program's manuscript template.
- [ ] Housekeeping: move the loose Paquay 2018 PDF into `papers/`; remove the duplicate Brandt PDF in `new papers/`.
- [ ] Confirm delivery dates with the advisors (the feedback workbook dates are template dates from a previous year).
