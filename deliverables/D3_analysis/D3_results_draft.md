# 4. Preliminary results (draft for Delivery 3)

> **Notes for the team (delete before submission).**
>
> * Draft written on 10 November 2026 from the outputs of `uld_planner` (command `scenarios`, Sections 5.4 and 9.3 of its documentation). Every figure below comes from those runs or from the test set `sets_prueba_heuristico_v1.xlsx`. Rewrite in the team's voice before submission.
> * Items in **[TEAM: ...]** need a decision or a check that could not be made from the folder.
> * The results rest on assumed box dimensions. The text says so wherever a number could be read as a projected saving; keep those sentences.
> * Section numbers continue the Delivery 2 manuscript (1 Introduction, 2 Literature review, 3 Methods and procedures).

## 4.1 Scope of this delivery

This section reports the first results of stage one of the model, the packing of boxes into contours, which Section 3.3 defined as the deliverable of the project. The results are preliminary: they come from the first and simplest version of the heuristic, run on test instances built by the team from the sponsor's records, and they will be strengthened in the final delivery. Stage two, the assignment of the built contours to aircraft positions, is not reported here.

Table 4.1 places the work against the five steps of Section 3.

**Table 4.1.** Steps of the methodology and their status.

| Step (Section 3) | Status in this delivery |
|---|---|
| 1. Mapping the current build up process | **[TEAM: state what was mapped after the October meeting with the sponsor's packing and planning staff, and where the process map is reported.]** |
| 2. Analyzing the historical records | Done. The records supply the mix of box types, the flower density and the fill of the real flights used below (Section 4.2). |
| 3. Formulating the problem | Done. The model is stated in Section 4.3. |
| 4. Building the decision support model | First version of the stage one heuristic running inside the Python tool (Section 4.4). |
| 5. Validation, calibration and sensitivity analysis | Started. Every contour built is checked by an independent validator and the heuristic was run on the test scenarios of Section 4.5. The comparison with the exact model on instances of 10 to 100 boxes is the next step. |

## 4.2 Data and test instances

The following terms are used in the rest of the section.

* **Pallet and contour.** Cargo travels on aluminum pallets of 88 by 125 in (IATA code PAG), on which the boxes are stacked and secured with a net. A contour is a pallet built up with its boxes to the shape that the fuselage allows; it is the sponsor's word for a built unit load device.
* **Position.** A place for one contour in the aircraft. The main deck of the 767 has 22 positions side by side, two across the width.
* **Chargeable weight.** The weight an airline bills: the larger of the gross weight and the volumetric weight, which is the volume divided by 6,000 cm³ per kilogram. Flowers are light for the space they take, so they are billed by volume: a full box weighs 14.35 kg and is billed as 17.5 kg.
* **Chargeable weight target.** The chargeable weight that the sponsor's capacity file sets for each position. The results are measured as the share of this target that is loaded.
* **Full box equivalent.** The sponsor's commercial unit for counting boxes: a full box counts 1, a half box 0.5, a quarter box 0.25. It is not a measure of space.
* **Payload.** The maximum weight of cargo the aircraft can carry.

The test instances describe one aircraft, the Boeing 767, which the sponsor named as the aircraft of most of its dispatches, and are built from three sources.

**Contours.** The sponsor's capacity file for the 767 gives, for each of the 22 side by side positions of the main deck, a usable base of 303 by 210 cm and a height of 254 cm, with a usable width that narrows in four bands: 210 cm up to a height of 119 cm, 187 cm up to 157 cm, 150 cm up to 210 cm and 107 cm up to the top. That is 13.56 m³ per position and 298.4 m³ for the 22 positions. The same file sets a chargeable weight target of 2,082 kg per position, 45,804 kg for the 22 positions. The remaining positions of the aircraft (18,903 kg of chargeable weight target) have no contour in the file; they are taken as full of flowers and enter only the aircraft totals. **[TEAM: the contour was taken from the team's transcription of the sponsor file; confirm with the sponsor that the bands narrow on the outboard side only.]**

