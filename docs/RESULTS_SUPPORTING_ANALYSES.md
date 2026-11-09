# Supporting analyses A1 to A4 (DRAFT, read the caveats first)

Declared in `docs/RESEARCH_DESIGN.md` section 10 (entry of 2026-11-09, "four supporting analyses declared before any
of them was run") and run on 2026-11-09 on the three ASI rounds (2022-23, 2023-24, 2024-25). They answer the
weaknesses that a reviewer would raise first. None changes a hypothesis, threshold or the system's placeholder
values. Result files are in `outputs/` (gitignored). Code: `study/calibrate.py` (A1), `study/sensitivity.py` (A2),
`study/scrutiny.py` (A3), `study/default_proxy.py` (A4); each has hand-worked tests.

```bash
python -m greeneis.study.calibrate --fit-path C:/Users/vitta/greeneis-data/asi/ASI24m.TXT --test-path C:/Users/vitta/greeneis-data/asi2425_csv --test-round 2024-25 --boot 1000 --out outputs/calibration_transfer_2023-24_to_2024-25.json
python -m greeneis.study.sensitivity --round 2022-23 <dir> --round 2023-24 <TXT> --round 2024-25 <dir> --out outputs/sensitivity_trust.json
python -m greeneis.study.scrutiny --round 2022-23 <dir> --round 2023-24 <TXT> --round 2024-25 <dir> --out outputs/scrutiny_diagnostics.json
python -m greeneis.study.default_proxy --round 2022-23 <dir> --round 2023-24 <TXT> --round 2024-25 <dir> --out outputs/default_proxy_alternatives.json
```

## A1. Cluster-bootstrap intervals for the calibration test

The earlier coverage intervals (Wilson) assumed independent records. Records cluster by state, so each draw here
resamples states with replacement in the fitting round (refitting the range) and in the test round (1,000 draws).
Point coverage and the verdict are unchanged; the interval and the share of draws inside the 85-95% band are new.

| Fuel | Class | 2022-23 coverage, cluster-bootstrap 95% interval, draws in band | 2024-25 coverage, interval, draws in band |
|---|---|---|---|
| Electricity | Estimated | 90.6%, 86.8-93.9%, 100% | 89.6%, 85.1-92.9%, 98% |
| Electricity | Default | 90.3%, 88.8-91.4%, 100% | 90.1%, 88.6-91.3%, 100% |
| Coal | Estimated | 90.4%, 81.8-95.3%, 87% | 87.9%, 80.1-92.9%, 80% |
| Coal | Default | 90.0%, 84.3-95.1%, 92% | 89.4%, 83.3-93.3%, 93% |
| LPG | Estimated | 89.3%, 81.7-94.2%, 85% | 90.1%, 84.5-93.0%, 96% |
| LPG | Default | 89.2%, 85.9-92.7%, 99% | 89.6%, 86.9-92.6%, 100% |

**Reading.** Honest intervals are much wider than the Wilson ones for the large cells (electricity Estimated:
about 7 points wide against under 1) and wide for coal and LPG (about 10 to 14 points). Electricity Default and
LPG Default stay inside the band in nearly every draw. **Coal Estimated and LPG Estimated do not reliably land in
85-95%: they do so in 80-96% of draws**, and coal Estimated in 2024-25 only in 80%. The claim "all twelve cells
transferred" is true of the point estimates but should be worded as "the point coverage of every cell lay in
85-95%; the cluster-bootstrap interval is inside the band for electricity Default and LPG Default and straddles its
lower edge for coal and LPG Estimated".

## A2. Sensitivity to the trust scores and ranges

Point estimates, three rounds, seven configurations (declared set: scores base 1.0 / 0.6 / 0.3, compressed
1.0 / 0.8 / 0.5, stretched 1.0 / 0.4 / 0.1; ranges at the placeholder 5 / 25 / 50% times k = 0.5, 2, 3, 5).

**Scores.** H4 and H5 are **identical** to the last digit in every configuration and round, as expected, since
they depend on the scores only through their order. H3 hardly moves:

| Scores | pooled rho (2022-23 / 2023-24 / 2024-25) | within `random_mix` |
|---|---|---|
| base 1.0 / 0.6 / 0.3 | -0.970 / -0.971 / -0.972 | -0.917 / -0.922 / -0.925 |
| compressed 1.0 / 0.8 / 0.5 | -0.971 / -0.972 / -0.973 | -0.911 / -0.918 / -0.918 |
| stretched 1.0 / 0.4 / 0.1 | -0.965 / -0.967 / -0.967 | -0.908 / -0.914 / -0.916 |

**Ranges.** The pooled coverage of the nominal 90% interval around a factory's footprint (H2) depends strongly on
the ranges and hardly on the round:

| Ranges | pooled coverage | `bills_only` | `random_mix` | `minimal` |
|---|---|---|---|---|
| x0.5 (2.5 / 12.5 / 25%) | 71% | 96% | 73-74% | 15-16% |
| x1 (placeholder) | 78% | 98% | 83% | 32% |
| x2 (10 / 50 / 100%) | 90% | 99% | 93% | 69-70% |
| x3 (15 / 75 / 150%) | 92% | 99% | 94-95% | 75% |
| x5 (25 / 125 / 250%) | 94-95% | 100% | 96% | 82% |

**Reading.**
1. H3, H4 and H5 are not artefacts of the placeholder scores or ranges.
2. **Doubling every placeholder range makes the pooled coverage 90%, but not the coverage of each profile.**
   Even at x5 a unit whose inputs are all defaults is covered only 82% of the time, while units with measured
   inputs are covered 99-100% (the ranges are too wide for them). A single multiplier fixes an average and not the
   structure; this is why the per-fuel and per-class ranges of the calibration test are needed.
3. The trust values and ranges stay labelled as placeholders; nothing here recalibrates the scores.

## A3. Did ASI scrutiny trim the tails?

Descriptive. The manual (3.15) has the scrutinising officer justify unusually high or low rates and auto-transfers
the rate for electricity and coal. Main population, all three rounds; "extreme" is a rate outside 0.5 to 2 times its
state's median.

| Round, fuel | Records | Extreme share | State modal-rate share, median / largest | Flag (declared rule) | Whole-number quantities | Printed rate differs from value / quantity |
|---|---|---|---|---|---|---|
| 2022-23 electricity | 23,928 | 0.4% | 14.3% / 49.1% | **yes** | 0.9% | 0.0% |
| 2023-24 electricity | 24,107 | 0.4% | 11.7% / 40.1% | **yes** | 1.0% | 0.0% |
| 2024-25 electricity | 24,431 | 0.4% | 12.8% / 42.0% | **yes** | 0.8% | 0.0% |
| 2022-23 coal | 1,036 | 7.2% | 6.0% / 33.3% | **yes** (largest state) | 46.4% (whole tonnes) | 0.0% |
| 2023-24 coal | 978 | 7.8% | 5.0% / 17.2% | no | 43.7% | 0.2% |
| 2024-25 coal | 895 | 9.7% | 6.9% / 21.4% | no | 46.5% | 0.1% |
| 2022-23 LPG | 1,544 | 9.1% | 4.7% / 21.7% | no | 1.0% | 0.0% |
| 2023-24 LPG | 1,579 | 8.2% | 3.3% / 11.4% | no | 1.0% | 0.0% |
| 2024-25 LPG | 1,461 | 9.0% | 4.2% / 14.8% | no | 0.7% | 0.1% |

**Findings.**
1. **The declared flag fired for electricity in all three rounds** (median state share of one identical rate above
   10%, and one state above 25%, up to 49%), and for coal in 2022-23 (one state at 33%). By the rule we fixed in
   advance this is read as a sign of imputed or standardised rates. It is also what regulated tariffs would look
   like, and the data cannot tell the two apart.
2. **Electricity rates are unusually uniform** against the other fuels: 0.4% of electricity records are extreme
   against 7-10% for coal and LPG. This is the reason the electricity Estimated error (median 6%) is the result
   most at risk of being too good.
3. The printed rate is value divided by quantity to within 1% in about 100% of records, so it is derived and is
   no independent check.
4. Coal quantities are whole tonnes in 44-46% of records, which is natural for a bulk fuel in tonnes and was not
   given a threshold.

**Estimated range, extreme against other records (2023-24 ranges).** The Estimated range covers 0-4% of extreme
records and 90-99% of the others (electricity 90-91%, coal 97-98%, LPG 98-99%). So the 88-91% overall coverage for
coal and LPG is a mix of near-perfect coverage on ordinary records and near-zero on the 7-10% extreme ones.

**Stress coverage** if editing had removed a further share q of records that behave like the extreme ones:

| q | electricity (3 rounds) | coal | LPG |
|---|---|---|---|
| 2% | 88-89% | 86-89% | 88% |
| 5% | 85-86% | 84-86% | 85-86% |
| 10% | 81-82% | 80-82% | 82% |

Coverage would fall below the 85% edge of the band at q of about 5% for electricity and about 4-6% for coal and
LPG. For electricity this is the point that matters: its extreme share is 0.4% while the fuels show 7-10%, so if
electricity's true extreme share were like the fuels', editing would have to have removed about 7% of records and
coverage would sit near the edge of the band. This is an assumption-laden bound, not an estimate of what happened.

**Conclusion for the paper.** The tails of the Estimated errors are the main threat to validity. Electricity, the
fuel that dominates every pooled figure, is the line where it bites hardest; coal and LPG are less exposed. The
paper should say so, quote electricity Estimated as a lower bound on its true range, and not present 6% as
the error of a spend-based electricity estimate for informal or unedited records. Metered or unedited data would
settle it.

## A4. Alternative Default proxies

Question: are H1 and H2 about the labels, or about one weak rule (persons as the scale)? Common set of
factories with persons, output and fixed assets all positive: about 19,700 factories and 21,800 item records per
round. Median absolute Default error (90th percentile in brackets), by scale of the Default proxy:

| Round | Fuel | Persons (main run) | Output value | Fixed assets |
|---|---|---|---|---|
| 2022-23 | Electricity | 75% (5.8) | 71% (4.9) | 76% (6.2) |
| 2022-23 | Coal | 80% (8.2) | 62% (6.8) | 84% (11.8) |
| 2022-23 | LPG | 90% (18.2) | 87% (25.0) | 93% (23.5) |
| 2023-24 | Electricity | 75% (6.0) | 72% (4.8) | 76% (6.5) |
| 2023-24 | Coal | 79% (6.9) | 62% (7.1) | 84% (11.0) |
| 2023-24 | LPG | 92% (17.3) | 89% (24.1) | 93% (22.1) |
| 2024-25 | Electricity | 75% (6.1) | 72% (5.1) | 77% (6.9) |
| 2024-25 | Coal | 77% (8.6) | 61% (6.8) | 87% (12.6) |
| 2024-25 | LPG | 88% (20.2) | 86% (26.5) | 92% (24.6) |

**Selection rule (fixed before running, applied to 2023-24 only).** Mean of the three fuels' median errors: persons
0.819, output 0.743, assets 0.845. Output has 0.907 of persons' mean, just above the 0.9 cut-off, so **persons stays
and nothing further was run** (no H1 or H2 rerun, no new Default ranges). The rule is not adjusted after seeing
this; an alternative that beat the bar would have needed to be at least 10% better.

**What it says.** No scale among the three rescues the Default proxy. Median error is 60-93% for every scale,
every fuel and every round; output is somewhat better for coal (about 15-18 points) and barely better for
electricity and LPG (2-4 points), and fixed assets is no better than persons. So the finding that a sector-average Default is a
coarse prior does not come from the choice of headcount as the scale: it holds for output value and fixed capital
too. It does not rule out a Default built on physical production quantity or on process-specific norms, which
the ASI files do not allow us to test across sectors. In the paper H1 is therefore stated for "a sector-average
guess scaled by headcount, output or fixed assets" and the per-fuel Default ranges are kept as the persons-based
ones.

## B1. Multi-input H3 check and the thin-lead group of H4 (exploratory, declared before running)

Among factories with two or more inputs, within `random_mix` (where the class mix varies by unit), Spearman's rho of
the absolute total error with (i) the trust index (expected negative) and (ii) the share of emissions from Default
inputs, the naive predictor (expected positive). State-level cluster-bootstrap 95% intervals, 1,000 draws.

| Round | Units | rho, trust index | rho, default share |
|---|---|---|---|
| 2022-23 | 2,418 | -0.771 (-0.799 to -0.746) | 0.651 (0.627 to 0.679) |
| 2023-24 | 2,422 | -0.790 (-0.815 to -0.763) | 0.675 (0.653 to 0.699) |
| 2024-25 | 2,241 | -0.808 (-0.822 to -0.793) | 0.670 (0.651 to 0.691) |

The 2023-24 row reproduces the earlier figures (-0.79 and 0.68). In every round the trust index correlates more
strongly with the error than the naive predictor does (by 0.12 to 0.14), and the intervals do not overlap. This is
the more informative version of H3, because here the class mix varies within the group.

Thin lead (under 10 percentage points between the two largest sources) under `bills_only`, factories with two or more
inputs:

| Round | Thin-lead factories | top source kept | Other factories | top source kept |
|---|---|---|---|---|
| 2022-23 | 125 | 76.0% | 2,287 | 97.9% |
| 2023-24 | 108 | 57.4% | 2,303 | 98.2% |
| 2024-25 | 111 | 66.7% | 2,117 | 98.3% |

The thin-lead group is about 5% of the multi-input factories, 108 to 125 per round, so each retention figure
rests on about a hundred factories. The direction (much less stable when the lead is thin) is the same in all
three rounds; the size of the drop is uncertain.
