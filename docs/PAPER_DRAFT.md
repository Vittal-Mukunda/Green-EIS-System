# Paper draft: what we will write (DRAFT 1, 2026-11-09)

How to read this file. Everything between the horizontal rules in sections 1 to 9 is proposed paper text, written
only from results already in `outputs/` and `docs/`. Text in **[brackets]** is an open item: an analysis not yet
run, a source not yet read, or a decision for the owner. Nothing here is a certified or audited emission figure,
and no result is claimed for informal units. Section 10 is the to-do list before submission; section 11 is the
reference list with how far each source has been checked.

**Positioning in one line.** An empirical calibration study of data-quality labels for fuel and electricity inputs,
tested on three years of Indian small-registered-factory returns, with the GreenEIS tool as the way the finding is
used. Informal units are the motivation and the open question, not a result.

---

## Title (pick one)

1. *How wrong are guessed fuel and electricity inputs? Per-fuel error ranges for data-quality labels in small
   Indian factories*
2. *Calibrating "measured, estimated, default" labels for energy inputs: evidence from three rounds of the Annual
   Survey of Industries*

## Abstract (about 210 words)

Emission estimates for India's small manufacturers rest on thin firm-level fuel data. A simple remedy is to label
each input measured, estimated or default and attach an uncertainty range to the label, but the ranges in common
use are assumptions. We test them on three rounds of the Annual Survey of Industries (2022-23 to 2024-25), using
about 24,000 registered factories of at most 50 persons per round as a stand-in for small units. For each
factory's reported electricity, coal and gas quantity we rebuild the number as a unit without that record would:
spend divided by a local price (estimated) or a sector average scaled by headcount (default). The estimated guess
is off by a median 6% for electricity and 17-19% for coal and LPG; the default guess by 74-75%, whichever of
headcount, output or fixed assets scales it. Assumed ranges of 25% and 50% cover a factory's true footprint in
78% of cases against a nominal 90%. Per-fuel 90% ranges fitted on one year had point coverage of 88-91% in the
other two in all twelve fuel-by-class cells, though state-level bootstrap intervals straddle the lower edge of an
85-95% band for estimated coal and LPG. The largest source stayed largest in 96-97% of factories with two or more
fuels when only bills were available. Electricity rates in the survey are unusually uniform, so electricity
errors may be understated. Results describe reported quantities in registered factories; informal units, metered
data and liquid fuels remain untested.

**Keywords:** carbon accounting; data quality; uncertainty; small and medium manufacturers; India; Annual Survey of
Industries.

---

## 1. Introduction

India's emissions from small and informal manufacturing are known only roughly. Two national studies built from
different inputs, one from fuel supply (CSTEP, 2018) and one from survey-based labour inputs (CEEW, 2018), put the
sector at about 110 and 105 million tonnes of CO2e for 2015-16, yet they disagree sharply on single fuels: for
brick-kiln coal, CEEW's own comparison lists estimates from about 26 to 69 million tonnes [the 35 to 69 end is
CEEW quoting Greentech, CPCB and MNRE; read those originals first, V-38]. Both studies point to
the same missing element, namely validated, firm-level fuel data, and CSTEP asks for a monitoring system that
records fuel consumption in the informal sector. A recent CSTEP study of 66 MSME units audited their energy use
with measuring instruments, but the unit reports went to the owners to protect confidentiality, and its own tables
of challenges list weak monitoring of fuel and energy use among the barriers [check wording against pp. 47 and
others before quoting].

A unit that starts recording its own data will not have meters for everything. Some inputs will be measured, some
worked out from other numbers (for instance a fuel bill divided by a price), and some filled in with a typical
value. A natural design is therefore to label every input accordingly and to carry a larger uncertainty for the
weaker labels. Data-quality indicators of this kind have a long history in life-cycle assessment (Weidema and
Wesnaes, 1996), and the uncertainty factors attached to their scores have themselves been derived from data for
a life-cycle database (Ciroth et al., 2016). What we could not find is a test, for the fuel and electricity
inputs of small manufacturers in India, of how far such labels predict realised error (the search is described
in 2.4). The ranges in our own prototype tool (plus or minus 5%, 25% and 50%) were design choices, and the
purpose of this paper is to check them.