**Flower boxes.** The box mix comes from the historical records analyzed in Section 3.2: of the 243,446 boxes shipped, 22.4% are full boxes, 41.4% half boxes, 31.2% quarter boxes, 3.9% third boxes and 1.1% eighth boxes (counting with them the few sixth and fifth boxes). The sponsor has not yet supplied box dimensions for most box types, so the test instances use the modular dimensions of Table 4.2, an assumption calibrated so that the volume per full box equivalent matches the volume billed on the waybills. Every box weighs 14.35 kg per full box equivalent, the average of the records, which gives the 137.4 kg per cubic meter of Section 3.2. The flower boxes form a pool that is slightly larger than the space available; the model loads as many as fit.

**Table 4.2.** Flower box types of the test instances. Dimensions are assumptions.

| Box type | Length x width x height (cm) | Volume (L) | Weight (kg) | Full box equivalent | Share of boxes |
|---|---|---|---|---|---|
| Full (F) | 100 x 50 x 21 | 105.0 | 14.35 | 1.000 | 22.4% |
| Half (H) | 100 x 25 x 21 | 52.5 | 7.18 | 0.500 | 41.4% |
| Quarter (Q) | 100 x 25 x 10.5 | 26.3 | 3.59 | 0.250 | 31.2% |
| Third (T) | 100 x 33 x 10.5 | 34.7 | 4.78 | 0.333 | 3.9% |
| Eighth (O) | 100 x 12.5 x 10.5 | 13.1 | 1.79 | 0.125 | 1.1% |

**Blueberries.** Blueberries enter as built pallets, each a rigid unit of 120 by 103 by 151.6 cm that weighs 452 kg and holds 240 cartons of twelve 125 g clamshells. Three shares are tested: 10%, 20% and 30% of the chargeable weight of the aircraft, that is 15, 29 and 43 pallets. Because the pallets are denser than the break even density, they are billed by gross weight. **[TEAM: cite the source of the pallet configuration; the test set records it as confirmed by the sponsor in November 2026.]**

**Weight limit and reference.** The payload is 52,480 kg, the public figure for the aircraft; the positions outside the main deck use about 15,586 kg of it. For comparison, the team's analysis of the sponsor's records shows that the real flights reached a median of 81% of the chargeable weight target of the aircraft and 93% at best (24 groupings of flights). **[TEAM: the sponsor stated 53 tons for the 767 in October; decide which payload the manuscript uses. With 53,000 kg the flowers only result changes from 98.2% to 99.6%.]**

## 4.3 Mathematical model

Stage one is a three dimensional packing problem with a fixed set of contours, in which the decision is which boxes to load and where (the output maximization case of Brandt and Nickel, 2019). For one contour, the formulation follows Paquay et al. (2016). Let *I* be the set of boxes; box *i* has length *l<sub>i</sub>*, width *w<sub>i</sub>*, height *h<sub>i</sub>*, weight *g<sub>i</sub>* and value *v<sub>i</sub>* (its full box equivalent). The contour has length *L*, width *W*, height *H*, weight limit *G* and bands *k* = 1, ..., *K* with top height *H<sub>k</sub>* and usable width *W<sub>k</sub>* (*H<sub>0</sub>* = 0). *M* is a large constant.

Decision variables: *s<sub>i</sub>* = 1 if box *i* is loaded; (*x<sub>i</sub>*, *y<sub>i</sub>*, *z<sub>i</sub>*) the position of its corner nearest to the origin; *r<sub>i</sub>* = 1 if the box is turned a quarter turn around the vertical axis; *p<sub>ij</sub><sup>d</sup>* = 1 if box *i* lies entirely on side *d* of box *j* (left, right, behind, in front, below, above); *t<sub>ik</sub>* = 1 if box *i* reaches into band *k*.

```
maximize   Σ_i v_i s_i

subject to
(1)  a_i = l_i + (w_i − l_i) r_i ,   b_i = w_i + (l_i − w_i) r_i          for every box i
(2)  x_i + a_i ≤ L + M (1 − s_i)
     y_i + b_i ≤ W + M (1 − s_i)
     z_i + h_i ≤ H + M (1 − s_i)                                           for every box i
(3)  z_i + h_i ≤ H_(k−1) + M t_ik
     y_i + b_i ≤ W_k + M (1 − t_ik) + M (1 − s_i)                          for every box i and band k
(4)  x_i + a_i ≤ x_j + M (1 − p_ij^1)      x_j + a_j ≤ x_i + M (1 − p_ij^2)
     y_i + b_i ≤ y_j + M (1 − p_ij^3)      y_j + b_j ≤ y_i + M (1 − p_ij^4)
     z_i + h_i ≤ z_j + M (1 − p_ij^5)      z_j + h_j ≤ z_i + M (1 − p_ij^6)
     Σ_d p_ij^d ≥ s_i + s_j − 1                                            for every pair i < j
(5)  Σ_i g_i s_i ≤ G
(6)  s_i , r_i , p_ij^d , t_ik binary ;  x_i , y_i , z_i ≥ 0
```

