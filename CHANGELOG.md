# Changelog

## 0.2.0: 2026-12-19 (unreleased): Dams Intelligence Atlas, Sector 05

Re-targeted the Chemical Intelligence Atlas code base to the U.S. Dams Sector, keeping its architecture, the Applied Insight design system and unified-platform compatibility.

### Added
- **Sector:** `dams` (05, SRMA CISA) set as the primary sector.
- **Interoperability:** `/api/v1/interop/manifest` and `/api/v1/interop/dependencies` (schema `ci-sector-atlas/1.0`) for the unified 16-sector platform and Network Dynamics Engine.
- **Ingestion adapters, all keyless:**
  - USACE National Inventory of Dams: national and state summary counts only;
  - EIA state hydroelectric generation and capacity;
  - BLS QCEW hydroelectric power generation by ownership;
  - Census CBP for dam-related industries;
  - OpenAlex.
  - Snapshots dated 2026-12-19: 23,377 observations and 175 works.
- **Disclosure:** the loader rejects hazard, condition, EAP, inundation and incident category keys (`FORBIDDEN_CATEGORY`); the NID adapter never reads those breakdowns.
- **Schema:** sector-neutral `encyclopedia_topics` and `encyclopedia_entries` tables (migration `0002_encyclopedia`).
- **Content:**
  - 59 engineering concepts in 10 topics, 20 dam and project types, 9 segments, 17 ecosystem categories, 32 organisations, 15 materials;
  - 28 technologies, 12 threat categories, 20 controls, 16 dam safety topics, 22 guidance topics, 16 incident case studies, 26 regulatory documents;
  - an OT security maturity template (12 domains, 48 practices) and 8 courses;
  - 31 cross-sector dependencies and a category-level supply chain.
- **Pages:** National Inventory of Dams (`/inventory`), engineering encyclopedia (`/encyclopedia`), hydropower (`/hydropower`) and dam safety (`/dam-safety`); overview, atlas, ecosystem, environment, industries and cross-sector pages rewritten for dams.
- **Simulations:** four synthetic models: reservoir flood operations, sedimentation and maintenance, basin service network redundancy, post-flood inspection backlog.
- **Assistant:** screening rules for dam harm, control-system attacks, targeting and weapons.
- **Scripts:** `scripts/check_content.py` (cross-references and forbidden-content scan) and `scripts/check_sources.py` (checks every cited URL, writes `docs/SOURCE_VERIFICATION.md`).
- **Tests:** 93 API tests, 12 unit tests, 93 end-to-end tests.

### Removed
- Chemical-specific pages (chemical encyclopedia, fertilizer, trade) and data (CBP NAICS 325, TRI, FAOSTAT, BLS PPI, PubChem). The chemical tables remain in the schema, empty, for unified-platform compatibility.

### Fixed during verification
- The search index cache could keep serving a record after it was unpublished; the cache stamp now includes public record counts.
- The assistant rate limiter leaked state between tests.
- Decade labels overlapped on inventory charts.
- The knowledge-graph legend did not map engineering concepts, materials or threat categories to a family.
- Several cited URLs had moved (CISA Dams SSP, DOE Hydropower Vision, USGS DRIP, FERC guidelines, U.S. Code links).

## 0.1.0 — 2026-12-15 (unreleased)

First working version.

### Added
- FastAPI backend with a 49-table schema, Alembic migration, SQLite and PostgreSQL support, and the `atlas` CLI (migrate, seed, ingest, review, set-role, serve).
- Publication workflow, data classifications, role-based access and a server-side disclosure layer.
- Ingestion adapters for Census County Business Patterns, BLS, FAOSTAT, EPA TRI, PubChem, OpenAlex and Census international trade (the last not yet run), with validation, versioned snapshots and a review queue.
- Seed content: 55 industries, 54 chemicals, 49 security controls, 29 technologies, 13 threat categories, 15 process-safety topics, 38 guidance topics, 12 incident case studies, 20 regulatory documents, 69 organisations, 24 courses; knowledge graph of 546 nodes and 2,625 edges.
- Next.js application with 36 modules: dashboard, taxonomy, encyclopedia with 3D structures, state atlas, knowledge graph, supply chain, cross-sector explorer, statistics explorers, security and safety libraries, simulation laboratory, research index, academy, reports and sharing, assistant, private self-assessment, data registry, administration.
- Accounts with sessions, CSRF protection, rate limiting, audit log and account deletion.
- Test suites: 68 API tests, 12 unit tests, 84 end-to-end, accessibility and mobile tests.
- Documentation set, CI workflow (passing on GitHub Actions) and a Docker Compose stack (not yet run).
- README screenshots (`scripts/capture-screenshots.mjs`) and a static project page for GitHub Pages (`docs/index.html`).

### Fixed during verification
- Region code columns were too narrow for census-region codes on PostgreSQL.
- Charts could take their first paint with light-theme colours in dark mode.
- The assistant's request screen missed some instruction-override phrasings.
- Small touch targets in related-link lists; horizontal overflow on the overview page at phone width.
- Uvicorn's access log recorded query strings; it is now disabled in favour of the path-only structured log.
- Deleting an account now also deletes that user's published collections.
- A fresh clone could not build the web app because `apps/web/public/` did not exist (found by the first CI run).
- Radar chart axis labels were clipped in narrow cards; long names now wrap.
