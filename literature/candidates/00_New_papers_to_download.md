---
title: "New Papers: Candidates Found in the Web Search"
subtitle: "Capstone: Optimising Flower and Blueberry Palletisation for Air Cargo on the Bogotá to Miami Corridor"
date: "October 2026"
---

# How to use this list

The search was run on 4 October 2026 with the goal of filling the gaps identified in the literature review: the output maximisation variant of ULD packing, the air cargo load planning literature that Desai et al. (2023) cite but that is not in the folder, recent fast heuristics for ULDs with real data, and sources on cut flower and berry logistics. The PDFs could not be downloaded from this session because the network it runs on does not allow direct file downloads from the repositories, so each entry gives the direct link, the open access status and the file name to use once saved in this folder. Bibliographic details marked "verified" were read from the publisher or repository page; the rest come from search result listings and should be checked when the PDF is opened.

Papers are grouped by priority. Tier 1 should go into the review; Tier 2 strengthens specific paragraphs; Tier 3 is context for the introduction and the product constraints.

# Tier 1. Directly on the problem

## Brandt, F. (2017). The air cargo load planning problem [Doctoral dissertation, Karlsruhe Institute of Technology].

Open access, verified. PDF: https://publikationen.bibliothek.kit.edu/1000075507/4402801

Why it matters: the dissertation decomposes air cargo load planning into four stages (aircraft configuration, build up scheduling, palletisation, weight and balance), which is the decomposition our methodology adopts, and it gives a published justification for it. Tested on 513 real flights with a reported 20 percent improvement in packing density over industry practice, at 13 to 38 minutes of computation per flight. Brandt also supplied the box data set used by Paquay (2017). File name: `Brandt 2017 PhD thesis The air cargo load planning problem.pdf`

## Brandt, F., & Nickel, S. (2019). The air cargo load planning problem: A consolidated problem definition and literature review on related problems. European Journal of Operational Research, 275(2), 399–410.

Paywalled. Get through the MIT Libraries proxy. Record: https://ideas.repec.org/a/eee/ejores/v275y2019i2p399-410.html

Why it matters: the consolidated problem definition that Desai et al. (2023) point to. It is the natural anchor for Section 2.3 and lets the review cite the standard taxonomy rather than reconstructing it from Desai's introduction. File name: `Brandt and Nickel 2019 The air cargo load planning problem consolidated definition and review.pdf`

## Heßler, K., Hintsch, T., & Wienkamp, L. (2025). A fast optimization approach for a complex real-life 3D multiple bin size bin packing problem. European Journal of Operational Research.

Open access preprint, verified: https://arxiv.org/pdf/2410.01445 (journal version at https://www.sciencedirect.com/science/article/abs/pii/S0377221725003844, paywalled)

Why it matters: the most recent treatment of exactly Paquay's problem, by a team at Schenker working on real air cargo instances. Cuboid and non cuboid ULDs, load stability, non stackable items and weight distribution, solved with an insertion heuristic inside a randomised greedy search that extends extreme points to non cuboid containers and divides each ULD into cells to speed up the feasibility checks. It is the method we should benchmark our constructive heuristic against. File name: `Hessler Hintsch Wienkamp 2025 Fast optimization approach for real life 3D multiple bin size bin packing air cargo.pdf`

## Tseremoglou, I., Bombelli, A., & Santos, B. F. (2022). A combined forecasting and packing model for air cargo loading: A risk-averse framework. Transportation Research Part E: Logistics and Transportation Review, 158, 102579.

Open access author version, verified: https://research.tudelft.nl/files/105315799/1_s2.0_S1366554521003367_main_1.pdf

Why it matters: the palletisation stage is modelled as a three dimensional multiple heterogeneous knapsack problem, that is, an output maximisation formulation in which the ULD set is given and the model selects what to load. This is the variant the review identified as missing from the folder. Tested on five real flights with 9 to 24 percent volume improvements over the airline's method, and it handles uncertain box dimensions, which matches the two thirds of the sponsor's boxes without recorded dimensions. File name: `Tseremoglou Bombelli Santos 2022 Combined forecasting and packing model for air cargo loading.pdf`

## Castellucci, P. B., Toledo, F. M. B., & Costa, A. M. (2019). Output maximization container loading problem with time availability constraints. Operations Research Perspectives, 6.

