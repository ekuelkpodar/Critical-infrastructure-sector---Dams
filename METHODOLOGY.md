# Methodology

## Principles

1. **Observed, dated, sourced.** Every statistic is an observation published by a named source for a stated period. The Atlas stores it with that period and never relabels it as "current".
2. **No invention.** The platform does not estimate, interpolate, forecast or back-fill missing values. An indicator without verified data is shown as *not available*, with the reason.
3. **Missing is not zero.** A withheld or absent value is stored as NULL with a suppression status and is rendered as a dash, excluded from totals and rankings, and drawn in a separate "no data" colour on maps.
4. **Like with like.** Figures from different programs are never combined into one series, even when they share a name.

## Indicators and their caveats

- **Dams in the National Inventory of Dams (USACE NID).** Read from the inventory's own national and state summary endpoint on the retrieval date (period `2026-12`). The data include:
  - the number of dam systems;
  - that number by primary purpose, owner category, dam type, height class and period completed;
  - federal and non-federal ownership;
  - primary and associated structures;
  - average age.

  Inventory criteria (height, storage and hazard potential) decide which small dams are listed, so a count is a count of *inventoried* dams, not of all dams. **A count says nothing about the safety, condition or risk of any dam or of the dams in a state.** The summaries also carry counts by hazard potential class, emergency action plan status and incidents. These are deliberately not read (see `DISCLOSURE_POLICY.md`). The District of Columbia has no inventoried dams and is shown as having no data.
- **Hydroelectric generation and capacity (EIA).** EIA's keyless state electricity tables (EIA-906/920/923 generation and EIA-860 capacity), "Total Electric Power Industry" rows only, 1990–2025 (the latest year differs between tables).
  - Conventional hydroelectric and pumped storage are kept separate.
  - Pumped-storage net generation is negative because pumping uses more electricity than is later generated; it is stored and shown signed, never as an absolute value.
  - Hydro's share of U.S. or state generation is computed by the Atlas from two EIA figures for the same year and producer type, and is labelled as derived.
- **Hydroelectric power generation employment and wages (BLS QCEW, NAICS 221111).**
  - Annual averages for the nation and each state, for each ownership separately (federal, state and local government, private), 2019–2024.
  - Ownership series are never summed into one total, because undisclosed cells would make a sum misleading.
  - Cells the source does not disclose are stored as suppressed, not zero.
  - The federal series falls sharply in 2024 (from 6,601 to 1,739 employees, and from 89 to 68 establishments) exactly as published by BLS. The source gives no explanation; QCEW industry codes change when establishments are reclassified. The Atlas treats this as a series break, not a measured change in jobs, and says so beside the chart.
- **Establishments, employment, payroll (Census County Business Patterns), 2022 and 2023.** The industries are:
  - 22111 electric power generation;
  - 221111 hydroelectric power generation;
  - 221310 water supply and irrigation systems;
  - 237990 other heavy and civil engineering construction, which includes dam construction among other projects;
  - 541330 engineering services.

  CBP covers **private establishments with paid employees only**, so publicly owned hydropower is missing; QCEW is the better economic picture for hydropower. CBP applies noise infusion and withholds some cells, and the source flags are preserved. The 2023 file uses NAICS 2022 and the 2022 file uses NAICS 2017.
- **No program merging.** NID, EIA, QCEW and CBP figures are never combined into one series. For example, QCEW and CBP establishment counts for NAICS 221111 differ in coverage and are shown separately and labelled.
- **Not available.** The overview lists six indicators the Atlas does not have, with the reason for each:
  - levee systems and miles;
  - dams by hazard potential or condition (excluded by policy);
  - state dam safety program staffing and budgets;
  - FERC-licensed projects;
  - dam incidents and failures per year;
  - reservoir storage capacity.

## Disclosure control

State is the finest geography. Every loaded dataset is already aggregated by its publisher; platform-computed cells built from fewer than three reporting units are suppressed (`ATLAS_MIN_CELL_SIZE`), and cells withheld by the source stay withheld (627 observations in the current snapshots are null with a suppression status). No complementary-suppression analysis is performed beyond this rule, which is a known limitation recorded in the plan.

## Content

Explanatory content (encyclopedia entries, dam and project types, technologies, controls, regulations, incidents, courses) is original summary text written for the Atlas, each record citing registry sources. Incident case studies (for example Teton 1976, Oroville 2017, Edenville and Sanford 2020) report findings from official and independent forensic investigations and separate documented facts from unknowns; they describe what failed and what was learned, never how to cause a failure. Regulatory entries record a legal status and the date it was last verified.

## Knowledge graph

Nodes are published records and categories; edges are derived from the cross-references in the seed content. Each edge stores its source, an evidence statement, a confidence level, a verification status and a review date. Supply-chain and cross-sector edges link **categories of industry**, labelled *documented*, *widely accepted* or *illustrative*; widths in diagrams are uniform because no flow quantities are loaded.

## Simulations

All four models (reservoir flood operations, sedimentation and maintenance, basin service network redundancy, post-flood inspection backlog) are synthetic teaching models on fictional systems with abstract units. Results depend on the stated assumptions, are reproducible from the seed, and are labelled synthetic in the UI and in exports. Monte Carlo outputs show the median with a 5th–95th percentile band. Sensitivity analysis varies defensive levers one at a time; the models do not search for damaging scenarios and cannot be pointed at real facilities.

## Maturity self-assessment

Twelve domains of dam and hydropower OT security, four practices each (48 practices), rated 0–5 (0 = not assessed). A domain score is the mean of its **rated** practices; unrated practices are excluded rather than counted as zero. The overall score is the mean of rated domains. The roadmap lists practices at level 1 ("Now"), level 2 ("Next") and level 3 without confirmed evidence ("Later"). The baseline shown on the radar chart (level 3) is illustrative. This is an educational instrument designed for this platform; it is not a NIST assessment, a certification, or evidence of regulatory compliance.

## Assistant

Requests are screened for unsafe or out-of-scope intent, then answered from the top-ranked passages of published Atlas content. Without an API key the answer is the passages themselves; with one, a model writes a short answer restricted to those passages and must cite them. Citations are registry sources attached to the retrieved records, so they cannot be invented. Retrieved text is treated as data, not instructions.

## Research index

Publications are retrieved from OpenAlex by fixed topic queries and ranked by citation count. This is a bibliographic convenience, not a systematic review: some highly cited results are only loosely related to the U.S. dams sector, and inclusion is not endorsement.
