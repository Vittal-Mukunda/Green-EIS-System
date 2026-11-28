"""Everything the site says, taken from the paper (paper/main.tex) and nothing else.

Every number here is copied from the paper, not recomputed; `tests/test_paper_site.py` checks that each
number in this file appears in main.tex. Change a number here only after it changes in the paper.
Wording is kept as short and plain as the paper allows.
"""

from __future__ import annotations

TITLE = "Trusting guessed numbers"
SUBTITLE = (
    "Calibrating data-provenance labels in an emissions information system, with evidence from small "
    "registered factories in India"
)
AUTHORS = "Vittal Mukunda, Vel Varadan, Srujan N, Lavanya LB · RV College of Engineering, Bengaluru"

# ---- Overview ------------------------------------------------------------------------------------
QUESTION = (
    "Each input is labelled measured, estimated or default, and each label carries a range. "
    "Do the labels predict real error? What ranges should they carry? Which input should be fixed first?"
)
SCOPE = (
    "About 24,000 registered factories of at most 50 persons per round, from three rounds of India's Annual "
    "Survey of Industries (2022-23 to 2024-25). Electricity, coal and gas. Reported, not metered, quantities. "
    "Informal units, metered data and liquid fuels are untested."
)
HEADLINE = [
    ("Estimated values", "6%", "median error, electricity (17-19% coal, LPG)"),
    ("Default values", "74-89%", "median error"),
    ("Assumed ranges", "78%", "of cases covered, target 90%"),
    ("Fitted ranges", "88-91%", "covered in the other two rounds"),
    ("Largest source", "96-97%", "still largest from bills alone"),
]
ANSWER = (
    "Labels are a sensible way to be honest about data quality, but their ranges must be set per fuel and "
    "tested on data. Ranges fitted on one round held in the round before and after; the assumed ranges did not."
)
CONTRIBUTIONS = [
    "A system design where every input carries a data class, and the footprint carries a trust index and a range.",
    "Per-fuel error ranges for two simple gap-filling rules, fitted on one round and tested on two others.",
    "Design lessons from an analysis fixed in advance and repeated unchanged on three rounds.",
]

# ---- Related work --------------------------------------------------------------------------------
CONTEXT = [
    ("Informal-sector emissions, 2015-16", "110 and 105", "million t CO2e, two national studies"),
    ("Brick-kiln coal", "26 vs 35-69", "million t, one estimate vs three earlier ones"),
    ("MSME audit", "66 units", "unit data kept confidential"),
]
STREAMS = [
    ("National estimates", "Sector emissions", "No checkable factory data"),
    ("Audits", "Measured data for chosen plants", "Costly, selective, can be biased"),
    (
        "Gap-filling rules",
        "Ways to estimate a missing quantity",
        "Their error per fuel in small Indian factories",
    ),
    (
        "Labels and uncertainty",
        "Scores, data-based factors, propagation rules",
        "Whether ranges match real error out of sample",
    ),
    ("Corporate accounting", "Firm data incomplete or inconsistent", "Ranges for a guessed input"),
]
CLOSEST = "Closest work: Ciroth et al. (2016), who also set quality-based uncertainty from data. We differ in three ways:"
DIFFERENCES = [
    "We measure error, not spread: each guess is compared with the same factory's reported quantity.",
    "We fit the 5th and 95th percentiles directly, not a lognormal.",
    "We test the ranges on other survey rounds.",
]
SEARCH_NOTE = (
    "We found no study that does this for small Indian factories. Search: about 35 queries, not a "
    "systematic review."
)

