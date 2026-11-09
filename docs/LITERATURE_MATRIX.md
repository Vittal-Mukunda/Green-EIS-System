# Literature matrix for Section II of the paper (2026-11-09)

Built in answer to a review of the literature review (rated 6.5/10: sources right, engagement too thin). Every row
was checked against Crossref or OpenAlex; the "Read" column says how far. Nothing here is cited for more than was
read: a source read only as metadata is described in the paper by its title alone.

Read levels: **full** (whole text read), **abstract** (abstract read from Crossref, OpenAlex, Semantic Scholar or
the publisher), **title** (metadata only; the abstract is not public in any index tried).

**Cut for the six-page limit (later on 2026-11-09).** Rows 11, 14, 16, 19, 20 and 22 below (Andersson et al.,
Nguyen et al., Weidema 1998, Muller, Lesage and Samson, Kuo et al., Lloyd and Ries) were removed from the paper to
fit six pages; four of them were cited by title only. Fig. 2 (coverage bars, a repeat of Table V) was removed too.
The paper now has 23 references.

## Cited in the paper (before the six-page cut)

| # | Source | Stream | What it does (as read) | Relation to this study | Read |
|---|---|---|---|---|---|
| 1 | Ananthakumar and Roshna (CSTEP 2018) | National estimates | Informal-sector emissions from fuel supply; about 110 MtCO2e for 2015-16 | Motivation; source of the fuel factors | full |
| 2 | Biswas, Ganesan and Gupta (CEEW 2018) | National estimates | Emissions from survey-based labour inputs; about 105 MtCO2e; brick-coal comparison 26 vs 35-69 Mt | Motivation; shows fuel-level disagreement | full |
| 3 | CSTEP (2024), CSTEP-RR-2024-03 | Audits | 66 units in seven clusters audited by BEE-certified auditors with instruments; unit reports kept confidential | Audits exist but are selective and not public | full text, figures not |
| 4 | Ryan (2018), NBER WP 24619 | Audits | Field experiment offering energy consulting to energy-intensive Indian plants | Audited energy data exist for chosen plants | abstract |
| 5 | Duflo, Greenstone, Pande and Ryan (2013), QJE | Audits | Third-party auditors paid by plants reported emissions just below the standard; true emissions higher | Audit figures are not automatically a reference | abstract |
| 6 | Goldar and Majumder (2025), Climate Change Econ. | Survey data | Plant-level ASI 2014-15 to 2018-19 used to estimate plant CO2 intensity | Same data family | abstract |
| 7 | Rentschler et al. (2026), Cleaner Environ. Syst. | Corporate accounting | Footprint reliability limited by incomplete or insufficiently specific data; 17 company projects | Data-quality problem in firms | abstract |
| 8 | Halat et al. (2026), CSR & Environ. Manag. | Corporate accounting | SME case studies: estimation methods hinder Scope 3 accuracy, hotspots still identifiable | Supports the hotspot question (H4) | abstract |
| 9 | Gibson and Rozelle (2005), World Bank Econ. Rev. | Gap-filling rules | Unit values (spend / quantity) used as price proxies give substantial biases | The estimated rule is the unit-value identity in reverse | abstract |
| 10 | Oh and Min (2024), Energy | Gap-filling rules | Predicts manufacturing-SME energy consumption from industry characteristics | Benchmark-type estimation (default rule) | title |
| 11 | Andersson, Arfwidsson and Thollander (2018), J. Cleaner Prod. | Gap-filling rules | Benchmarks SME energy performance with an efficiency index from an audit programme | Benchmark-type estimation | title |
| 12 | Hou, Cai, Qu and Xu (2018), ES&T | Gap-filling rules | Missing LCI unit-process data estimated from similar processes; checked against withheld values; accuracy falls as missingness rises | Closest analogue of our leave-one-out validation | abstract |
| 13 | Zhao et al. (2021), ES&T | Gap-filling rules | Decision-tree estimation of missing unit-process data from known flows | Same family | abstract |
| 14 | Nguyen, Diaz-Rainey and Kuruppuarachchi (2021), Energy Econ. | Gap-filling rules | Machine-learning prediction of corporate carbon footprints | Same family, firm level | title |
| 15 | Weidema and Wesnæs (1996), J. Cleaner Prod. | Quality labels | Data-quality indicators for LCI; origin of the pedigree matrix | Origin of the label idea | title (described in 17) |
| 16 | Weidema (1998), Int. J. LCA | Quality labels | Multi-user test of the matrix; ecoinvent 3 largely reverts to this revised version (per 17) | The label scheme was itself refined by testing | title (described in 17) |
| 17 | Ciroth, Muller, Weidema and Lesage (2016, online 2013), Int. J. LCA | Uncertainty calibration | Empirical uncertainty factors for pedigree scores: data sets grouped by score, GSD per group, ratio to best group; sources GEMIS, E-PRTR, NATS, TREMOD, GREET; factors at most 2.80; non-qualified estimate candidate above 50 dropped; generic defaults, case-specific analysis preferable | Closest precedent; we measure paired error not spread, fit distribution-free quantiles, test out of sample, per fuel | full |
| 18 | Muller et al. (2016, online 2014), Int. J. LCA | Uncertainty calibration | Extends the pedigree approach from lognormal to the other ecoinvent v3 distributions via the coefficient of variation; formulas checked against 10,000-run Monte Carlo; lognormal additional uncertainty named as a limitation | Validation is of formulas, not against data | full |
| 19 | Muller, Lesage and Samson (2016), Int. J. LCA | Uncertainty calibration | Algorithm to update uncertainty factors with new information | Updating factors (we refit per round) | title |
| 20 | Kuo et al. (2015), Int. J. Precis. Eng. Manuf.-Green Tech. | Quality labels | Data-quality indicator applied to carbon and water footprints | Labels outside LCA databases | title |
| 21 | Penman et al. (IPCC 2000), GPG | Uncertainty propagation | Chapter 6: Rule A (Eq. 6.3) for sums, valid for uncorrelated errors with SD below about 30% of the mean; Tier 2 Monte Carlo | Our Eq. (2) is Rule A; recommends Monte Carlo for skewed ranges | chapter 6 full |
| 22 | Lloyd and Ries (2007), J. Ind. Ecol. | Uncertainty propagation | Survey of quantitative uncertainty approaches in LCA; Monte Carlo and fuzzy sets in few studies | Context for propagation | abstract |
| 23 | Klaaßen and Stoll (2021), Nat. Commun. | Corporate accounting | Harmonises Scope 3; corporate reports omit half of emissions in the tech sector | Firm data incomplete | abstract |
| 24 | Busch, Johnson and Pioch (2022), J. Ind. Ecol. | Corporate accounting | Carbon data inconsistent across providers; third-party estimates less consistent than reported data | Estimated vs reported, at firm level | abstract |

