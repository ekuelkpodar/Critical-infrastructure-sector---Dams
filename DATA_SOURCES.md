# Data sources

_Generated from the source registry by `scripts/generate_data_docs.py`; edit `data/seeds/sources.yaml`, not this file._

Every statistic and every content record in the Atlas cites one or more of the sources below. A source being listed does **not** mean all of its data is loaded: the **Datasets** table shows exactly what is in the database, and the status column is the truth about coverage.

## Datasets

| Dataset | Source | Status | Version (retrieved) | Rows | Update frequency | Coverage | Limitations |
|---|---|---|---|---|---|---|---|
| **County Business Patterns - dam-related industries by state** (`census-cbp-dams`) | County Business Patterns | Loaded | 2026-12-19 | 1,560 | Annual | United States and states; reference years 2022 and 2023 | CBP covers private establishments with paid employees only: federal, state and municipal hydropower is excluded. 237990 and 541330 are much broader than dams and are context only. Cells with fewer than three establishments are withheld by Census and stored as suppressed; noise flags are preserved. |
| **EIA hydroelectric generation and capacity by state** (`eia-hydro-generation`) | State Electricity Data (historical state tables and EIA-860 capacity) | Loaded | 2026-12-19 | 17,190 | Annual | United States and states (Puerto Rico not stored); generation 1990-2024, capacity 1990-2025 | Net generation of pumped storage is usually negative because pumping consumes more electricity than generation returns. Hydro output varies strongly with precipitation and snowpack, so a single year is not a trend. The latest capacity year may be preliminary. Plant counts are counts of facilities with that energy source, not dams. |
| **National Inventory of Dams - summary counts by state** (`usace-nid-summaries`) | National Inventory of Dams (NID) | Loaded | 2026-12-19 | 2,907 | Continuous (biennial major updates); re-ingested on demand | United States and 50 states plus DC; as of the retrieval date | A count says how many dam systems the inventory lists; it says nothing about the safety or condition of any dam. The NID is updated continuously, so each version is an as-of snapshot. The inventory covers dams meeting its own size and hazard criteria (not every small structure). Categories are the source's own labels. Territories are not stored. |
| **National Levee Database - summary statistics** (`usace-nld-summaries`) | National Levee Database | **Not loaded** | — | — | Continuous | Not yet ingested | No version has been ingested. Levee alignments and leveed-area maps would not be stored. |
| **OpenAlex research metadata snapshot - dams and hydropower** (`openalex-dams-works`) | OpenAlex | Loaded | 2026-12-19 | 175 | On demand | Global scholarly literature | Search relevance is automated; inclusion does not imply endorsement or quality review. Citation counts change over time. |
| **QCEW - hydroelectric power generation by ownership and state** (`bls-qcew-hydro`) | Quarterly Census of Employment and Wages (QCEW) | Loaded | 2026-12-19 | 1,720 | Annual (quarterly in the source) | United States and states; 2019-2024 annual averages | Establishments are worksites classified to hydroelectric generation, not dams. Many hydropower workers of utilities and agencies are classified to other industries. Cells not disclosed by BLS are stored as suppressed. Ownership series are never summed into a total here. |
| **U.S. state boundaries (generalised 1:10m)** (`us-states-geometry`) | us-atlas (U.S. Census Bureau cartographic boundary files, pre-built TopoJSON) | **Not loaded** | — | — | Static | 50 states and District of Columbia | Generalised boundaries for thematic mapping only. |

## How to refresh a dataset

```bash
uv run atlas ingest <nid|eia|qcew|cbp|openalex>   # download, validate, store as a new version (status: validated)
uv run atlas review list                                           # see the review queue
uv run atlas review approve <id>                                   # publish (administrator action; also available at /admin)
```

No adapter needs an API key. Snapshots are written to `data/seeds/snapshots/<dataset>/<date>.json` so a clone can be seeded without network access. Raw downloads go to `data/raw/` (git-ignored). Only published aggregates are requested: NID summary counts (never hazard potential, condition or emergency action plan status), EIA state tables, QCEW and CBP industry totals. No single-dam or single-plant record is requested or stored.

URL health of every registered source is checked by `uv run python scripts/check_sources.py`; the latest result is in `docs/SOURCE_VERIFICATION.md`.

## Source registry