# ---- System --------------------------------------------------------------------------------------
PIPELINE = [
    "Input records: quantity, unit and data class (meter, bill or typical value)",
    "Factor library (value, unit, source, year) and a decimal engine give tCO2e per input",
    "Footprint with a trust index T and a range U, from the classes",
    "Hotspots and cost link, what-if, recommendations, one-page report",
]
FORMULA_T = r"T = \frac{1}{E}\sum_i E_i\, s_{c(i)}"
FORMULA_U = r"U = \frac{1}{E}\sqrt{\sum_i \left(E_i\, u_{c(i)}\right)^2} \qquad \text{reported as } E(1 \pm U)"
FORMULA_NOTE = (
    "E_i: emissions of input i. s: score and u: range of its class. U is the IPCC simple rule for a sum; it "
    "assumes uncorrelated errors under about 30% of the mean, which does not hold well here."
)
CLASSES = [
    ("Measured", "1.0", "±5%"),
    ("Estimated", "0.6", "±25%"),
    ("Default", "0.3", "±50%"),
]
CLASSES_NOTE = "Design choices, not calibrated. The paper tests the ranges."
FACTORS = [
    ("Grid electricity", "0.727 tCO2/MWh", "CEA, 2023-24, used for all three rounds"),
    ("Methane (CH4)", "28", "100-year warming potential"),
    ("Nitrous oxide (N2O)", "265", "100-year warming potential"),
]
CHECKS = [
    ("Worked example", "38.97 tCO2e", "trust index 0.72, range ±12.9%"),
    ("CSTEP table rebuilt", "43 of 56", "cells match"),
    ("Flagged, not corrected", "13", "furnace oil from 2012-13, naphtha all years, LPG 2015-16"),
]
NOT_TESTED = (
    "Hotspots, cost link, what-if and recommendations are not evaluated, and no user study was run. "
    "The system estimates; it does not certify."
)

# ---- Data and method -----------------------------------------------------------------------------
ROUNDS = ("2022-23", "2023-24", "2024-25")
SAMPLE = [
    ("Small factories", "24,350", "24,517", "24,866"),
    ("With 1+ usable input", "23,979", "24,154", "24,479"),
    ("With 2+ usable inputs", "2,438", "2,442", "2,257"),
    ("Electricity records", "23,928", "24,107", "24,431"),
    ("Coal records", "1,036", "978", "895"),
    ("Gas (as LPG) records", "1,544", "1,579", "1,461"),
    ("States", "35", "36", "36"),
]
DATA_NOTES = [
    "Open factories, at most 50 persons. Survey weights ignored.",
    "The reference is what the factory reported, not a metered value.",
    "Coal includes coke and charcoal; gas includes biogas and is read as LPG. Other fuels have no usable quantity.",
]
RULES = [
    ("Estimated", "Spend ÷ median price paid by other factories in the same state"),
    ("Default", "Median quantity per person in the same industry × the factory's persons"),
]
RULES_NOTE = "Both leave the factory out and need at least four others. Error = (guess - reported) ÷ reported."
PROFILES = [
    ("Bills only", "Electricity measured, fuels estimated"),
    ("Invoices main", "Electricity and largest fuel measured, others estimated"),
    ("Random mix", "Measured, estimated or default with chance 0.4, 0.4, 0.2"),
    ("Minimal", "Everything default"),
]
PROFILES_NOTE = (
    "Simulated behaviour, not observed owners. Each assumed ±range is read as a 90% interval."
)
TESTING = [
    "Five hypotheses, each with a fail condition, fixed before the first run.",
    "Intervals: bootstrap resampling states, 1,000 draws. p-values Holm-adjusted.",
    "Ranges: 5th to 95th percentile of reported ÷ guess, fitted on 2023-24, applied unchanged to the other "
    "rounds. A cell passes if coverage is 85-95% on at least 100 records.",
    "Nothing was changed after results were seen.",
]

# ---- Proxy errors (Table III, 2024-25) --------------------------------------------------------------
FUELS = ("Electricity", "Coal", "LPG")
ERRORS = [
    # fuel, records, estimated median, estimated 90th pct, default median, default 90th pct
    ("Electricity", "24,431", 5.8, 18.5, 73.6, 574),
    ("Coal", "895", 17.3, 66.3, 77.4, 917),
    ("LPG", "1,461", 18.8, 59.7, 86.7, 1592),
]
ERRORS_OTHER = (
    "Other rounds are within 3 points at the median: estimated 5.7-5.9% electricity, 17-18% coal, "
    "18-19% LPG; default 74%, 77-80%, 87-89%."
)
ERRORS_NOTE = "About 90% of records are electricity, so pooled figures mostly describe electricity."

