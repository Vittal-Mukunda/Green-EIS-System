# Research design (DRAFT for owner review, 2026-10-25)

Status: **draft, not approved.** Nothing here is frozen. Numbers marked *placeholder* are design choices,
not findings. Sources are cited by the labels of the reference document
([ref](reference/GreenEIS_Research_and_Design_Reference.docx), `[S#]` = its Source Register).

## 1. Problem and gap

Emission estimates for India's informal manufacturing sector are built top-down (CSTEP 2018 from fuel
supply; CEEW 2018 from survey-based labour inputs) and disagree (110 vs 105 MtCO2e for 2015-16; brick-kiln
coal 26 Mt vs 35-69 Mt) [S1, S2]. Both name the same missing element: validated, firm-level fuel data;
CSTEP asks for "a transparent monitoring system to record fuel consumption by various industries in the
informal sector". A unit that does record its own data will mix metered, estimated and defaulted values.
Existing SME tools either ignore this or rate it without testing the rating against realised error.

**The gap this project addresses:** whether a simple data-class label (measured / estimated / default) on
each input tells a unit's manager how far to believe its footprint and its hotspot ranking, and where
improving the data is worth the effort. The label and its numbers (ref §6.5) are currently *placeholders*
(scores 1.0 / 0.6 / 0.3; ranges ±5% / ±25% / ±50%); no one has shown they are right.

## 2. Research question

> **RQ.** For small Indian manufacturing units, how well do data-class labels (measured / estimated /
> default) predict the error of a unit's calculated emissions and the stability of its hotspot ranking, and
> does using them to decide which data to improve first outperform ignoring them?

**Scope of the evidence (added 2026-11-09, see §10).** The problem is motivated by the informal sector, but the
question as worded is about small manufacturing units, and the only unit-level data obtained are ASI returns of
small *registered* factories. The study therefore answers the question for small registered factories and for
the quantities they report under three fixed fuel lines; it does not test informal units.

Sub-questions: (a) how large are the realised errors of "estimated" and "default" inputs against measured
values; (b) are the placeholder ranges calibrated; (c) does the trust index track realised error; (d) when
is the top hotspot robust; (e) which improvement rule reduces error fastest.

## 3. Design in one paragraph

Take real units for which an energy audit gives **measured** annual fuel, electricity and cost data. The
audit values are the reference ("measured baseline"). For each unit, re-derive each input the way a small
unit without that measurement realistically would: **Estimated** = a proxy computed from other quantities the
audit also reports (spend ÷ typical price; rated power × hours × load factor; stock opening/closing);
**Default** = cluster-typical value scaled by unit size or production (leave-the-unit-out). The gap between
the re-derived value and the measured value is the **realised error**. Run the GreenEIS engine on measured
and on degraded inputs, under several *data-quality profiles* (e.g. "bills only", "minimal"), and compare
totals, trust index, and hotspot rankings. This is a **simulation of data-quality conditions on real
measurements**, not an observation of how owners actually behave.

## 4. Hypotheses (each with its measure and what would falsify it)

Unit of analysis is the **unit** (cases from one unit are not independent): use cluster bootstrap by unit,
report confidence intervals, Holm correction over H1-H5. Thresholds are placeholders to confirm.

