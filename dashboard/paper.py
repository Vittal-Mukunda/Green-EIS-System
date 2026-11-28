"""Everything the site says, taken from the paper (paper/main.tex) and nothing else.

Every number here is copied from the paper, not recomputed; `tests/test_paper_site.py` checks that each
number in this file appears in main.tex. Change a number here only after it changes in the paper.
Ratios are kept as strings so that they print exactly as in the paper (1.00, not 1.0).
Wording is kept as short and plain as the paper allows.
"""

from __future__ import annotations

TITLE = "Do small factories emit more per rupee?"
SUBTITLE = (
    "Factory size, emission intensity and the case for an emissions information system in Indian "
    "manufacturing"
)
AUTHORS = "Vittal Mukunda, Vel Varadan, Srujan N, Lavanya LB · RV College of Engineering, Bengaluru"

# ---- Overview ------------------------------------------------------------------------------------
QUESTION = (
    "Within the same industry, do small factories emit more per rupee of output than large ones? And how "
    "much emission lies above each industry's benchmark, the gap an information system would show?"
)
SCOPE = (
    "About 48,000 to 51,000 open registered factories per round, from three rounds of India's Annual Survey "
    "of Industries (2022-23 to 2024-25). Purchased electricity, coal and gas. Reported, not metered, "
    "quantities. Liquid fuels and own generation are left out."
)
HEADLINE = [
    ("All industries pooled", "2x", "large vs small: 50-58 against 25-28 t per Rs crore"),
    ("Same industry", "1.00-1.05", "small vs large ratio; interval contains 1 every round"),
    ("Electricity only", "16-22%", "more per rupee in small factories"),
    ("Above industry median", "74-76%", "of large factories' emissions"),
    ("Large factories", "91%", "of tracked emissions"),
]
ANSWER = (
    "No. Within an industry, small factories emit about as much per rupee as large ones; the pooled doubling "
    "is industry mix. The spread among peers is far larger than any size effect, and most of the emission "
    "above the industry median is in large factories."
)
CONTRIBUTIONS = [
    "A test, fixed in advance and run on three rounds, of whether small factories are more emission-intensive "
    "than large ones in the same industry.",
    "Benchmark headroom by size class: how many factories sit above their industry's benchmark, and how much "
    "of the emissions lies above it.",
    "An information-system design that reports each factory's intensity, its industry benchmark and its excess.",
]

# ---- Related work --------------------------------------------------------------------------------
CONTEXT = [
    ("Brick-kiln coal", "26 vs 35-69", "million t, one estimate vs three earlier ones"),
    ("MSME audit", "66 units", "unit data kept confidential"),
]
STREAMS = [
    ("National estimates", "Top-down sector emissions", "No factory-level figure"),
    ("Audits", "Measured data for chosen units", "Unit data confidential; can be biased"),
    (
        "Plant intensity from ASI",
        "CO2 intensity across space and with foreign investment",
        "Size within an industry",
    ),
    (
        "SME energy efficiency",
        "Barriers, drivers, management practices",
        "Intensity by size in Indian data",
    ),
    ("Energy benchmarking", "Comparing a plant with comparable plants", "Headroom by size class"),
    (
        "Corporate carbon data",
        "Incomplete or inconsistent firm data",
        "What a peer comparison would show",
    ),
]
SEARCH_NOTE = (
    "We found no study that tests, within industries and over several rounds, whether small Indian factories "
    "emit more per rupee than large ones. Search on Crossref and OpenAlex, not a systematic review."
)