**Research question.** For small Indian manufacturing units, how well do data-class labels (measured, estimated,
default) predict the error of a unit's calculated emissions and the stability of its hotspot ranking, and what
ranges should the labels carry?

**Scope.** Unit-level fuel data for informal units are not available to us. We therefore use the Annual Survey of
Industries (ASI), which covers registered factories, restricted to factories with at most 50 persons, and we say so
throughout. We treat these factories as a stand-in for the formal edge of the small-unit population and make no
claim about informal units.

**Contributions.**
1. Per-fuel empirical ranges for two cheap ways of filling a missing input (spend over a local price; a sector
   average scaled by headcount), for electricity, coal and LPG, with the error distributions behind them. The
   idea of calibrating quality-based uncertainty against data is not new (Ciroth et al., 2016); the contribution
   is its application to the activity data of small Indian factories, fuel by fuel.
2. Evidence that class-level placeholder ranges are miscalibrated and that calibration must be per fuel, with a
   check that ranges fitted in one survey year hold in the two adjacent years.
3. A pre-specified, replicated design: hypotheses, thresholds and proxy rules were logged before each run, the
   analysis was repeated on two further years without change, and code and aggregate results are available.

## 2. Background and related work

### 2.1 Why firm-level fuel data matter
Two studies estimate emissions from India's informal manufacturing from the top down and reach similar totals by
different routes. CSTEP (2018) builds its estimate from fossil-fuel supply and puts the informal sector at about 110
million tonnes of CO2e for 2015-16; CEEW (2018) uses survey-based labour inputs and arrives at about 105 million
tonnes for the same year. Underneath the similar totals the fuel-level estimates disagree: CEEW's own comparison
gives estimates of brick-kiln coal use from about 26 to about 69 million tonnes, the upper end quoted from other
studies [V-38]. The same two papers also show where the fuel goes: CEEW attributes the largest shares of informal
coal in 2005-06 to non-metallic minerals (mostly bricks), textile finishing and dyeing, and food processing, and
reports that by 2015-16 dyeing units it interviewed had moved from coal toward petroleum coke. Both papers
identify the same remedy, validated firm-level fuel data, and CSTEP asks for a system that records the fuel used
by informal-sector industries; this data gap is the starting point of the present paper.

### 2.2 Audits of small units
Detailed audits exist for small samples. CSTEP (2024) audited 66 MSME units in seven clusters, including 12 in
Ludhiana and 10 in Tiruppur for textiles, using BEE-certified energy auditors and measuring instruments. The unit
reports were given to the owners to keep them confidential, so what is public is cluster-level scenarios and one
representative unit per cluster. These are modelled scenarios, not observed before-and-after savings. The
report's own tables of challenges list weak monitoring of fuel and energy use among the barriers faced by units,
for example in its textile section. **[Report text read on 2026-11-09, its figures not; check the wording of
Table 13 against the page before quoting.]**

### 2.3 Data-quality labels and uncertainty
Scoring the quality of input data and converting the scores to uncertainty is established practice. Weidema and
Wesnaes (1996) proposed data-quality indicators for life-cycle inventories, the origin of the pedigree matrix.
Ciroth et al. (2016) derived empirically based uncertainty factors for the pedigree matrix scores used in the
ecoinvent database, and Muller et al. (2014) applied the pedigree approach to the probability distributions
foreseen in ecoinvent v3 **[both read at metadata level only; their methods, data and results must be read before
the paper says how ours differs]**. Kuo et al. (2015) apply a data-quality indicator to carbon and water
footprints. For greenhouse-gas inventories more broadly, the IPCC's good-practice guidance sets out how
uncertainty is to be managed (Penman et al., 2000), and the GHG Protocol publishes guidance on quantifying
inventory uncertainty **[abstract only; read its pedigree table before citing]**.

For small manufacturers the obstacle is the data itself. A study of corporate carbon-footprint data readiness
reports that the reliability of footprints is often limited by incomplete or insufficiently specific data
(Rentschler et al., 2026), and a Scope 3 method for manufacturing SMEs addresses the same difficulty at the value
chain level (Halat et al., 2026) **[both abstracts only]**. In India, plant-level ASI returns have been used to
estimate the CO2 emission intensity of manufacturing plants (Goldar and Majumder, 2025) **[abstract only]**, which
is the same data family we use. Commercial carbon tools for SMEs exist; we make no claim about how they treat
data quality, because their methods are not public in a form we could check.