| # | Hypothesis | Measure and test | Falsified if |
|---|---|---|---|
| H1 | Default inputs have larger realised error than Estimated inputs | per unit×activity \|ε\| = \|x̃ − x\|/x; paired Wilcoxon, D vs E | median difference ≤ 0 or its 95% CI includes 0 |
| H2 | The placeholder ranges are miscalibrated | q90 of \|ε\| per class vs placeholder u; coverage of the nominal-90% total interval T̃(1±U) over the true total | q90 within [u/1.5, 1.5u] for both classes **and** coverage within [80%, 95%] |
| H3 | The trust index tracks realised total error | Spearman ρ between index T and \|ε_total\|, expected negative, **pooled across profiles and within the random_mix profile** (revised 2026-10-25, see §10) | either correlation is not negative in the bootstrap replicate |
| H4 | The top hotspot is usually robust, but less so when the lead is thin or its data are weak | P(top-1 degraded = top-1 measured) with CI; logistic model on lead gap (share #1 − #2) and class of #1 | lower CI bound on P under the "bills only" profile < 80%, or no association with lead gap |
| H5 | Upgrading the **largest hotspot's** input first cuts total error more than upgrading the lowest-trust item or a random item | paired reduction in \|ε_total\| after one upgrade, per rule | largest-first is not better than both alternatives (CI of paired difference includes 0) |

H1-H3 test the trust score itself; H4-H5 test the hotspot and prioritisation logic that the reference
document asserts without evidence (ref §6.5, §6.6, §8.2).
A secondary, descriptive comparison: does T beat a naive predictor "share of emissions from Default
inputs"? Reported, not tested.

## 5. Procedure and data

1. **Data gate (Phase 1a, before the study is committed to):** inventory unit-level audits we can
   legitimately obtain (SAMEEKSHA cluster manuals and annexures; archived or re-hosted BEE audits; any unit
   the owner can reach). **Go** if ≥ 20 units from ≥ 2 clusters have usable measured fuel and electricity
   quantities plus at least one proxy variable (cost, hours, production, rated load). *Placeholder
   threshold.* Each source's terms of use are recorded.
2. Engine reproduces published arithmetic first (Phase 1c): ref §7 worked example and CSTEP table rows.
3. Build proxies and defaults from documented rules fixed **before** looking at the errors; log them.
4. Run the simulation; compute outcomes; apply the pre-specified analysis; report all five hypotheses,
   including the ones that fail.

**Fallback if the gate fails (Tier B).** Generate units from published cluster typical-unit tables
(micro/small/medium), with stated error models for Estimated and Default. H1-H3 then become circular
(the answer is the assumption) and are **dropped**; only H4-H5 are reported, as "conditional on the assumed
error model". The contribution then shrinks to a design plus a sensitivity study, and the paper must say
so. The owner decides whether to proceed on Tier B.

## 6. Validation of the engine (not hypotheses)

- Reproduces ref §7 (hand calculation, test_engine.py and test_analysis_modules.py): 38.97 tCO2e (13.086 +
  18.91155 + 5.47239 + 1.49625), trust index 0.7228, uncertainty ±12.886%, scenarios 0.82 / 1.89 / 2.62 /
  5.33 tCO2e. Done.
- Recomputes all 56 cells of CSTEP Table 8 from Table 7 and the report's own factors (validation.py,
  test_validation.py). A cell matches when within 1% or one unit of the last printed decimal. **43 match;
  13 are flagged, not corrected:** furnace oil 2012-13 to 2015-16 (published about 9-16% of the recomputed
  value, ratio 0.09-0.16), **naphtha in all eight years** (ratio 0.87-2.64, not mentioned in the reference
  document, which tested only furnace oil and diesel) and LPG 2015-16 (published 0.22, recomputed 0.18).
  Diesel (HSDO), LDO, kerosene and LSHS reproduce in every year. Causes unverified (V-22); the authors have not
  been contacted.
- Unit labelling: factors are stored in kg/TJ with units explicit (CSTEP prints "kt/TJ").

## 7. Threats to validity (state in the paper)

- Audited units joined an efficiency programme; they are not representative of the informal sector.
- "Measured" audit values are the reference but carry their own error and some auditor estimates.
- Our proxies and defaults simulate owners; real owners may err differently (more, or less).
- Small N and few clusters: pilot-scale, results do not generalise beyond this sample.
- Annual audit data cannot test the system's monthly entry; the monthly workflow is a design feature,
  not a tested one (optional: a 3-5 person usability check, reported separately).
- Placeholder scores and thresholds are tuned by nobody on this data; changing them after seeing results
  is not allowed (sensitivity analysis only).

## 8. Out of scope

Process emissions, Scope 3, LCA, real-time sensors, certification, bill/invoice OCR (ref §5.4, §8.3).

## 9. Open decisions for the owner

1. Is "gap paper" CSTEP (2018), as assumed, or another paper?
2. Accept Tier B as a fallback, or stop and re-plan if the data gate fails?
3. Are H1-H5 the right five, or is that too many for the time available? (Cheapest cut: drop H5.)
4. Interpretation of the placeholder ±u as a nominal 90% interval (needed for H2). Alternative: 1 SD.
5. Greenhouse-warming potentials: AR5 (28 / 265) to match CSTEP, or AR6? Draft uses AR5, parameterised.

## 10. Change log (before any real data)

- **2026-10-25, H3 made two-part.** The first draft tested only the pooled correlation between the trust
  index and total error. On synthetic data that correlation was -0.85, but most of it comes from profiles
  differing in class mix *by construction* (the "minimal" profile always has T = 0.3), so it would look
  strong whatever the index is worth. H3 now also requires a negative correlation **within** `random_mix`,
  where the class mix varies unit by unit. Decided before any real data exist; the thresholds were not tuned
  on results.