# ---- System --------------------------------------------------------------------------------------
PIPELINE = [
    "Input records: quantity, unit and data class; output value of the period",
    "Factor library (value, unit, source, year) and a decimal engine give tCO2e per input",
    "Intensity I = E / Y against the industry benchmark B",
    "Excess max(0, E - B·Y), hotspots and cost link, what-if, one-page report",
]
FORMULA_X = r"X = \max\left(0,\; E - B\,Y\right)"
FORMULA_NOTE = (
    "E: the factory's emissions from tracked inputs. Y: its output in Rs crore. B: the benchmark intensity of "
    "its industry, the median or the stricter 25th percentile."
)
EXCESS_NOTE = (
    "The excess is a gap to peers, not a measured saving: it says where to look, not what can be cut. "
    "In the paper it is computed on the survey data; the data-entry interface does not yet show it."
)
FACTORS = [
    ("Grid electricity", "0.727 tCO2/MWh", "CEA, 2023-24, used for all three rounds"),
    ("Methane (CH4)", "28", "100-year warming potential"),
    ("Nitrous oxide (N2O)", "265", "100-year warming potential"),
]
CHECKS = [
    ("Worked example", "38.97 tCO2e", "four inputs, hand-calculated"),
    ("CSTEP table rebuilt", "43 of 56", "cells match"),
    ("Flagged, not corrected", "13", "cells that differ"),
]
NOT_TESTED = (
    "Hotspots, cost link, what-if and recommendations are not evaluated, and no user study was run. "
    "The system estimates; it does not certify."
)

# ---- Data and method -----------------------------------------------------------------------------
ROUNDS = ("2022-23", "2023-24", "2024-25")
SAMPLE = [
    ("All factories", "48,366", "49,191", "50,721"),
    ("Small (up to 50 persons)", "19,755", "19,744", "19,817"),
    ("Medium (51-249)", "16,867", "17,044", "17,720"),
    ("Large (250 or more)", "11,744", "12,403", "13,184"),
    ("Industry divisions", "36", "36", "38"),
    ("States", "35", "36", "36"),
]
DATA_NOTES = [
    "Open factories with output and at least one of purchased electricity, coal or gas. Survey weights "
    "ignored in the main run.",
    "Quantities are what the factory reported, not metered values. Gas is read as LPG.",
    "Petrol, diesel, furnace oil, other fuels and own-generated electricity have no usable quantity and are "
    "left out.",
]
METHOD = [
    ("Intensity", "tCO2e per Rs crore of output value"),
    ("Test", "ln(intensity) on size class, with industry fixed effects; ratio of small to large"),
    ("Interval", "Bootstrap resampling states, 1,000 draws"),
    (
        "Decision",
        "Supported if the interval is above 1, contradicted if below 1, otherwise unresolved",
    ),
    ("Headroom", "Industries with at least 10 factories; benchmark = median or 25th percentile"),
]
METHOD_NOTE = (
    "The hypothesis, its decision rule and four sensitivity runs were fixed before any figure for factories "
    "above 50 persons was computed."
)

# ---- Size and intensity (Table II, 2024-25) ------------------------------------------------------
BANDS = [
    # persons, factories, median, IQR, pooled, output share, emission share
    ("1-50", "19,817", "16.9", "6.5-46.3", "24.8", "2.5%", "1.3%"),
    ("51-100", "6,220", "16.1", "6.0-48.2", "27.1", "2.6%", "1.5%"),
    ("101-249", "11,500", "15.5", "6.1-41.7", "29.4", "10.3%", "6.5%"),
    ("250-999", "10,510", "15.7", "6.5-38.4", "35.4", "29.5%", "22.2%"),
    ("1,000+", "2,674", "17.3", "6.6-42.1", "58.4", "55.1%", "68.5%"),
]
BANDS_SUMMARY = (
    "Pooled intensity roughly doubles from small to large factories (25-28 against 50-58 t per Rs crore over "
    "the three rounds). The median factory shows no such rise."
)
BANDS_NOTES = [
    "Pooled = total emissions ÷ total output. The largest plants drive it: factories of 1,000+ persons give "
    "55-57% of output and 68-70% of tracked emissions.",
    "Large factories: 84-85% of output and 91% of tracked emissions. Small: 2.5-2.6% of output and 1.3-1.4% "
    "of emissions.",
    "Medians in the three rounds: 16.9-18.6 small, 15.6-16.7 medium, 16.0-16.8 large.",
]