### 2.4 Gap addressed and how we searched
The closest work we found is the empirical calibration of pedigree-matrix uncertainty factors in LCA (Ciroth et
al., 2016). It sets the bar for our approach and tempers any claim of novelty: calibrating quality-based
uncertainty against data has been done before. What we did not find, in a limited search, is the same exercise
for the fuel and electricity activity data of Indian small manufacturers, where the "labels" are the
measured, estimated and default classes of a unit's own records and the test is whether per-fuel ranges fitted in
one survey year hold in the next. **The search was run on 2026-11-09 on Crossref and OpenAlex with about fifteen
queries (data-quality calibration, SME carbon accounting, spend-based estimation, ASI energy data, informal-sector
energy). Google Scholar and Semantic Scholar returned nothing and several topics returned no usable results, so
this is not a systematic review. Run a full search (and a snowball from Ciroth et al.) before the paper states
that no prior study exists.** We therefore write "we found no study that" and never "first".

## 3. Data

**Source.** Unit-level returns of the Annual Survey of Industries, Ministry of Statistics and Programme
Implementation (MoSPI), obtained through the National Data Archive for three rounds: 2022-23, 2023-24 and 2024-25
[add catalogue pages and download dates; V-44]. Use of the data follows the archive's access agreement: non-commercial
use, no attempt to identify any enterprise, citation of the source, and a copy of the paper sent to MoSPI [confirm
the same text on the ASI request form, V-48].

**Population.** Factories with status "open" and at most 50 persons employed in total (Block E, total employees),
with a usable industry code. The cap of 50 is a design choice fixed before the first run; a cap of 100 is a
declared sensitivity run. Per round: 24,350 (2022-23), 24,517 (2023-24) and 24,866 (2024-25) factories qualify,
across 35 or 36 states. Survey multipliers are ignored, so figures describe the factories in the files, not the
population.

**Inputs used.** The ASI return gives quantity and purchase value for three fixed lines only: purchased electricity
(kWh), coal (tonnes) and gas (kg). Petrol, diesel, furnace oil, other fuel (including firewood) and own-generated
electricity carry no usable quantity-and-value pair. The manual defines the coal line to include coke and
charcoal and the gas line to include biogas and other LPG; we apply one emission factor per line and read gas as
LPG by default (natural gas is a declared sensitivity run). [V-45, V-46]

**Table 1. Sample by round** (main run)

| | 2022-23 | 2023-24 | 2024-25 |
|---|---|---|---|
| Factories in file | 68,462 | 68,641 | 71,134 |
| Open factories | 56,230 | [fill from log] | 59,205 |
| Small (at most 50 persons) | 24,350 | 24,517 | 24,866 |
| With at least one usable item | 23,979 | 24,154 | 24,479 |
| With two or more items | 2,438 | 2,442 | 2,257 |
| Item records: electricity / coal / gas | 23,928 / 1,036 / 1,544 | 24,107 / 978 / 1,579 | 24,431 / 895 / 1,461 |
| States (clusters) | 35 | 36 | 36 |

**The reference quantity is what the factory reported; it is not metered.** Returns pass through MoSPI scrutiny:
the scrutinising officer must justify unusually high or low rates, and the rate per unit is filled in
automatically for electricity and coal (manual, section 3.15). Reporting errors, rounding, unit slips and scrutiny
edits are therefore part of the "truth" in the study, and the tails of real errors may be thinner than in
unedited records. Section 5.5 reports diagnostics; they show electricity rates to be unusually uniform, so the
electricity results should be read as a lower bound on true error.

## 4. Method

### 4.1 Labels and proxies
For every factory and input we know the reported quantity and the purchase value. We then rebuild the quantity the
way a unit without that record would, using two rules fixed before any run:

- **Estimated:** spend divided by the typical price of the same item in the same state, where the typical price is
  the median value-per-unit of the other factories in that state and item (leave-one-out; at least four others).
- **Default:** the median quantity per person of the other factories in the same two-digit industry division and
  item, multiplied by the factory's own persons (leave-one-out). Persons are the scale because cost of production
  contains the fuel bill being predicted.