Also cited for data and methods: CEA v20.0 (read), ASI unit-level data (used), Efron (1979), Field and Welsh (2007)
(abstract), Holm (1979) (secondary listing only).

## Evaluated, not cited

| Source | Why not cited |
|---|---|
| Allcott, Collard-Wexler and O'Connell (2016), AER 106(3) 587-624 | Electricity shortages in Indian manufacturing; abstract read; off the question |
| Qin and Suh (2017), Int. J. LCA 22(7) 1138-1145, "What distribution function do life cycle inventories follow?" | Directly relevant to the lognormal assumption, but no abstract is public; read before citing |
| Rypdal and Winiwarter (2001), Environ. Sci. Policy 4, 107-116 | National-inventory uncertainty; no abstract public; read before citing |
| McKenna and Norman (2010), Energy Policy 38(10) 5878-5891 | Spatial industrial heat loads; whether it uses employment as a proxy is unverified |
| Cagno and Trianni (2013); Trianni, Cagno and Farné (2016), Applied Energy | SME energy-efficiency barriers; not about estimation error |
| Pérez-López et al. (2024), conference paper on the pedigree matrix in prospective LCA | Venue unclear; abstract says the factors were criticised as expert-based or from few sources |

## The reviewer's questions, answered from this search

| Question | Answer |
|---|---|
| Have studies calibrated uncertainty in industrial energy consumption? | Not found. The closest is the LCA work (17-19), which calibrates spread by data-quality score, not error of an energy estimate |
| Have expenditure-based fuel estimates been evaluated? | Not for industrial fuel. Unit values as price proxies were evaluated for households (9) and found biased |
| Similar methods for SMEs outside India? | Prediction and benchmarking of SME energy exist (10, 11); their error ranges were not read (title only) |
| Empirical uncertainty calibration in corporate carbon accounting? | Not found; the literature reports inconsistency and omission (23, 24, 7) |
| Measured vs estimated vs default activity data compared? | In LCA, estimates of missing data were checked against withheld values (12, 13); not for energy inputs of small factories |

## Still to do before submission

1. Read Oh and Min (10), Andersson et al. (11), Nguyen et al. (14) and Muller, Lesage and Samson (19) beyond their
   titles; they are described in the paper only by what their titles say.
2. Read Qin and Suh (2017); if it shows LCI data are not lognormal, it supports the distribution-free choice.
3. The search (about 35 queries in two rounds) is still not systematic; a snowball from Ciroth et al. (17) is the
   cheapest next step.