# ---- Within industry (Table III) -----------------------------------------------------------------
RATIOS = [
    # run, then (ratio, low, high) for each round
    ("Main", ("1.02", "0.89", "1.15"), ("1.05", "0.94", "1.16"), ("1.00", "0.90", "1.11")),
    (
        "E1 electricity only",
        ("1.20", "1.08", "1.34"),
        ("1.22", "1.11", "1.35"),
        ("1.16", "1.05", "1.28"),
    ),
    (
        "E2 untracked under 10%",
        ("1.01", "0.89", "1.16"),
        ("1.07", "0.95", "1.20"),
        ("1.07", "0.96", "1.20"),
    ),
    (
        "E3 trim 1% tails",
        ("1.01", "0.91", "1.11"),
        ("1.03", "0.94", "1.12"),
        ("0.99", "0.90", "1.09"),
    ),
    (
        "E4 survey weights",
        ("1.03", "0.89", "1.18"),
        ("1.04", "0.93", "1.18"),
        ("0.99", "0.87", "1.13"),
    ),
    (
        "Medium vs large",
        ("0.99", "0.88", "1.14"),
        ("1.00", "0.90", "1.15"),
        ("0.97", "0.88", "1.11"),
    ),
]
RATIOS_SUMMARY = (
    "Small factories are 2%, 5% and 0% more intensive than large ones in the same industry, and every interval "
    "contains 1. The hypothesis is unresolved in all three rounds."
)
RATIOS_NOTES = [
    "The intervals rule out a small-factory penalty above about 16% and a large-factory penalty above about 12%.",
    "Only electricity alone differs: small factories emit 16-22% more per rupee from purchased electricity. "
    "Large plants may generate part of their own power, which the survey gives without a quantity; untested.",
    "Untracked fuels take a similar share of energy spend in every class: 18.6-19.3% small, 16.6-19.3% medium, "
    "19.3-20.0% large.",
]

# ---- Benchmark headroom (Table IV) ---------------------------------------------------------------
HEADROOM = [
    # class, above median, excess at median, above 25th pct, excess at 25th pct
    ("Small", "51%", "59-60%", "74%", "78-79%"),
    ("Medium", "49%", "57-59%", "75%", "77-79%"),
    ("Large", "50%", "74-76%", "76-77%", "88-89%"),
]
HEADROOM_SUMMARY = (
    "In every class about half the factories sit above their industry median. The emission above it is "
    "59-60% of small factories' total and 74-76% of large factories'. Large factories emit 91% of the total, "
    "so most of the headroom is there."
)
HEADROOM_NOTES = [
    "Range over the three rounds. Excess = emissions above the benchmark at the same output, as a share of "
    "the class's tracked emissions. Industries with at least 10 factories (31-32 per round).",
    "Within each class, intensity varies by a factor of six to seven and a half between the 25th and 75th "
    "percentile.",
    "All classes together: 72-75% of tracked emissions lie above the median, 87-88% above the 25th percentile.",
    "These shares measure how unequal intensity is among peers. They shrink if product mix within an industry "
    "really differs.",
]

# ---- Lessons and limits --------------------------------------------------------------------------
FINDINGS = [
    (
        "Small is not dirtier per rupee",
        "Within an industry, no sign that small factories emit more per rupee; a gap above about 16% either "
        "way is ruled out. The pooled doubling reflects industry mix.",
    ),
    (
        "Where an information system pays",
        "Peer spread dwarfs any size effect, and the excess is largest among large factories. A system that "
        "benchmarks each factory against its industry points first to the most intensive large plants. "
        "A design argument, not a result.",
    ),
]
LESSONS = [
    ("Compare within an industry", "An intensity alone mostly reflects what a factory makes."),
    (
        "Report intensity per rupee and excess in tonnes",
        "A small factory can be far above its benchmark yet small in tonnes.",
    ),
    (
        "Show the data behind each number",
        "About a fifth of energy spend is on fuels without a quantity; say what a footprint omits.",
    ),
    ("Treat the excess as a question", "It is a prompt for an audit, not a verdict."),
]
LIMITS = [
    ("Population", "Registered factories only; survey weights ignored in the main run."),
    ("Reference", "Reported, not metered."),
    (
        "Fuels",
        "Liquid fuels, firewood and own generation absent; about a fifth of energy spend untracked.",
    ),
    ("Industry", "Two-digit divisions are broad; product mix can differ by size."),
    ("Output", "Value, not physical quantity, so prices enter the intensity."),
    ("Causation", "Size is not assigned; associations only."),
    (
        "Independence",
        "Rounds share a survey and probably many factories: stability, not replication.",
    ),
    ("Headroom", "A statistic of peers, not a technical potential."),
    ("System", "Not tested with users; benchmark and excess not yet in the interface."),
]
NEXT_STEPS = (
    "Next: physical output and finer industry codes, liquid fuels and own generation, and a field test of "
    "whether showing the benchmark leads factories to act."
)