# ---- Hypotheses (Table IV) -----------------------------------------------------------------------
HYP_SUMMARY = (
    "All five passed in every round and in both sensitivity runs (gas read as natural gas; up to 100 persons). "
    "Holm p = 0.005 in every main run, the floor for 1,000 draws, so read the effect sizes."
)
HYPOTHESES = [
    # id, claim, measure, three rounds
    (
        "H1",
        "Defaults err more than estimates",
        "Median error, est. / def. (%)",
        ("6.2 / 75.1", "6.2 / 74.8", "5.9 / 74.4"),
    ),
    (
        "",
        "",
        "Paired difference [95% CI]",
        ("0.66 [0.64, 0.69]", "0.66 [0.64, 0.68]", "0.65 [0.64, 0.67]"),
    ),
    (
        "H2",
        "Assumed ranges are wrong",
        "90th pct error, est. / def. (%)",
        ("21 / 593", "22 / 599", "22 / 617"),
    ),
    ("", "", "Coverage of 90% interval (%)", ("78.2", "78.1", "78.3")),
    (
        "H3",
        "Trust index tracks error",
        "Correlation, pooled / random mix",
        ("-0.97 / -0.92", "-0.97 / -0.92", "-0.97 / -0.93"),
    ),
    ("", "", "2+ inputs: index / default share", ("-0.77 / 0.65", "-0.79 / 0.68", "-0.81 / 0.67")),
    (
        "H4",
        "Largest source stays largest",
        "Kept, bills only (%) [95% CI]",
        ("96.7 [95.7, 97.6]", "96.4 [95.4, 97.3]", "96.7 [95.8, 97.6]"),
    ),
    ("", "", "Kept, lead under 10 points / other (%)", ("76 / 98", "57 / 98", "67 / 98")),
    ("", "", "Factories, thin lead / all", ("125 / 2,412", "108 / 2,411", "111 / 2,228")),
    (
        "H5",
        "Fix the largest source first",
        "Error cut: largest / lowest trust / random",
        ("0.139 / 0.097 / 0.077", "0.158 / 0.096 / 0.085", "0.128 / 0.039 / 0.069"),
    ),
    (
        "",
        "",
        "Margin [95% CI]",
        ("0.042 [0.015, 0.063]", "0.062 [0.010, 0.088]", "0.059 [0.030, 0.100]"),
    ),
    ("", "", "Factories (states)", ("92 (18)", "67 (16)", "49 (13)")),
]
HYP_NOTES = [
    (
        "H1, H2",
        "Defaults: 90th-percentile error 593-617% against an assumed 50%. Coverage 78%: 97-98% bills only, 83% random mix, 32% all default.",
    ),
    (
        "H3",
        "Mostly structural: nine in ten factories have one input. With 2+ inputs the index (-0.77 to -0.81) beats the default share (0.65-0.68). Exploratory.",
    ),
    ("H4", "Kept in 96-97%, but only 57-76% when the lead is under ten points."),
    (
        "H5",
        "Largest-first won every round, but on only 49-92 factories, and in effect against a random choice. Suggestive.",
    ),
]

# ---- Ranges (Table V) ----------------------------------------------------------------------------
RANGES = [
    # input, fitted range, 2022-23 coverage (CI), 2024-25 coverage (CI), placeholder 2022-23, placeholder 2024-25
    ("Electricity, estimated", "0.82-1.18", 90.6, "86.8-93.9", 89.6, "85.1-92.9", 95, 95),
    ("Electricity, default", "0.07-10.1", 90.3, "88.8-91.4", 90.1, "88.6-91.3", 32, 32),
    ("Coal, estimated", "0.55-1.92", 90.4, "81.8-95.3", 87.9, "80.1-92.9", 63, 63),
    ("Coal, default", "0.05-12.8", 90.0, "84.3-95.1", 89.4, "83.3-93.3", 27, 30),
    ("LPG, estimated", "0.59-2.05", 89.3, "81.7-94.2", 90.1, "84.5-93.0", 65, 65),
    ("LPG, default", "0.03-21.3", 89.2, "85.9-92.7", 89.6, "86.9-92.6", 22, 23),
]
RANGES_SUMMARY = (
    "Fitted on 2023-24 and applied unchanged: all six cells landed within 85-95%. "
    "The assumed ranges covered 22-65%, except estimated electricity (95%)."
)
RANGES_NOTES = [
    "Range = reported ÷ guess holds for 90% of records. Coverage in % with bootstrap 95% interval.",
    "Electricity and default cells stay in the band in 92-100% of bootstrap draws; estimated coal and LPG in only 80-96%.",
    "Coal cells rest on 21-28 states.",
    "Fitted upper ends for estimated coal and LPG (1.92, 2.05) sit below each test round's own 95th percentile (2.11-2.31).",
]

