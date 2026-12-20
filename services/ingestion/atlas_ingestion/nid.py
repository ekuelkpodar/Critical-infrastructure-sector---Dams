"""USACE National Inventory of Dams (NID): summary counts for the nation and each state.

Only the inventory's own *summary* endpoint is requested (``/api/context-summaries/{nation|state}/{key}``).
A record about a single dam is never requested, stored or loaded: no dam name, position, owner name,
hazard potential classification, condition assessment, emergency action plan status or risk note.

Of what a summary carries, only these are read: the number of dam systems; that number by primary
purpose, owner category, dam type, height class and period completed; federal / non-federal ownership;
primary / associated structures; and the average age. The summaries also carry counts by hazard
potential class, emergency-action-plan status, an incident count and several percentages. They are
deliberately **never read** into a record (see DISCLOSURE_POLICY.md): a hazard class describes the
consequences of a hypothetical failure, not the condition of a dam, and state-by-state hazard tallies
are not needed for education. This matches the unified Critical Infrastructure Intelligence platform's
``usace-nid`` adapter, which reads the same breakdowns.

A count says how many dam systems the inventory lists. It says nothing about the safety of any dam or
of the dams in a place.
"""
from __future__ import annotations

import json
import re
from datetime import date

from .core import ObservationRecord, RateLimiter, Snapshot, http_client, request_with_retry
from .regions import STATE_FIPS

BASE = "https://nid.sec.usace.army.mil/api/context-summaries/"

# Breakdowns that are read, with a label for each category the source uses. Unknown categories are
# kept with the source's own key as label rather than dropped, so a source change is visible.
GROUPS: dict[str, tuple[str, dict[str, str]]] = {
    "purpose": ("Primary purpose", {
        "recreation": "Recreation", "floodControl": "Flood risk reduction", "fireProtection": "Fire protection, stock or small farm pond",
        "irrigation": "Irrigation", "waterSupply": "Water supply", "hydro": "Hydroelectric", "fishPond": "Fish and wildlife pond",
        "tailings": "Tailings", "debrisControl": "Debris control", "gradeStabilization": "Grade stabilization",
        "navigation": "Navigation", "other": "Other", "undetermined": "Undetermined"}),
    "owner": ("Owner category", {
        "private": "Private", "local": "Local government", "state": "State", "federal": "Federal", "public": "Public utility",
        "tribe": "Tribal", "unlisted": "Not listed"}),
    "type": ("Dam type", {
        "earth": "Earth", "concrete": "Concrete", "gravity": "Gravity", "rockfill": "Rockfill", "masonry": "Masonry",
        "arch": "Arch", "multiArch": "Multi-arch", "buttress": "Buttress", "rcc": "Roller-compacted concrete",
        "stone": "Stone", "timber": "Timber crib", "other": "Other", "undetermined": "Undetermined"}),
    "height": ("Height class", {
        "lt25ft": "Under 25 ft", "rg25to50ft": "25 to 50 ft", "rg51to100ft": "51 to 100 ft", "gt100ft": "Over 100 ft",
        "undetermined": "Undetermined"}),
    "year": ("Period completed", {
        "lt1900": "Before 1900", "rg1900to1909": "1900s", "rg1910to1919": "1910s", "rg1920to1929": "1920s", "rg1930to1939": "1930s",
        "rg1940to1949": "1940s", "rg1950to1959": "1950s", "rg1960to1969": "1960s", "rg1970to1979": "1970s", "rg1980to1989": "1980s",
        "rg1990to1999": "1990s", "gt1999": "2000 or later", "undetermined": "Undetermined"}),
    "owned": ("Federal ownership", {"federal": "Federally owned", "nonFederal": "Not federally owned"}),
    "structure": ("Structure role", {"primary": "Primary structure", "associated": "Associated structure"}),
}
# Groups that the summary carries but that are never read (documented so a reviewer can check).
NEVER_READ = ("hazard", "eap", "eapHH", "eapSH", "incident", "highHazard", "hydropowerDams", "federalRegulated", "stateRegulated", "usace")
# Keys the source repeats under a second name ("gt100ft_1" duplicates "gt100ft"; "0ft" duplicates "undetermined").
DUPLICATE_KEYS = re.compile(r"(_\d+|^0ft)$")
_KEY = re.compile(r"^[A-Za-z0-9]+$")