# ---- References (the paper's bibliography, in its order) -------------------------------------------
REFERENCES = [
    'M. R. Ananthakumar and N. Roshna, "Greenhouse gas emissions from the informal sector in India," CSTEP, Bengaluru, 2018.',
    'T. Biswas, K. Ganesan and V. Gupta, "Greenhouse gases emission estimates for the informal manufacturing industry of India," CEEW, New Delhi, Issue Brief, May 2018.',
    'CSTEP, "Scope for deep decarbonisation in the MSME manufacturing sector," Rep. CSTEP-RR-2024-03, Jun. 2024.',
    'B. Goldar and P. Majumder, "Spatial heterogeneity in carbon emissions intensity and the role of foreign direct investment," Climate Change Econ., vol. 16, no. 3, 2025.',
    'A. Trianni, E. Cagno and S. Farné, "Barriers, drivers and decision-making process for industrial energy efficiency: A broad study among manufacturing small and medium-sized enterprises," Appl. Energy, vol. 162, pp. 1537-1551, 2016.',
    'P. Thollander and M. Ottosson, "Energy management practices in Swedish energy-intensive industries," J. Cleaner Prod., vol. 18, no. 12, pp. 1125-1133, 2010.',
    'N. Ryan, "Energy productivity and energy demand: Experimental evidence from Indian manufacturing plants," NBER Working Paper 24619, May 2018.',
    'J. Ke, L. Price, M. McNeil, N. Z. Khanna and N. Zhou, "Analysis and practices of energy benchmarking for industry from the perspective of systems engineering," Energy, vol. 54, pp. 32-44, 2013.',
    'M. Rentschler et al., "Organizational data readiness for corporate carbon footprint calculation," Cleaner Environ. Syst., vol. 22, Art. no. 100501, 2026.',
    'K. Halat, S. Childe, N. Golding and J. Summerscales, "Scope 3 carbon emissions assessment for manufacturing SMEs," Corp. Soc. Responsib. Environ. Manag., vol. 33, no. 5, pp. 6302-6321, 2026.',
    'L. Klaßen and C. Stoll, "Harmonizing corporate carbon footprints," Nat. Commun., vol. 12, 2021.',
    'T. Busch, M. Johnson and T. Pioch, "Corporate carbon performance data: Quo vadis?" J. Ind. Ecol., vol. 26, no. 1, pp. 350-363, 2022.',
    'E. Duflo, M. Greenstone, R. Pande and N. Ryan, "Truth-telling by third-party auditors and the response of polluting firms," Quart. J. Econ., vol. 128, no. 4, pp. 1499-1545, 2013.',
    'B. P. Weidema and M. S. Wesnæs, "Data quality management for life cycle inventories," J. Cleaner Prod., vol. 4, no. 3-4, pp. 167-174, 1996.',
    'Central Electricity Authority, "CO2 baseline database for the Indian power sector, user guide, version 20.0," Dec. 2024.',
    'MoSPI, "Annual Survey of Industries 2022-23, 2023-24 and 2024-25: Unit-level data," National Data Archive, microdata.gov.in.',
    'B. Efron, "Bootstrap methods: Another look at the jackknife," Ann. Statist., vol. 7, no. 1, pp. 1-26, 1979.',
    'C. A. Field and A. H. Welsh, "Bootstrapping clustered data," J. Roy. Statist. Soc. B, vol. 69, no. 3, pp. 369-390, 2007.',
]
DATA_CREDIT = (
    "ASI unit-level data: MoSPI National Data Archive. Only aggregate results are shown; unit-level data are "
    "not redistributed."
)
