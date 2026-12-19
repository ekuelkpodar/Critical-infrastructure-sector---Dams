# Implementation plan and status

This is the source of truth for what is **done and tested**, **done but not fully tested**, **pending** and **blocked**. Last updated 2026-12-19.

Legend:

- ✅ implemented and covered by automated tests
- 🟡 implemented, but checked by hand or only partly tested
- ⬜ not implemented
- ⛔ blocked on something external

## Origin and brief

The Dams Intelligence Atlas (Sector 05) was built from the code, architecture and design system of the Chemical Intelligence Atlas (Sector 01). The request named a specification file, `Dams-Atlas-Claude-Code.md`, but it was **not present** in the repository or in the working environment. The scope was therefore taken from:

- the request itself: ecosystem, national statistics, geographic visualizations, engineering encyclopedia, hydropower, environmental stewardship, knowledge graph, defensive cybersecurity, simulation laboratory, learning academy, and unified-platform compatibility;
- the Chemical Atlas's module structure.

If the specification turns up, compare it against this file and record the differences here.

## Verification performed (2026-12-19)

| Check | Result |
|---|---|
| `uv run pytest tests/api` on SQLite | 93 passed |
| Same suite on PostgreSQL | **Not run** for the Dams build (no PostgreSQL server in the authoring environment) |
| `pnpm test:web` (Vitest) | 12 passed |
| `pnpm test:e2e` (Playwright, Chromium, against the production build) | 93 passed. This covers every route rendering without errors, the user flows (including the inventory and simulation flows), an axe WCAG 2.2 AA scan in light and dark themes with no serious or critical violations, mobile layout checks and the navigation drawer |
| `pnpm typecheck`, `uv run ruff check .` | clean |
| `next build` | succeeds |
| `atlas seed` on a fresh database | 0 warnings; graph of 458 nodes and 3,148 edges with no dangling references |
| `scripts/check_content.py` | 17 files, 448 keys, 2,047 references, 0 errors |
| `scripts/check_sources.py` (every cited URL) | 110 URLs: 96 answered; 12 refused an automated client with 403 (FERC ×4, of which 2 were confirmed through a search index, congress.gov ×3, ISO ×2, NOAA, TVA, GitHub); 2 could not be reached from the sandbox (globaltailingsreview.org, levees.sec.usace.army.mil). See `docs/SOURCE_VERIFICATION.md` |
| Data spot checks | NID national total 92,675 dams. The 2024 drop in the QCEW federal series was checked against the raw BLS file and is genuine as published |
| Manual browser review (screenshots) | Overview, inventory, atlas, hydropower, graph, simulation, dam safety and other pages in both themes |
| GitHub Actions CI | **Not yet run** for this repository |

Not verified:

- Docker images and `docker compose up`;
- Firefox and Safari;
- screen-reader testing;
- the generative assistant path (no API key was configured);
- load testing.

## Phase 1: Foundation (inherited from the Chemical Atlas and adapted)

| Item | Status |
|---|---|
| Monorepo, settings, CLI, schema (51 tables + 4 views; migration `0002_encyclopedia` adds sector-neutral encyclopedia tables), SQLite and PostgreSQL | ✅ |
| Publication workflow, classifications, roles, disclosure layer | ✅ |
| Sector registry: `dams` is sector 05, SRMA CISA | ✅ |
| Source registry (100 sources, 7 datasets of which 5 have snapshots, 11 metrics) | ✅ |
| Applied Insight design system, app shell, 7 groups / 36 modules, command palette, light/dark, guided tour | ✅ (tour 🟡 manual only) |
| Docker Compose, Dockerfiles | 🟡 written, **not run** |

## Phase 2: Core intelligence

| Item | Status |
|---|---|
| National overview: 19 KPIs in three groups (infrastructure, hydropower, economy), each with definition, period, scope, source, verification date and limitations; 6 indicators shown as not available, each with its reason | ✅ |
| National Inventory of Dams: aggregate counts by purpose, owner, type, height and decade, nationally and per state (`/inventory`) | ✅ |
| Engineering encyclopedia: 59 entries in 10 topics, with synonyms and topic search | ✅ |
| Hydropower module (EIA generation, capacity, pumped storage, derived hydro share, state rankings) and 8 further segments | ✅ |
| Industry ecosystem (17 categories), industry classification (17 industries), dam and project types (20), organisations (32), materials (15) | ✅ |
| Statistics and economy explorers (EIA, QCEW by ownership, CBP), CSV export with provenance | ✅ |
| Environmental stewardship: content, concepts and environmental law; statistical layers listed as not loaded | ✅ |
| Geographic atlas: state choropleth for dam counts, generation, capacity, derived hydro share and employment; ranking; region panel; accessible table | ✅ |
| Levee statistics (USACE National Levee Database) | ⬜ registered as a dataset with no snapshot; the NLD host did not answer from the authoring sandbox |
| FERC licensed and exempt projects, reservoir storage, incidents and failures per year, state dam safety program resources | ⬜ shown as "not available" with reasons |
| Hazard potential and condition counts | **Excluded by policy**: not a gap to fill (see `DISCLOSURE_POLICY.md`) |
| Environmental statistics (fish passage, water quality, dam removals counts) | ⬜ |

