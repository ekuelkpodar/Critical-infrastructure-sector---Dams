"""Static check of the seed content files, runnable without a database.

Checks every data/seeds/content/*.yaml (and data/synthetic/*.content.yaml) for: a known `table`, required item
fields, unique slugs, ISO dates, source slugs defined in sources.yaml or the file's own `sources:`, cross-reference
keys that resolve to an item somewhere in the content, quiz answers in range, and a forbidden-field deny list.

    uv run python scripts/check_content.py          # exit status 1 on any error
"""
from __future__ import annotations

import re
import sys
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SEEDS = ROOT / "data" / "seeds"
TABLE_PREFIX = {
    "technologies": "technology", "threat_categories": "threat", "security_controls": "control", "safety_controls": "safety",
    "guidance_topics": "guidance", "facility_types": "facility", "regulatory_documents": "regulation", "incidents": "incident",
    "encyclopedia_topics": "topic", "encyclopedia_entries": "concept", "materials": "material", "segments": "segment",
    "organizations": "org", "industry_categories": "category", "learning_courses": "course", "simulation_models": "simulation",
    "assessment_templates": "assessment",
}
REL_TYPES = {"BELONGS_TO", "CLASSIFIED_AS", "USED_IN", "PRODUCES_CATEGORY", "DEPENDS_ON_CATEGORY", "SUPPLIES_CATEGORY",
             "RELATED_TO", "REGULATED_BY", "GUIDED_BY", "PROTECTED_BY", "MITIGATED_BY", "ASSOCIATED_WITH", "REPORTED_BY",
             "STUDIED_IN", "DOCUMENTED_IN", "LOCATED_IN_REGION"}
SECTORS = {"chemical", "commercial-facilities", "communications", "critical-manufacturing", "dams", "defense-industrial-base",
           "emergency-services", "energy", "financial-services", "food-and-agriculture", "government-services-and-facilities",
           "healthcare-and-public-health", "information-technology", "nuclear", "transportation-systems", "water-and-wastewater"}
FORBIDDEN = re.compile(r"\b(latitude|longitude|lat/long|(?:gps|geographic) coordinates|nidid|nid id)\b", re.I)
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def main() -> int:
    errors: list[str] = []
    reg = yaml.safe_load((SEEDS / "sources.yaml").read_text())
    known_sources = {s["slug"] for s in reg["sources"]}
    files = sorted((SEEDS / "content").glob("*.yaml")) + sorted((ROOT / "data" / "synthetic").glob("*.content.yaml"))
    docs = []
    for f in files:
        doc = yaml.safe_load(f.read_text())
        docs.append((f, doc))
        known_sources |= {s["slug"] for s in doc.get("sources") or []}
    keys: set[str] = {f"sector:{s}" for s in SECTORS} | {f"source:{s}" for s in known_sources}
    tax = yaml.safe_load((SEEDS / "taxonomy.yaml").read_text())
    keys |= {f"industry:{i['code']}" for i in tax["industries"]}
    for f, doc in docs:
        prefix = TABLE_PREFIX.get(doc.get("table"))
        if not prefix:
            errors.append(f"{f.name}: unknown table {doc.get('table')!r}")
            continue
        for it in doc.get("items") or []:
            keys.add(f"{prefix}:{it.get('slug')}")
    refs = 0
    for f, doc in docs:
        prefix = TABLE_PREFIX.get(doc.get("table"))
        if not prefix:
            continue
        seen: set[str] = set()
        for it in doc.get("items") or []:
            where = f"{f.name}/{it.get('slug')}"
            for fld in ("slug", "name", "summary"):
                if not it.get(fld):
                    errors.append(f"{where}: missing {fld}")
            slug = str(it.get("slug", ""))
            if not SLUG.match(slug):
                errors.append(f"{where}: slug is not kebab-case")
            if slug in seen:
                errors.append(f"{where}: duplicate slug")
            seen.add(slug)
            srcs = it.get("sources") or []
            if not srcs:
                errors.append(f"{where}: no sources")
            for s in srcs:
                if s not in known_sources:
                    errors.append(f"{where}: unknown source {s!r}")
            lv = it.get("last_verified")
            if lv is not None and not isinstance(lv, date):
                errors.append(f"{where}: last_verified must be an ISO date")
            for entry in it.get("related") or []:
                parts = str(entry).split(None, 1)
                rel, target = (parts[0], parts[1]) if len(parts) == 2 else ("RELATED_TO", parts[0])
                refs += 1
                if rel not in REL_TYPES:
                    errors.append(f"{where}: unknown relationship type {rel!r}")
                if target not in keys:
                    errors.append(f"{where}: dangling related key {target!r}")
            d = it.get("details") or {}
            for fld, pre in (("regulations", "regulation"), ("threats_addressed", "threat")):
                for v in d.get(fld) or []:
                    refs += 1
                    if f"{pre}:{v}" not in keys:
                        errors.append(f"{where}: dangling {fld} entry {v!r}")
            for v in it.get("topics") or []:
                if f"topic:{v}" not in keys:
                    errors.append(f"{where}: dangling topic {v!r}")
            if it.get("parent") and f"org:{it['parent']}" not in keys:
                errors.append(f"{where}: dangling parent {it['parent']!r}")
            for q in it.get("quiz") or []:
                if not (0 <= int(q.get("answer", -1)) < len(q.get("options") or [])):
                    errors.append(f"{where}: quiz answer out of range: {q.get('q')!r}")
            if FORBIDDEN.search(yaml.safe_dump(it)):
                errors.append(f"{where}: contains a forbidden location term")
    for e in errors:
        print("error:", e)
    print(f"{len(files)} files, {len(keys)} keys, {refs} references checked, {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