The objective is the value loaded, measured in full box equivalents as stated in Section 3.3. Constraint (1) gives the footprint of a box in its orientation; flower boxes travel lying flat, so only the turn around the vertical axis is allowed. Constraints (2) and (3) keep every loaded box inside the contour: (3) says that a box reaching above the base of band *k* must stay within the width of that band. Constraint (4) prevents overlap between loaded boxes, and (5) is the weight limit of the contour. Across contours, the same structure is repeated with one more constraint, the payload of the aircraft.

Three requirements of Section 3.3 complete the problem. Each box must be supported from below, and the center of gravity of the contour must stay near the center of its base (Paquay, 2017). Flowers have priority over blueberries: the objective is lexicographic, first the full box equivalents of flowers, then the kilograms of blueberries. In the test scenarios of this delivery the blueberry share is fixed instead, to measure what each share costs in flowers.

A model of this kind grows with the square of the number of boxes through constraint (4): a contour of about 120 boxes already needs more than 40,000 binary variables. This is why it is used only as a reference on small instances, and why the contours are built by a heuristic (Section 3.4).

## 4.4 Heuristic for stage one

Delivery 2 announced a constructive heuristic that places boxes one at a time at extreme points. Following the advisors' guidance to start from simple greedy decisions and add complexity step by step, this delivery reports a simpler rule of the same family, in which boxes are stacked in columns. Column stacking is also the preference stated in Section 3.3, since it preserves the compression strength of corrugated boxes (Kim & Lee, 2026). The extreme point version will be measured against it.

**The idea in one sentence.** The heuristic fills one contour at a time by building columns of identical boxes side by side, always starting with the largest box that fits.

**Step by step.**

1. **Sort the boxes.** The product with priority comes first; within a product, from the largest box to the smallest. For flowers the order is full, half, third, quarter, eighth.
2. **Take the first empty contour.**
3. **Choose the box.** It is the first box in the sorted list that still fits standing on the floor of the contour.
4. **Build a column.** That same box is placed one on top of another until one of three things happens: the column reaches the height that the contour allows at that place, a weight limit is reached, or no boxes of that type are left.
5. **Top up the column.** If room is left above it, the column is completed with the first box in the list that fits there.
6. **Move to the next place and repeat from step 3.** Columns stand side by side across the width of the contour, from the inboard edge toward the aircraft wall. When the width is used up, a new row of columns starts further along the length.
7. **Close the contour.** When no box fits on the floor, the whole load is moved as one block toward the center of the base, to bring its center of gravity closer to the center, and the next contour starts.
8. **Stop.** The build ends when the contours, the boxes or the payload of the aircraft run out.

Figure 4.1 shows the same steps as a flow diagram.

![Figure 4.1](figures/fig_flowchart_en.png)

**Figure 4.1.** Flow diagram of the stage one heuristic. The two diamonds are the questions that repeat: whether another box fits on the floor of the contour, and whether contours, boxes and payload are left.

**Why the columns differ in height.** The fuselage is curved, so a contour cannot be loaded to the same height across its whole width. The sponsor's file describes the contour as steps: near the inboard edge boxes can be stacked up to 254 cm, and less and less toward the aircraft wall. A column can rise to the height allowed at the step where its outer side falls (Figure 4.2).

![Figure 4.2](figures/fig_cross_section_en.png)

**Figure 4.2.** A contour seen from the front, with one row of columns. The black line is the contour, the limit of what can be loaded. Under each column, the boxes it holds (F full box, H half box).

**The same example with numbers.** The full box of Table 4.2 is 100 cm long, 50 cm wide and 21 cm high. The usable width of the contour (210 cm) takes four columns of 50 cm and leaves 10 cm (Table 4.3).

