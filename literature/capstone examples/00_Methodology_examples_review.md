# Review of GCLOG capstone examples: what their methodology sections do

*10 October 2026. Seven final manuscripts downloaded by Mariano. All are final deliverables (Sections 1 to 6), not second deliveries, so their methods sections describe work already done; ours describes work planned. Observations below come from reading each Section 3 and the validation and sensitivity parts of Sections 4 and 5.*

## 1. The seven manuscripts

| File | Topic | Method type | Advisors | Methods section |
|---|---|---|---|---|
| Monsalve et al. 2023 | Inventory of a car rental fleet, Colombia | MILP, multi period, Gurobi and Python | Gutiérrez Franco, Mejía Argueta | "3. Methods and procedures", 5 subsections, one paragraph each, about one page plus a flow figure |
| Ghiglione et al. 2022 | Warehouse picking, zoned storage | Quasi experiment, coarsened exact matching, t tests | Escamilla, Laporte, Mejía Argueta | "3. Methods and procedures", six step list with figure, then 3.1 to 3.4, long |
| Pérez and Goitia 2022 | Circular practices through social media | Bass diffusion simulation, AnyLogic | Ponce, Gutiérrez | "3. Methods and procedures", four step framework figure, 3.1 to 3.4, about two pages |
| Pina Pardo et al. 2021 | Two echelon last mile network | Deterministic and two stage stochastic MILP, sample average approximation | Winkenbach, Janjevic | "3. Problem description and mathematical formulations", full model with parameters and variables in tables |
| Rodrigues et al. 2023 | Altitude aware routing | TSP variant as MIP, Gurobi and Python | Winkenbach, Janjevic | "3. Methods and procedures", research design framed with Bertrand and Fransoo (2002), then the model |
| Sethuramanujam and Fernández 2022 | Banana losses, Antioquia | Interviews, flow mapping, Monte Carlo simulation in Python | Mejía Argueta, Antonini, Larco | "3. Methodology", 3.1 study design, 3.2 data collection, 3.3 data analysis and output |
| Ruiz et al. 2021 | Road freight cross country comparison | Semi structured interviews, coding, radar charts | Correll | "3. Methods and procedures", method by method |

## 2. Patterns common to all or most

1. **Heading.** Five of seven call the section "Methods and procedures"; the programme template seems to use that name. Section 4 is "Numerical setting" or "Case study", Section 5 "Results and discussion", Section 6 "Conclusions and future research". Our heading "Proposed Methodology" should become "Methods and procedures" and the later sections should be planned with those names.
2. **A flow figure opens the section.** Monsalve ("Capstone research methodology"), Pérez ("Methodologic framework") and Ghiglione ("Six step methodology") all open with a figure showing the steps as boxes, with "Source: team's elaboration" under it. Ours has no figure. Add one with the five steps.
3. **Steps are enumerated first, then one subsection per step.** The lead paragraph names the steps, each step gets a numbered subsection (3.1, 3.2, ...), and the subsection title names the step, not a topic. Ours already does this.
4. **Length.** Except Ghiglione, the methods sections run one to two pages. Monsalve is the shortest, one paragraph per step. The advisors' two page target is consistent with the examples; our current draft at about 2,300 words is longer than every example except Ghiglione.
5. **Little citation inside methods.** Citations appear to justify a method choice (Rodrigues cites Bertrand and Fransoo for the research design, Ruiz cites sources for interviews and coding, Pina Pardo cites the SAA literature), not to restate the literature review. Ours cites more than the examples; that is defensible because the advisors asked for justification, but each citation should justify a choice, not repeat Section 2.
6. **Plain voice.** "The team", "the authors", "we". Short sentences. Bullet lists are used freely for data items and interview questions (Monsalve lists the ten questions asked in interviews and the eight data items requested).

## 3. Monsalve et al. (2023) is the closest template

Same two advisors as ours, an optimisation model, and a company sponsor. Its five steps are:

