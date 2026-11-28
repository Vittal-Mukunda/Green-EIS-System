"""Everything the site says, taken from the paper (paper/main.tex) and nothing else.

Every number here is copied from the paper, not recomputed; `tests/test_paper_site.py` checks that each
number in this file appears in main.tex. Change a number here only after it changes in the paper.
Ratios and ranges are kept as strings so that they print exactly as in the paper (1.00, not 1.0).
Wording is plain: the site explains the paper's findings to a reader who has not read it.
"""

from __future__ import annotations

TITLE = "Do small factories emit more per rupee?"
SUBTITLE = (
    "Factory size, emission intensity and the case for an emissions information system in Indian "
    "manufacturing"
)
AUTHORS = "Vittal Mukunda, Vel Varadan, Srujan N, Lavanya LB · RV College of Engineering, Bengaluru"

# ---- Overview ------------------------------------------------------------------------------------
CENTRAL_MESSAGE = (
    "Small factories are not more polluting per rupee than large factories in the same industry. Large "
    "factories, though, produce most of the emissions, so finding and improving the most polluting large "
    "plants would do the most good."
)
HEADLINE = [
    ("Same industry, small vs large", "1.00-1.05", "ratio in the three years; no clear difference"),
    ("All industries pooled", "2x", "large look twice as intensive: industry mix"),
    ("Electricity only", "16-22%", "more per rupee in small factories"),
    ("Above industry median", "about half", "of factories, in every size class"),
    ("Large factories", "91%", "of all tracked emissions"),
]
STUDY_AT_A_GLANCE = [
    ("Data", "India's Annual Survey of Industries, 2022-23, 2023-24 and 2024-25"),
    ("Factories", "48,366, 49,191 and 50,721 open registered factories"),
    ("Fuels", "Purchased electricity, coal and gas, as reported by the factory"),
    ("Measure", "tCO2e per Rs crore of output value (emission intensity)"),
]
QUICK_REVISION = [
    (
        "RQ1: Do small factories emit more per rupee than large ones in the same industry?",
        "No clear difference. Ratio 1.02, 1.05 and 1.00; every interval contains 1.",
    ),
    (
        "RQ2: How much of each size group's emissions lies above its industry benchmark?",
        "About half the factories in every group are above the median, but the excess is largest for "
        "large factories: 74-76% of their emissions.",
    ),
]

# ---- Research questions --------------------------------------------------------------------------
WHY = (
    "A common view holds that small factories are wasteful: old equipment, little energy management and no "
    "one whose job is to watch fuel bills. If that is so, policy should target small units. If large plants "
    "are as wasteful per rupee, the bigger gains lie where most emissions are, and the tool that finds them "
    "is an information system that compares each plant with its peers."
)
RQS = [
    (
        "RQ1",
        "Within the same industry, do small registered factories in India emit more per rupee of output than "
        "large ones?",
        "If two factories make similar products, does the smaller one produce more pollution for the money "
        "it earns?",
    ),
    (
        "RQ2",
        "How much of each size class's emissions lies above its industry's benchmark?",
        "Each factory is compared with the typical (median) factory of its own industry, like a pupil "
        "compared with the average of their own class. How many are above it, and by how much?",
    ),
]
HYPOTHESIS = (
    "H-S1: within the same industry, small factories emit more per rupee of output than large ones. "
    "Supported if the 95% interval of the small-to-large ratio lies above 1, contradicted if below 1, "
    "unresolved otherwise. Fixed before any figure for factories above 50 persons was computed."
)
CONTRIBUTIONS = [
    "A test, fixed in advance and run on three years of data, of whether small factories are more "
    "emission-intensive than large ones in the same industry.",
    "Benchmark headroom by size class: how many factories sit above their industry's benchmark, and how much "
    "of the emissions lies above it.",
    "An information-system design, GreenEIS, that reports each factory's intensity, its industry benchmark "
    "and its excess.",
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
    "We found no study that tests, within industries and over several years, whether small Indian factories "
    "emit more per rupee than large ones. Search on Crossref and OpenAlex, not a systematic review."
)

# ---- Method and data -----------------------------------------------------------------------------
STEPS = [
    ("Collect the data", "Annual Survey of Industries returns for 2022-23, 2023-24 and 2024-25."),
    (
        "Group factories by size",
        "Small: up to 50 persons. Medium: 51-249. Large: 250 or more.",
    ),
    (
        "Calculate emissions",
        "From reported purchased electricity, coal and gas, with Indian emission factors.",
    ),
    ("Calculate intensity", "Emissions divided by output value: tCO2e per Rs crore."),
    (
        "Compare within industry",
        "Small against large in the same industry, with a statistical model and bootstrap intervals.",
    ),
    (
        "Measure excess",
        "Each factory against its industry's median and 25th-percentile intensity.",
    ),
]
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
    ("Model", "ln(intensity) on size class, with industry fixed effects; ratio of small to large"),
    ("Interval", "Bootstrap resampling states, 1,000 draws"),
    (
        "Checks",
        "E1 electricity only; E2 little untracked fuel; E3 trimmed tails; E4 survey weights",
    ),
    ("Benchmark", "Industries with at least 10 factories; median or 25th percentile"),
]
FORMULA_X = r"X = \max\left(0,\; E - B\,Y\right)"
FORMULA_NOTE = (
    "Excess X. E: the factory's emissions from tracked inputs. Y: its output in Rs crore. B: the benchmark "
    "intensity of its industry (median, or the stricter 25th percentile)."
)