# ---- Robustness ----------------------------------------------------------------------------------
SCORES_NOTE = "Other trust scores (1.0/0.8/0.5 and 1.0/0.4/0.1): H2, H4 and H5 unchanged; H3 moves by at most 0.01."
MULTIPLIERS = [("× 0.5", "71%"), ("× 1", "78%"), ("× 2", "90%"), ("× 3", "92%"), ("× 5", "94-95%")]
MULTIPLIER_NOTE = (
    "Doubling reaches 90% on average, but 99% for bills only and 69-70% when everything is default "
    "(82% even at × 5). One multiplier fixes the average, not the structure."
)
DEFAULTS_NOTE = (
    "Scaling defaults by output or fixed assets instead of headcount: median error still 60-93%. "
    "Output's error was 0.907 of headcount's against a bar of 0.9, so headcount was kept."
)
SCRUTINY = [
    ("Rate outside ½-2× state median", "0.4%", "7-10%"),
    ("State's records sharing one rate", "12-14%", ""),
]
SCRUTINY_NOTES = [
    "Survey officers must justify unusual rates. The flag for standardised rates fired for electricity in all "
    "three rounds (coal in 2022-23). Tariffs would look the same, so editing cannot be ruled out.",
    "If editing removed a further 5% or 10% of extreme records, coverage would fall from about 90% to 84-86% "
    "or 80-82%. Electricity errors may be understated.",
]

# ---- Lessons and limits --------------------------------------------------------------------------
LESSONS = [
    (
        "Use per-fuel, per-class ranges, as multiples",
        "Reported was 0.82-1.18 × an electricity estimate and about 0.6-2.0 × a coal or LPG estimate. A headcount default is only an order-of-magnitude guess.",
    ),
    (
        "Combine ranges by simulation",
        "Monte Carlo instead of the simple formula, sampling shared prices together. Proposed, not tested.",
    ),
    (
        "Show how much rests on defaults",
        "Coverage fell to 32% when every input was default. Warn when defaults dominate.",
    ),
    (
        "Capture electricity bills first",
        "The best estimate, and about 83% of 2023-24 emissions. Subject to the editing caveat.",
    ),
    ("Flag thin leads", "Say when the top source leads by under ten points."),
    (
        "Do not oversell a priority rule",
        "Largest-first looks best, but on under 100 factories per round, against a random choice.",
    ),
]
LIMITS = [
    (
        "Population",
        "Registered factories (smallest about 10 workers); informal units untested; weights ignored.",
    ),
    ("Reference", "Reported, not metered; includes reporting errors and edits."),
    ("Proxies", "Ranges belong to two rules and simulated behaviour."),
    (
        "Independence",
        "Rounds share a survey and probably many factories: stability, not replication.",
    ),
    ("Clusters", "Coal and LPG cells rest on 21-32 states."),
    ("Fuels", "Liquid fuels and firewood absent."),
    ("Few inputs", "At most three per factory; only 9-10% have two or more."),
    ("Scores", "Trust scores stay uncalibrated; only ranges are calibrated."),
    ("System", "Not tested with users, buyers or lenders."),
    ("Literature", "The search was limited."),
]
NEXT_STEPS = (
    "Next: audited or metered units, liquid fuels and firewood, a full comparison with pedigree-matrix "
    "calibration, and a usability study with unit owners and lenders."
)

