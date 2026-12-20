# Disclosure policy

The Atlas exists for education, dam safety, defensive cybersecurity and resilience. It must never become a tool for reconnaissance or attack planning. Public availability of a source does not make every combination of its data appropriate to republish; this policy describes what the platform publishes, what it refuses to hold, and how that is enforced.

## What the Atlas publishes

- National, regional and state-level statistics from public sources, with source suppression preserved.
- Educational descriptions of industries, engineering concepts, generic dam and project *types*, technologies, threat *categories*, defensive controls, safety practices, regulations and documented incidents (from official or independent investigation reports).
- Relationships between **categories** (industries, sectors, materials), each labelled with its evidence status.
- Synthetic simulations of fictional systems.

## What the Atlas does not hold or publish

- Locations, coordinates, addresses or names of real dams or facilities tied to statistics; any map layer below state level. No record about a single dam is requested from the National Inventory of Dams.
- **Hazard potential classifications, condition assessments, emergency action plan status, inundation maps or incident tallies** — not per dam and not as state counts, even though the NID summaries publish some of them. A hazard class describes the consequences of a hypothetical failure (often read wrongly as the dam's condition), and state-by-state tallies would add targeting value without educational need.
- Reservoir operating rules, gate settings, spillway control logic or SCADA details of real projects.
- Site layouts, network diagrams, device configurations, credentials, or connectivity information.
- Assessments, rankings or labels of the security or safety weaknesses of real organisations or facilities.
- Supplier–customer relationships between named companies or sites.
- Exploit or bypass techniques, ways to defeat gate, spillway, monitoring or control-system protections, or procedures for causing an uncontrolled release or a structural failure.
- Users' private assessment results.

## Enforcement in the system

| Control | Where |
|---|---|
| Regions restricted to nation / region / state; other codes rejected at load | `atlas_ingestion.core.validate_records`, database check constraint |
| Observation entities restricted to industries, inventory categories, energy sources, series and similar categories — no facility entity type | `sector_core.disclosure.ALLOWED_OBSERVATION_ENTITIES` |
| Hazard, condition, EAP, emergency-action, inundation and incident category keys rejected at load | `atlas_ingestion.core.FORBIDDEN_CATEGORY` |
| NID adapter requests only the national/state summary endpoint and reads an allow-list of breakdowns | `atlas_ingestion.nid` |
| Every loaded source is already aggregated by its publisher (state or nation); no plant- or dam-level file is read | `atlas_ingestion.eia`, `qcew`, `cbp`, `nid` |
| Minimum cell size of 3 reporting units for platform aggregates (`ATLAS_MIN_CELL_SIZE`) | `sector_core.disclosure.cell_is_disclosable` |
| Source suppression flags preserved; suppressed values are NULL | loader + API |
| Only `published` records with a public classification are served | `public_filter` on every public query |
| Deny-list of sensitive field names stripped from all public responses | `sector_core.disclosure.scrub` |
| Nothing is published automatically; an administrator approves each dataset version | review queue |
| Shared collections limited to an allow-list of public routes | `routers/private.py` |
| Assistant declines failure-causing, offensive, targeting (for example "which dams are most vulnerable"), weapons and prompt-injection requests; answers only from published content | `atlas_research.assistant` |
| Simulations accept only bounded abstract parameters; sensitivity limited to defensive levers | `atlas_simulation.models` |

`scripts/check_content.py` scans the seed content for forbidden material (latitude, longitude, GPS coordinates, NID identifiers) and checks every cross-reference before it is loaded. Automated tests in `tests/api` cover each control above.

## Reviewing new data or content

Before approving anything in the review queue, a reviewer should ask: Does it stay at or above state level? Could it be combined with other Atlas data to profile a specific site? Does it preserve the source's suppression? Does it describe how to defend rather than how to attack? Is every claim sourced and dated? If any answer is unsatisfactory, reject it; rejected versions are retained but can never be published.

## Reporting a concern

If you believe something in the Atlas could enable harm, or reveals information about a specific facility or organisation, report it to the maintainers privately (see `SECURITY.md`). Content of concern is withdrawn first and assessed second.