Open access. Journal: https://www.sciencedirect.com/science/article/pii/S2214716019300910 and preprint: https://arxiv.org/abs/1907.06701

Why it matters: output maximisation (choose which boxes to load into fixed containers) combined with boxes that become available at different times, which is precisely the sponsor's situation where cargo for one flight arrives in several trucks. Author details from the arXiv listing; confirm against the PDF. File name: `Castellucci Toledo Costa 2019 Output maximization container loading problem with time availability.pdf`

## Paquay, C., Schyns, M., & Limbourg, S. (2016). A mixed integer programming formulation for the three-dimensional bin packing problem deriving from an air cargo application. International Transactions in Operational Research, 23(1–2), 187–213.

Open access author version: https://orbi.uliege.be/bitstream/2268/159225/1/itor3.pdf

Why it matters: already cited in the first deliverable but not in the folder. It is the formulation that the 2018 heuristics and the dissertation build on. File name: `Paquay Schyns Limbourg 2016 MIP formulation for 3D bin packing from an air cargo application.pdf`

## Vancroonenburg, W., Verstichel, J., Tavernier, K., & Vanden Berghe, G. (2014). Automatic air cargo selection and weight balancing: A mixed integer programming approach. Transportation Research Part E, 65, 70–83.

Open access author version: https://lirias.kuleuven.be/retrieve/0ef52618-9741-4b12-bdd9-a3bf850431a1

Why it matters: cited by Desai et al. (2023) and by Paquay (2017). It selects which ULDs to fly and balances the aircraft in one model, so it is the level two reference that also contains a selection decision. File name: `Vancroonenburg et al 2014 Automatic air cargo selection and weight balancing MIP.pdf`

# Tier 2. Strengthens specific paragraphs

## Mao, M. (2024). Palletization and build-up scheduling problem from an air cargo application [Master's thesis, Delft University of Technology].

Open access, verified: https://repository.tudelft.nl/file/File_1901467a-ae5d-4c99-b145-1f2805e74bca

Why it matters: a two phase framework with a 3D bin packing model solved by MIP and an extreme point heuristic, followed by scheduling of ULD build up at workstations, on data from Cainiao. Useful as a recent worked example of the heuristic we propose and of the build up timing issue the sponsor raised. File name: `Mao 2024 MSc thesis Palletization and build up scheduling air cargo.pdf`

## Mesquita, A. C. P. de, et al. (2024). Air cargo load and route planning in pickup and delivery operations. Expert Systems with Applications.

Open access author version: https://www.aerologlab.ita.br/static/documents/ESWA2024.pdf (journal: https://www.sciencedirect.com/science/article/abs/pii/S0957417424005773). The related ITA doctoral thesis is at https://www.aerologlab.ita.br/static/documents/TeseAntonioCelioPereiraDeMesquitaFinal.pdf

Why it matters: integrates loading with multi stop routing, which is beyond our scope, but the loading component and the Brazilian data make it a nearby Latin American reference. Author list to confirm from the PDF. File name: `Mesquita et al 2024 Air cargo load and route planning in pickup and delivery operations.pdf`

## Lurkin, V., & Schyns, M. (2015). The airline container loading problem with pickup and delivery. European Journal of Operational Research, 244(3), 955–965.