# ---- References (the paper's bibliography, in its order) -------------------------------------------
REFERENCES = [
    'M. R. Ananthakumar and N. Roshna, "Greenhouse gas emissions from the informal sector in India," CSTEP, Bengaluru, 2018.',
    'T. Biswas, K. Ganesan and V. Gupta, "Greenhouse gases emission estimates for the informal manufacturing industry of India," CEEW, New Delhi, Issue Brief, May 2018.',
    'CSTEP, "Scope for deep decarbonisation in the MSME manufacturing sector," Rep. CSTEP-RR-2024-03, Jun. 2024.',
    'B. P. Weidema and M. S. Wesnæs, "Data quality management for life cycle inventories," J. Cleaner Prod., vol. 4, no. 3-4, pp. 167-174, 1996.',
    'A. Ciroth, S. Muller, B. Weidema and P. Lesage, "Empirically based uncertainty factors for the pedigree matrix in ecoinvent," Int. J. Life Cycle Assess., vol. 21, no. 9, pp. 1338-1348, 2016.',
    'N. Ryan, "Energy productivity and energy demand: Experimental evidence from Indian manufacturing plants," NBER Working Paper 24619, May 2018.',
    'E. Duflo, M. Greenstone, R. Pande and N. Ryan, "Truth-telling by third-party auditors and the response of polluting firms," Quart. J. Econ., vol. 128, no. 4, pp. 1499-1545, 2013.',
    'B. Goldar and P. Majumder, "Spatial heterogeneity in carbon emissions intensity and the role of foreign direct investment," Climate Change Econ., vol. 16, no. 3, 2025.',
    'M. Rentschler et al., "Organizational data readiness for corporate carbon footprint calculation," Cleaner Environ. Syst., vol. 22, Art. no. 100501, 2026.',
    'K. Halat, S. Childe, N. Golding and J. Summerscales, "Scope 3 carbon emissions assessment for manufacturing SMEs," Corp. Soc. Responsib. Environ. Manag., vol. 33, no. 5, pp. 6302-6321, 2026.',
    'J. Gibson and S. Rozelle, "Prices and unit values in poverty measurement and tax reform analysis," World Bank Econ. Rev., vol. 19, no. 1, pp. 69-97, 2005.',
    'J. Oh and D. Min, "Prediction of energy consumption for manufacturing SMEs considering industry characteristics," Energy, vol. 300, Art. no. 131621, 2024.',
    'P. Hou, J. Cai, S. Qu and M. Xu, "Estimating missing unit process data in life cycle assessment using a similarity-based approach," Environ. Sci. Technol., vol. 52, no. 9, pp. 5259-5267, 2018.',
    'B. Zhao, C. Shuai, P. Hou, S. Qu and M. Xu, "Estimation of unit process data for life cycle assessment using a decision tree-based approach," Environ. Sci. Technol., vol. 55, no. 12, pp. 8439-8446, 2021.',
    'S. Muller et al., "The application of the pedigree approach to the distributions foreseen in ecoinvent v3," Int. J. Life Cycle Assess., vol. 21, no. 9, pp. 1327-1337, 2016.',
    "J. Penman et al., Eds., Good Practice Guidance and Uncertainty Management in National Greenhouse Gas Inventories, IPCC, 2000.",
    'L. Klaßen and C. Stoll, "Harmonizing corporate carbon footprints," Nat. Commun., vol. 12, 2021.',
    'T. Busch, M. Johnson and T. Pioch, "Corporate carbon performance data: Quo vadis?" J. Ind. Ecol., vol. 26, no. 1, pp. 350-363, 2022.',
    'Central Electricity Authority, "CO2 baseline database for the Indian power sector, user guide, version 20.0," Dec. 2024.',
    'MoSPI, "Annual Survey of Industries 2022-23, 2023-24 and 2024-25: Unit-level data," National Data Archive, microdata.gov.in.',
    'B. Efron, "Bootstrap methods: Another look at the jackknife," Ann. Statist., vol. 7, no. 1, pp. 1-26, 1979.',
    'C. A. Field and A. H. Welsh, "Bootstrapping clustered data," J. Roy. Statist. Soc. B, vol. 69, no. 3, pp. 369-390, 2007.',
    'S. Holm, "A simple sequentially rejective multiple test procedure," Scand. J. Statist., vol. 6, no. 2, pp. 65-70, 1979.',
]
DATA_CREDIT = (
    "ASI unit-level data: MoSPI National Data Archive. Only aggregate results are shown; unit-level data are "
    "not redistributed."
)