Leave-one-out keeps a factory's own record out of its own proxy, so the error is a prediction error. We define the
realised error as the relative difference between proxy and reference, and the ratio r = reference quantity /
proxy quantity, so that r = 1 is a perfect proxy.

### 4.2 Data-quality profiles
A unit's inputs are rebuilt under four simulated profiles of what it records: `bills_only` (electricity measured;
fuels estimated), `invoices_main` (electricity and the largest fuel measured; others estimated), `random_mix`
(each input measured, estimated or default with probability 0.4, 0.4, 0.2) and `minimal` (everything default).
**These profiles are assumptions about behaviour, not observations of owners.**

### 4.3 Footprint, trust index and ranges
Emissions use the project's factor library (value, unit, source and year stored with every factor; CO2e with AR5
warming potentials; the grid factor for electricity from CEA v20.0) [V-01, V-05]. The trust index of a unit is the
emission-weighted mean of class scores (1.0, 0.6, 0.3), and its uncertainty is the root-sum-square of class ranges
(plus or minus 5%, 25%, 50%). **All of these values are uncalibrated placeholders and are tested here, not assumed.**

### 4.4 Hypotheses (declared before the first run, `docs/RESEARCH_DESIGN.md`)
H1 default errors exceed estimated errors; H2 the placeholder ranges are miscalibrated (90th-percentile error and
coverage of the nominal 90% interval); H3 the trust index tracks realised total error (pooled and within
`random_mix`); H4 the top hotspot is usually kept, less so when its lead is under ten percentage points; H5
upgrading the largest hotspot's input first cuts total error more than upgrading the lowest-trust or a random one.
Each has a stated falsification condition. Confidence intervals use a cluster bootstrap over states (1,000
draws, seed fixed) and the five tests are Holm-corrected.

### 4.5 Calibration transfer
For each fuel and proxy class we take the 5th and 95th percentile of r in 2023-24, giving a nominal 90% interval
[r05, r95] times the proxy. We apply it unchanged to 2022-23 and 2024-25 and report coverage, next to the
coverage of the placeholder interval proxy times (1 plus or minus u). A cell with at least 100 test records counts
as transferred when its coverage lies in 85-95%. The rule was logged before either held-out year was analysed.

### 4.6 Pre-specification and replication
Settings, thresholds and sensitivity runs were logged with dates in `docs/RESEARCH_DESIGN.md` section 10 before
each round was run. The 2023-24 run was done once as declared; 2024-25 and 2022-23 repeat it without change. No
threshold, proxy rule or profile was altered after seeing results.

## 5. Results

### 5.1 Proxy errors by fuel
**Table 2. Absolute relative error of the two proxies against the reported quantity, 2024-25** (other rounds in
the supplement; Estimated figures for all three rounds are in the text)

| Input | Estimated, median | Estimated, 90th pct | Default, median | Default, 90th pct |
|---|---|---|---|---|
| Electricity | 5.8% | 18.5% | 73.6% | 574% |
| Coal | 17.3% | 66.3% | 77.4% | 917% |
| LPG | 18.8% | 59.7% | 86.7% | 1,592% |

Estimated electricity error is 5.8-6.0% (median) and 17-19% (90th percentile) in all three rounds; for coal 17-18%
and 62-66%; for LPG 18-19% and 58-61%. Pooled results are about 90% electricity, so pooled medians (6% Estimated,
74-75% Default) mostly describe electricity, and per-fuel figures should be quoted. Spend over a state price works
well for electricity, where tariffs are nearly uniform within a state, and moderately for coal and LPG. A
sector-average guess scaled by headcount is poor for every fuel, with a heavy right tail: for a share of factories
the guess is more than twice the reported value. This ordering (H1) held in every round and sensitivity run.

### 5.2 The five hypotheses across three rounds
**Table 3. Results by round (main run; Holm-adjusted p is 0.005, the smallest value 1,000 draws allow, so we report
effect sizes and intervals instead of p-values)**