- **2026-10-25, validation finding broadened.** The reference document reported only the furnace-oil
  anomaly; the full recomputation also flags naphtha (all years) and LPG 2015-16 (§6).
- **2026-10-25, implementation notes that matter for interpretation.** Bootstrap clusters are state-year
  groups (prices are shared within them). With fewer than 10 clusters the analysis refuses to give a verdict.
  The nominal interval is read as a 90% interval for H2 (decision 4 in §9 is still open).
- **2026-10-25, before the first run on real data (ASI 2023-24).** Written before any outcome was computed.
  The ASI unit-level file was downloaded and described (counts only, no errors or hypothesis tests).
  Decisions fixed for the case table (details in `src/greeneis/study/asi.py`): open factories only; at most
  50 persons in total (placeholder from §9); sector = 2-digit NIC division of the return code; price group
  and bootstrap cluster = state (the file holds one year); scale for the Default proxy = persons (not cost of
  production, which contains the fuel bill being predicted); survey multiplier ignored; only the three fixed
  lines with a quantity (electricity, coal, gas); "gas consumed" read as LPG. **The main run uses exactly
  these.** Two sensitivity runs are declared now and no others: (1) gas as natural gas; (2) at most 100
  persons. Whatever the runs show is reported, including failures. Known limits: the reference quantity is
  reported, not metered; liquid fuels are not usable (the schedule gives no unit), so a factory has at most
  three items and H4 and H5 cover only factories with electricity plus coal or gas.
- **2026-10-26 10:10 IST, sector decision and one declared exploratory cut (written before the cut was run).**
  (1) For **new unit-level collection** the primary sector is textile wet processing (NIC 13), with brick
  kilns only as the motivating case (reasons and criteria in `docs/DATA_TO_COLLECT.md`). This does not
  change the ASI main run, which used all sectors and stays the confirmatory result. (2) One exploratory
  cut of the ASI 2023-24 data is declared: the same run restricted to **NIC 13 factories at the analysis
  stage only**. Case table, proxies (price medians and sector intensities, fitted on all sectors), seed
  20261025, 1000 bootstrap draws, 50-person limit, gas as LPG, profiles, thresholds and Holm correction are
  identical to the main run. It is reported as exploratory whatever it shows, including "insufficient data"
  (fewer than 10 clusters) and verdicts resting on few rows. No other sector cut is declared. The result may
  not be used to change any threshold, proxy rule or profile.
- **2026-11-09, second round of ASI (2024-25) as a held-out year; written before any outcome was computed.**
  The owner supplied the public ASI 2024-25 unit-level files (CSV, same Blocks A-J as 2023-24; 71,134
  factories, 59,205 open, 36 states). Only counts were looked at: electricity (kWh), coal (tonnes) and gas
  (kg) carry quantity and value as before; petrol/diesel/oil and other fuel still carry none; own-generated
  electricity now carries a quantity (kWh) but never a value, so it stays unusable. Two runs are fixed now.
  **R1, replication:** exactly the settings of the 2023-24 main run (open factories, at most 50 persons,
  gas as LPG, state as price group and bootstrap cluster, persons as Default scale, seed 20261025, 1000
  draws, same profiles, thresholds and Holm correction). Proxies are fitted inside 2024-25 only. The two
  declared sensitivity runs (gas as natural gas; at most 100 persons) are repeated and no others.
  **R2, calibration transfer:** for each fuel (electricity, coal, LPG) and proxy class (Estimated, Default)
  take the ratio r = reference quantity / proxy quantity per item record. From the 2023-24 main-run case
  table take the 5th and 95th percentiles of r, giving a nominal 90% interval [r05, r95] x proxy. Apply it
  unchanged to the 2024-25 records and report the share whose reference falls inside (coverage), next to the
  coverage of the placeholder interval proxy x (1 +/- u) with u = 25% (Estimated) and 50% (Default). A cell
  with at least 100 records in 2024-25 counts as **transferred** if coverage is within [85%, 95%]; fewer
  records: reported as insufficient. This is a test of whether per-fuel ranges fitted in one year hold in
  the next, not a change to the system's placeholder values; the dashboard's values change only through a
  later logged entry. Both runs are reported whatever they show, including failures. Known limits: both
  years are the same survey and the same proxy rules, and the reference is reported, not metered.
