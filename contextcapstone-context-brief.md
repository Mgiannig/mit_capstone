# Capstone Context Brief — Air Cargo Palletization Optimization

**Sponsor company:** The Elite Flower Group (Colombian floriculture)
**Program:** MIT GCLOG Capstone
**Working language:** English
**Last updated:** September 10, 2026

---

## How to use this document

This is a standing context file. Anything marked **[Confirmed]** comes from the sponsor company or from agreed project scope. Anything marked **[Open]** has not been verified yet and must not be treated as an input assumption until it is resolved. Do not fill gaps with assumed values — flag them instead.

---

## 1. Project overview

**Topic.** Optimization of ULD / pallet build-up for air cargo of fresh flowers and berries on the Bogotá–Miami route.

**Core question.** What is the best palletization? Specifically: determine the best combination of boxes, products and customers that ships the largest quantity of flowers at the lowest cost per flight.

**Route.** Bogotá (BOG) → Miami (MIA). **[Confirmed]**

**Aircraft in scope.** Primary aircraft is the Boeing 767. Additional options under consideration are the A330 and one further variant recorded in meeting notes as "743" — see Open Questions. **[Confirmed for B767 and A330]**

**Deliverables.** The project has several deliverables. The first is the descriptive section: introduction, state of the art, and research question. **[Confirmed]**

---

## 2. Scope decision: charter flights

The analysis focuses on **charter flights**, for the following reason:

- Charters carry a **fixed cost** per flight. Because of this, neither the total weight loaded nor a price-per-kilo rate drives the cost equation.
- The binding constraint is therefore **aircraft volume and its physical restrictions**, not chargeable weight.
- The objective becomes: fill as much of the available volume as possible with the highest-value product mix.

**Data basis.** Historical charters already flown by the company. **[Confirmed]**

---

## 3. Current process (as-is)

1. Trucks are dispatched from the farms to the airport.
2. Airline ground staff unload the trucks and run the cargo through the belts.
3. Staff pick up the cargo **box by box** and build the contours.
4. A single truckload may be split across more than one flight.
5. Not all cargo for a given flight arrives at the same time.

Points 4 and 5 mean the build-up process does not have full visibility of the final load at the moment it starts — this is a real operational constraint worth capturing.

---

## 4. Product mix: flowers and blueberries

**Loading priority.** Fill with flowers first, then complete with blueberries. **[Confirmed]**

**Why blueberries matter.** In practice, pallet space is frequently left over that cannot be filled with flowers. Blueberries are the fill product for that residual space. Modelling how this "top-up" is decided is an explicit part of the optimization, not an afterthought — the question is how to use it to squeeze additional utilization out of the aircraft.

---

## 5. Decision variables (what we assume we control)

The model assumes control over three decisions:

1. **Which boxes** the product is placed into.
2. **How those boxes are arranged** / oriented.
3. **Where in the aircraft** they are positioned.

Anything outside these three is treated as given.

---

## 6. Domain glossary

### Final product

The finished product sold to the customer. It is **not necessarily a single flower species** — a bouquet may combine roses with carnations, for example. Each bouquet carries its own commercial name, and those names are what appear in the final-products listing.

Implication: product identity in the data is at the bouquet/SKU level, not the species level.

### Box sizes

All box denominations are expressed **as a fraction of the Full Box**, which is the largest size:

| Denomination | Abbrev. | Relationship |
|---|---|---|
| Full Box | F, FB | Reference size |
| Half Box | H, HB | 1/2 of a Full Box |
| Quarter Box | Q, QB | 1/4 of a Full Box |
| Eighth Box | — | 1/8 of a Full Box |

**Critical caveat:** these sizes are **not well standardized**. A Full Box itself can come in several variations. The denomination expresses a *proportion relative to the Full Box*, not a fixed physical measurement. Any model that assumes a single canonical FB dimension will misrepresent reality — box dimensions need to be treated as a variable, or at minimum grouped into FB variants.

### Contours

The built-up units into which boxes are loaded during the build-up process. Term recorded as used by the sponsor's staff; see Open Questions on whether to standardize on ULD terminology.

---

## 7. Demand and shipping policy

- What ships is driven by the quantities each customer buys. A dedicated team manages this.
- **Product that was not requested is not shipped.** If a customer orders 10 boxes, 10 boxes ship.
- Some customers do order extra product to hold as inventory. This depends on the commercial negotiation.

Implication: order quantities are largely exogenous to the optimization. We are optimizing how to load a given demand, not how much to sell.

---

## 8. Evaluation criteria

**Cost and efficiency.**

Given the fixed-cost structure of charters, "efficiency" is primarily about volume utilization of the aircraft, and "cost" is effectively cost per unit of product delivered rather than cost per flight.

---

## 9. Open questions

These are unresolved and must be confirmed before being used as model inputs.

1. **Aircraft variant "743".** Recorded alongside the B767 and A330. If read as an IATA equipment code it corresponds to the Boeing 747-300, but it may be shorthand for a different 747 variant. The exact model must be confirmed before pulling deck dimensions or ULD configurations.
2. **Contours vs. ULD terminology.** Confirm whether "contour" refers to the ULD itself, to the permitted build profile, or to something else in the sponsor's usage, and standardize the term across the report.
3. **Truck-to-flight split.** Meeting notes indicate a truckload can be spread across more than one flight. Confirm the exact operational rule and whether it is a constraint we must respect or a degree of freedom we can use.
4. **Weight limits on charters.** Cost is fixed and independent of weight, but confirm whether an operational maximum takeoff / payload weight still applies as a hard constraint alongside volume.
5. **Box dimension data.** Given that FB sizes are not standardized, confirm whether the sponsor can supply actual dimensions per box variant, or whether we need to derive them from historical charter data.

---

## 10. Working conventions

- All capstone deliverables are written in **English**.
- Do not introduce numerical assumptions (dimensions, weights, costs, volumes) that are not sourced from sponsor data or from the historical charter dataset. If a figure is needed and unavailable, flag it as a data gap.
-Do not invent ANY data. Everything that you say must be referenced in APA format.
-Do not use the character "-" as it sounds too IA. Write as human as possible