| | 2022-23 | 2023-24 | 2024-25 |
|---|---|---|---|
| H1 median error Estimated / Default | 6.2% / 75.1% | 6% / 75% | 5.9% / 74.4% |
| H1 median difference (95% CI) | 0.664 (0.643-0.690) | 0.66 (0.64-0.68) | 0.653 (0.636-0.674) |
| H2 90th pct error Estimated / Default | 21% / 593% | 22% / 599% | 22% / 617% |
| H2 coverage of the nominal 90% interval | 78.2% | 78% | 78.3% |
| H3 rho pooled / within `random_mix` | -0.970 / -0.917 | -0.97 / -0.92 | -0.972 / -0.925 |
| H4 top hotspot kept (95% CI) | 96.7% (95.7-97.6) | 96.4% (95.4-97.3) | 96.7% (95.8-97.6) |
| H4 thin lead / thick lead | 76% / 98% | 57% / 98% | 67% / 98% |
| H5 factories (states) | 92 (18) | 67 (16) | 49 (13) |
| H5 margin, largest-first over best alternative (95% CI) | 0.042 (0.015-0.063) | 0.062 (0.010-0.088) | 0.059 (0.030-0.100) |

**H2.** The placeholder ranges are wrong. Default values have a 90th-percentile error of about 600% against an
assumed 50%, and the nominal 90% interval around a factory's footprint contained the true value in 78% of cases.
Coverage depends on the profile: 98% under `bills_only` and about 100% under `invoices_main`, where inputs are
measured or well estimated, 83% under `random_mix` and 32% under `minimal` (2024-25).

**H3.** The correlation between the trust index and total error is about -0.97 pooled and -0.92 within
`random_mix`, but most of it is structural: about 22,000 of 24,000 factories have a single input, so their error
is fixed by the class assigned. Among the 2,241 to 2,422 factories per round with two or more inputs, the within-`random_mix` correlation of
the trust index with the total error is -0.77 (2022-23), -0.79 (2023-24) and -0.81 (2024-25), against 0.65, 0.68
and 0.67 for the naive predictor "share of emissions from Default inputs". The state-level cluster-bootstrap
intervals do not overlap (for example -0.80 to -0.75 against 0.63 to 0.68 in 2022-23), so the trust index carries
information beyond the naive predictor, by about 0.12 to 0.14 in correlation (exploratory, declared before it was
run, not a pre-specified hypothesis).

**H4.** The largest source stays the largest in 96-97% of factories with two or more inputs under `bills_only`
(83% under `minimal` in 2023-24). Retention falls to 57-76% when the lead is under ten points, against 98% otherwise. The
thin-lead group is 108 to 125 factories per round (about 5% of those with two or more inputs), so each of those
percentages rests on about a hundred factories (a binomial interval of roughly plus or minus 9 points at 57%). A
factory has at most three inputs here, which limits the test.

**H5.** Upgrading the largest hotspot's input first reduced total error more than the alternatives in every round
(0.13-0.16 against 0.04-0.10 for lowest-trust-first and 0.07-0.09 for random), but on fewer than 100 factories per
round. We treat it as suggestive.

### 5.3 Do per-fuel ranges transfer?
**Table 4. 90% ranges fitted on 2023-24 (r = reference / proxy) and their coverage in the other two rounds**

| Input | Class | Range fitted on 2023-24 | Coverage 2022-23 (n) | Coverage 2024-25 (n) | Placeholder coverage 2022-23 / 2024-25 |
|---|---|---|---|---|---|
| Electricity | Estimated | 0.82 to 1.18 | 90.6% (23,928) | 89.6% (24,428) | 95.1% / 94.9% |
| Electricity | Default | 0.07 to 10.1 | 90.3% (23,928) | 90.1% (24,431) | 32.0% / 32.3% |
| Coal | Estimated | 0.55 to 1.92 | 90.4% (1,025) | 87.9% (875) | 62.5% / 62.9% |
| Coal | Default | 0.05 to 12.8 | 90.0% (1,010) | 89.4% (870) | 27.3% / 29.7% |
| LPG | Estimated | 0.59 to 2.05 | 89.3% (1,529) | 90.1% (1,451) | 65.3% / 64.6% |
| LPG | Default | 0.03 to 21.3 | 89.2% (1,529) | 89.6% (1,457) | 21.6% / 23.4% |

