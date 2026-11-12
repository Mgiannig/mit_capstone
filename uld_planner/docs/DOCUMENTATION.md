# ULD Planner: technical documentation

Decision support prototype for the build up of air cargo contours (ULDs) of flowers and blueberries on the Bogotá to Miami route. MIT GCLOG capstone, sponsor The Elite Flower Group. This document describes what the application does, the models it uses and why, the assumptions it rests on, and how to run and extend it.

**Version:** 0.1.0, 28 October 2026, updated 9 November 2026. **Language:** Python 3.10 or later (developed on 3.12).

**Conventions.** Lengths in centimeters, weights in kilograms, volumes in cubic meters unless stated. "Contour" is the sponsor's word for a built ULD. "Full box equivalent" (FBE) is the commercial unit of the sponsor's records, not a measure of space. Every number in the configuration files carries a `status` (reference or assumption) and a `source`; outputs repeat the warnings so that no assumption is presented as data.

**Stage one heuristic.** On 9 November 2026 the heuristics that built the contours were removed, with their experiments and results, to start again from a simpler design. Version 0, greedy columns, was written the same day and the blueberry core mode on 10 November (Section 5.4); the first results on the team's test scenarios are in Section 9.3.

---

## Contents

1. [What the application does](#1-what-the-application-does)
2. [Quick start](#2-quick-start)
3. [Architecture](#3-architecture)
4. [Data pipeline (Step 2 of the methodology)](#4-data-pipeline-step-2-of-the-methodology)
5. [Stage one: building the contours](#5-stage-one-building-the-contours)
6. [Stage two: contours to aircraft positions](#6-stage-two-contours-to-aircraft-positions)
7. [Exact model and bounds used for validation](#7-exact-model-and-bounds-used-for-validation)
8. [Economics: chargeable weight and blueberry consolidation](#8-economics-chargeable-weight-and-blueberry-consolidation)
9. [Validation and analysis results](#9-validation-and-analysis-results)
10. [Assumptions register](#10-assumptions-register)
11. [HTTP API reference](#11-http-api-reference)
12. [Command line reference](#12-command-line-reference)
13. [Tests](#13-tests)
14. [Limitations and next steps](#14-limitations-and-next-steps)
15. [References](#15-references)

---

## 1. What the application does

The application implements Steps 2 to 5 of the methodology submitted in Delivery 2:

| Delivery 2 step | What the application provides | Where |
|---|---|---|
| 2. Analyzing the historical records | Baseline per waybill and per flight (boxes, FBE, gross, volumetric and chargeable weight, derived volume, density, paid air), box catalog, imputation of missing dimensions, calibration against billed volume | `data/`, command `baseline` |
| 3. Formulating the problem | Two loading modes (output maximization and input minimization), the essential constraints of Paquay (2017), the flower before blueberry priority and the center of gravity tolerance | `models.py`, `packing/validate.py` |
| 4. Building the decision support model | Stage one heuristic, version 0: greedy columns (Section 5.4). Weight and balance assignment to positions (stage two), HTTP API that can be called again as cargo arrives, build instructions per contour, HTML report with pictures | `packing/columns.py`, `service.py`, `loading/`, `api.py`, `viz.py` |
| 5. Validation, calibration and sensitivity | Exact mixed integer model and knapsack bound for small instances, independent validation of every contour, the team's test scenarios (flowers only, segregated blueberries and blueberry core). The benchmark against the exact model, the backtest and the sensitivity experiments were removed with the earlier heuristics and are still to be rebuilt | `exact/`, `packing/validate.py`, `scenarios.py` |

The three research questions (RQ1 use of capacity, RQ2 packaging strategies, RQ3 benefits of a decision support tool) are answered with the stage one heuristic as it grows from version 0. The data baseline for RQ1 and the API and stage two for RQ3 are in place.

## 2. Quick start

```bash
cd "uld_planner"
python -m venv .venv
.venv/Scripts/python -m pip install -e ".[analysis,server,dev]"
```

Dependencies are split so that the hosted API stays small. The core install (numpy, PuLP, HiGHS, FastAPI, pydantic) is all the API needs. The extra `analysis` (pandas, openpyxl, matplotlib) is needed by the sponsor data pipeline and the figures; `server` adds uvicorn for `serve`; `dev` adds the test tools; `gurobi` adds gurobipy.

The sponsor workbooks are read from `../data/` (the capstone `data` folder). Another folder can be set with the environment variable `ULD_PLANNER_DATA`. The first read takes about 40 seconds; later reads use a cache in `.cache/`.

Typical session:

```bash
.venv/Scripts/python -m uld_planner baseline
```

```bash
.venv/Scripts/python -m uld_planner flights
```

```bash
.venv/Scripts/python -m uld_planner plan --flight "2026-04-27 217789" --berries 3000 --png
```

```bash
.venv/Scripts/python -m uld_planner scenarios
```

```bash
.venv/Scripts/python -m uld_planner serve
```

On macOS and Linux the interpreter is `.venv/bin/python`. The last command starts the API at `http://127.0.0.1:8000`; interactive documentation is at `/docs`. A request file can also be run without a server: `python -m uld_planner request examples/request_example.json`. The test scenarios are read from `../data_sets/sets_prueba_heuristico_v1.xlsx` (or the file in `ULD_PLANNER_SCENARIOS`).

Outputs go to `outputs/` (tables as CSV and Markdown, plans as JSON and HTML).

## 3. Architecture

```
uld_planner/
  config/                   ULD catalog, aircraft layouts, blueberry assumptions (JSON, editable)
  src/uld_planner/
    models.py               BoxType, ULDType (contour as half spaces), Placement, PackingRules, ULDLoad, Plan
    config.py               reads the JSON catalogs, applies position height limits
    data/
      loader.py             reads and joins the three workbooks, normalizes flight numbers, caches
      catalog.py            box catalog, dimension parsing, imputation and calibration, weight per box
      baseline.py           baseline per waybill and flight, ballast table
      instances.py          historical flight instances and synthetic test instances
      scenarios.py          test scenarios read from the team's workbook
    packing/                stage one
      columns.py            version 0 of the heuristic: greedy columns
      validate.py           independent check of every built contour
    loading/aircraft.py     stage two: greedy and exact assignment to positions
    exact/mip_packing.py    exact MIP for one contour and the knapsack bound
    economics.py            chargeable weight and consolidation saving
    metrics.py              indicators per contour and per flight, build instructions
    service.py              glue shared by the API and the command line; build_contours is the stage one entry point
    scenarios.py            runs the test scenarios and reports their indicators
    viz.py                  3D view, top view (build sheet), HTML report
    api.py                  FastAPI application
    cli.py                  command line
  tests/                    pytest suite
  docs/                     this documentation and the assumptions register (ASSUMPTIONS.md)
  examples/                 sample API request
  outputs/                  results (created on demand, not versioned)
```

Data flow for one flight:

```
workbooks ──► loader ──► catalog (dimensions, imputation, calibration, weights) ──► instance (box types, demand)
                                                                                         │
config (ULDs, aircraft, rules) ─────────────────────────────────────────────────────────┤
                                                                                         ▼
                                     stage one: build_contours (greedy columns, version 0)
                                                                                         │
                                                                                         ▼
                                     stage two: assignment of built contours to positions (MIP or greedy)
                                                                                         │
                                                                                         ▼
                              validation (independent) ──► metrics, build instructions, JSON, HTML, pictures
```

The two stages run in sequence, as in practice (Brandt and Nickel, 2019, describe planning as strictly sequential) and as Delivery 2 decided: contours first, aircraft positions second (Desai et al., 2023).

## 4. Data pipeline (Step 2 of the methodology)

### 4.1 Reading and joining

`data/loader.py` reads `flight_list.xlsx`, `awb_detail.xlsx` and `shipment_detail.xlsx`. The rules inherited from the team's data analysis of 16 September 2026 are enforced in code:

* The three files join on the air waybill without loss.
* `shipment_detail` is **never deduplicated**. Its 39,979 identical rows are real packing lines; deduplicating breaks the reconciliation with the waybill totals. A test checks that the 84,082 lines are kept.
* Waybill totals are the `AWB_` columns of `awb_detail`, repeated on every customer row; the share of third party volume is computed per waybill.
* Flight numbers are free text. `normalize_flight` removes separators and leading zeros of the number (`5Y072`, `5Y074`, `5Y0074`; `21 7796`, `21-7796`) and flags the two strings that name two flights or part of one (`QT3020 Y QT3018`, `QT3018 1PARTE MEDIO`). A flight instance is the pair (date in `flight_list`, normalized flight), which gives the 35 instances of the data report.

### 4.2 Baseline

`data/baseline.py` reproduces every headline figure of the data report, and a test fails if any of them changes: 264 waybills, 243,446 boxes, gross 1,829,396 kg, volumetric 2,218,790 kg, chargeable 2,220,556 kg, paid air (chargeable minus gross) 391,160 kg, volumetric above gross on 254 waybills, derived volume 13,312.7 m³, density 137.4 kg/m³ (interquartile range 130 to 146), 32.4% of boxes with dimensions. Volume is volumetric weight times the divisor (6,000 cm³ per kg), an assumption confirmed on seven fully dimensioned waybills only.

### 4.3 Box catalog, imputation and weights

`data/catalog.py` parses dimensions from the alias text (`ELITE 70X50X20 FB FLAT`), including the two traps of the data report: one alias in millimeters (`970X240X105`) and two with an asterisk as separator. Only 35 of 90 aliases carry dimensions. Three imputation modes are available and every output states which one was used:

| Mode | What it does | When to use |
|---|---|---|
| `none` | Boxes without dimensions are left out | Strict analysis on known boxes only |
| `proxy` | Each missing box takes the shape of the most shipped dimensioned alias of its denomination (F 70x50x20, H 70x50x13, Q 62x26x20, O 97x12x10.5, S 83.5x17.2x14.8). Third and fifth boxes (T, K), which have no dimensioned alias, take the half box footprint with a height interpolated by full box equivalent | Comparison |
| `proxy_calibrated` (default) | As `proxy`, then the height of imputed boxes is scaled so that the box volume of the flight equals the volume implied by its billed volumetric weight | Planning historical flights |

Calibration result (command `baseline`, file `calibration_by_waybill.csv`): with plain proxies the modeled volume is a median 86% of the billed volume; calibrated, the median is 100%. Calibration is done per flight by default (one factor per flight keeps one height per alias and fewer box types); per waybill is available.

Weight per box is not recorded anywhere. Each waybill's gross weight is spread over its boxes in proportion to box volume, which assumes uniform density inside a waybill. The narrow density range across waybills (130 to 146 kg/m³) supports it.

### 4.4 Instances

`data/instances.py` turns the dimensioned lines of a flight into box types (alias, denomination and height) with a quantity, an average weight and the FBE per box. Synthetic instances draw box types from the dimensioned aliases, weighted by boxes shipped, with up to nine variants (the median waybill has nine).

## 5. Stage one: building the contours

### 5.1 Problem

Given a set of box types with quantities and a set of contours, decide which boxes go into which contour, where and in which orientation. Two modes exist because the sponsor buys capacity in two ways (advisors' meeting of 15 October 2026):

* **`max_load` (charter, fixed capacity).** The contours are fixed (the positions of the aircraft) and the objective is the value loaded: flowers in FBE first, then blueberries in kilograms. This is the output maximization case of Brandt and Nickel (2019) that Delivery 2 adopted.
* **`min_ulds` (commercial booking).** Every box must fly and the objective is to use as few contours as possible (the input minimization of Paquay, 2017). With an aircraft, the positions left empty are the saving.

### 5.2 Contour model

A contour is its bounding box `[0, L] x [0, W] x [0, H]` intersected with linear half spaces `a_x x + a_y y + a_z z <= b`. Three shapes are used on the 767 freighter (values and sources in `docs/ASSUMPTIONS.md`, Section 3):

* **Side by side main deck pallet.** 243.8 cm (96 in) high; only the outboard side tapers, following the break points published by Avianca Cargo: full width up to 108.4 cm, then 200.9 cm at 157.5 cm, 162.3 cm at 207.7 cm and 116.3 cm at the top. Each segment of the drawn side becomes one half space (`profile` in `config/ulds.json`). Left side positions are mirror images.
* **Side by side main deck pallet, sponsor file (`PAG_MD767_ELITE`).** The contour of the sponsor's file as the team's test set transcribes it: usable base 303 by 210 cm, 254 cm high, in four bands measured from the inboard edge (210 cm wide up to 119 cm, 187 cm up to 157 cm, 150 cm up to 210 cm, 107 cm up to the top), 13.56 m³. A stepped side is not convex, so it is kept as `bands` (top height and usable width per band) instead of half spaces: a box is inside if its outer side stays within the width of the highest band it reaches. The test scenarios use this contour; the aircraft file keeps the public one until the sponsor confirms how the bands are anchored.
* **Nose and tail pallet.** Loaded across the aircraft, 200.7 cm high, narrowing on both ends of its 125 in side above 109.2 cm (`chamfers` along x).
* **Lower deck.** A rectangular 162.6 cm pallet build, and LD2 and LD8 containers with an angled lower side (`base_bevel`).

Because every region drawn with half spaces is convex (the drawn widths shrink faster with height), a box is inside it if its worst corner satisfies every half space, which is one vectorized test. Position height limits (193 cm at A1, 200 cm at A13) produce a contour with the same cuts and a lower top.

### 5.3 Constraints

| Constraint | Treatment | Source |
|---|---|---|
| Box inside the contour | Hard, worst corner test against bounding box and half spaces | Paquay (2017); Brandt and Nickel (2019), admissible contour |
| No overlap | Hard | Paquay (2017) |
| Allowed orientations | Hard; `upright` (turn around the vertical axis only, default for flower boxes that travel flat), `fixed` or `all` six | Paquay (2017); permitted orientations requested from the sponsor |
| Support from below | Hard; at least `min_support` (default 80%) of the base rests on the floor or on top faces at exactly its height | Paquay (2017), vertical stability |
| Contour weight limit | Hard; the ULD rating minus tare, or the position limit minus tare if lower | Paquay (2017); position limits in `docs/ASSUMPTIONS.md` |
| Row, zone and cumulative limits | Hard; the cargo of all contours of each group stays within the group limit | Wolfová (2026); Amerijet (2024) |
| Center of gravity of the contour | Hard; within `cg_tolerance` (default 10% of length and width) of the base center. Version 0 only centers the finished load; the validator reports the contours left outside the tolerance | Paquay (2017); stage two assumes the contour weight acts at the position center |
| Aircraft payload | Hard across contours, counting ULD tare | Sponsor: 53 t on a 767 (20 October 2026) |
| Aircraft volumetric capacity | Hard by default, can be switched off | Sponsor: 57 t volumetric on a 767 (20 October 2026) |
| Flowers before blueberries | Hard in the `residual` policy (blueberries cannot displace a flower box) | Delivery 2, Section 3.3; sponsor brief |
| One product per contour | Optional (`segregate`): a contour holds flowers or blueberries, never both | Segregated build mode of the team's test scenarios |
| Blueberry core | Optional (`berry_core`, `core_margin`): up to that many blueberry units side by side along the length in the middle of a contour, at least the margin from the usable edges, nothing on top, flowers on the floor around | Core build mode of the team's test scenarios |
| Heavier boxes below | Preference; not modeled yet | Sponsor recommendation (20 October 2026) |
| Thermal position, fragility, crush | Not modeled by default; `max_load_on_top` per box and `max_stack_height` are available when data exist | Delivery 2 keeps them as preferences until flower data exist |

### 5.4 Heuristic: version 0, greedy columns

The earlier heuristics (an extreme point constructive heuristic with columns of identical boxes, multi start, center of gravity repair and ruin and recreate, and the simple greedy steps of the heuristic ladder) were removed on 9 November 2026, together with their experiments and results, to start again from a simpler design. Version 0 (`packing/columns.py`, called by `build_contours` in `service.py`) is that starting point: the simplest constructive rule that respects the constraints of Section 5.3, against which every later version is measured. It follows the advisors' guidance of 15 October 2026: start with simple greedy decisions and add complexity step by step.

```
sort the box types: product priority first, then the largest volume
for each contour, in the order given:
    repeat
        take the first box type in the order that fits on the floor,
            in the first row with room for it, else in a new row
        stack that box until the contour, a weight limit or the stock stops it
        top the column up with the first type in the order that fits on it
    until no box fits on the floor
    slide the finished load, as one block, toward the center of the base
```

* **Rows and columns.** The floor of a contour is split into rows across its length. The first box of a row sets its depth, with its longer side along the length of the contour; columns fill the row along the width, from the inboard edge outward.
* **Support by construction.** A box goes on the floor or inside the footprint of the box below it, so every box is fully supported and the support rule never fails.
* **Limits.** Before every box the heuristic checks the contour (bounding box, half spaces, bands), the weight limit of the contour, the aircraft payload (gross, with the tare of the contours in use), the volumetric capacity, the row, zone and cumulative limits, `max_stack_height` and `max_load_on_top`.
* **Products.** Boxes are released in lots, each loaded before the next one is looked at. With `residual`, flowers come first and blueberries take what is left. With `reserved`, blueberries come first up to `berry_reserved_kg` (the mandatory blueberry pallets of the test scenarios), then flowers, then the remaining blueberries. `segregate` keeps one product per contour. The policy `weighted` and `berry_share_max` are not implemented in version 0; a warning says so.
* **Modes.** The contours are filled in the order given, which serves both modes: in `max_load` the positions are fixed and the boxes left over are reported; in `min_ulds` the positions left empty are the saving, and without an aircraft more contours are opened until everything flies.
* **Replanning.** Closed contours are kept as they are. Open contours keep their boxes where they are and continue in new rows beyond them; version 0 does not stack on boxes it did not place.
* **Blueberry core.** With `berry_core` the blueberry units (built pallets) are placed before any flower: the first units in the order, up to `berry_core` per contour, side by side along the length and centered on the base, moved toward the inboard edge if the contour asks for it and never closer than `core_margin` to the usable edges; one unit fewer is tried when the block does not fit. The floor left is four rectangles, a lane on each side of the core along the whole length and a pocket at each end, and the column rule fills them in that order. Nothing is placed over the core, and blueberry units that find no core stay behind. A contour with a core is not moved in the last step, so the core keeps its margins.
* **Center of gravity.** The only step is the last one: the finished load is moved as a block toward the center of the base, as far as the contour allows. The validator reports the contours that remain outside the tolerance.

**Worked by hand.** On the sponsor contour (Section 5.2) with the full box of the test set (100 by 50 by 21 cm), the floor takes three rows of 100 cm and each row four columns 50 cm wide. Their outer sides are at 50, 100, 150 and 200 cm from the inboard edge, under the bands of 107, 107, 150 and 210 cm, so they hold 12, 12, 10 and 5 boxes: 39 boxes per row, 117 per contour, 12.3 of 13.56 m³. A test checks this count.

**Arrival order.** With `order="arrival"` the same engine is fed one box at a time in a random order (a seed makes it reproducible) and nothing is sorted: each box goes to the first contour and the first column where it fits, else to a new column on the floor. It is meant to stand for building the contours as the cargo arrives; Section 9.3 shows that, as written, it loads less than the real flights did.

### 5.5 Independent validation

`packing/validate.py` rechecks every contour without using the engine's bookkeeping: bounding box, half spaces and bands, pairwise overlap, support share, weight limit and center of gravity. Every plan returned by the API and the command line carries the list of violations per contour and a global `valid` flag. Version 0 satisfies every check by construction except the center of gravity, which it does not steer; in the tests and the scenarios that is the only violation reported (Section 9.3).

## 6. Stage two: contours to aircraft positions

`loading/aircraft.py` follows Desai et al. (2023). Variables `a[u, p] = 1` if contour `u` goes to position `p`.

```
minimize    d
subject to  sum_p a[u,p] = 1                          for every contour u
            sum_u a[u,p] <= 1                          for every position p
            a[u,p] = 0  if the ULD type is not allowed at p or is taller than p allows
            w_u a[u,p] <= max_kg[p]
            -d <= sum_{u,p} w_u (arm_p - target) a[u,p] <= d
            fwd W <= sum_{u,p} w_u arm_p a[u,p] <= aft W
            | sum_{u,p} w_u lat_p a[u,p] | <= lateral limit
            sum_{u, p in G} w_u a[u,p] <= max_G         for every row, zone and cumulative group G
```

`w_u` is the contour's gross weight (cargo plus tare) and `W` the total. It is solved with HiGHS (or Gurobi or CBC through PuLP) with a 20 second limit and an absolute gap of 500 kg·m (a 1 cm shift of the center of gravity of a 50 t load). A greedy rule (heaviest contour first, to the free compatible position that keeps the running moment closest to the target and respects the group limits) is the fallback. Desai et al. (2023) also model fuel stages and crushable cargo; those need the carrier's weight and balance manual.

**The B767 layout now comes from public sources.** Arms are meters aft of the leading edge of the mean aerodynamic chord, from a Boeing loading schedule reproduced in Wolfová (2026) and consistent with an Atlas Air 767-300BCF loadsheet in the NTSB docket of flight 3591. Position, row, zone and cumulative limits come from Wolfová (2026) and Amerijet (2024), taking the lower value where they differ. The cargo center of gravity is kept between 7% and 35% MAC and steered to 27% MAC; applying aircraft limits to the cargo alone treats the empty aircraft and fuel as balanced at the target, because their arms are not public. The file is still not the weight and balance manual of the carrier that flies Elite's cargo, and every response says so. Details in `docs/ASSUMPTIONS.md`, Section 2.

## 7. Exact model and bounds used for validation

`exact/mip_packing.py` is the output maximization version of the three dimensional packing model of Paquay, Schyns and Limbourg (2016), with the relative position formulation of Chen, Lee and Shen (1995):

```
maximize    sum_i v_i s_i                                         (v_i: volume in liters)
subject to  x_i + lx_i <= L + M (1 - s_i), same for y and z       (inside the bounding box)
            a . worst_corner(i) <= b + M (1 - s_i)                (inside every half space)
            sum_i w_i s_i <= weight limit
            x_i + lx_i <= x_j + M (1 - p1_ij) ... z_j + lz_j <= z_i + M (1 - p6_ij)
            sum_k pk_ij >= s_i + s_j - 1                          (no overlap of loaded pairs)
            lx_i = l_i + (w_i - l_i) r_i, ly_i = w_i + (l_i - w_i) r_i   (turn around z)
            s_i >= s_j for identical boxes i < j                  (symmetry breaking)
            optional center support: z_i = 0 or the base center of i lies on the top face of a loaded box
```

Support (unless `center` is chosen), the center of gravity and the bands of a stepped contour are not modeled, so the MIP is a relaxation of the stage one problem and **its optimum is an upper bound**. A gap measured against it overstates the true gap. When the solver stops at the time limit, its best bound is still a valid upper bound. A second bound for any instance size is the linear relaxation of the volume and weight knapsack. The solver is HiGHS by default; Gurobi (named in Delivery 2) is used with `--solver gurobi` when `gurobipy` and a license are installed.

## 8. Economics: chargeable weight and blueberry consolidation

Air freight bills `max(gross, volume / divisor)`. With divisor 6,000 cm³/kg the break even density is 166.7 kg/m³; the sponsor's flowers average 137.4 kg/m³, so they pay for air. `economics.py` implements the consolidation effect that the sponsor calls blueberries as "ballast". For flowers with gross `G` and volumetric weight `Vw > G`, and `m` kg of blueberries of density `rho` on the same waybill, with `k = 166.7 / rho`:

```
separate  = max(G, Vw) + max(m, k m)
combined  = max(G + m, Vw + k m)
saving    = separate - combined = min(Vw - G, m (1 - k))     when rho > 166.7
```

Each kilogram of blueberries consolidated saves `1 - k` kilograms of chargeable weight until the flowers' paid air is used up. The saving is zero if the blueberry cartons are below break even density. Over the period, the paid air was 391,160 kg; the blueberry weight needed to absorb it is 2.3 million kg at 200 kg/m³ and 0.9 million kg at 300 kg/m³ (file `ballast_by_berry_density.csv`). The effect only applies where flowers and blueberries are billed together, which must be confirmed with the sponsor and the agencies.

## 9. Validation and analysis results

The results below were produced on 29 October 2026 with the configuration files as shipped, so they inherit every assumption of Section 10 and `docs/ASSUMPTIONS.md`. Files are in `outputs/`, which is kept out of version control because its tables are derived from the sponsor's records; the command `baseline` regenerates them from the workbooks. The results of the earlier stage one heuristics (benchmark, backtest, sensitivity analysis, build pattern catalog and the online simulation) were removed with them on 9 November 2026; Section 9.3 holds the first results of version 0.

### 9.1 Baseline and calibration

The baseline reproduces the data report exactly (Section 4.2). Per flight instance (35): median billed volume 335 m³ (interquartile range 294 to 524), median density 136.8 kg/m³, median share of chargeable weight that is air 18.0%, median share of boxes with dimensions 32%. Imputing missing boxes with plain proxy shapes gives a modeled volume of a median 86% of the billed volume (interquartile range 79% to 93%); after calibration the median is 100% and the interquartile range collapses to 100% to 100%. One waybill keeps a ratio of 0.38: it is 729-94370990, which the data report already flagged as billed on something other than its box dimensions.

A regression of each waybill's billed volume on its boxes per alias (non negative least squares, 264 waybills) recovers the three most shipped dimensioned boxes within 0 to 5%, which supports the 6,000 divisor beyond the seven waybills of the data report, and estimates the volume of the 13 most shipped aliases without dimensions (57.5% of the boxes) within 12.5% at 90% confidence. The full boxes among them hold 92 to 105 L against the 70 L proxy, which is why calibration has to inflate imputed boxes by a factor of 1.11 to 1.36 per flight. The estimates are in `alias_estimates_from_billing.csv`; they are not used by default while the sponsor measures those boxes.

### 9.2 Blueberry consolidation

Over the 25 shipping days the flowers paid for 391,160 kg of air. Consolidated on the same waybill, each kilogram of blueberries saves 0.17 kg of chargeable weight at 200 kg/m³, 0.33 kg at 250 kg/m³ and 0.44 kg at 300 kg/m³; below 166.7 kg/m³ there is no saving (Section 8). The regression of 9.1 puts every main flower box between 117 and 159 kg/m³, all below that threshold, so no flower box fills the paid air by itself.

### 9.3 Stage one, version 0: first results on the team's test scenarios

Produced on 9 and 10 November 2026 with the command `scenarios`. Inputs, all from the team's workbook `sets_prueba_heuristico_v1.xlsx` of 7 November 2026: the 22 side by side main deck positions with the sponsor contour (13.56 m³ each, 298.4 m³ in all); a pool of flower boxes in the physical mix of the records, with modular dimensions that are an assumption; blueberries as built pallets of 120 by 103 by 151.6 cm and 452 kg; a payload of 52,480 kg, of which the rest of the aircraft, taken full of flowers at its chargeable weight target of 18,903 kg, uses about 15,586 kg gross. The chargeable weight target of the main deck is 45,804 kg. Per the workbook, the real flights reached a median of 81% of the target and 93% at best (24 groupings of flights not coded 5Y).

| Scenario | Flower boxes loaded | Flower FBE | Blueberry pallets | Blueberry contours | Volume used | Chargeable weight, main deck (kg) | Share of target | Gross weight, aircraft (kg) | Contours outside the center of gravity tolerance |
|---|---|---|---|---|---|---|---|---|---|
| E00_FLOR, flowers only | 4,022 | 2,570.6 | 0 | 0 | 90.4% | 44,973 | 98.2% | 52,478 | 1 |
| E10_SEG, 10% blueberries, segregated | 3,240 | 1,805.2 | 15 | 7 | 72.5% | 38,065 | 83.1% | 47,976 | 1 |
| E20_SEG, 20% | 1,817 | 951.0 | 29 | 14 | 51.5% | 29,584 | 64.6% | 42,180 | 2 |
| E30_SEG, 30% | 0 | 0 | 43 | 22 | 27.0% | 19,409 | 42.4% | 34,995 | 0 |
| S20_SEG_18OZ, 20% in 18 oz cartons | 1,966 | 1,201.7 | 24 | 12 | 57.3% | 33,977 | 74.2% | 45,785 | 1 |
| E10_NUC, 10% blueberries, core | 3,229 | 2,118.9 | 15 | 8 | 83.6% | 43,560 | 95.1% | 52,479 | 1 |
| E20_NUC, 20% | 2,476 | 1,668.6 | 29 | 15 | 76.7% | 42,147 | 92.0% | 52,479 | 1 |
| E30_NUC, 30% | 1,746 | 1,218.2 | 43 | 22 | 69.8% | 40,728 | 88.9% | 52,479 | 0 |
| S20_NUC_18OZ, 20% in 18 oz cartons | 2,385 | 1,668.1 | 24 | 12 | 73.8% | 42,145 | 92.0% | 52,478 | 1 |

"Blueberry contours" counts the contours that hold blueberry pallets: alone in the segregated mode, as a core with flowers around in the core mode (two pallets per core, the workbook's maximum).

Reading:

* **Flowers only: weight stops the build before space does.** Version 0 reaches 98.2% of the target and stops at the payload. Rerun with no payload limit it loads 101.1% of the target (46,290 kg, 93.1% of the volume) and the aircraft would weigh 53,558 kg; with the sponsor's 53,000 kg it reaches 99.6%. Under the assumed boxes the 767 is close to balanced between weight and volume, which agrees with the estimate in the workbook.
* **Segregated blueberries give up chargeable weight.** A contour takes two pallets (904 kg, 27.6% of its volume) in place of about 1,722 kg of flowers that bill about 2,100 kg. At 10% blueberries seven contours hold the fifteen pallets (the partial pallet is low enough to stand beside a full one) and the main deck falls to 83.1% of the target; at 30% the pallets take all 22 contours and no flowers fly on the main deck. The payload no longer binds in any of these cases.
* **A core with flowers around recovers most of that loss.** With the same pallets as a core, the main deck reaches 95.1% of the target at 10% blueberries, against 83.1% segregated, and 92.0% and 88.9% at 20% and 30%. A contour with two pallets still takes 51 full boxes and 20 half boxes around them. In the three cases the build stops at the payload, and at 30% the payload runs out before any flower reaches the last two contours, which fly with their pallets alone.
* **Under the payload, blueberries cost chargeable weight.** A kilogram of blueberries bills one kilogram; a kilogram of flowers, at 137.4 kg/m³, bills about 1.21. Once the payload binds, every kilogram of blueberries replaces a kilogram of flowers and the aircraft bills less: 95.1% of the target at 10% blueberries against 98.2% with flowers only, and 452 fewer flower FBE. Without the payload limit the core scenarios would load 97.7%, 96.1% and 94.5% of the target and the aircraft would weigh 53,452 to 54,569 kg. Under the assumed boxes and payload, blueberries do not fill spare weight on the 767; they compete for it, as the workbook anticipated.
* **One pallet per core is worse.** Spreading the pallets one per contour loads 89.6% of the target at 10% blueberries and cannot take the 29 or 43 pallets of the other two scenarios in 22 contours.
* **Center of gravity.** After the load is centered, at most two contours per scenario stay outside the 10% tolerance: the one that holds the partial pallet in the segregated mode and the last contour that takes flowers when the payload or the stock stops it midway.
* **Arrival order.** Ten random arrival orders of the flowers only scenario load 71% to 73% of the target (mean 71.8%; 1,858 to 1,905 FBE against 2,571 sorted), with at most two contours outside the center of gravity tolerance. That is below the 81% median of the real flights, so the rule is weaker than what the handlers do and cannot stand for the current build without calibration; the difference between the sorted and the arrival order runs overstates the value of sorting.

**Limits of these results.** They rest on assumed box dimensions that stack without gaps, on a pool that always offers a box that fits, on one density for every flower box and on the team's reading of how the bands are anchored. They show how the rule behaves and which constraint binds; they are not a projection of what the sponsor would gain.

## 10. Assumptions register

The full register is `docs/ASSUMPTIONS.md`: every input the sponsor's data does not provide, the value used, its status (sponsor, reference, secondary, derived or assumption), its source and what would replace it. The research behind the aircraft and ULD values is in `research/767_capacity/` of the capstone folder. The values that shape the results most:

| Parameter | Value | Status | Source | Where to change |
|---|---|---|---|---|
| Aircraft | Boeing 767-300 freighter on every flight; the flights coded 5Y (Atlas) and QT (Avianca) were probably flown by a 747 and an A330 | Sponsor plus reference | Sponsor (11 October 2026); US DOT T-100 | `--aircraft`, `config/aircraft/` |
| Payload, volumetric capacity | 53,000 kg; 57,000 kg volumetric (342 m³) | Sponsor | N. Montoya, 20 October 2026 | `config/aircraft/b767-300f.json` |
| Main deck | 24 positions; side by side contour 243.8 cm high, outboard side tapered as drawn by Avianca Cargo; A1 193 cm, A13 200 cm | Reference | Boeing (2008); Avianca Cargo (n.d.); Amerijet (2024) | `config/ulds.json` |
| Lower deck | 4 pallets (162.6 cm, rectangular) and 7 LD8 rows | Secondary | Wolfová (2026); NTSB docket DCA19MA086 | `config/aircraft/b767-300f.json` |
| Weight limits | Positions 3,429 to 4,627 kg (side by side), rows 4,853 kg and 6,803 kg, zone and cumulative limits | Reference and secondary, lower value | Amerijet (2024); Wolfová (2026) | same |
| Balance | Arms from LEMAC; cargo center of gravity between 7% and 35% MAC, target 27%; lateral limit 23,042 kg·m | Secondary and reference; applying them to cargo alone is an assumption | Wolfová (2026); NTSB docket DCA19MA086; FAA TCDS A1NM | same |
| Box dimensions | 32.4% parsed; the rest proxy shapes calibrated per flight to billed volume | Derived and assumption | Team analysis; regression estimates waiting for the sponsor's measurements | `--impute` |
| Weight per box | Waybill gross spread by volume | Assumption | No line level weight | `data/catalog.py` |
| Rim and height datum | 2.5 cm rim; heights from the top of the base | Assumption | No source | `config/ulds.json` |
| Blueberry carton | 40 x 30 x 10 cm, 2.3 kg | Reference (net weight) and assumption | FreshPlaza (2024) | `config/products.json` |
| Test scenarios | Sponsor contour in bands (13.56 m³), modular flower boxes, built blueberry pallets, payload 52,480 kg | Sponsor values and assumptions, as flagged in the workbook | `sets_prueba_heuristico_v1.xlsx` (team, 7 November 2026) | the workbook; `config/ulds.json` (`PAG_MD767_ELITE`) |
| Support, contour center of gravity | 80% of the base; 10% of length and width | Assumption | Team choice | `PackingRules` |

## 11. HTTP API reference

Start with `python -m uld_planner serve` (or `uvicorn uld_planner.api:app`). OpenAPI documentation is served at `/docs`.

| Method and path | Purpose |
|---|---|
| `GET /health` | Status and version |
| `GET /v1/catalog/ulds` | ULD catalog with usable volume, limits, status and source |
| `GET /v1/catalog/aircraft`, `GET /v1/catalog/aircraft/{code}` | Aircraft layouts, with group limits and balance limits |
| `GET /v1/catalog/blueberry-boxes` | Blueberry carton assumptions |
| `POST /v1/plan` | Build plan (stage one and, with an aircraft, stage two) |
| `POST /v1/assign` | Stage two only, for contours built elsewhere |
| `POST /v1/economics/consolidation` | Chargeable weight with and without consolidating blueberries |

**`POST /v1/plan` request**

| Field | Type | Meaning |
|---|---|---|
| `boxes` | list | `id`, `length`, `width`, `height` (cm), `weight` (kg per box), `quantity` (boxes still to load), `product` (`flower` or `blueberry`), optional `priority`, `fbe`, `value`, `orientation` (`upright`, `fixed`, `all`), `max_load_on_top` |
| `aircraft` | string or null | Aircraft code (for example `b767-300f`); its positions are the contours |
| `uld_codes`, `uld_counts` | list, map | Contours without an aircraft: types to open (`min_ulds`) or a fixed count per type |
| `rules` | object | `mode`, `min_support`, `max_stack_height`, `cg_tolerance_x/y`, `enforce_cg`, `berry_policy`, `berry_reserved_kg`, `berry_share_max`, `segregate`, `berry_core`, `core_margin` |
| `existing_ulds` | list | Contours already built: `uld_id`, `uld_type`, `position`, `closed`, `placements` (box coordinates as returned with `include_placements`) |
| `stage2`, `stage2_method` | bool, string | Run stage two (`mip` or `greedy`) |
| `include_placements`, `include_instructions` | bool | Return every box coordinate and the build steps |

**Response**

* `summary`: contours used, boxes and FBE demanded and loaded, FBE service level, blueberry kilograms, cargo weight and volume, volume utilization of used contours, density, volumetric and chargeable weight, paid air, runtime.
* `ulds`: per contour, the type, position, boxes, FBE, weights, utilization, center of gravity offset, `violations`, contents and `build_instructions` (step, box type, count, position x and y, height from and to, footprint, whether the box is turned).
* `unplaced`, `stage2`, `rules`, `warnings`, `valid`.

Example: `examples/request_example.json`. A replanning call sends the same box list with the quantities still waiting and the contours already built in `existing_ulds`.

## 12. Command line reference

`python -m uld_planner <command> --help` lists every option.

| Command | Output |
|---|---|
| `baseline [--divisor]` | `waybill_baseline.csv`, `flight_baseline.csv`, `box_catalog.csv`, `proxy_shapes.csv`, `calibration_by_waybill.csv`, `ballast_by_berry_density.csv`, `baseline_totals.json` |
| `flights` | Flight instances with volume, density and dimension coverage |
| `plan --flight KEY [--aircraft] [--mode] [--berries N] [--policy] [--png] [--placements]` | `outputs/plans/<flight>.json` and `.html`, optional PNG per contour |
| `scenarios [IDS] [--order size\|arrival] [--seed N] [--seeds K] [--payload KG] [--core N] [--png]` | Runs the test scenarios of the team's workbook (default: every one the heuristic covers: flowers only, segregated, and core without flowers on top): `outputs/scenarios/<id>_<order>.json` and `.html`, `summary_<order>.md` and `.json`, optional PNG per contour |
| `request FILE [--output]` | Runs an API request file offline |
| `serve [--host] [--port]` | HTTP API |

### Deploying the API on Vercel

The repository is ready to deploy as a single Vercel Function running FastAPI (Vercel, n.d.):

| File | Role |
|---|---|
| `app.py` | Entrypoint at the repository root; puts `src/` on the path and exposes `app` from `uld_planner.api` |
| `pyproject.toml` | `[tool.vercel] entrypoint = "app:app"`; core dependencies only, so the function bundle stays small (about 130 MB installed, against a 500 MB limit) |
| `vercel.json` | `maxDuration` 300 seconds for `app.py` (the maximum on the Hobby plan); `excludeFiles` drops tests, docs, outputs and examples from the bundle |
| `.vercelignore` | Keeps `.venv/`, `.cache/`, `outputs/` and `tests/` out of the upload, so no table derived from the sponsor's records leaves the machine through a deployment |
| `.python-version` | Python 3.12 |

Deploy from the `uld_planner` folder with the Vercel CLI (`vercel deploy`), or connect the Git repository and set the project's root directory to `uld_planner`. To call the API from a browser application on another domain, set the environment variable `ULD_PLANNER_CORS_ORIGINS` to that origin (several origins separated by commas). Alternatively, Vercel Services can host this backend next to an existing Next.js frontend in one project, with private calls between them.

Points to keep in mind:

* **Runtime.** The function allows 300 seconds; version 0 builds the contours of a historical flight of 5,380 boxes in about 0.2 seconds.
* **No persistent state.** The API keeps nothing between calls; replanning works by sending back the contours already built (`existing_ulds`).
* **Data.** The sponsor workbooks are not part of the deployment and the API never reads them; it plans whatever box list the request carries.
* **Access.** The API has no authentication. Before exposing it beyond the team, protect the deployment (for example with Vercel's deployment protection) so that nobody else can run plans on it.

Verified on 28 October 2026 in a clean environment with the core dependencies only: the root entrypoint imports without pandas or matplotlib and the CORS header is sent for the configured origin. A real deployment was not made from this session.

## 13. Tests

`python -m pytest` runs 30 tests in about 10 seconds. They cover: contour volume, chamfer, bevel and band checks and the support rule, through the independent validator; orientations; version 0 of the heuristic (the box count of a contour worked by hand, topping up, weight and payload limits, segregated contours with pallets on the floor, the blueberry core with its margins and the flowers around it, a reproducible arrival order, contours received already built, opening contours until everything flies, and three scenarios of the workbook); stage two one to one and compatible assignment, the MIP not worse than the greedy rule, and row, zone and cumulative limits with both methods; the exact MIP within the knapsack bound; the consolidation formula; flight normalization and dimension parsing; the baseline figures of the data report; that packing lines are never deduplicated; calibration of a flight to its billed volume; and the API: catalog, input validation, consolidation, and a plan call with and without an aircraft. Tests that need the sponsor workbooks or the scenario workbook are skipped when the files are absent.

## 14. Limitations and next steps

* **Stage one heuristic.** Version 0 is deliberately simple (Section 5.4): one stack on top of each column, rows that keep the depth of their first box, no steering of the center of gravity beyond centering the load, no flowers on top of blueberry pallets, a core that is always centered instead of placed where the boxes around it fit best, no improvement phase. Next steps, in order: the gap against the exact model on small instances, extreme points (the constructive rule named in Delivery 2), real box dimensions, and the build mode with low blueberry pallets under the flowers.
* **Comparison with the current build.** The arrival order rule loads less than the real flights did (Section 9.3), so it does not yet stand for the handlers' practice; the real fill of the records remains the reference.
* **Aircraft data.** The aircraft file now rests on public sources, but not on the weight and balance manual of the carrier that flies Elite's cargo, and the aircraft type differs by carrier (Section 10). The empty aircraft and fuel are not in the balance model.
* **Box master.** Two thirds of the boxes are imputed. A box master with dimensions, tare and permitted orientations for the 90 aliases (request 2) replaces the proxies without code changes: dimensions go into the box list. The 13 most shipped aliases without dimensions were sent to the sponsor for measurement; their volumes estimated from billing are ready as an interim input.
* **Blueberries.** Cartons, density, quantities and compatibility with flowers are assumptions (request 4). The policies and the consolidation formula are ready to be fed real values.
* **Thermal and crush rules.** Available as parameters (`max_load_on_top`, `max_stack_height`) but not calibrated, since there are no flower data.

## 15. References

Amerijet International Airlines. (2024). *767-300 BDSF cargo loading configurations* [PDF]. https://amerijetprod.wpenginepowered.com/wp-content/uploads/2024/12/B767-300-load-configurations.pdf

Avianca Cargo. (n.d.). *Oversized and overweight cargo* [Brochure]. Retrieved October 29, 2026, from https://www.aviancacargo.com/downloads/oversize_eng.pdf

The Boeing Company. (2003). *Pallets and containers: ULD specifications* (TBC-LL-0033F, LD-2; TBC-LL-0037F, P1P; TBC-LL-0039F, LD-8; TBC-LL-0043F, P6P) [Documents hosted by a third party]. https://files.supersite.aruba.it/media/24307_c1669514383f20232421ab3d35b3166e78e8119c.pdf

The Boeing Company. (2008). *Boeing 767-200SF and 767-300F/-300BCF* [Presentation slides hosted by a third party]. https://files.supersite.aruba.it/media/24307_d595b3b4d2275a7e2e52665375071b6e90ba5552.pdf

Brandt, F., & Nickel, S. (2019). The air cargo load planning problem: A consolidated problem definition and literature review on related problems. *European Journal of Operational Research, 275*(2), 399–410. https://doi.org/10.1016/j.ejor.2018.07.013

Chen, C. S., Lee, S. M., & Shen, Q. S. (1995). An analytical model for the container loading problem. *European Journal of Operational Research, 80*(1), 68–76.

Desai, J., Srivathsan, S., Lai, W. Y., Li, L., & Yu, C. (2023). An optimization-based decision support tool for air cargo loading. *Computers & Industrial Engineering, 175*, Article 108816. https://doi.org/10.1016/j.cie.2022.108816

Federal Aviation Administration. (2024). *Type certificate data sheet A1NM: Boeing 767-200, 767-300, 767-300F, 767-400ER, 767-2C* (Rev. 41). https://drs.faa.gov/browse/excelExternalWindow/DRSDOCID150834703020240822132731.0001

FreshPlaza. (2024). *Packaging configuration limits blueberry container loads from Peru*. https://www.freshplaza.com/asia/article/9880305/packaging-configuration-limits-blueberry-container-loads-from-peru/

National Transportation Safety Board. (2020). *Operational factors, attachment 4: Weight and balance information* (Docket DCA19MA086). https://data.ntsb.gov/Docket/Document/docBLOB?ID=8720539&FileExtension=pdf&FileName=DCA19MA086%20Attachment%204%20-%20Weight%20and%20Balance%20Information%20(FINAL)_Redacted-Rel.pdf

Paquay, C. (2017). *The three-dimensional rectangular multiple bin size bin packing problem with transportation constraints: A case study in the field of air transportation* [Doctoral dissertation, HEC Liège, Université de Liège].

Paquay, C., Schyns, M., & Limbourg, S. (2016). A mixed integer programming formulation for the three-dimensional bin packing problem deriving from an air cargo application. *International Transactions in Operational Research, 23*(1–2), 187–213. https://doi.org/10.1111/itor.12111

U.S. Department of Transportation, Bureau of Transportation Statistics. (2026). *T-100 segment (all carriers)* [Data set; 2025 and January to July 2026]. TranStats. https://www.transtats.bts.gov/

Vercel. (n.d.). *Deploy a FastAPI app on Vercel*. Retrieved October 28, 2026, from https://vercel.com/docs/frameworks/backend/fastapi

VRR. (n.d.). *PAG air cargo pallet: Dimensions and size*. Retrieved October 29, 2026, from https://vrr.aero/products/pag-pallet/

Wolfová, T. (2026). *Návrh optimálního rozmístění nákladu na ložné ploše letounu B767-300F* [Optimization of cargo load distribution on the cargo deck of the Boeing 767-300 Freighter] [Master's thesis, VŠB Technical University of Ostrava]. http://hdl.handle.net/10084/159793

*Note on sources.* The FreshPlaza article year, the page details of Chen et al., and the year of Wolfová's thesis (its repository lists 2025) were not rechecked against the original documents in this session; verify them before citing in the manuscript. Full entries for every airline guide and Boeing document are in `research/767_capacity/` and `docs/ASSUMPTIONS.md`.