## Phase 3: Relationships

| Item | Status |
|---|---|
| Knowledge graph (458 nodes, 3,148 edges) with per-edge source, evidence, confidence and review date; five guided paths | ✅ |
| Supply chain: 29 category nodes, 42 links with evidence status, 8 resilience strategies | ✅ |
| Cross-sector explorer: 31 dependencies between the Dams Sector and other sectors, in both directions | ✅ |
| Unified-platform interop: `/api/v1/interop/manifest` and `/api/v1/interop/dependencies` (schema `ci-sector-atlas/1.0`, `weight: null`) | ✅ |
| Quantified dependency weights for the Network Dynamics Engine | ⬜ no flow data; weights deliberately null |

## Phase 4: Security, safety and resilience

| Item | Status |
|---|---|
| Industrial technology (28, IT/OT/safety layers), cyber threat categories (12), defensive control library (20 controls across the six NIST CSF 2.0 functions) | ✅ |
| Physical security, emergency preparedness, resilience guidance (22 topics plus 8 supply-chain strategies) | ✅ |
| Dam safety (16 topics; Swiss-cheese, bow-tie, defence-in-depth and risk-reduction hierarchy diagrams) | ✅ |
| Incident library (16 case studies with 48 lessons; documented facts kept separate from unknowns) | ✅ |
| Regulatory library (26 documents, 33 version entries; each status carries a verification date, enforced by a test) | ✅ |
| Private maturity self-assessment for dam OT security (12 domains, 48 practices, radar, roadmap) | ✅ |

The content in this phase is original educational summary text that cites public sources. It has **not** been reviewed by dam safety engineers, OT security specialists or counsel, and that review is a prerequisite for relying on it.

## Phase 5: Research, simulation and learning

| Item | Status |
|---|---|
| Simulation lab: reservoir flood operations (Monte Carlo), sedimentation and maintenance (system dynamics), basin service network redundancy (network), post-flood inspection backlog (discrete-event); sensitivity over defensive levers only | ✅ |
| Research index (175 OpenAlex works) | ✅; 🟡 relevance is topical and citation-ranked |
| Learning academy: 8 courses, 32 lessons, 53 quiz questions | ✅ |
| Assistant: retrieval mode with citations and dam-specific request screening (harm, offensive, targeting, weapons, prompt injection) | ✅ |
| Assistant: generated answers via the Anthropic API | 🟡 implemented, **never exercised** |

## Phase 6: Sharing, administration and hardening

The parts inherited from the Chemical Atlas are unchanged and covered by its tests: accounts, CSRF, roles, rate limiting, audit log, review queue, collections and share links. Also unchanged:

- ⬜ password reset, e-mail verification and MFA;
- ⛔ OpenAPI → TypeScript generation, which does not run under TypeScript 7.

The GitHub Pages project page (`docs/index.html`) has been rewritten for the Dams Atlas. It is a static overview, not a live demo.

## Known limitations

- The NID snapshot is a single point in time (retrieved 2026-12-19). The NID changes continuously, so its counts are not a time series.
- CBP covers only private establishments and only 2022–2023. QCEW covers 2019–2024. The federal QCEW series has a break in 2024.
- EIA data are by state and producer type; individual plants are deliberately not used.
- The search index is rebuilt in memory; nothing refreshes snapshots automatically.
- The `chemicals`, `chemical_families` and related tables and `MoleculeViewer` are kept for unified-platform compatibility and are empty or unused here.
- Regulatory statuses were verified on 2026-12-19 and will go stale.

## Next steps, in priority order

1. Expert review of the dam safety, OT security and regulatory content.
2. Run the API tests on PostgreSQL and the CI workflow on GitHub Actions; run `docker compose up --build`.
3. Ingest USACE National Levee Database summaries (aggregate only) from a network that can reach it.
4. Add FERC project counts by state (aggregate) and a dam-removal count series, after confirming licensing and disclosure suitability.
5. Exercise the generative assistant with an API key, including adversarial prompts.
6. Add dependency weights for the Network Dynamics Engine once a defensible quantitative source exists.
7. Do a manual accessibility audit and device testing.