**Table 4.3.** The four columns of one row of full boxes.

| Column | Place across the width | Height allowed at its outer side | Full boxes that fit |
|---|---|---|---|
| 1 | 0 to 50 cm | 254 cm | 12 (252 cm) |
| 2 | 50 to 100 cm | 254 cm | 12 (252 cm) |
| 3 | 100 to 150 cm | 210 cm | 10 (210 cm) |
| 4 | 150 to 200 cm | 119 cm | 5 (105 cm) |

That is 39 full boxes per row. Column 4 stays low and has room above it: it is topped up with two half boxes, which are narrower (25 cm), so their outer side falls on a step that allows more height. Along its length the contour measures 303 cm and each row takes 100 cm, the length of the box, so three equal rows fit. In all, 117 full boxes and 6 half boxes per contour, which fill 12.6 of the 13.56 m³, or 93% (Figure 4.3).

![Figure 4.3](figures/fig_contour_flowers_only.png)

**Figure 4.3.** The same contour complete, with its three rows: three dimensional view and top view with the number of boxes per column. The dashed outlines are the half boxes that top up the lowest columns.

**What is checked.** Before each box the heuristic checks that it stays inside the contour, that the contour stays within its weight limit and that the aircraft stays within its payload. Every box stands on the floor or on a box at least as large, so it is supported over its whole base. At the end an independent validator rechecks every contour (inside the contour, no overlap, support, weight and center of gravity) and reports any that fails.

**The same rule as pseudocode.**

```
sort the box types: product priority first, then the largest volume
for each contour, in order:
    repeat
        take the first box type in the order that fits on the floor,
            in the first row with room for it, else in a new row
        stack that box until the contour, a weight limit or the stock stops it
        top the column up with the first type in the order that fits on it
    until no box fits on the floor
    slide the finished load, as one block, toward the center of the base
```

Blueberry pallets are handled in two ways, which the scenarios compare. In the **segregated** mode a contour holds blueberry pallets or flowers, never both. In the **core** mode up to two pallets stand side by side in the middle of the contour, at least 25 cm from its edges, and the same column rule fills the floor around them: a lane on each side and a pocket at each end. Nothing is placed on top of the pallets in either mode.

## 4.5 Results

Table 4.4 and Figure 4.4 give the results for the 22 main deck positions. Each run takes less than one second.

**Table 4.4.** Results of the stage one heuristic on the test scenarios (22 main deck positions).

| Blueberry share | Mode | Flower boxes loaded | Flower full box equivalents | Blueberry pallets | Contours with blueberries | Volume used | Chargeable weight, main deck (kg) | Share of target | Gross weight, aircraft (kg) |
|---|---|---|---|---|---|---|---|---|---|
| 0% | Flowers only | 4,022 | 2,570.6 | 0 | 0 | 90.4% | 44,973 | 98.2% | 52,478 |
| 10% | Segregated | 3,240 | 1,805.2 | 15 | 7 | 72.5% | 38,065 | 83.1% | 47,976 |
| 10% | Core | 3,229 | 2,118.9 | 15 | 8 | 83.6% | 43,560 | 95.1% | 52,479 |
| 20% | Segregated | 1,817 | 951.0 | 29 | 14 | 51.5% | 29,584 | 64.6% | 42,180 |
| 20% | Core | 2,476 | 1,668.6 | 29 | 15 | 76.7% | 42,147 | 92.0% | 52,479 |
| 30% | Segregated | 0 | 0 | 43 | 22 | 27.0% | 19,409 | 42.4% | 34,995 |
| 30% | Core | 1,746 | 1,218.2 | 43 | 22 | 69.8% | 40,728 | 88.9% | 52,479 |

![Figure 4.4](figures/fig_share_of_target.png)

**Figure 4.4.** Share of the main deck chargeable weight target loaded in each scenario. The dashed lines are the median and the best fill of the real flights in the sponsor's records.

**Flowers only.** The heuristic loads 2,570.6 full box equivalents and reaches 98.2% of the chargeable weight target of the main deck. What stops it is the payload, not the space: the aircraft weighs 52,478 kg against a payload of 52,480 kg, with 90.4% of the volume used. Run without the weight limit, the same rule fills 93.1% of the volume and 101.1% of the target, and the aircraft would weigh 53,558 kg.