| Source | Publisher | Licence or terms | Access | Used for |
|---|---|---|---|---|
| [American Society of Civil Engineers](https://www.asce.org/) | ASCE | Public website | manual | — |
| [Association of State Dam Safety Officials](https://damsafety.org/) | ASDSO | Public website | manual | — |
| [Report Card for America's Infrastructure](https://infrastructurereportcard.org/) | American Society of Civil Engineers | Public website (summarised only) | manual | — |
| Applied Insight editorial content | Applied Insight | Educational content written for this platform | manual | Explanatory text written for the Atlas. Not a statistical source. |
| Applied Insight synthetic data | Applied Insight | Fictional data | generated | Fictional river basins, dams and parameters used only by the Simulation Laboratory. |
| [Lessons Learned from Dam Incidents and Failures (case studies)](https://damfailures.org/) | Association of State Dam Safety Officials | Public website (case studies summarised only) | manual | — |
| [Bonneville Power Administration](https://www.bpa.gov/) | Bonneville Power Administration | U.S. Government work (public domain) | manual | — |
| [Bureau of Reclamation](https://www.usbr.gov/) | Bureau of Reclamation | U.S. Government work (public domain) | manual | — |
| [Dam Safety Program](https://www.usbr.gov/ssle/damsafety/) | Bureau of Reclamation | U.S. Government work (public domain) | manual | — |
| [Design Standards and Technical Publications](https://www.usbr.gov/tsc/techreferences/) | Bureau of Reclamation | U.S. Government work (public domain) | manual | — |
| [Hydropower Program](https://www.usbr.gov/power/) | Bureau of Reclamation | U.S. Government work (public domain) | manual | — |
| [Best Practices in Dam and Levee Safety Risk Analysis](https://www.usbr.gov/damsafety/risk/methodology.html) | Bureau of Reclamation and U.S. Army Corps of Engineers | U.S. Government work (public domain) | manual | — |
| [Critical Infrastructure Sectors](https://www.cisa.gov/topics/critical-infrastructure-security-and-resilience/critical-infrastructure-sectors) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Cross-Sector Cybersecurity Performance Goals](https://www.cisa.gov/cross-sector-cybersecurity-performance-goals) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Cybersecurity and Infrastructure Security Agency](https://www.cisa.gov/) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Dams Sector](https://www.cisa.gov/topics/critical-infrastructure-security-and-resilience/critical-infrastructure-sectors/dams-sector) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Dams Sector-Specific Plan (2015) fact sheet](https://www.cisa.gov/sites/default/files/2023-01/dams-ssp-fact-sheet-112015-508.pdf) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Industrial Control Systems resources](https://www.cisa.gov/topics/industrial-control-systems) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Known Exploited Vulnerabilities Catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Shields Up guidance](https://www.cisa.gov/shields-up) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [StopRansomware Guide](https://www.cisa.gov/stopransomware) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Electric Power Research Institute](https://www.epri.com/) | EPRI | Public website | manual | — |
| [Dam safety publications (Federal Guidelines for Dam Safety series, FEMA P-93, P-64 and others)](https://www.fema.gov/emergency-managers/risk-management/dam-safety/publications) | Federal Emergency Management Agency | U.S. Government work (public domain) | manual | — |
| [Federal Emergency Management Agency](https://www.fema.gov/) | Federal Emergency Management Agency | U.S. Government work (public domain) | manual | — |
| [Integrated Public Alert and Warning System (IPAWS)](https://www.fema.gov/emergency-managers/practitioners/integrated-public-alert-warning-system) | Federal Emergency Management Agency | Public domain (U.S. Government work) | manual | — |
| [National Dam Safety Program](https://www.fema.gov/emergency-managers/risk-management/dam-safety) | Federal Emergency Management Agency | U.S. Government work (public domain) | manual | — |
| [National Incident Management System](https://www.fema.gov/emergency-managers/nims) | Federal Emergency Management Agency | U.S. Government work (public domain) | manual | — |
| [National Preparedness](https://www.fema.gov/emergency-managers/national-preparedness) | Federal Emergency Management Agency | U.S. Government work (public domain) | manual | — |
| [Rehabilitation of High Hazard Potential Dams grant program](https://www.fema.gov/emergency-managers/risk-management/dam-safety/rehabilitation-high-hazard-potential-dams) | Federal Emergency Management Agency | U.S. Government work (public domain) | manual | — |
| [Dam Safety and Inspections](https://www.ferc.gov/dam-safety-and-inspections) | Federal Energy Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Engineering Guidelines for the Evaluation of Hydropower Projects](https://www.ferc.gov/dam-safety-and-inspections/regulations-guidelines-manuals) | Federal Energy Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Federal Energy Regulatory Commission](https://www.ferc.gov/) | Federal Energy Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Hydropower](https://www.ferc.gov/industries-data/hydropower) | Federal Energy Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Global Industry Standard on Tailings Management (Global Tailings Review)](https://globaltailingsreview.org/) | Global Tailings Review (ICMM, UNEP and PRI) | Public website (summarised only) | manual | — |
| [Hydro Research Foundation](https://www.hydrofoundation.org/) | Hydro Research Foundation | Public website | manual | — |
| [International Commission on Large Dams](https://www.icold-cigb.org/) | ICOLD | Public website | manual | — |
| [International Hydropower Association](https://www.hydropower.org/) | IHA | Public website | manual | — |
| [ISO 22301](https://www.iso.org/standard/75106.html) | ISO | Copyrighted standard (summarised only) | manual | — |
| [ISO/IEC 27001](https://www.iso.org/standard/27001) | ISO/IEC | Copyrighted standard (summarised only) | manual | — |
| [ISA/IEC 62443 series](https://www.isa.org/standards-and-publications/isa-standards/isa-iec-62443-series-of-standards) | International Society of Automation / IEC | Copyrighted standard (summarised only) | manual | — |
| [Federal Power Act (16 U.S.C. chapter 12)](https://www.law.cornell.edu/uscode/text/16/chapter-12) | Legal Information Institute, Cornell Law School (text of the U.S. Code from the Office of the Law Revision Counsel) | U.S. Government work (public domain) | manual | — |
| [National Dam Safety Program Act (33 U.S.C. 467 et seq.)](https://www.law.cornell.edu/uscode/text/33/467) | Legal Information Institute, Cornell Law School (text of the U.S. Code from the Office of the Law Revision Counsel) | U.S. Government work (public domain) | manual | — |
| [Reclamation Safety of Dams Act (43 U.S.C. 506 et seq.)](https://www.law.cornell.edu/uscode/text/43/506) | Legal Information Institute, Cornell Law School (text of the U.S. Code from the Office of the Law Revision Counsel) | U.S. Government work (public domain) | manual | — |
| [H.R.267 - Hydropower Regulatory Efficiency Act of 2013 (113th Congress)](https://www.congress.gov/bill/113th-congress/house-bill/267) | Library of Congress (Congress.gov) | U.S. Government work (public domain) | manual | — |
| [S.3021 - America's Water Infrastructure Act of 2018 (115th Congress)](https://www.congress.gov/bill/115th-congress/senate-bill/3021) | Library of Congress (Congress.gov) | U.S. Government work (public domain) | manual | — |
| [S.612 - Water Infrastructure Improvements for the Nation (WIIN) Act (114th Congress)](https://www.congress.gov/bill/114th-congress/senate-bill/612) | Library of Congress (Congress.gov) | U.S. Government work (public domain) | manual | — |
| [us-atlas (U.S. Census Bureau cartographic boundary files, pre-built TopoJSON)](https://github.com/topojson/us-atlas) | Mike Bostock / U.S. Census Bureau | ISC (data public domain) | bulk_download | — |
| [North American Electric Reliability Corporation](https://www.nerc.com/) | NERC | Public website | manual | — |
| [National Hydropower Association](https://www.hydro.org/) | NHA | Public website | manual | — |
| [Cybersecurity Framework 2.0](https://www.nist.gov/cyberframework) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-61 Rev. 3, Incident Response Recommendations and Considerations for Cybersecurity Risk Management](https://csrc.nist.gov/pubs/sp/800/61/r3/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-82 Rev. 3, Guide to Operational Technology (OT) Security](https://csrc.nist.gov/pubs/sp/800/82/r3/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [NOAA Fisheries](https://www.fisheries.noaa.gov/) | National Oceanic and Atmospheric Administration | U.S. Government work (public domain) | manual | — |
| [National Oceanic and Atmospheric Administration](https://www.noaa.gov/) | National Oceanic and Atmospheric Administration | U.S. Government work (public domain) | manual | — |
| [National Weather Service](https://www.weather.gov/) | National Oceanic and Atmospheric Administration | U.S. Government work (public domain) | manual | — |
| [Johnstown Flood National Memorial](https://www.nps.gov/jofl/index.htm) | National Park Service | U.S. Government work (public domain) | manual | — |
| [Critical Infrastructure Protection (CIP) Reliability Standards](https://www.nerc.com/pa/Stand/Pages/ReliabilityStandards.aspx) | North American Electric Reliability Corporation | Copyrighted standards (summarised only) | manual | — |
| [HydroSource](https://hydrosource.ornl.gov/) | Oak Ridge National Laboratory | Public research data portal (terms per dataset) | manual | — |
| [Oak Ridge National Laboratory](https://www.ornl.gov/) | Oak Ridge National Laboratory | Public website | manual | — |
| [18 CFR Part 12 - Safety of Water Power Projects and Project Works](https://www.ecfr.gov/current/title-18/chapter-I/subchapter-B/part-12) | Office of the Federal Register (eCFR) | U.S. Government work (public domain) | manual | — |
| [40 CFR Part 257 - Criteria for Classification of Solid Waste Disposal Facilities and Practices (Subpart D, coal combustion residuals)](https://www.ecfr.gov/current/title-40/chapter-I/subchapter-I/part-257) | Office of the Federal Register (eCFR) | U.S. Government work (public domain) | manual | — |
| [OpenAlex](https://openalex.org/) | OurResearch | CC0 | api | Keyless requests share a small daily budget per IP address; set ATLAS_OPENALEX_API_KEY for reliable use. |
| [Pacific Northwest National Laboratory](https://www.pnnl.gov/) | Pacific Northwest National Laboratory | Public website | manual | — |
| [National Performance of Dams Program](https://npdp.stanford.edu/) | Stanford University | Public research website | manual | — |
| [Tennessee Valley Authority](https://www.tva.com/) | Tennessee Valley Authority | Public website | manual | — |
| [ATT&CK for ICS (defensive knowledge base)](https://attack.mitre.org/matrices/ics/) | The MITRE Corporation | MITRE ATT&CK terms of use | manual | — |
| [Dam Safety Program](https://www.usace.army.mil/Missions/Civil-Works/Dam-Safety-Program/) | U.S. Army Corps of Engineers | U.S. Government work (public domain) | manual | — |
| [Hydropower (Civil Works)](https://www.usace.army.mil/Missions/Civil-Works/Hydropower/) | U.S. Army Corps of Engineers | U.S. Government work (public domain) | manual | — |
| [Levee Safety Program](https://www.usace.army.mil/Missions/Civil-Works/Levee-Safety-Program/) | U.S. Army Corps of Engineers | U.S. Government work (public domain) | manual | — |
| [National Inventory of Dams (NID)](https://nid.sec.usace.army.mil/) | U.S. Army Corps of Engineers | U.S. Government work (public domain) | api | Keyless public API. Only the context-summary endpoint (nation and states) is used; single-dam records are never requested. Hazard potential, emergency action plan, incident and percentage fields of the summaries are never read. |
| [National Levee Database](https://levees.sec.usace.army.mil/) | U.S. Army Corps of Engineers | U.S. Government work (public domain) | manual | Not ingested. Referenced in educational content only. |
| [Navigation (Civil Works)](https://www.usace.army.mil/Missions/Civil-Works/Navigation/) | U.S. Army Corps of Engineers | U.S. Government work (public domain) | manual | — |
| [U.S. Army Corps of Engineers](https://www.usace.army.mil/) | U.S. Army Corps of Engineers | U.S. Government work (public domain) | manual | — |
| [USACE Engineering Regulations and Manuals](https://www.publications.usace.army.mil/) | U.S. Army Corps of Engineers | U.S. Government work (public domain) | manual | — |
| [Quarterly Census of Employment and Wages (QCEW)](https://www.bls.gov/cew/) | U.S. Bureau of Labor Statistics | U.S. Government work (public domain) | bulk_download | Keyless open-data CSV slices from data.bls.gov/cew/data/api/. Undisclosed cells are kept as suppressed. |
| [County Business Patterns](https://www.census.gov/programs-surveys/cbp.html) | U.S. Census Bureau | U.S. Government work (public domain) | bulk_download | State and U.S. complete files downloaded from www2.census.gov/programs-surveys/cbp/datasets/ (the Census Data API needs a key). |
| [North American Industry Classification System (2022)](https://www.census.gov/naics/) | U.S. Census Bureau | U.S. Government work (public domain) | manual | — |
| [Natural Resources Conservation Service](https://www.nrcs.usda.gov/) | U.S. Department of Agriculture | U.S. Government work (public domain) | manual | — |
| [Hydropower Vision: A New Chapter for America's 1st Renewable Electricity Source (2016)](https://www.energy.gov/cmei/water/new-vision-united-states-hydropower) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [Power Marketing Administrations](https://www.energy.gov/power-marketing-administrations) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [U.S. Department of Energy](https://www.energy.gov/) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [Water Power Technologies Office](https://www.energy.gov/eere/water/water-power-technologies-office) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [Seven Iranians Working for Islamic Revolutionary Guard Corps-Affiliated Entities Charged for Conducting Coordinated Campaign of Cyber Attacks Against U.S. Financial Sector (press release, 24 March 2016)](https://www.justice.gov/opa/pr/seven-iranians-working-islamic-revolutionary-guard-corps-affiliated-entities-charged) | U.S. Department of Justice | U.S. Government work (public domain) | manual | — |
| [Mine Safety and Health Administration (impoundments and refuse piles)](https://www.msha.gov/) | U.S. Department of Labor | U.S. Government work (public domain) | manual | — |
| [EIA Open Data API](https://www.eia.gov/opendata/) | U.S. Energy Information Administration | U.S. Government work (public domain) | api_key_required | Not used: needs a free key. The keyless state files carry the same annual state aggregates. |
| [Hydropower explained](https://www.eia.gov/energyexplained/hydropower/) | U.S. Energy Information Administration | U.S. Government work (public domain) | manual | — |
| [State Electricity Data (historical state tables and EIA-860 capacity)](https://www.eia.gov/electricity/data/state/) | U.S. Energy Information Administration | U.S. Government work (public domain) | bulk_download | Keyless XLS/XLSX files. The EIA Open Data API needs a free key and is not required. |
| [Clean Water Act Section 401 Water Quality Certification](https://www.epa.gov/cwa-401) | U.S. Environmental Protection Agency | U.S. Government work (public domain) | manual | — |
| [Coal Combustion Residuals (CCR) disposal](https://www.epa.gov/coalash) | U.S. Environmental Protection Agency | U.S. Government work (public domain) | manual | — |
| [Summary of the Clean Water Act](https://www.epa.gov/laws-regulations/summary-clean-water-act) | U.S. Environmental Protection Agency | U.S. Government work (public domain) | manual | — |
| [Summary of the Endangered Species Act](https://www.epa.gov/laws-regulations/summary-endangered-species-act) | U.S. Environmental Protection Agency | U.S. Government work (public domain) | manual | — |
| [Summary of the National Environmental Policy Act](https://www.epa.gov/laws-regulations/summary-national-environmental-policy-act) | U.S. Environmental Protection Agency | U.S. Government work (public domain) | manual | — |
| [U.S. Environmental Protection Agency](https://www.epa.gov/) | U.S. Environmental Protection Agency | U.S. Government work (public domain) | manual | — |
| [National Fish Passage Program](https://www.fws.gov/program/national-fish-passage) | U.S. Fish and Wildlife Service | U.S. Government work (public domain) | manual | — |
| [U.S. Fish and Wildlife Service](https://www.fws.gov/) | U.S. Fish and Wildlife Service | U.S. Government work (public domain) | manual | — |
| [Dam Removal Information Portal and dam removal science](https://www.usgs.gov/software/dam-removal-information-portal-drip) | U.S. Geological Survey | U.S. Government work (public domain) | manual | — |
| [U.S. Geological Survey](https://www.usgs.gov/) | U.S. Geological Survey | U.S. Government work (public domain) | manual | — |
| [Water Resources Mission Area](https://www.usgs.gov/mission-areas/water-resources) | U.S. Geological Survey | U.S. Government work (public domain) | manual | — |
| [United States Society on Dams](https://www.ussdams.org/) | USSD | Public website | manual | — |
| [Western Area Power Administration](https://www.wapa.gov/) | Western Area Power Administration | U.S. Government work (public domain) | manual | — |
