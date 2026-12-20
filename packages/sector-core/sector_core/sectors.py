"""The 16 U.S. critical infrastructure sectors and the per-sector configuration object.

This repository implements Sector 05, Dams (``ATLAS_SECTOR=dams``). The registry, numbering and slugs match the
unified Critical Infrastructure Intelligence platform (``sector_id: dams``, ``number: 5``).

Adding a sector to the platform means: add a SectorConfig, add seed files under data/seeds/<sector>/,
and (optionally) sector-specific adapters. Models, API routers and UI shells are shared.
"""
from __future__ import annotations

from dataclasses import dataclass

# (slug, name, Sector Risk Management Agency) as listed by CISA.
SECTORS: list[tuple[str, str, str]] = [
    ("chemical", "Chemical", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("commercial-facilities", "Commercial Facilities", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("communications", "Communications", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("critical-manufacturing", "Critical Manufacturing", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("dams", "Dams", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("defense-industrial-base", "Defense Industrial Base", "Department of Defense"),
    ("emergency-services", "Emergency Services", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("energy", "Energy", "Department of Energy"),
    ("financial-services", "Financial Services", "Department of the Treasury"),
    ("food-and-agriculture", "Food and Agriculture", "Department of Agriculture and Department of Health and Human Services"),
    ("government-services-and-facilities", "Government Services and Facilities", "General Services Administration and Federal Protective Service (DHS)"),
    ("healthcare-and-public-health", "Healthcare and Public Health", "Department of Health and Human Services"),
    ("information-technology", "Information Technology", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("nuclear", "Nuclear Reactors, Materials, and Waste", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("transportation-systems", "Transportation Systems", "Department of Homeland Security and Department of Transportation"),
    ("water-and-wastewater", "Water and Wastewater Systems", "Environmental Protection Agency"),
]


@dataclass(frozen=True)
class SectorConfig:
    slug: str
    name: str
    number: int
    classification_roots: tuple[str, ...]   # roots in the statistical classification (NAICS)
    description: str


CHEMICAL = SectorConfig(
    slug="chemical",
    name="Chemical",
    number=1,
    classification_roots=("325",),
    description=(
        "The Chemical Sector manufactures, stores, uses and transports chemicals that other industries and "
        "everyday life depend on. NAICS 325 (Chemical Manufacturing) is its main statistical footprint, but the "
        "critical infrastructure sector is broader: it also includes distribution, storage, transport and end users "
        "that are classified elsewhere in official statistics."
    ),
)

DAMS = SectorConfig(
    slug="dams",
    name="Dams",
    number=5,
    classification_roots=("221111", "221310", "237990"),
    description=(
        "The Dams Sector delivers critical water retention and control services: hydroelectric power, municipal and "
        "industrial water supply, agricultural irrigation, sediment and flood risk reduction, river navigation for "
        "inland bulk shipping, industrial waste management and recreation. Its assets include dam projects, "
        "hydropower projects, navigation locks, levees, hurricane barriers, mine tailings impoundments and other "
        "water retention and control facilities. Most U.S. dams are privately owned and most are regulated by "
        "states; federal agencies own and regulate a smaller number of large projects. No single industry code "
        "covers the sector, so the Atlas combines the National Inventory of Dams with energy and labour statistics."
    ),
)

# Every implemented sector keeps its own config so one codebase (and the unified platform) can host several.
SECTOR_CONFIGS: dict[str, SectorConfig] = {CHEMICAL.slug: CHEMICAL, DAMS.slug: DAMS}
PRIMARY_SECTOR = DAMS