1. As is situation and background: twenty interviews with the company; the list of questions asked; a paragraph on how the company plans today.
2. Literature review to understand the practical approaches: one paragraph saying which approach fits best (an optimisation model) and which alternative was considered (heuristics), and which assumptions are borrowed from the literature.
3. Data collection and data processing: a bullet list of the data requested from the company.
4. Analytical model: the model type (MILP, multi period, maximise gross margin), the decisions it takes, its outputs, and the fact that it is built to be flexible to changes in the inputs.
5. Sensitivity analysis: which variables will be relaxed and why (budget, renting period, exchange rate, consumer price index).

This maps almost one to one onto our five steps (process mapping, data analysis, formulation and case for optimisation, decision support model and heuristic, validation and sensitivity). Our structure is in line with what these advisors have accepted before. Monsalve also writes the methods in the future and conditional ("a sensitivity analysis must be added", "this study will tackle"), which is the register our second delivery needs.

## 4. Validation and sensitivity as the examples do them

- **Rodrigues**: two sets of experiments. First a toy instance with mock data (six customers) to check that the solver behaves as expected and to measure runtime as the instance grows. Then real world data, split into training and evaluation sets. This is the cleanest pattern for us: small synthetic instances to check the heuristic and measure the gap to the exact model, then the historical waybills split for calibration and testing.
- **Pina Pardo**: validates the stochastic model by solving the deterministic MILP many times under simulated scenarios and comparing. The idea of validating one model against a simpler one is the same as our gap measurement against the exact formulation on small instances.
- **Ghiglione**: placebo test and a test at a second level of aggregation, to show that the effect is not an artefact. Not directly applicable, but the principle of a second, independent check is.
- **Monsalve**: sensitivity as named scenarios (limited budget, renting period of four and eight quarters, depreciation rate, pessimistic exchange rate) reported as one bar chart of the objective per scenario. Our three families of sensitivity are more detailed than any example; the examples suggest reporting them as a short list of named scenarios and one chart.
- **Software**: Gurobi with Python in Monsalve, Pina Pardo and Rodrigues; AnyLogic in Pérez; Python scripts in Sethuramanujam. Naming the language and the solver is standard.

## 5. Suggested changes to our Section 3

1. Rename to "3. Methods and procedures". Keep the five numbered subsections.
2. Add Figure 1, the five steps as boxes with arrows, caption "Capstone research methodology", source "team's elaboration".
3. Cut the prose toward the two page target. Candidates: the list of data findings in Step 2 (already in Section 1), the second half of the "why optimisation" argument in Step 3, and the Crainic citation in Step 4.
4. In Step 1, add the count of meetings held with the sponsor and the list of questions asked, in the style of Monsalve **[Team: number and dates of sponsor meetings, and who attended]**.
5. In Step 2, consider turning the data requests into a bullet list, as Monsalve does; the advisors asked for paragraphs, so keep it short or put the list in a table.
6. In Step 4, add a small table with three columns, inputs, model, outputs, so the decision support tool is understood at a glance without a formulation.
7. In Step 5, add the toy instance stage before the historical backtest, following Rodrigues: synthetic instances of 10 to 100 boxes, where the exact model still solves, to check the heuristic and measure its gap.
8. Name the software: Python, and the solver for the exact benchmark once the team chooses it (the examples use Gurobi, which has an academic licence) **[Team: decide]**.
9. Optional: open the section with one sentence framing the research design, as Rodrigues does with Bertrand and Fransoo (2002) on quantitative model based research in operations management. The paper is not in the folder and must be downloaded and read before it is cited.

## 6. Formatting observed in the final manuscripts

Title, authors with numbered affiliations, "Advised by" line with the advisors' affiliations, abstract, then numbered sections. The header "GCLOG Capstone Project manuscript" appears on every page. Our second delivery has the affiliations flagged as pending; the examples show the exact format to copy. None of the examples uses hyphens heavily in prose beyond compound terms, so our no hyphen convention will not read as unusual.
