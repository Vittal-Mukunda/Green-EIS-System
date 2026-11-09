# Second year on real data: ASI 2024-25 (DRAFT, read the caveats first)

Run on 2026-11-09 with the two runs declared in `docs/RESEARCH_DESIGN.md` section 10 (entry of 2026-11-09,
written **before** any 2024-25 outcome was computed). Result files are in `outputs/` (gitignored):
`study_asi_2024-25.json` (R1 main), `..._sens_natgas.json`, `..._sens_100.json`, and
`calibration_transfer_2023-24_to_2024-25.json` (R2). Reproduce:

```bash
python -m greeneis.study.run --source asi --path C:/Users/vitta/greeneis-data/asi2425_csv --round 2024-25 --seed 20261025 --boot 1000 --out outputs/study_asi_2024-25.json
python -m greeneis.study.calibrate --fit-path C:/Users/vitta/greeneis-data/asi/ASI24m.TXT --test-path C:/Users/vitta/greeneis-data/asi2425_csv --out outputs/calibration_transfer_2023-24_to_2024-25.json
```

## What the data are

ASI 2024-25 unit-level files supplied by the owner (per-block CSV, same blocks as 2023-24; V-44: source page
and portal terms not recorded). 71,134 factories, 59,205 open, 36 states. Main run (open, at most 50 persons):
24,866 factories, **24,479 with at least one usable item, 2,257 with two or more**, 26,787 item records
(electricity 24,431, LPG 1,461, coal 895). Same fixed fuel lines as before: electricity (kWh), coal (tonnes),
gas (kg) have a quantity and a value; petrol/diesel/oil and other fuel have no quantity. The reference
quantity is what the factory reported, not a metered value. Proxies are fitted inside 2024-25 only.

## R1: replication of the five hypotheses (exactly the 2023-24 settings)

All five come out **supported** (Holm-adjusted p = 0.005, the floor for 1,000 draws) in the main run and in both
declared sensitivity runs. The numbers sit close to the 2023-24 run:

| H | 2024-25 | 2023-24 | Same caveat as before |
|---|---|---|---|
| H1 | median error Default 74% vs Estimated 6%; difference 0.65 (CI 0.64-0.67) | 75% vs 6%; 0.66 | pooled figures are 90% electricity |
| H2 | 90th percentile error Default 617%, Estimated 22%; pooled coverage of the "90%" interval 78% | 599%, 22%; 78% | per fuel, Estimated is about 19% (electricity), 66% (coal), 60% (LPG), so calibration must be per fuel |
| H3 | pooled rho -0.97; within `random_mix` -0.93 | -0.97; -0.92 | mostly structural (about 22,000 of 24,000 factories have one item). The check on factories with two or more items was not repeated for 2024-25 |
| H4 | top hotspot kept 96.7% (CI 95.8-97.6%) among 2,228 factories; 98% when the lead is 10 points or more, 67% under 10 points | 96.4%; 98%; 57% | at most three activities per factory; the size of the thin-lead group is not recorded in the result file |
| H5 | error reduction 0.128 (largest first) vs 0.039 (lowest trust first) vs 0.069 (random); margin 0.059, CI 0.030-0.100 | 0.158, 0.096, 0.085; margin 0.062, CI 0.010-0.088 | **49 factories in 13 states** (91 in the 100-person run); the interval now stays clear of zero but the sample is smaller than 2023-24's 67 |

The two sensitivity runs give the same verdicts. Gas as natural gas changes only the emission coefficient, not
the proxy errors, so H1-H3 are identical to the main run by construction.

## R2: do per-fuel ranges fitted on 2023-24 hold in 2024-25?

For each fuel and proxy class the 5th and 95th percentile of ratio r = reference / proxy in 2023-24 gives a
nominal 90% interval. Applied unchanged to 2024-25 (a cell with at least 100 records counts as transferred when
its coverage is 85-95%):

| Fuel | Class | 2023-24 interval (x proxy) | 2024-25 records | Calibrated coverage | Placeholder coverage | Verdict |
|---|---|---|---|---|---|---|
| Electricity | Estimated | 0.82 to 1.18 | 24,428 | 89.6% | 94.9% (+/-25%) | transferred |
| Electricity | Default | 0.07 to 10.1 | 24,431 | 90.1% | 32.3% (+/-50%) | transferred |
| Coal | Estimated | 0.55 to 1.92 | 875 | 87.9% | 62.9% | transferred |
| Coal | Default | 0.05 to 12.8 | 870 | 89.4% | 29.7% | transferred |
| LPG | Estimated | 0.59 to 2.05 | 1,451 | 90.1% | 64.6% | transferred |
| LPG | Default | 0.03 to 21.3 | 1,457 | 89.6% | 23.4% | transferred |

**What it says.** All six cells transferred. The ranges that the 2023-24 errors imply are stable across the
two years, while the placeholder ranges are wrong for every cell except electricity Estimated, where +/-25% is in
fact slightly too wide (it covers 95% where a 90% interval is meant). The Default intervals are very wide (a
factor of 10 to 20 either way); a Default value is only a coarse prior, which is itself the finding.

## What it does not show

- **Same survey, same proxy rules, adjacent years.** The transfer test shows the error pattern is stable, not
  that it holds for another country's data, for informal units or for metered quantities (V-47).
- Factories may be in both years' samples; DSLs are anonymised per round so overlap cannot be checked (V-47).
- Coal also covers coke and charcoal, and gas also covers biogas (V-45): the per-fuel ranges are for what factories
  *report* under those lines.
- Liquid fuels and firewood still have no quantity (V-46), and the textile cut was not repeated for 2024-25.
- "Supported" and "transferred" mean the pre-specified criteria were met, not that a claim is established.
- The per-fuel ranges here are a result about a held-out year. The dashboard's placeholder values are unchanged
  and may change only through a later logged entry.