- **2026-11-09 (later), third round: ASI 2022-23 as a second held-out year; written before any 2022-23 outcome
  was computed.** The owner supplied the public ASI 2022-23 per-block CSV files (68,462 factories, 56,230 open,
  35 states). Only counts were looked at before this entry (24,350 small factories, 23,979 with at least one
  item, 2,438 with two or more; electricity, coal and gas lines usable exactly as in the other rounds). One
  layout difference was found and handled from the schedule, not from any result: 2022-23 Block E has no
  transgender row, so total employees is serial 9 (not 10); serial 9 equals serials 5 + 6 + 7 + 8 for the
  factories inspected. Two runs are fixed now, both with every setting and criterion of the 2026-11-09 entry
  above. **R1 (2022-23):** replication of H1-H5 at the 2023-24 settings, plus the same two declared sensitivity
  runs. **R2 (2022-23):** the per-fuel ranges fitted on 2023-24 are applied unchanged to 2022-23 (backwards in
  time), same cell rule (at least 100 records, coverage within [85%, 95%]). Descriptive only, no test: each
  test year's own 5th and 95th percentile of r are listed beside the fitted ones. Nothing else is declared.
- **2026-11-09 (after the three rounds were run), reframing of scope; no hypothesis, threshold, proxy rule,
  profile or range was changed.** The paper will state its population as **small registered factories** (ASI,
  up to 50 persons), used as a stand-in for informal units, and will not say any result holds for the informal
  sector. Reason: the motivating gap is informal manufacturing, the data are registered factories (smallest about
  10 workers), survey weights were ignored, and the reference is reported rather than metered. The research
  question's wording ("small Indian manufacturing units") is kept, with the scope sentence added in §2. The
  planned paper is outlined in `docs/PAPER_DRAFT.md`, with its analyses still to be declared there before they
  are run (cluster-bootstrap intervals, trust-value sensitivity, a better Default proxy, data-editing check).
- **2026-11-09 (after the three rounds were run), four supporting analyses declared before any of them was run.**
  All use the same three rounds, population (open, at most 50 persons), gas as LPG, seed 20261025 and the proxies
  of the main run; none changes a hypothesis, threshold or the system's placeholder values. Layout facts used,
  found from the schedule and by arithmetic on the files, not from any result: Block C holds fixed assets, and
  the grand total of net closing value (column 13) is serial 10 in 2022-23 and 2023-24 and serial 13 in 2024-25
  (it equals land + subtotal + capital work in progress for every factory in all three rounds); Block J lists
  products, and total output is the sum of column 13 (ex-factory value) over product rows, the row with item code
  9995000 being the printed total.
  **A1, cluster-bootstrap intervals for the calibration test.** For each fuel-by-class cell and each test round,
  1,000 draws: resample states with replacement in the fitting round (2023-24) and refit [r05, r95], resample
  states with replacement in the test round and compute the coverage of the refitted interval. Report the
  2.5th and 97.5th percentiles of coverage and the share of draws inside 85-95%. The verdict (point coverage in
  [85%, 95%], at least 100 records) is unchanged; the interval is reported beside it.
  **A2, sensitivity to the placeholder trust values and ranges** (H2 to H5, point estimates, all three rounds, 50
  bootstrap draws since only point estimates are read). Score sets for measured / estimated / default: base
  1.0 / 0.6 / 0.3, compressed 1.0 / 0.8 / 0.5, stretched 1.0 / 0.4 / 0.1. Range sets: the placeholder ranges
  (5 / 25 / 50%) times k for k = 0.5, 1, 2, 3, 5. H4 and H5 depend on the scores only through their order, so
  they are expected not to change; the run checks that. H2's pooled coverage is reported against k.
  **A3, diagnostics on ASI scrutiny (descriptive, no test).** For each round and each of the three fuel lines in
  the main population: (a) share of records whose rate (value / quantity) lies outside 0.5 to 2 times the state
  median ("extreme"), and outside 0.25 to 4; (b) share of records whose rate, rounded to 0.01, equals the state's
  modal rate, as a median over states and the largest state share; (c) share of quantities that are exact
  multiples of 100 (kWh, kg) or of 1 tonne for coal; (d) share where the printed rate differs from value /
  quantity by more than 1%; (e) coverage of the 2023-24 per-fuel ranges separately for extreme and other records,
  and a stress coverage if editing had removed a further share q = 2, 5 or 10% of records with the extreme
  records' coverage: [(1 - p) c_n + (p + q) c_e] / (1 + q), p the extreme share, c_n and c_e the coverages of
  the other and extreme records. Flags fixed in advance: a median state modal-rate share above 10%, or any state
  above 25%, is read as a sign of imputed rates.
  **A4, alternative Default proxies.** The Default proxy's scale is changed from persons to (i) total output
  value (Block J, Rs) and (ii) total net fixed assets at closing (Block C, Rs); both are independent of the
  fuel bill being predicted. Comparisons use the common set of main-population factories with persons, output and
  assets all positive. Selection rule, applied on 2023-24 only: the winner is the scale with the lowest mean over
  the three fuels of the median absolute Default error; it replaces persons only if that mean is at least 10%
  below persons' (ratio at most 0.9), otherwise persons stays. If a scale wins: H1 and H2 are rerun with it for
  all three rounds (common set, main settings, 1,000 draws), and its per-fuel Default ranges are fitted on
  2023-24 and tested on the other two rounds under the same cell rule. If persons stays, the three scales'
  per-fuel errors are reported and nothing else is run. Per-fuel median and 90th-percentile Default errors of all
  three scales in all three rounds are reported either way (descriptive).