**Blueberry pallets in their own contours.** A contour takes only two pallets, because at their height a single pallet fits across the width (Figure 4.5, first image). Those two pallets weigh 904 kg and use 27.6% of the volume of the contour, where flowers would weigh about 1,722 kg and bill about 2,100 kg. With 10% of blueberries the main deck falls to 83.1% of the target; with 30% the pallets take all 22 contours and no flowers travel on the main deck. In the segregated scenario with 20% of blueberries the pool of flower boxes ran out before the last contour was full (87% of its volume), so its 64.6% is slightly understated.

**Blueberry pallets as a core.** With the same pallets in the middle of the contour and flowers around them, a contour with two pallets still takes 51 full boxes and 20 half boxes (Figure 4.5, second image). The main deck reaches 95.1% of the target with 10% of blueberries, 92.0% with 20% and 88.9% with 30%. In the three cases the build stops at the payload.

![Figure 4.5a](figures/fig_contour_segregated.png)
![Figure 4.5b](figures/fig_contour_core.png)

**Figure 4.5.** A contour with two blueberry pallets: segregated (first image) and as a core with flowers around (second image).

**Center of gravity.** In every scenario at most two of the 22 contours end outside the tolerance of 10% of the base: in the segregated mode the contour that holds the partial blueberry pallet, and in every mode the last contour that receives flowers, when the payload or the end of the pool stops its build midway. No other constraint is violated in any contour.

## 4.6 What the results mean for the sponsor

**On the 767, weight and volume run out almost together.** With flowers alone, the aircraft reaches its payload when about 90% of the main deck volume is used. This matters for the premise of the project that blueberries could use weight that flowers leave free: under the boxes assumed here, there is little free weight to use. It agrees with what the sponsor's packing staff said in October, that blueberries are limited by weight when they travel by air.

**Once the payload binds, blueberries replace flowers kilogram for kilogram, and bill less.** A kilogram of blueberries is billed as one kilogram. A kilogram of flowers, at 137.4 kg per cubic meter, is billed as about 1.21 kg. Carrying 10% of blueberries as a core therefore lowers the chargeable weight of the main deck from 98.2% to 95.1% of the target and leaves 452 full box equivalents of flowers behind. Whether that exchange is worth it depends on the value of each product, which the records do not contain. **[TEAM: this qualifies the "ballast" argument of Delivery 1; align the introduction.]**

**If blueberries fly, how they are built matters more than how many fly.** At the same 10% share, the core mode loads 12 points more of the target than the segregated mode (95.1% against 83.1%) and 314 more full box equivalents of flowers. A decision rule for blueberries, one of the outputs promised in the introduction, would start here: blueberry pallets should share contours with flowers and not occupy positions by themselves.

**Comparison with the current build.** The real flights reached a median of 81% of the target and 93% at best; the heuristic reaches 98.2% with flowers only. The difference with the median, about 7,900 kg of chargeable weight on the main deck of one flight, is the ceiling of what a better build could add, not a projection: the model loads boxes of assumed, modular dimensions from a pool that always offers a box that fits, while the handlers at the airport build with the boxes that arrive, in the order in which they arrive. The estimate will be revised with real box dimensions.

## 4.7 Limitations and next steps

The results describe how the method behaves and which constraint binds; four limits apply to every number.

* **Box dimensions are assumed.** The modular boxes of Table 4.2 stack without gaps, which favors a column rule. The measurements requested from the sponsor will replace them.
* **One weight per full box equivalent.** Every flower box has the same density. Since the payload is the binding constraint, the real weights by product may change the results.
* **The aircraft outside the main deck is not modeled.** It is taken as full at its target, while the fill of the real flights refers to the whole aircraft.
* **The comparison with the current build is indirect.** It uses the fill of past flights, not a rebuild of those flights with their own boxes.

For the final delivery the team will: (1) measure the gap between the heuristic and the exact model of Section 4.3 on instances of 10 to 100 boxes, as planned in Section 3.5; (2) extend the heuristic to extreme points and compare it with the column rule reported here; (3) rerun the scenarios with real box dimensions and rebuild historical flights from their own waybills; (4) test the mode in which low blueberry pallets travel under the flowers; and (5) add stage two, the position of each contour in the aircraft, which also answers where a blueberry pallet should travel.