def entity_key(group: str, category: str | None = None) -> str:
    return "nid:total" if group == "total" else f"nid:{group}/{category}"


def _count(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and v >= 0


def parse_summary(doc: dict, region_code: str, period: str, as_of: str) -> list[ObservationRecord]:
    """Turn one context summary into observation records (pure; unit-tested). Hazard and EAP keys are ignored."""
    if not isinstance(doc, dict) or not _count(doc.get("totalNumberOfSystems")):
        raise ValueError(f"NID {region_code}: summary has no count of dam systems")
    cov = f"National Inventory of Dams summary as of {as_of}; dam systems listed in the inventory"
    common = dict(entity_type="inventory_category", region_code=region_code, period=period, period_type="as_of", coverage=cov)
    out = [ObservationRecord(metric="dam-count", unit="dams", entity_key=entity_key("total"), entity_label="All dam systems",
                             value=float(doc["totalNumberOfSystems"]), **common)]
    age = doc.get("averageAgeYears")
    if isinstance(age, (int, float)) and not isinstance(age, bool) and age >= 0:
        out.append(ObservationRecord(metric="dam-average-age", unit="years", entity_key=entity_key("total"), entity_label="All dam systems",
                                     value=round(float(age), 2), **common))
    for group, (glabel, labels) in GROUPS.items():
        cells = doc.get(group)
        if not isinstance(cells, dict):
            continue
        for cat, v in cells.items():
            if DUPLICATE_KEYS.search(cat) or not _KEY.match(cat):
                continue
            label = f"{glabel}: {labels.get(cat, cat)}"
            if _count(v):
                out.append(ObservationRecord(metric="dam-count", unit="dams", entity_key=entity_key(group, cat), entity_label=label, value=float(v), **common))
            elif v is None:
                out.append(ObservationRecord(metric="dam-count", unit="dams", entity_key=entity_key(group, cat), entity_label=label, value=None,
                                             suppression_status="not_available", note="The summary gives no value for this category.", **common))
    return out


def fetch() -> Snapshot:
    today = date.today()
    period, as_of = today.strftime("%Y-%m"), today.isoformat()
    snap = Snapshot(dataset="usace-nid-summaries", adapter="nid", version_label=as_of, retrieved_at=today)
    limiter = RateLimiter(0.5)  # one request every two seconds
    contexts = [("nation", "USA", "US")] + [("state", ab, fips) for fips, (ab, _n, _r) in STATE_FIPS.items()]
    with http_client(60) as client:
        for ctx, key, region in contexts:
            limiter.wait()
            url = f"{BASE}{ctx}/{key}"
            try:
                doc = json.loads(request_with_retry(client, "GET", url).content)
            except Exception as exc:  # keep what we have; the gap is recorded, never filled
                snap.notes.append(f"{ctx}/{key}: request failed ({type(exc).__name__})")
                continue
            if str(doc.get("contextKey", "")).upper() != key.upper():
                snap.notes.append(f"{ctx}/{key}: summary is for {doc.get('contextKey')!r}; skipped")
                continue
            snap.source_urls.append(url)
            snap.records.extend(parse_summary(doc, region, period, as_of))
    snap.notes.append("Summary endpoint only; no single-dam record requested. Hazard potential, emergency action plan, incident and percentage fields are never read.")
    snap.notes.append("A dam can have several purposes; the summary counts the primary purpose. Purpose, type and owner counts are the source's own categories.")
    return snap
