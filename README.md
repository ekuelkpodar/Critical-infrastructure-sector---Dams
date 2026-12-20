# Dams Intelligence Atlas

**Understanding, Visualizing and Protecting America's Dams Critical Infrastructure** · Applied Insight · Sector 05 of the 16 U.S. critical infrastructure sectors

A working web application about the U.S. Dams Sector. It covers what the sector's dams, locks, levees and hydropower projects do and how they are built. It shows where dams, hydropower and the dams workforce are concentrated, at state level. It explains how the sector connects to energy, water, agriculture, transportation and the other critical infrastructure sectors, and how owners, regulators and engineers keep dams safe, secure and resilient. It is built for students, engineers, defenders, researchers and policymakers.

It is deliberately **not** a dam directory or a reconnaissance tool. Nowhere in it are there:

- dam locations or names tied to statistics;
- hazard-potential classifications or condition ratings;
- emergency action plan or inundation data;
- network details;
- security assessments of real organisations.

See [DISCLOSURE_POLICY.md](DISCLOSURE_POLICY.md).

The application is built on the architecture, design system and code of the **Chemical Intelligence Atlas** (Sector 01, [Critical-infrastructure-sector---Chemical](https://github.com/ekuelkpodar/Critical-infrastructure-sector---Chemical)). Its sector identifier (`dams`, number 5) and its interoperability endpoints (`/api/v1/interop/manifest`, `/api/v1/interop/dependencies`, schema `ci-sector-atlas/1.0`) are intended for the future unified 16-sector platform and Network Dynamics Engine.

![National overview: KPI cards with period, scope, source and verification date](docs/screenshots/overview.png)

## Screenshots

All screenshots are of the running application with the data committed in this repository. To regenerate them, run `node scripts/capture-screenshots.mjs` while the app is running; set `ATLAS_E2E_CHROMIUM` to use a specific Chromium build.

| | |
|---|---|
| **Geographic atlas**: state-level choropleth, ranking and accessible table. No dam locations.<br>![Geographic atlas](docs/screenshots/atlas.png) | **National Inventory of Dams**: counts by purpose, owner, type, height and decade, nationally or for one state.<br>![Inventory](docs/screenshots/inventory.png) |
| **Hydropower**: EIA generation, capacity, pumped storage and hydro's share of U.S. electricity.<br>![Hydropower](docs/screenshots/hydropower.png) | **Engineering encyclopedia**: 59 concepts in 10 topics, from spillways to fish passage.<br>![Encyclopedia entry for spillways](docs/screenshots/encyclopedia.png) |
| **Knowledge graph**: guided paths such as "From rain to the grid". Every relationship carries its source.<br>![Knowledge graph](docs/screenshots/graph.png) | **Dam safety**: barrier thinking, bow-tie and defence in depth, explained visually.<br>![Dam safety](docs/screenshots/dam-safety.png) |
| **Simulation laboratory**: four seeded synthetic models (reservoir flood operations, sedimentation, network redundancy, post-flood inspection backlog).<br>![Simulation laboratory](docs/screenshots/simulation.png) | **Maturity self-assessment**: private, 12 domains and 48 practices for dam OT security, with a radar profile and roadmap.<br>![Security maturity self-assessment](docs/screenshots/assessment.png) |
| **Regulatory library**: each entry carries a legal status and the date it was verified.<br>![Regulatory library](docs/screenshots/regulations.png) | **Learning academy**: 8 courses with quizzes and progress tracking.<br>![Learning academy](docs/screenshots/academy.png) |

The app supports light and dark themes ([overview in the light theme](docs/screenshots/overview-light.png)). More screenshots: [supply chain](docs/screenshots/supply-chain.png), [cyber defense](docs/screenshots/cyber-defense.png).

## What is in it

| Area | Modules |
|---|---|
| Explore | National overview (19 KPIs with full provenance; 6 indicators shown as not available, with reasons), industry ecosystem, state-level geographic atlas, knowledge graph, cross-sector dependencies |
| Sector | National Inventory of Dams (aggregate counts), engineering encyclopedia (59 concepts, 10 topics), hydropower, pumped storage and seven other segments, navigation and locks, flood risk reduction, water supply and irrigation, levees and barriers, dam and project types (20, generic), organisations (32) |
| Intelligence | Supply chain (category level), materials, generation statistics, economy (QCEW and CBP), environmental stewardship |
| Safety and security | Industrial technology (IT/OT, 28 technologies), cyber threat categories (12), 20 defensive controls by NIST CSF 2.0 function, physical security, dam safety, incident case studies (16), regulations (26, each with legal status and verification date), emergency preparedness, resilience, a private maturity self-assessment |
| Research and simulation | Four synthetic simulation models with sensitivity analysis over defensive levers, research index (175 OpenAlex works), emerging technologies |
| Learn | 8 courses (32 lessons, 53 quiz questions) with progress tracking, reports and shareable collections, a cited assistant that works without an API key |
| Data and administration | Source registry (100 sources), datasets, pipeline, review queue, roles, audit log |

### Data loaded today

All snapshots were retrieved on 2026-12-19 from keyless public downloads; no adapter needs an API key.

| Dataset | What is used | Observations |
|---|---|---|
| USACE National Inventory of Dams | Summary counts by purpose, owner type, dam type, height class, decade completed, plus average age; nation and 50 states | 2,907 |
| U.S. EIA state electricity data | Hydroelectric and pumped-storage net generation and capacity, plus the all-sources total used for hydro's share; 1990–2025 | 17,190 |
| BLS QCEW | NAICS 221111 hydroelectric power generation: establishments, employment and wages, by ownership; 2019–2024 | 1,720 |
| Census County Business Patterns | Dams-related industries (private establishments only); 2022–2023 | 1,560 |
| OpenAlex | Research works on dam engineering, safety, hydropower and environment | 175 works |

The District of Columbia has no dams in the NID; it is shown as having no data, not as zero. What is **not** loaded is listed in [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md), and the app shows it as "not available" rather than estimating it. Examples: levee statistics, FERC licence counts, incident and failure counts per year, and reservoir storage. The hazard-potential and condition counts that the NID does publish are left out by policy. Every cited URL was checked on 2026-12-19; results are in [docs/SOURCE_VERIFICATION.md](docs/SOURCE_VERIFICATION.md).

## Quick start

Requirements: [uv](https://docs.astral.sh/uv/) (it installs Python 3.11 for you), Node 22 and pnpm.

```bash
pnpm setup        # uv sync, pnpm install, create the database, load seeds and data snapshots
pnpm dev:api      # terminal 1 - API on http://127.0.0.1:8000  (docs at /api/docs)
pnpm dev:web      # terminal 2 - web app on http://localhost:3000
```

No configuration is needed. The default database is a SQLite file at `data/atlas.db`, and all data comes from snapshots committed under `data/seeds/`. To use PostgreSQL or an AI model for the assistant, copy `.env.example` to `.env`.

```bash
ATLAS_DATABASE_URL=postgresql://localhost/atlas uv run atlas migrate && uv run atlas seed
uv run atlas ingest nid        # refresh a dataset (nid, eia, qcew, cbp, openalex); it lands in the review queue
docker compose up --build      # PostgreSQL + API + web (see infrastructure/README.md for its status)
```

To get an administrator account, either set `ATLAS_BOOTSTRAP_ADMIN_EMAIL` before registering with that address, or run `uv run atlas set-role <email> administrator`.

## Tests and checks

```bash
pnpm test:api     # 93 pytest tests: rules, parsers, API, auth, privacy isolation, NID policy, interop (SQLite; set ATLAS_TEST_DATABASE_URL for PostgreSQL)
pnpm test:web     # 12 Vitest unit tests
pnpm test:e2e     # 93 Playwright tests: every route, key flows, axe accessibility (light and dark), mobile
pnpm typecheck && uv run ruff check .
uv run python scripts/check_content.py    # content references and forbidden-content scan
uv run python scripts/check_sources.py    # check every cited URL (network needed)
```

## Repository layout

```
apps/api            FastAPI application, CLI (`atlas`), seed loader
apps/web            Next.js application (App Router)
packages/sector-core   settings, database models, publication workflow, disclosure rules, sector registry
packages/ui, types, visualizations   shared React primitives, TypeScript contracts, chart/map/graph components
services/ingestion  source adapters (nid, eia, qcew, cbp, openalex) and validation
services/analytics  observation queries, assessment scoring
services/knowledge-graph  graph builder                 services/simulation  simulation models
services/research   search index and assistant
data/seeds          registry, content (YAML) and dated data snapshots      data/synthetic  fictional examples
database/migrations Alembic migrations                   database/schemas    exported PostgreSQL schema
tests/api, tests/e2e    automated tests                  infrastructure      Dockerfiles
scripts             data docs, content and source checks, screenshots
docs                design system, source verification, screenshots and the GitHub Pages project page
```

## Documentation

[ARCHITECTURE.md](ARCHITECTURE.md) · [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) (status of everything, including what is unfinished) · [METHODOLOGY.md](METHODOLOGY.md) · [DATA_SOURCES.md](DATA_SOURCES.md) · [DATA_DICTIONARY.md](DATA_DICTIONARY.md) · [docs/SOURCE_VERIFICATION.md](docs/SOURCE_VERIFICATION.md) · [DISCLOSURE_POLICY.md](DISCLOSURE_POLICY.md) · [SECURITY.md](SECURITY.md) · [PRIVACY.md](PRIVACY.md) · [CONTRIBUTING.md](CONTRIBUTING.md) · [CHANGELOG.md](CHANGELOG.md) · [docs/DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md)

## Important notices

This Atlas is for educational and research use. It is not legal, engineering, safety, security or compliance advice.

Statistics are dated observations from the cited sources, with the limitations stated beside them; verify against the source before relying on a figure. A count of dams says nothing about the safety or condition of any dam.

The maturity self-assessment is an educational tool designed for this platform. It is not a NIST, FERC or CISA assessment, a certification or a regulatory determination.
