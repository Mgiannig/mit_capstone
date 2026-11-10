---
title: "Literature Review Outline"
subtitle: "Capstone: Optimising Flower and Blueberry Palletisation for Air Cargo on the Bogotá to Miami Corridor"
date: "October 2026"
---

# Purpose of this document

This is the skeleton the team agreed to use for the literature review that goes into the second deliverable. Every section lists the question it answers, the papers from the project folder that feed it, and the point it must make for the capstone. The review is written in English, follows APA 7 for citations, and never introduces figures that are not traceable to a cited source or to the sponsor's own data.

# Source base

Eleven PDF files were found in the project folder. One is a duplicate (the Chaomuang and Jantapirak chapter appears twice). Two were set aside because they do not bear on the research questions: the paper on noise and efficiency of cargo UAV propellers (Schmähl and Hornung, 2026) and the paper on combustion of corrugated cartons in aircraft cargo compartments (Feng et al., 2026). The remaining nine sources are grouped into three streams.

| Stream | Sources in the folder | What the stream contributes |
|---|---|---|
| A. Packing boxes into ULDs | Paquay (2017); Paquay, Limbourg, Schyns and Oliveira (2018) | The three dimensional bin packing formulation with air transport constraints, and the heuristics that make it solvable |
| B. Loading ULDs into the aircraft | Desai, Srivathsan, Lai, Li and Yu (2023) | The air cargo loading problem, aircraft constraints, and a deployed decision support tool |
| C. Perishable product constraints | Chaomuang and Jantapirak (2026); Kim and Lee (2026); Ikegaya et al. (2023); Hoffmann et al. (2025); Nkwocha, Tsige, Maphosa, Coetzee and Opara (2026); Lukasse et al. (2026) | Temperature behaviour inside ULDs and containers, packaging and pallet design rules, mixed cargo compatibility, and the cold chain context |

Two further works are cited in the first deliverable but are not in the folder: Paquay, Schyns and Limbourg (2016) and Paquay, Limbourg and Schyns (2018). Both are chapters of the Paquay (2017) dissertation, so their content is covered through the thesis. Their full citations were taken from the reference lists of Desai et al. (2023) and Paquay et al. (2018).

# Skeleton of Section 2, Literature Review

## 2.1 Air cargo for perishables and the ULD as the unit of analysis

Question answered: why does the problem live at the ULD level, and what makes perishable air cargo different from general freight?

Sources: Paquay (2017) for what a ULD is, why its packing matters and the scale of the ULD fleet; Chaomuang and Jantapirak (2026) for the share of perishables in air cargo, the ULD types used for horticultural products and the handling practices observed at build up; Lukasse et al. (2026) for the modal context (reefer containers, carbon footprint ratio against air, the trend away from air for perishables that can tolerate sea transit).

Point to make: flowers stay in the air mode because of shelf life and geography, and the ULD build up is where volume is won or lost.

## 2.2 Packing boxes into ULDs: the three dimensional bin packing problem with transportation constraints

Question answered: how has the problem of filling a ULD been formalised and solved?

Sources: Paquay (2017), Paquay et al. (2018).

Points to make: typology (multiple bin size bin packing, input minimisation); the constraint set (weight limit, orientation, stability, fragility, weight distribution, truncated ULD shapes); exact formulation is intractable beyond small instances; matheuristics and a tailored constructive heuristic give usable solutions in seconds; the data structure that favours constructive heuristics (few box types repeated many times) matches the sponsor's waybills.

## 2.3 Assigning ULDs to aircraft positions: the air cargo loading problem

Question answered: once ULDs are built, how are they placed in the aircraft and what constraints apply?

Sources: Desai et al. (2023), plus the earlier works it reviews (Mongeau and Bès; Limbourg, Schyns and Laporte; Vancroonenburg et al.; Brandt and Nickel), cited as secondary references through Desai.

Points to make: the objective is centre of gravity, not volume; constraints are position weight limits, zero fuel weight, CG envelope, shear limits, lateral balance; the decomposition between ULD packing and aircraft loading is standard in the literature; the problem needs aircraft data that the sponsor has not yet supplied.

## 2.4 Product constraints for perishables: temperature, position in the ULD and packaging

Question answered: which physical and quality constraints must a flower and berry packing model respect beyond geometry and weight?

Sources: Chaomuang and Jantapirak (2026) for temperature behaviour by box position and the critical role of tarmac exposure; Kim and Lee (2026) for corrugated box design, pallet conformation and column stacking; Ikegaya et al. (2023) for mixed cargo of products with different storage needs; Hoffmann et al. (2025) and Nkwocha et al. (2026) for the effect of stacking and load arrangement on cooling uniformity.

Points to make: position inside the ULD matters for temperature; box dimension standardisation is a precondition for stable stacks and for any packing model; mixing products in one load is feasible but needs compatibility rules; the cold chain literature is mostly about sea and storage, so transfer to air ULDs has to be made explicit.

## 2.5 Synthesis: similarities, differences and the gap

Question answered: where do the streams agree, where do they diverge, and what remains unaddressed?

Content: a comparison table (problem, objective, decision level, constraints, method, data, relevance to the capstone) followed by a short gap statement: no source treats a fixed capacity, output maximisation packing problem for mixed perishables with a priority rule between products, and none works with the box denomination system used in Colombian floriculture.

# Skeleton of Section 3, Proposed Methodology

Three paragraphs, at most two pages: (1) study design and the staged approach, (2) data, inputs and outputs, (3) analysis plan, validation and limits. The methodology must answer the advisor's questions from the first deliverable: why a decomposition into two levels, why an integrated formulation is not pursued, which constraints are essential, what the objective represents, how feasibility is ensured, and how historical records are used.

# Working rules

1. English throughout; APA 7 in text and in the reference list.
2. No number without a source. Values that come from the sponsor's files are attributed to the team's data analysis of those files.
3. No hyphen character in prose. Dashes in DOIs and URLs are left as they are because they are part of the identifier.
4. Each paper summary follows the same four parts: objective, methodology, results, critique.