The point coverage of every cell lay inside the pre-set band (85-95%). In practice: a spend-based electricity figure should carry
about minus 18% to plus 18% (the reference is 0.82 to 1.18 times the estimate for 90% of factories), coal and LPG
about minus 40% to plus 100%, and a headcount-based default is only an order-of-magnitude prior (a factor of 10 to
20 either way). The placeholder plus or minus 25% is close to right only for estimated electricity. The upper end
of the coal and LPG Estimated ranges is slightly low when fitted on 2023-24 alone (each other year's own 95th
percentile of r is 2.1-2.3), so the lowest coverage, 87.9%, is for coal Estimated in 2024-25.
Record-level intervals understate the uncertainty because records cluster by state, so we resampled states in
both the fitting and the test round (1,000 draws, refitting each range). The intervals are much wider: electricity
Estimated 87-94% (2022-23) and 85-93% (2024-25), electricity Default 89-91%, LPG Default 86-93%, coal Default
83-95%, coal Estimated 80-95% and LPG Estimated 82-94%. Electricity Default, LPG Default and electricity Estimated
stay inside the band in 98-100% of draws, coal Default in 92-93%, and coal Estimated and LPG Estimated in only
80-96% (coal Estimated in 2024-25 in 80%). The per-fuel ranges are therefore firmly stable for electricity and
for the Default class, and less certain for estimated coal and LPG, which rest on about 900 to 1,500 records.

### 5.4 Sensitivity
Reading gas as natural gas changes only the emission coefficient, so H1-H3 are identical by construction and H4-H5
barely move. Raising the size cap to 100 persons leaves every verdict unchanged (H5 in 2022-23 has a Holm-adjusted
p of 0.017; all others 0.005). A Default scaled by output value or by fixed assets instead of headcount does not rescue
it: the median error stays 60-93% for every scale, fuel and round (output is 15-18 points better for coal and 2-4
for electricity and LPG; under the rule fixed in advance, output's mean error was 0.907 of headcount's against a
0.9 bar, so headcount was kept). H1 and H2 therefore do not depend on headcount as the scale.
We reran the study with other trust scores (compressed 1.0 / 0.8 / 0.5, stretched 1.0 / 0.4 / 0.1) and with the
ranges multiplied by 0.5, 2, 3 and 5. H4 and H5 do not change at all, because they depend on the scores only
through their order, and H3's correlations move by at most 0.02. H2 depends strongly on the ranges: pooled
coverage of the nominal 90% interval is 71%, 78%, 90%, 92% and 94% for multipliers 0.5, 1, 2, 3 and 5. Doubling
every range therefore reaches 90% on average, but not in each profile: units with measured inputs are then
covered 99% of the time (ranges too wide), while units whose inputs are all defaults are covered only 69-70%
(and 82% even at a multiplier of 5). One multiplier fixes an average, not the structure, which is why the
per-fuel and per-class ranges of 5.3 are needed.

### 5.5 Did ASI scrutiny thin the tails?
Diagnostics, fixed in advance and descriptive. Electricity rates are unusually uniform: only 0.4% of electricity
records have a rate beyond twice or below half their state's median, against 7-10% for coal and LPG; a median of
12-14% of a state's electricity records share one identical rate (up to 40-49% in one state), and our
pre-declared flag for standardised rates (median state share above 10% or any state above 25%) fired for
electricity in all three rounds and for coal in 2022-23. Regulated tariffs would produce the same pattern, so the
data cannot tell tariff uniformity from editing. The printed rate equals value over quantity, so it carries no
independent information. The Estimated range covers 90-99% of ordinary records but 0-4% of the extreme ones. If
editing had removed a further 5% or 10% of extreme-looking records, coverage would fall from about 90% to
84-86% and 80-82%. We therefore treat the electricity Estimated error (median 6%) as a lower bound.

## 6. Discussion

**What the evidence says.** A label is worth carrying, but its range must depend on the fuel. Spend-based estimates
are good for electricity, acceptable for coal and LPG, and a headcount-based default is useful only as a coarse
prior. The ranges implied by three years of data are stable, so a tool can ship fixed per-fuel ranges instead of a
single plus or minus per class, and can warn when a unit's footprint rests mostly on defaults. The largest source
is usually identified correctly even from bills alone, except when two sources are close.

**What it means for GreenEIS.** The class-level placeholders should be replaced by per-fuel ranges, as an
asymmetric multiplicative interval, through a logged change. The trust scores 1.0 / 0.6 / 0.3 remain placeholders:
this paper calibrates ranges, not scores. The what-if, cost link and report modules are supporting features that
this paper does not evaluate.

