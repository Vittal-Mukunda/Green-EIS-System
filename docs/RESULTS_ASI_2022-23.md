# Third year on real data: ASI 2022-23 (DRAFT, read the caveats first)

Run on 2026-11-09 with the two runs declared in `docs/RESEARCH_DESIGN.md` section 10 (second entry of
2026-11-09, written **before** any 2022-23 outcome was computed). Result files in `outputs/` (gitignored):
`study_asi_2022-23.json` (R1 main), `..._sens_natgas.json`, `..._sens_100.json`,
`calibration_transfer_2023-24_to_2022-23.json` (R2). Reproduce:

```bash
python -m greeneis.study.run --source asi --path C:/Users/vitta/greeneis-data/asi2223_csv --round 2022-23 --seed 20261025 --boot 1000 --out outputs/study_asi_2022-23.json
python -m greeneis.study.calibrate --fit-path C:/Users/vitta/greeneis-data/asi/ASI24m.TXT --test-path C:/Users/vitta/greeneis-data/asi2223_csv --test-round 2022-23 --out outputs/calibration_transfer_2023-24_to_2022-23.json
```

## What the data are

ASI 2022-23 unit-level files supplied by the owner (per-block CSV; V-44 applies: source page and portal terms
not recorded). 68,462 factories, 56,230 open, 35 states. Main run (open, at most 50 persons): 24,350 factories,
**23,979 with at least one usable item, 2,438 with two or more**, 26,508 item records (electricity 23,928,
LPG 1,544, coal 1,036). Same fixed fuel lines as in the other rounds. One layout difference: Block E has no
transgender row in 2022-23, so total employees is serial 9, not 10 (V-51). The reference quantity is what the
factory reported, not metered.

## R1: replication of H1-H5

All five **supported** in the main run and in both declared sensitivity runs (the 100-person run's H5 has a
Holm-adjusted p of 0.017, the others 0.005). Three rounds side by side (all at the same settings):

| | 2022-23 | 2023-24 | 2024-25 |
|---|---|---|---|
| Small factories with at least one item / two or more | 23,979 / 2,438 | 24,154 / 2,442 | 24,479 / 2,257 |
| H1 median error Estimated / Default | 6.2% / 75.1% | 6% / 75% | 5.9% / 74.4% |
| H2 90th percentile error Estimated / Default | 21% / 593% | 22% / 599% | 22% / 617% |
| H2 pooled coverage of the "90%" interval | 78.2% | 78% | 78.3% |
| H3 rho pooled / within `random_mix` | -0.970 / -0.917 | -0.97 / -0.92 | -0.972 / -0.925 |
| H4 top hotspot kept (thin lead / thick lead) | 96.7% (76% / 98%) | 96.4% (57% / 98%) | 96.7% (67% / 98%) |
| H5 factories (states) | 92 (18) | 67 (16) | 49 (13) |
| H5 margin of largest-first over the best alternative (CI) | 0.042 (0.015-0.063) | 0.062 (0.010-0.088) | 0.059 (0.030-0.100) |

Per fuel, 2022-23 Estimated error: electricity median 6%, 90th percentile 17%; coal 18%, 62%; LPG 18%, 61%. The
caveats of the other rounds carry over unchanged: pooled figures are 90% electricity; the H3 correlation is
largely structural (most factories have one item); at most three activities per factory; H5 rests on under 100
factories, so the sample size, not the direction, is the weakness.

## R2: the 2023-24 per-fuel ranges applied backwards to 2022-23

| Fuel | Class | Range fitted on 2023-24 (x proxy) | 2022-23 records | Calibrated coverage (95% CI) | Placeholder coverage | Verdict |
|---|---|---|---|---|---|---|
| Electricity | Estimated | 0.82 to 1.18 | 23,928 | 90.6% (90.2-91.0) | 95.1% | transferred |
| Electricity | Default | 0.07 to 10.1 | 23,928 | 90.3% (89.9-90.7) | 32.0% | transferred |
| Coal | Estimated | 0.55 to 1.92 | 1,025 | 90.4% (88.5-92.1) | 62.5% | transferred |
| Coal | Default | 0.05 to 12.8 | 1,010 | 90.0% (88.0-91.7) | 27.3% | transferred |
| LPG | Estimated | 0.59 to 2.05 | 1,529 | 89.3% (87.7-90.8) | 65.3% | transferred |
| LPG | Default | 0.03 to 21.3 | 1,529 | 89.2% (87.6-90.7) | 21.6% | transferred |

All six cells transferred in both directions in time: the 2023-24 ranges applied to 2024-25 (see
`RESULTS_ASI_2024-25.md`) gave 88-90%, and applied to 2022-23 give 89-91%.

**One detail worth saying.** The upper end of the Estimated range for coal and LPG is a little low in 2023-24
(95th percentile of r 1.92 and 2.05) compared with the other two years (2.14 and 2.11 for coal, 2.22 and 2.31 for
LPG, each year's own value). Coverage still lands inside the band, with the lowest cell at 87.9% (coal Estimated,
2024-25), but a range fitted on all three years would be slightly wider at the top. That is a possible logged
refinement for the dashboard, not a change made here.

## What it does not show

- Three rounds of the same survey with the same proxy rules: stable error patterns, not independent evidence
  for informal units, other countries or metered quantities (V-47). Factories may recur across rounds; DSLs are
  anonymised per round so overlap cannot be checked.
- Coal includes coke and charcoal, gas includes biogas (V-45); liquid fuels and firewood have no quantity (V-46);
  the textile cut was not repeated for 2022-23 or 2024-25.
- "Supported" and "transferred" mean the pre-specified criteria were met, not that a claim is established.