# ---- RQ1: small vs large -------------------------------------------------------------------------
RQ1_VERDICT = (
    "Not supported. Within the same industry, small factories emitted 2% more per rupee than large ones in "
    "2022-23, 5% more in 2023-24 and 0% in 2024-25, and every interval contains 1. The data cannot show that "
    "small factories pollute more."
)
RQ1_STATS = [
    ("2022-23", "1.02", "interval 0.89-1.15"),
    ("2023-24", "1.05", "interval 0.94-1.16"),
    ("2024-25", "1.00", "interval 0.90-1.11"),
]
POOLED_POINT = (
    "Comparing all industries together, large factories look about twice as intensive: 50-58 against 25-28 "
    "tCO2e per Rs crore. That is because large factories sit in heavier industries. The type of industry "
    "matters more than factory size."
)
BANDS = [
    # persons, factories, median, IQR, pooled, output share, emission share (2024-25)
    ("1-50", "19,817", "16.9", "6.5-46.3", "24.8", "2.5%", "1.3%"),
    ("51-100", "6,220", "16.1", "6.0-48.2", "27.1", "2.6%", "1.5%"),
    ("101-249", "11,500", "15.5", "6.1-41.7", "29.4", "10.3%", "6.5%"),
    ("250-999", "10,510", "15.7", "6.5-38.4", "35.4", "29.5%", "22.2%"),
    ("1,000+", "2,674", "17.3", "6.6-42.1", "58.4", "55.1%", "68.5%"),
]
BANDS_NOTE = (
    "Pooled = total emissions ÷ total output. The median factory does not get more intensive with size; the "
    "pooled figure does, because of the largest plants in heavy industries."
)
RATIOS = [
    # run, then (ratio, low, high) for each year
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
RATIOS_NOTES = [
    "A ratio above 1 means small factories emit more per rupee than large ones in the same industry.",
    "The intervals rule out a small-factory penalty above about 16% and a large-factory penalty above about 12%.",
    "The checks E2 to E4 leave every interval containing 1. Only electricity alone (E1) differs; see Other "
    "findings.",
]

# ---- RQ2: benchmark headroom ---------------------------------------------------------------------
RQ2_VERDICT = (
    "About half the factories in every size class are above their industry median. Large factories carry the "
    "largest excess, 74-76% of their emissions, and they emit 91% of the total, so most of the room for "
    "improvement is there."
)
HEADROOM = [
    # class, above median, excess at median, above 25th pct, excess at 25th pct
    ("Small", "51%", "59-60%", "74%", "78-79%"),
    ("Medium", "49%", "57-59%", "75%", "77-79%"),
    ("Large", "50%", "74-76%", "76-77%", "88-89%"),
]
HEADROOM_READ = [
    "Above: share of factories more intensive than the benchmark.",
    "Excess: emissions above the benchmark at the same output, as a share of the class's tracked emissions. "
    "Range over the three years; industries with at least 10 factories (31-32 per year).",
    "All classes together: 72-75% of tracked emissions lie above the median, 87-88% above the 25th percentile.",
]
HEADROOM_CAUTION = (
    "Excess is a gap to similar factories, not pollution proven to be avoidable. A factory above its benchmark "
    "may make a heavier product. The shares shrink if product mix within an industry really differs."
)

# ---- Other findings ------------------------------------------------------------------------------
ELECTRICITY = (
    "On purchased electricity alone, small factories emit 16-22% more per rupee than large ones in the same "
    "industry, with intervals above 1 in all three years; medium factories emit 0.89-0.90 times as much as "
    "large ones. One possible reason is that large plants generate part of their own electricity, which the "
    "survey records without a quantity. This could not be tested."
)
SHARES = [
    ("Large factories, output", "84-85%", "of all output"),
    ("Large factories, emissions", "91%", "of tracked emissions"),
    ("Small factories, output", "2.5-2.6%", "of all output"),
    ("Small factories, emissions", "1.3-1.4%", "of tracked emissions"),
]
SHARES_NOTE = "Factories of 1,000 or more persons alone give 55-57% of output and 68-70% of tracked emissions."
UNTRACKED = [
    ("Small", "18.6-19.3%"),
    ("Medium", "16.6-19.3%"),
    ("Large", "19.3-20.0%"),
]
UNTRACKED_NOTE = (
    "About a fifth of energy spend goes on fuels the survey gives without a quantity. The share is similar in "
    "every class, so missing fuels do not seem to tilt the comparison, but better monitoring is needed."
)
SPREAD = (
    "Within each size class, intensity differs by a factor of six to seven and a half between the 25th and "
    "75th percentile: the spread among similar factories is far larger than any size effect."
)

# ---- GreenEIS ------------------------------------------------------------------------------------
GREENEIS_INTRO = (
    "GreenEIS is the prototype emissions information system built in this project. Think of it as a health "
    "check for a factory's emissions: it says how the factory compares with similar factories."
)
GREENEIS_STEPS = [
    "Collect the factory's electricity, fuel, energy cost and output data, with the data class of each input "
    "(measured, estimated or default)",
    "Calculate greenhouse gas emissions with a factor library (value, unit, source, year) and a decimal engine",
    "Calculate emission intensity: emissions per Rs crore of output",
    "Compare it with the industry benchmark",
    "Show the excess above the benchmark, and where emissions and cost come from",
    "Give a what-if, recommendations and a one-page report",
]
DESIGN_LESSONS = [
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
FACTORS = [
    ("Grid electricity", "0.727 tCO2/MWh", "CEA, 2023-24, used for all three years"),
    ("Methane (CH4)", "28", "100-year warming potential"),
    ("Nitrous oxide (N2O)", "265", "100-year warming potential"),
]
CHECKS = [
    ("Worked example", "38.97 tCO2e", "four inputs, hand-calculated"),
    ("CSTEP table rebuilt", "43 of 56", "cells match"),
    ("Flagged, not corrected", "13", "cells that differ"),
]
PROTOTYPE_NOTE = (
    "A prototype. It has not been tested with users, and its effect on what factories do is unknown. In the "
    "paper the benchmark and excess are computed on the survey data; the data-entry interface does not yet "
    "show them. The system estimates; it does not certify."
)

# ---- Limitations ---------------------------------------------------------------------------------
LIMITS = [
    (
        "Limited fuel data",
        "Petrol, diesel, furnace oil, firewood and own-generated electricity are left out.",
    ),
    ("Reported data", "Quantities are what factories reported, not metered values."),
    ("Limited population", "Registered factories only; survey weights ignored in the main run."),
    ("Broad industries", "Two-digit industry codes; product mix can differ by size."),
    ("Output in rupees", "Value, not physical quantity, so prices enter the intensity."),
    ("No causal proof", "Size is not assigned; the study shows associations, not causes."),
    (
        "Not independent years",
        "The years share a survey and probably many factories: stability, not replication.",
    ),
    (
        "Benchmark is not potential",
        "Being above the benchmark does not mean all excess can be removed.",
    ),
    ("Prototype not tested", "GreenEIS has not been tested with users."),
]

# ---- Conclusion ----------------------------------------------------------------------------------
CONCLUSION = [
    "Small factories do not emit more per rupee than large factories in the same industry.",
    "The apparent doubling of intensity with size comes from industry mix.",
    "In every size class about half the factories are above their industry median.",
    "The excess is largest among large factories, which emit most of the total.",
    "A system that benchmarks each factory against its own industry would point to the most intensive large "
    "plants first.",
]
NEXT_STEPS = (
    "Physical output and finer industry codes, liquid fuels and own generation, and a field test of whether "
    "showing the benchmark leads factories to act."
)

# ---- Viva questions -----------------------------------------------------------------------------
QA = [
    (
        "What is the main objective?",
        "To test whether small factories emit more greenhouse gas per rupee of output than large ones in the "
        "same industry, and to measure how much emission lies above industry benchmarks.",
    ),
    (
        "What is the most important finding?",
        "Within the same industry, size makes no clear difference to emission intensity: the small-to-large "
        "ratio is 1.00-1.05 and every interval contains 1.",
    ),
    (
        "Why do large factories look twice as intensive overall?",
        "Because they sit in heavier industries. Pooled over all industries they emit 50-58 against 25-28 "
        "tCO2e per Rs crore, but within an industry the gap disappears.",
    ),
    (
        "Why do large factories matter most for cutting emissions?",
        "They emit 91% of tracked emissions, and their excess above the industry median is 74-76% of their "
        "emissions.",
    ),
    (
        "What is the difference between emission intensity and excess?",
        "Intensity is emissions per rupee of output. Excess is the emission above the industry benchmark at "
        "the same output.",
    ),
    (
        "What is GreenEIS?",
        "A prototype emissions information system that calculates a factory's emissions and intensity and "
        "compares them with its industry benchmark.",
    ),
    (
        "What is the one exception in the results?",
        "Electricity alone: small factories emit 16-22% more per rupee from purchased electricity. Large "
        "plants may generate some of their own power; this was not tested.",
    ),
    (
        "What is the practical use?",
        "It shows where to look first: the most intensive large plants in each industry. It does not show "
        "that a system reduces emissions.",
    ),
    (
        "What is the biggest limitation?",
        "Not all fuels are covered, quantities are reported rather than metered, and the study does not show "
        "that an information system actually cuts emissions.",
    ),
]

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