**What it does not say.** These are the errors of two particular proxy rules against reported quantities in small
registered factories. A better default rule would shrink the H1 gap and the default ranges. The results say nothing
about how a real owner would fill in the record, nor about unregistered units, nor about metered quantities.

## 7. Threats to validity and limitations

1. **Population.** ASI covers registered factories; the smallest have about 10 workers. Informal units, the
   motivation of this work, are outside it. Survey weights were ignored.
2. **Reference is reported, not metered.** Reporting errors and scrutiny edits are inside the truth.
   Electricity rates are unusually uniform and our flag for standardised rates fired in every round (5.5); if
   editing removed 5-10% more extreme-looking records, coverage would be about 80-86%, so electricity Estimated is
   a lower bound on real error.
3. **The proxies and profiles are ours.** The ranges are properties of these two rules, and the profiles are
   simulated behaviour.
4. **Three rounds are not independent.** Same survey, same rules, probably many of the same factories (identifiers
   are anonymised per round, so overlap cannot be checked).
5. **Coverage of lines.** The coal line includes coke and charcoal and the gas line includes biogas; one factor is
   applied per line. Diesel, furnace oil and firewood have no quantity and are absent, although they matter most
   for many small units.
6. **Few inputs per factory.** At most three, and only about 10% have two or more, which limits H3 to H5.
7. **Placeholder scores.** The trust scores were never calibrated; we calibrate ranges only.
8. **No user validation.** We did not test the tool with owners, buyers or lenders.
9. **Pooled results are mostly electricity.** Per-fuel results should be quoted.

## 8. Conclusion and future work

Labelling inputs as measured, estimated or default is a sensible way to be honest about data quality, but the
ranges attached to the labels need to be set per fuel and tested. On three rounds of Indian small-factory returns,
simple per-fuel ranges fitted on one year held in the next and the one before, and the assumed ranges did not.
The next steps are: tests on metered or audited units, which is the main missing evidence; a survey of
unincorporated enterprises [check whether it records fuel quantities]; liquid fuels and firewood; a better default
rule; and a usability check with unit owners and lenders.

## 9. Data and code availability

Code, tests and aggregate result files are in the project repository [URL, licence]. Unit-level ASI files are not
redistributed; they are obtainable from MoSPI's National Data Archive under its access agreement. Each result can
be regenerated with the commands in `docs/RESULTS_ASI_2022-23.md`, `docs/RESULTS_ASI_2024-25.md` and
`docs/RESULTS_ASI_2023-24.md`. We will send a copy of the paper to MoSPI as the agreement requires.

---

## 10. To do before submission (in order of value)

| # | Item | Why | Declare first in RESEARCH_DESIGN §10 |
|---|---|---|---|
| 1 | ~~Cluster-bootstrap intervals for every coverage figure~~ **done (A1, section 5.3)** | Wilson intervals assume independent records | declared and run |
| 2 | ~~Sensitivity of H3 to H5 to the trust values and ranges~~ **done (A2, section 5.4): H4 and H5 unchanged, H3 within 0.02, H2 depends on the ranges** | CLAUDE.md rule 3 | declared and run |
| 3 | ~~Check how ASI scrutiny could trim error tails~~ **done (A3, section 5.5): flag fired for electricity; open question whether tariffs or editing** | Biggest threat to the coverage claim | declared and run |
| 4 | ~~Better Default proxy~~ **done (A4, section 5.4): output and fixed assets do not rescue Default; persons kept** | Shows H1 and H2 are not about one weak rule | declared and run |
| 5 | **Partly done.** Search on Crossref and OpenAlex found the closest prior work (Ciroth et al., 2016); still to do: read Ciroth et al. and Muller et al. in full and say how ours differs, read the GHG Protocol uncertainty guidance, run a systematic search with a snowball from Ciroth et al., read the CSTEP 2024 figures | Without it the novelty claim cannot stand | no |
| 6 | Confirm the access agreement on the ASI request form; replace the real anonymised rows in the 2023-24 test fixtures | Terms: no identification of enterprises; applicant-only access (V-48) | no |
| 7 | ~~Report the size of the thin-lead group for H4; repeat the multi-input H3 check~~ **done (B1, section 5.2)** | Missing numbers in 5.2 | declared and run |
| 8 | Decide a target venue with your teacher and fit length and format | Page limit decides what goes to a supplement | no |
| 9 | Optional: 2021-22 round; a survey of unincorporated enterprises; any metered or audited units | Strengthens generalisation | yes if analysed |
| 10 | ~~Update the public dashboard pages to three rounds~~ **done 2026-11-09 (Overall Findings, section G); the gap pages still draw figures from 2023-24** | Consistency | no |