- **2026-11-09 (later), one more exploratory report declared before it was run (analysis B1).** For each round, at the
  main settings and with the existing proxies and profiles: among factories with two or more inputs, within
  `random_mix`, Spearman's rho of the trust index with the absolute total error and of the share of emissions from
  Default inputs with the absolute total error, each with a state-level cluster-bootstrap 95% interval (1,000
  draws); and, for H4, the number of factories with a thin lead (under 10 percentage points) under `bills_only`
  and how often the top source is kept among them and among the others. Exploratory; no verdict changes.
- **2026-11-28, new study S: emission intensity by factory size (owner's decision; declared before any figure
  for factories above 50 persons was computed).** The owner redirected the paper from calibrating the trust
  labels to comparing small and large registered factories and arguing for an emissions information system.
  Everything below was fixed before the run; code `study/size_intensity.py`, result
  `outputs/size_intensity.json`.
  *Population, per round (2022-23, 2023-24, 2024-25):* open factories with persons recorded and above 0, a
  usable 2-digit NIC division (not 99), output value above 0 (Block J product rows summed, as in A4) and at least
  one tracked input (purchased electricity, coal or gas with quantity and value above 0 and a convertible unit;
  gas read as LPG, as in the main study). No upper size limit. Survey multipliers ignored in the main run.
  *Emissions:* tracked inputs only, through the engine and factor library (grid factor 0.727 tCO2/MWh for every
  round). Fuels without a quantity (petrol, diesel and oil; other fuel; own-generated electricity) cannot be
  converted and are left out; their share of fuel spend is reported by size class (see C1).
  *Intensity:* tCO2e per Rs crore of output value. *Size classes by total persons:* small at most 50, medium 51
  to 249, large 250 or more. *Bands (descriptive gradient):* 1-50, 51-100, 101-249, 250-999, 1,000 or more.
  *H-S1 (tested):* within the same industry, small factories emit more per rupee of output than large ones.
  Measure: OLS of ln(intensity) on size-class dummies with NIC-division fixed effects, per round; the ratio
  exp(b_small - b_large). 95% interval from a cluster bootstrap over states (1,000 draws, seed 20261128). The
  hypothesis is supported in a round if the interval lies above 1, contradicted if it lies below 1, and
  unresolved otherwise. The same for medium against large is reported, untested.
  *Descriptive:* per class and band, factories, median and quartiles of intensity, pooled intensity (sum of
  emissions over sum of output), share of total output and of tracked emissions; tracked energy spend as a share
  of output.
  *C1, coverage by size:* per class, the share of fuel and electricity spend (tracked plus the three lines
  without quantity) that falls on lines without quantity.
  *B1, benchmark headroom (descriptive; the information-system argument):* within each NIC division and round
  with at least 10 factories, the benchmark is the median intensity. A factory's excess is its emissions minus
  benchmark x its output, floored at 0. Report per class the share of factories above the benchmark and the excess
  as a share of the class's tracked emissions; the same with the 25th percentile as the benchmark.
  *Sensitivities (ratio of H-S1 only, same bootstrap):* E1 electricity emissions only (factories with
  electricity); E2 factories whose untracked share of fuel spend is below 10%; E3 trimming the 1% tails of ln
  intensity per round; E4 multiplier-weighted least squares. No verdict changes with them; they are reported.
  *Not claimed:* that size causes the difference (prices, product mix within a division and untracked fuels can
  all differ by size), or that any factory used an information system.
