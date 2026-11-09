"""The one registry of sources the project cites.

Every citation on the Study, analysis and Overall Findings pages is a key into `REFERENCES`; the
References page is generated from the same list, so a title, year or link is written once. Each entry says
how far it has been checked (`verification`), because the project reference document (ref, section 11)
retrieved many sources as abstracts only.

Verification levels, strongest first:

- ``read_original``: the project read the original document (CSTEP 2018, CEEW 2018, CEA v20.0 Table S, the
  ASI 2023-24 layout documents).
- ``metadata_verified``: title, authors, year and DOI or page were confirmed against the publisher or
  Crossref on 2026-10-26; the full text was not read here.
- ``abstract_only``: the reference document retrieved an abstract, summary page or extract; details are
  quoted through it.
- ``unverified``: authors, year or exact title are not established; check before citing in the paper
  (TODO(verify), see docs/VERIFY.md).

Nothing here is invented: where a field is not known it is left empty and the entry says so.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Final

VERIFICATION: Final = {
    "read_original": "Read in the original",
    "metadata_verified": "Metadata verified, full text not read",
    "abstract_only": "Abstract or summary only",
    "unverified": "Unverified: check before citing",
}

CATEGORIES: Final = {
    "original": "Original studies that introduced the problem",
    "supporting": "Supporting studies and literature",
    "standards": "Reporting standards and guidance",
    "factors": "Emission-factor and dataset documentation",
    "methods": "Methodological references",
    "project": "Project documents",
    "software": "Software libraries",
}


@dataclass(frozen=True)
class Reference:
    key: str
    category: str
    authors: str  # "Surname, I., Surname, I." or the organisation; empty if not established
    year: str
    title: str
    venue: str  # journal, publisher or series, with volume and pages where known
    verification: str
    doi: str = ""
    url: str = ""
    ref_id: str = (
        ""  # the label in the project reference document's Source Register (ref section 11)
    )
    note: str = ""
    label: str = ""  # in-text name when authors or year are not established

    def __post_init__(self) -> None:
        if self.category not in CATEGORIES:
            raise ValueError(f"{self.key}: unknown category {self.category!r}")
        if self.verification not in VERIFICATION:
            raise ValueError(f"{self.key}: unknown verification {self.verification!r}")

    @property
    def link(self) -> str:
        return f"https://doi.org/{self.doi}" if self.doi else self.url

    @property
    def short(self) -> str:
        """In-text form: 'CSTEP (2018)', 'Weidema and Wesnaes (1996)' or 'Kuo et al. (2015)'."""
        if self.label:
            return self.label
        surnames = re.findall(r"([^,&]+?),\s*(?:[A-Z]\.[-\s]?)+", self.authors)
        if not surnames:
            who = self.authors or self.title
        elif len(surnames) == 1 and "et al" not in self.authors:
            who = surnames[0].strip()
        elif len(surnames) == 2 and "et al" not in self.authors:
            who = f"{surnames[0].strip()} and {surnames[1].strip()}"
        else:
            who = f"{surnames[0].strip()} et al."
        return f"{who} ({self.year})" if self.year else who


def citation(ref: Reference) -> str:
    """One consistent style: Authors (Year). Title. Venue. DOI or URL."""
    parts = []
    head = f"{ref.authors} ({ref.year})." if ref.authors and ref.year else None
    if head is None and ref.authors:
        head = f"{ref.authors} (year not established)."
    if head is None and ref.year:
        head = f"({ref.year})."
    if head:
        parts.append(head)
    parts.append(ref.title.rstrip(".") + ".")
    if ref.venue:
        parts.append(ref.venue.rstrip(".") + ".")
    if ref.link:
        parts.append(ref.link)
    return " ".join(parts)


_S1_URL = (
    "http://www.ghgplatform-india.org/Images/Publications/CSTEP_GHG_emission_Informal%20sector.pdf"
)
_S2_URL = (
    "https://www.ceew.in/sites/default/files/"
    "CEEW_GHG_Emissions_from_the_Informal_Sector_Policy_Brief_15May18.pdf"
)

REFERENCES: Final[tuple[Reference, ...]] = (
    # ---- original studies ------------------------------------------------------------------
    Reference(
        "cstep2018",
        "original",
        "Ananthakumar, M. R., & Roshna, N.",
        "2018",
        "Greenhouse Gas Emissions from the Informal Sector in India",
        "CSTEP, Bengaluru; supported by Shakti Sustainable Energy Foundation and GHG Platform India",
        "read_original",
        url=_S1_URL,
        ref_id="S1",
        label="CSTEP (2018)",
        note="Source of the fuel factors and calorific values in the factor library and of the 2015-16 "
        "estimate of 110 MtCO2e. Its Tables 7 and 8 are recomputed on the Gap 2 page.",
    ),
    Reference(
        "ceew2018",
        "original",
        "Biswas, T., Ganesan, K., & Gupta, V.",
        "2018",
        "Greenhouse Gases Emission Estimates for the Informal Manufacturing Industry of India",
        "CEEW Issue Brief, May 2018",
        "read_original",
        url=_S2_URL,
        ref_id="S2",
        label="CEEW (2018)",
        note="The publisher's web page returned HTTP 403 when re-checked on 2026-10-26; the PDF link is "
        "the one recorded in the reference document.",
    ),
    # ---- supporting studies ----------------------------------------------------------------
    Reference(
        "cstep2024",
        "supporting",
        "CSTEP",
        "2024",
        "Scope for deep decarbonisation in the MSME manufacturing sector",
        "CSTEP, Bengaluru, report CSTEP-RR-2024-03, June 2024",
        "read_original",
        url="https://cstep.in/publication/scope-for-deep-decarbonisation-in-the-msme-manufacturing-sector/",
        ref_id="S5",
        note="Report PDF (97 pages) text read on 2026-11-09, its figures not (V-49): 66 units in seven "
        "clusters, 12 of them in Ludhiana and 10 in Tiruppur; audits by BEE-certified energy auditors with "
        "measuring instruments (section 2.2); unit reports handed to the owners for confidentiality "
        "(section 2.7); 'deficiencies in monitoring of fuel and energy usage' listed in Tables 7 and 13.",
    ),
    Reference(
        "cstep_project",
        "supporting",
        "CSTEP",
        "",
        "Decarbonising and Scaling Clean Energy Solutions in India's MSME Manufacturing Sector "
        "(project page)",
        "CSTEP",
        "abstract_only",
        url="https://cstep.in/projects/decarbonising-and-scaling-clean-energy-solutions-in-indias-msme-manufacturing-sector/",
        ref_id="S4",
        note="Project page read in full by the reference document; it shows no publication date. Cited "
        "by the recommendation rules.",
    ),
    Reference(
        "energetica2024",
        "supporting",
        "Energetica India",
        "2024",
        "CSTEP Report Highlights Pathways for Decarbonising India's MSME Manufacturing Sector",
        "Energetica India, 6 July 2024 (news coverage of the CSTEP 2024 report)",
        "abstract_only",
        url="https://www.energetica-india.net/news/cstep-report-highlights-pathways-for-decarbonising-indias-msme-manufacturing-sector",
        ref_id="S7",
        note="Secondary source. Verify technology-specific figures against the CSTEP report.",
    ),
    Reference(
        "dte2022",
        "supporting",
        "Upadhyay, D.",
        "2022",
        "India's MSMEs must pare emissions and climate finance may be the nudge they need",
        "Down To Earth, 20 June 2022",
        "metadata_verified",
        url="https://www.downtoearth.org.in/energy/india-s-msmes-must-pare-emissions-and-climate-finance-may-be-the-nudge-they-need-83359",
        ref_id="S3",
        note="Headline, author and date re-checked on 2026-10-26. The credit-gap figures quoted in it are "
        "secondary and partly garbled in the reference document's copy; treat them as approximate.",
    ),
    Reference(
        "kuo2015",
        "supporting",
        "Kuo, T. C., Huang, M.-L., Hsu, C. W., Lin, C. J., Hsieh, C.-C., & Chu, C.-H.",
        "2015",
        "Application of data quality indicator of carbon footprint and water footprint",
        "International Journal of Precision Engineering and Manufacturing-Green Technology, 2(1), 43-50",
        "metadata_verified",
        doi="10.1007/s40684-015-0006-y",
        ref_id="S10",
        note="Authors, year and pages confirmed against Crossref on 2026-10-26.",
    ),
    Reference(
        "weidema1996",
        "supporting",
        "Weidema, B. P., & Wesnaes, M. S.",
        "1996",
        "Data quality management for life cycle inventories: an example of using data quality indicators",
        "Journal of Cleaner Production, 4(3-4), 167-174",
        "metadata_verified",
        doi="10.1016/S0959-6526(96)00043-1",
        note="Metadata confirmed against Crossref on 2026-10-26. Cited as the origin of the data-quality-"
        "indicator matrix that the pedigree-matrix approach builds on; not listed in the reference "
        "document's register.",
    ),
    Reference(
        "ciroth2016",
        "supporting",
        "Ciroth, A., Muller, S., Weidema, B., & Lesage, P.",
        "2016",
        "Empirically based uncertainty factors for the pedigree matrix in ecoinvent",
        "The International Journal of Life Cycle Assessment, 21(9), 1338-1348",
        "read_original",
        doi="10.1007/s11367-013-0670-5",
        note="Read in full on 2026-11-09 (PDF supplied by the owner; online 2013-12-20, volume 21 of 2016). "
        "Factors are ratios of the geometric standard deviation of data-set groups sorted by pedigree score "
        "to that of the best group; sources GEMIS, E-PRTR, NATS, TREMOD and GREET; factors at most 2.80; the "
        "non-qualified-estimate candidate (above 50) was dropped; no out-of-sample coverage test. Closest "
        "prior work; the paper (Section II-D) states how this study differs.",
    ),
    Reference(
        "muller2014",
        "supporting",
        "Muller, S., Lesage, P., Ciroth, A., Mutel, C., Weidema, B. P., & Samson, R.",
        "2016",
        "The application of the pedigree approach to the distributions foreseen in ecoinvent v3",
        "The International Journal of Life Cycle Assessment, 21(9), 1327-1337",
        "read_original",
        doi="10.1007/s11367-014-0759-5",
        note="Read in full on 2026-11-09 (PDF supplied by the owner; online 2014-05-29, volume 21 of 2016). "
        "Carries the pedigree approach from the lognormal to the other ecoinvent v3 distributions through "
        "the coefficient of variation; formulas checked against 10,000-run Monte Carlo simulation, not data.",
    ),
    Reference(
        "penman2000",
        "standards",
        "Penman, J., Kruger, D., Galbally, I., Hiraishi, T., Nyenzi, B., Emmanuel, S., Buendia, L., "
        "Hoppaus, R., Martinsen, T., Meijer, J., Miwa, K., & Tanabe, K.",
        "2000",
        "Good practice guidance and uncertainty management in national greenhouse gas inventories",
        "IPCC National Greenhouse Gas Inventories Programme (publisher details not confirmed)",
        "metadata_verified",
        note="Title and year (accepted by the IPCC Plenary in May 2000) confirmed on the IPCC NGGIP page and "
        "editors on OpenAlex on 2026-11-09; publisher and city not confirmed. Chapter 6 read in the "
        "original: Equation 6.3 (Rule A) is the root-sum-square rule for a sum, valid for uncorrelated "
        "errors with a standard deviation below about 30% of the mean; Tier 2 is Monte Carlo simulation.",
    ),
    Reference(
        "goldar2025",
        "supporting",
        "Goldar, B., & Majumder, P.",
        "2025",
        "Spatial heterogeneity in carbon emissions intensity and the role of foreign direct investment: "
        "evidence from India's organized sector manufacturing plants",
        "Climate Change Economics, 16(3)",
        "metadata_verified",
        doi="10.1142/s2010007825500095",
        note="Metadata and abstract confirmed against Crossref on 2026-11-09: plant-level ASI data for "
        "2014-15 to 2018-19 are used to estimate plant CO2 emission intensities. Full text not read.",
    ),
    Reference(
        "rentschler2026",
        "supporting",
        "Rentschler, M., Schutzbach, M., Pinzon, A., Diehl, L., Miehe, R., & Sauer, A.",
        "2026",
        "Organizational data readiness for corporate carbon footprint calculation: current state and "
        "development pathways",
        "Cleaner Environmental Systems, 22, 100501",
        "metadata_verified",
        doi="10.1016/j.cesys.2026.100501",
        note="Metadata confirmed against Crossref and the abstract read on OpenAlex on 2026-11-09: the "
        "reliability of corporate carbon footprints is often limited by incomplete or insufficiently "
        "specific data. Full text not read.",
    ),
    Reference(
        "halat2026",
        "supporting",
        "Halat, K., Childe, S., Golding, N., & Summerscales, J.",
        "2026",
        "Scope 3 Carbon Emissions Assessment for Manufacturing SMEs",
        "Corporate Social Responsibility and Environmental Management, 33(5), 6302-6321",
        "metadata_verified",
        doi="10.1002/csr.70489",
        ref_id="S11",
        note="The reference document gives 'Childe et al.'; Crossref lists Halat as first author "
        "(V-14). Only the abstract was read.",
    ),
    # ---- added for the paper's Section II on 2026-11-09 (docs/LITERATURE_MATRIX.md) ------------
    Reference(
        "ryan2018",
        "supporting",
        "Ryan, N.",
        "2018",
        "Energy productivity and energy demand: experimental evidence from Indian manufacturing plants",
        "NBER Working Paper 24619",
        "metadata_verified",
        doi="10.3386/w24619",
        note="Abstract read on the NBER page on 2026-11-09: a field experiment offering energy consulting to "
        "energy-intensive Indian plants. Full text not read.",
    ),
    Reference(
        "duflo2013",
        "supporting",
        "Duflo, E., Greenstone, M., Pande, R., & Ryan, N.",
        "2013",
        "Truth-telling by third-party auditors and the response of polluting firms: experimental evidence "
        "from India",
        "The Quarterly Journal of Economics, 128(4), 1499-1545",
        "metadata_verified",
        doi="10.1093/qje/qjt024",
        note="Abstract read on 2026-11-09: auditors paid by the plants reported emissions just below the "
        "standard although true emissions were typically higher. Full text not read.",
    ),
    Reference(
        "gibson2005",
        "supporting",
        "Gibson, J., & Rozelle, S.",
        "2005",
        "Prices and unit values in poverty measurement and tax reform analysis",
        "The World Bank Economic Review, 19(1), 69-97",
        "metadata_verified",
        doi="10.1093/wber/lhi002",
        note="Abstract read on 2026-11-09: unit values used as price proxies give substantial biases. "
        "Full text not read.",
    ),
    Reference(
        "oh2024",
        "supporting",
        "Oh, J., & Min, D.",
        "2024",
        "Prediction of energy consumption for manufacturing small and medium-sized enterprises (SMEs) "
        "considering industry characteristics",
        "Energy, 300, 131621",
        "unverified",
        doi="10.1016/j.energy.2024.131621",
        note="Metadata confirmed on 2026-11-09; no abstract is public in the indexes tried. "
        "Cited by title only.",
    ),
    Reference(
        "andersson2018",
        "supporting",
        "Andersson, E., Arfwidsson, O., & Thollander, P.",
        "2018",
        "Benchmarking energy performance of industrial small and medium-sized enterprises using an energy "
        "efficiency index: results based on an energy audit policy program",
        "Journal of Cleaner Production, 182, 883-895",
        "unverified",
        doi="10.1016/j.jclepro.2018.02.027",
        note="Metadata confirmed on 2026-11-09; the repository record could not be read. "
        "Cited by title only.",
    ),
    Reference(
        "hou2018",
        "supporting",
        "Hou, P., Cai, J., Qu, S., & Xu, M.",
        "2018",
        "Estimating missing unit process data in life cycle assessment using a similarity-based approach",
        "Environmental Science & Technology, 52(9), 5259-5267",
        "metadata_verified",
        doi="10.1021/acs.est.7b05366",
        note="Abstract read on 2026-11-09: estimates checked against withheld ecoinvent values; accuracy "
        "falls as more data are missing. Full text not read.",
    ),
    Reference(
        "zhao2021",
        "supporting",
        "Zhao, B., Shuai, C., Hou, P., Qu, S., & Xu, M.",
        "2021",
        "Estimation of unit process data for life cycle assessment using a decision tree-based approach",
        "Environmental Science & Technology, 55(12), 8439-8446",
        "metadata_verified",
        doi="10.1021/acs.est.0c07484",
        note="Abstract read on 2026-11-09. Full text not read.",
    ),
    Reference(
        "nguyen2021",
        "supporting",
        "Nguyen, Q., Diaz-Rainey, I., & Kuruppuarachchi, D.",
        "2021",
        "Predicting corporate carbon footprints for climate finance risk analyses: a machine learning "
        "approach",
        "Energy Economics, 95, 105129",
        "unverified",
        doi="10.1016/j.eneco.2021.105129",
        note="Metadata confirmed on 2026-11-09; no abstract is public in the indexes tried. "
        "Cited by title only.",
    ),
    Reference(
        "weidema1998",
        "supporting",
        "Weidema, B. P.",
        "1998",
        "Multi-user test of the data quality matrix for product life cycle inventory data",
        "The International Journal of Life Cycle Assessment, 3(5), 259-265",
        "metadata_verified",
        doi="10.1007/BF02979832",
        note="Metadata confirmed on 2026-11-09; described through Ciroth et al. (2016), which says "
        "ecoinvent 3 largely reverts to this revised matrix. Not read itself.",
    ),
    Reference(
        "muller2016b",
        "supporting",
        "Muller, S., Lesage, P., & Samson, R.",
        "2016",
        "Giving a scientific basis for uncertainty factors used in global life cycle inventory databases: an "
        "algorithm to update factors using new information",
        "The International Journal of Life Cycle Assessment, 21(8), 1185-1196",
        "unverified",
        doi="10.1007/s11367-016-1098-5",
        note="Metadata confirmed on 2026-11-09; no abstract is public in the indexes tried. "
        "Cited by title only.",
    ),
    Reference(
        "lloyd2007",
        "methods",
        "Lloyd, S. M., & Ries, R.",
        "2007",
        "Characterizing, propagating, and analyzing uncertainty in life-cycle assessment: a survey of "
        "quantitative approaches",
        "Journal of Industrial Ecology, 11(1), 161-179",
        "metadata_verified",
        doi="10.1162/jiec.2007.1136",
        note="Abstract read on Crossref on 2026-11-09. Full text not read.",
    ),
    Reference(
        "klaassen2021",
        "supporting",
        "Klaassen, L., & Stoll, C.",
        "2021",
        "Harmonizing corporate carbon footprints",
        "Nature Communications, 12 (article number not confirmed)",
        "metadata_verified",
        doi="10.1038/s41467-021-26349-x",
        note="Abstract read on OpenAlex on 2026-11-09: in a tech-sector case study, corporate reports omit "
        "half of total emissions. Full text not read.",
    ),
    Reference(
        "busch2022",
        "supporting",
        "Busch, T., Johnson, M., & Pioch, T.",
        "2022",
        "Corporate carbon performance data: quo vadis?",
        "Journal of Industrial Ecology, 26(1), 350-363",
        "metadata_verified",
        doi="10.1111/jiec.13008",
        note="Abstract read on Crossref on 2026-11-09: third-party estimates are less consistent than data "
        "from corporate reports, and Scope 3 is the least consistent. Full text not read.",
    ),
    Reference(
        "digital_reporting",
        "supporting",
        "",
        "",
        "Recommended Features for Digital Reporting Systems to Support Emissions Disclosures for Small "
        "and Medium-Sized Enterprises",
        "Conference chapter in Software Business in Digital Societies (TU Eindhoven research portal)",
        "unverified",
        url="https://research.tue.nl/en/publications/recommended-features-for-digital-reporting-systems-to-support-emi/",
        ref_id="S12",
        label="Digital reporting features for SMEs",
        note="Abstract only; authors and year were not shown in the retrieved text.",
    ),
    Reference(
        "ai_reporting",
        "supporting",
        "",
        "",
        "AI-Assisted Emission Reporting for Small and Medium-Sized Enterprises (SMEs)",
        "University of Technology Sydney repository",
        "unverified",
        url="https://opus.lib.uts.edu.au/rest/bitstreams/9d1aa619-e7a5-4763-bab3-5d7e6756f3c9/retrieve",
        ref_id="S13",
        label="AI-assisted SME emission reporting",
        note="Partial extract; authors and year were not shown in the retrieved text.",
    ),
    Reference(
        "srilanka2024",
        "supporting",
        "",
        "2024",
        "Carbon accounting in Sri Lankan SMEs: challenges and opportunities",
        "13th Annual International Research Conference (AiRC-2024), 27 November 2024",
        "abstract_only",
        url="https://dspace.lib.seu.ac.lk/items/c976c9ac-a82c-4d80-8e93-70a4ea059157",
        ref_id="S14",
        label="Sri Lankan SME carbon accounting (2024)",
        note="Abstract only; authors not recorded.",
    ),
    Reference(
        "t20_brief",
        "supporting",
        "",
        "",
        "Policy brief on automated carbon accounting for SMEs (T20 Brazil; exact title not established)",
        "SOAS repository",
        "unverified",
        url="https://eprints.soas.ac.uk/43486/1/T20Brazil.pdf",
        ref_id="S15",
        label="T20 Brazil brief",
        note="Fragmentary extract. The contract-loss claim attributed to it must be checked in the "
        "original before use.",
    ),
    Reference(
        "zocca2018",
        "supporting",
        "Zocca, R. O., Lima, T. M., et al.",
        "2018",
        "Computational tool to foster systematic thinking and sustainable environmental conscience in "
        "the selection of energy sources systems in agrifood companies",
        "Repository record (venue not established)",
        "unverified",
        url="https://ubibliorum.ubi.pt/entities/publication/94099ded-92e1-4a59-b68b-cfa9f6b7ef06",
        ref_id="S18",
        note="Abstract only; full author list and venue not shown. A Crossref title search on "
        "2026-10-26 did not find it.",
    ),
    Reference(
        "nist7850",
        "supporting",
        "NIST",
        "2012",
        "NIST Interagency Report 7850 (decision-guidance database "
        "system for sustainable manufacturing; exact title wording not established)",
        "NIST Interagency Report",
        "unverified",
        url="https://nvlpubs.nist.gov/nistpubs/ir/2012/NIST.IR.7850.pdf",
        ref_id="S19",
        note="Extract only; check the title in the original.",
    ),
    Reference(
        "helo2024",
        "supporting",
        "Helo, P., & Mayanti, B.",
        "2024",
        "Dynamics of energy costs and emissions in operations: analysing energy operational adjustment",
        "Conference paper (venue as recorded in the reference document)",
        "unverified",
        url="https://osuva.uwasa.fi/items/f697ba76-838f-44da-9713-444d4184fea7/full",
        ref_id="S20",
        note="Abstract only. A 2026 IEEE Engineering Management Review article by Helo, Mayanti and Mahmud "
        "(doi 10.1109/emr.2026.3709537) has a similar title; whether it is the same work was not "
        "established.",
    ),
    Reference(
        "neves2022",
        "supporting",
        "Neves-Silva, R., & Camarinha-Matos, L. M.",
        "2022",
        "Context-Based Decision Support System for Energy Efficiency in Industrial Plants",
        "Sustainability, 14(7), 3885",
        "metadata_verified",
        doi="10.3390/su14073885",
        ref_id="S21",
        note="Authors confirmed against Crossref on 2026-10-26 (the reference document had none). Only "
        "the abstract was read.",
    ),
    Reference(
        "ecovadis_estimator",
        "supporting",
        "ESG Post",
        "",
        "EcoVadis Carbon Estimator helps decarbonisation efforts across enterprises",
        "Trade press / vendor material",
        "unverified",
        url="https://esgpost.com/ecovadis-carbon-estimator-helps-decarbonisation-efforts-across-enterprises/",
        ref_id="S22",
        note="Marketing material. Illustrates that commercial SME tools exist; not evidence of "
        "effectiveness.",
    ),
    Reference(
        "persefoni_sme",
        "supporting",
        "Persefoni",
        "",
        "Carbon accounting for SMEs: misconceptions",
        "Vendor blog",
        "unverified",
        url="https://persefoni.com/blog/carbon-accounting-smes-misconceptions",
        ref_id="S22",
        note="Marketing material; same caveat as the EcoVadis entry.",
    ),
    # ---- standards and guidance -------------------------------------------------------------
    Reference(
        "ghgp_uncertainty",
        "standards",
        "GHG Protocol",
        "",
        "Quantitative Inventory Uncertainty (guidance on uncertainty assessment in GHG inventories)",
        "World Resources Institute and WBCSD",
        "abstract_only",
        url="https://ghgprotocol.org/sites/default/files/Quantitative%20Uncertainty%20Guidance.pdf",
        ref_id="S9",
        note="Extract only; the pedigree-matrix table in the full guidance has not been read. The trust "
        "values are not calibrated against it yet (CLAUDE.md rule 3). No publication year is recorded.",
    ),
    Reference(
        "ipcc2006",
        "standards",
        "IPCC",
        "2006",
        "2006 IPCC Guidelines for National Greenhouse Gas Inventories, Volume 2: Energy",
        "Institute for Global Environmental Strategies, Hayama",
        "unverified",
        url="https://www.ipcc-nggip.iges.or.jp/public/2006gl/vol2.html",
        note="Cited through CSTEP (2018), which follows it. The original was not read and no factor in "
        "the library is taken from it directly.",
    ),
    # ---- factor and dataset documentation ---------------------------------------------------
    Reference(
        "cea_v20",
        "factors",
        "Central Electricity Authority, Ministry of Power",
        "2024",
        "CO2 Baseline Database for the Indian Power Sector, User Guide, Version 20.0 (December 2024), "
        "Table S",
        "CEA, New Delhi",
        "read_original",
        url="https://cea.nic.in/wp-content/uploads/baseline/2025/07/User_Guide__ver_17_2021.pdf",
        ref_id="S16",
        label="CEA CO2 Baseline Database v20.0 (2024)",
        note="Grid factor 0.727 tCO2/MWh (average) and 0.757 (combined margin), FY 2023-24, read "
        "directly from Table S of v20.0 (V-01). The URL is the version-17 guide recorded in the "
        "reference document; the v20.0 URL was not recorded (TODO(verify)).",
    ),
    Reference(
        "asi2023",
        "factors",
        "Ministry of Statistics and Programme Implementation (MoSPI)",
        "2024",
        "Annual Survey of Industries, 2023-24, unit-level merged file (ASI24m.TXT) and Data Structure "
        "document",
        "MoSPI National Data Archive (microdata.gov.in)",
        "read_original",
        url="https://microdata.gov.in",
        label="MoSPI, ASI 2023-24",
        note="Public file, downloaded 2026-10-25. The data-structure document was used to read the "
        "layout. The portal's terms of use are unread (V-18, V-37), so only aggregate results are "
        "published. The catalogue page URL for the round was not recorded.",
    ),
    Reference(
        "sameeksha",
        "factors",
        "SAMEEKSHA (hosted by TERI)",
        "",
        "MSME cluster profiles and detailed project reports",
        "sameeeksha.org",
        "abstract_only",
        url="https://sameeeksha.org",
        note="Background on clusters only; no number on the site comes from these files (V-17).",
    ),
    # ---- methods ---------------------------------------------------------------------------
    Reference(
        "efron1979",
        "methods",
        "Efron, B.",
        "1979",
        "Bootstrap methods: another look at the jackknife",
        "The Annals of Statistics, 7(1), 1-26",
        "metadata_verified",
        doi="10.1214/aos/1176344552",
        note="Basis of the cluster bootstrap used for every confidence interval in the study.",
    ),
    Reference(
        "holm1979",
        "methods",
        "Holm, S.",
        "1979",
        "A simple sequentially rejective multiple test procedure",
        "Scandinavian Journal of Statistics, 6(2), 65-70",
        "unverified",
        url="https://www.jstor.org/stable/4615733",
        note="Used for the correction across H1-H5. Crossref does not list it. On 2026-11-09 the fields "
        "matched a secondary listing (Wikipedia, with JSTOR 4615733 and MR 0538597); JSTOR itself could not "
        "be read, so it stays unverified against the publisher.",
    ),
    Reference(
        "field2007",
        "methods",
        "Field, C. A., & Welsh, A. H.",
        "2007",
        "Bootstrapping clustered data",
        "Journal of the Royal Statistical Society Series B: Statistical Methodology, 69(3), 369-390",
        "metadata_verified",
        doi="10.1111/j.1467-9868.2007.00593.x",
        note="Metadata and abstract confirmed against Crossref on 2026-11-09. Cited in the paper for the "
        "cluster bootstrap (resampling whole clusters, here states).",
    ),
    # ---- project documents -----------------------------------------------------------------
    Reference(
        "refdoc",
        "project",
        "Owner of the project",
        "2026",
        "GreenEIS: Research and Design Reference (Table 5.1 gap analysis; Source Register, section 11)",
        "docs/reference/GreenEIS_Research_and_Design_Reference.docx",
        "read_original",
        label="Reference document (2026)",
        note="Source of the list of seven research gaps and of the labels S1-S22. It is a project "
        "document, not a published source.",
    ),
    Reference(
        "researchdesign",
        "project",
        "GreenEIS project",
        "2026",
        "Research design: question, hypotheses H1-H5, procedure, threats to validity",
        "docs/RESEARCH_DESIGN.md",
        "read_original",
    ),
    Reference(
        "results_asi",
        "project",
        "GreenEIS project",
        "2026",
        "Results of the pre-specified run on ASI 2023-24, with the declared sensitivity and textile cuts",
        "docs/RESULTS_ASI_2023-24.md and outputs/study_asi_2023-24*.json",
        "read_original",
    ),
    Reference(
        "verify",
        "project",
        "GreenEIS project",
        "2026",
        "Unverified-items register (V-01 to V-39)",
        "docs/VERIFY.md",
        "read_original",
    ),
    # ---- software --------------------------------------------------------------------------
    Reference(
        "streamlit",
        "software",
        "Streamlit Inc.",
        "",
        "Streamlit documentation",
        "streamlit.io",
        "metadata_verified",
        url="https://docs.streamlit.io",
    ),
    Reference(
        "plotly",
        "software",
        "Plotly Technologies Inc.",
        "",
        "Plotly Python graphing library",
        "plotly.com",
        "metadata_verified",
        url="https://plotly.com/python/",
    ),
    Reference(
        "pandas",
        "software",
        "The pandas development team",
        "",
        "pandas documentation",
        "pandas.pydata.org",
        "metadata_verified",
        url="https://pandas.pydata.org/docs/",
    ),
    Reference(
        "numpy",
        "software",
        "NumPy developers",
        "",
        "NumPy documentation",
        "numpy.org",
        "metadata_verified",
        url="https://numpy.org/doc/",
    ),
    Reference(
        "scipy",
        "software",
        "SciPy developers",
        "",
        "SciPy documentation",
        "scipy.org",
        "metadata_verified",
        url="https://docs.scipy.org/doc/scipy/",
    ),
    Reference(
        "statsmodels",
        "software",
        "statsmodels developers",
        "",
        "statsmodels documentation",
        "statsmodels.org",
        "metadata_verified",
        url="https://www.statsmodels.org/stable/",
    ),
)

SOFTWARE_PACKAGES: Final = {
    "streamlit": "streamlit",
    "plotly": "plotly",
    "pandas": "pandas",
    "numpy": "numpy",
    "scipy": "scipy",
    "statsmodels": "statsmodels",
}

_BY_KEY = {r.key: r for r in REFERENCES}


def get(key: str) -> Reference:
    """The reference with this key. Raises KeyError for an unknown key, so a typo cannot go unnoticed."""
    return _BY_KEY[key]


def by_ref_id(ref_id: str) -> Reference | None:
    """The reference carrying a reference-document label such as 'S7' (the first, if two share one)."""
    return next((r for r in REFERENCES if r.ref_id == ref_id), None)


def by_category() -> dict[str, list[Reference]]:
    return {cat: [r for r in REFERENCES if r.category == cat] for cat in CATEGORIES}


def anchor(key: str) -> str:
    """Page anchor of a reference on the References page."""
    return f"ref-{key}"