**Figures planned.** Fig. 1 design schematic (reference, proxy, label, footprint). Fig. 2 distribution of r by fuel
and class with the fitted 5th and 95th percentiles. Fig. 3 coverage by cell, placeholder against calibrated, two
test rounds. Fig. 4 top-hotspot retention against the lead gap. Supplement: all per-round tables, sensitivity runs,
the pre-specification log.

**Claims to avoid.** "Informal sector" as a result; "certified" or "audited" emissions; that the trust score is
calibrated; "first"; that results generalise beyond small registered factories; that lower emissions mean a greener
unit; p-values at the bootstrap floor as strength of evidence.

## 11. References and verification status

Read in the original: CSTEP (2018) Greenhouse Gas Emissions from the Informal Sector in India (Ananthakumar and
Roshna); CEEW (2018) Greenhouse Gases Emission Estimates for the Informal Manufacturing Industry of India (Biswas,
Ganesan and Gupta); CEA CO2 Baseline Database v20.0 (2024), Table S. Text read, figures not read: CSTEP (2024)
Scope for Deep Decarbonisation in the MSME Manufacturing Sector (97 pages, downloaded 2026-11-09).

Metadata verified against Crossref or OpenAlex, full text not read:
- Weidema, B. P. and Wesnaes, M. S. (1996), J. Cleaner Production 4(3-4), 167-174, doi 10.1016/S0959-6526(96)00043-1.
- Ciroth, A., Muller, S., Weidema, B. and Lesage, P. (2016), Empirically based uncertainty factors for the pedigree
  matrix in ecoinvent, Int. J. Life Cycle Assessment 21(9), 1338-1348, doi 10.1007/s11367-013-0670-5 (Crossref lists
  an online date of 2013-12-20 and the volume of 2016).
- Muller, S., Lesage, P., Ciroth, A., Mutel, C., Weidema, B. P. and Samson, R. (2014), The application of the
  pedigree approach to the distributions foreseen in ecoinvent v3, doi 10.1007/s11367-014-0759-5 (OpenAlex; journal
  and pages to confirm).
- Kuo, T. C. et al. (2015), Int. J. Precision Eng. Manuf.-Green Tech. 2(1), 43-50, doi 10.1007/s40684-015-0006-y.
- Penman, J. et al. (2000), Good practice guidance and uncertainty management in national greenhouse gas
  inventories, IPCC-NGGIP (OpenAlex record; publisher details to confirm).
- Goldar, B. and Majumder, P. (2025), spatial heterogeneity in carbon emissions intensity and foreign direct
  investment in India's organised-sector manufacturing plants, doi 10.1142/s2010007825500095 (journal to confirm).
- Rentschler, M. et al. (2026), Organizational data readiness for corporate carbon footprint calculation, doi
  10.1016/j.cesys.2026.100501 (abstract only).
- Halat, K., Childe, S., Golding, N. and Summerscales, J. (2026), Scope 3 carbon emissions assessment for
  manufacturing SMEs, Corporate Social Responsibility and Environmental Management 33(5), 6302-6321, doi
  10.1002/csr.70489 (abstract only).
- Efron, B. (1979), Annals of Statistics 7(1), 1-26, doi 10.1214/aos/1176344552.

Abstract only, read before citing: GHG Protocol, Quantitative Inventory Uncertainty guidance (year not recorded).

Unverified, check before citing: Holm (1979) (metadata written from memory); IPCC 2006 Guidelines, Volume 2 (cited
through CSTEP 2018); commercial-tool pages (EcoVadis, Persefoni; marketing material, not cited as evidence).

Data sources: MoSPI, Annual Survey of Industries 2022-23, 2023-24 and 2024-25 unit-level data and documentation,
National Data Archive [catalogue pages: 2022-23 is catalogue 205 and 2021-22 is 188 per the owner's data pack; the
2024-25 and 2023-24 catalogue pages were not recorded]. Full register: `src/greeneis/references.py`,
`docs/VERIFY.md`.