Paywalled (record: https://ideas.repec.org/a/eee/ejores/v244y2015i3p955-965.html). A conference version is open at https://orbi.uliege.be/bitstream/2268/146971/1/FinalSoumission_Roadef2013_LurkinV.pdf

Why it matters: the multi leg extension that Desai et al. (2023) list as a limitation of their own model. File name: `Lurkin and Schyns 2015 Airline container loading problem with pickup and delivery.pdf`

## Limbourg, S., Schyns, M., & Laporte, G. (2012). Automatic aircraft cargo load planning. Journal of the Operational Research Society, 63(9), 1271–1283.

Paywalled (record: https://ideas.repec.org/a/pal/jorsoc/v63y2012i9p1271-1283.html). Conference material open at https://orbi.uliege.be/bitstream/2268/85042/1/roadef_mschyns.pdf

Why it matters: the Liège group's aircraft loading model that minimises the moment of inertia; cited by both Desai and Paquay. File name: `Limbourg Schyns Laporte 2012 Automatic aircraft cargo load planning.pdf`

## Bortfeldt, A., & Wäscher, G. (2013). Constraints in container loading: A state-of-the-art review. European Journal of Operational Research, 229(1), 1–20.

Paywalled. Get through MIT Libraries.

Why it matters: the constraint typology that Paquay (2017) uses to decide which constraints to model. Citing it lets Section 3.1 say which constraint classes we include and exclude in the field's own vocabulary. File name: `Bortfeldt and Wascher 2013 Constraints in container loading review.pdf`

## Cargo aircraft capacity optimization: A hybrid approach comprising a genetic algorithm and large neighborhood search. (2025). Applied Sciences, 15(22), 11988.

Open access: https://www.mdpi.com/2076-3417/15/22/11988. Authors and abstract not verified from this session; check before citing.

File name: `Applied Sciences 2025 Cargo aircraft capacity optimization GA and LNS.pdf`

# Tier 3. Flower and berry context

## An analysis of conventional and modern packaging approaches for cut flowers: A review article. (2024). Frontiers in Plant Science, 15, 1371100.

Open access: https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2024.1371100/pdf. Authors to confirm from the PDF.

Why it matters: the only recent review found that is specifically about cut flower packaging. It would let Section 2.4 cite flower packaging directly instead of transferring rules from fresh produce. File name: `Frontiers Plant Science 2024 Review of packaging approaches for cut flowers.pdf`

## Mantilla, F., Mejía, G., & Tascón, D. (2025). The role of industry 4.0 technologies in the export flower industry: Insights from a systematic literature review and surveys in emerging economies. Results in Engineering, 25, 104507.

Open access, verified: https://www.sciencedirect.com/science/article/pii/S2590123025005845

Why it matters: surveys of 18 large Colombian flower companies covering post harvest, cold chain and airport logistics; same research group as the Gutiérrez, Ballesteros and Torres (2012) chapter cited in the introduction. Context for Section 1 and for the decision support tool argument. File name: `Mantilla Mejia Tascon 2025 Industry 4.0 technologies in the export flower industry.pdf`

## Mejía, G., Sarmiento, A., & Guerrero, W. (2023). Truck and cross-docking scheduling in the flower export sector in Colombia. Transportation Research Record.

Paywalled: https://journals.sagepub.com/doi/10.1177/03611981221130332

Why it matters: the step immediately upstream of ULD build up at El Dorado, by the same group. Useful to describe the arrival of cargo in several trucks. File name: `Mejia Sarmiento Guerrero 2023 Truck and cross docking scheduling flower export Colombia.pdf`

## Inter-American Development Bank. The transportation costs of fresh flowers: A comparison between Ecuador and major exporting countries (INT Working Paper 06).

Open access: https://publications.iadb.org/publications/english/document/The-Transportation-Costs-of-Fresh-Flowers-A-Comparison-between-Ecuador-and-Major-Exporting-Countries.pdf. Authors and year to take from the PDF.

Why it matters: cost structure of flower air freight in the region, which bears on the economic objective discussion in Section 1.5. File name: `IADB Transportation costs of fresh flowers Ecuador and major exporters.pdf`

## Ktenioudaki, A., O'Donnell, C. P., Emond, J. P., & do Nascimento Nunes, M. C. (2021). Blueberry supply chain: Critical steps impacting fruit quality and application of a boosted regression tree model to predict weight loss. Postharvest Biology and Technology, 179, 111590.

Open access, verified: https://www.sciencedirect.com/science/article/pii/S0925521421001290

Why it matters: the closest source found on blueberry quality along a supply chain, by the same Emond and Nunes group that Chaomuang and Jantapirak (2026) cite for air cargo temperature studies. It covers sea shipping, not air, so it serves only for blueberry handling requirements. File name: `Ktenioudaki et al 2021 Blueberry supply chain critical steps impacting fruit quality.pdf`

# Searched and discarded

The following came up and were set aside: trade and industry pages (Amerijet, Super Floral, C.H. Robinson, cargo planner guides) because they are not peer reviewed; the Springer chapter "Air cargo transportation considering load compatibility issues" (2025) because its content could not be checked and it sits behind a paywall; FastLoader (IJOCTA, LLM based loading) because it is outside the methods we propose; and several weight and balance papers for two leg or passenger operations (Zhao 2021, 2026) because Desai et al. (2023) already covers that level.
