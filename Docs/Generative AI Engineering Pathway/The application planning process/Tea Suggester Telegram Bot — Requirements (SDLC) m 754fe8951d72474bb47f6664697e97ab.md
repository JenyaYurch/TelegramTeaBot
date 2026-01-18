# Tea Suggester Telegram Bot — Requirements (SDLC).md

# Project Requirements for Cursor IDE — Modular Telegram Tea Bot (SDLC)

This document defines end-to-end software development lifecycle requirements for building a modular Telegram bot that parses tea catalogs from [teashop.by](http://teashop.by), stores structured data in PostgreSQL, and provides personalized tea recommendations using a lightweight RAG pattern and LLM-powered reasoning.

### 1. Inception and Scope

- Goal: Deliver a production-ready, modular, and extensible Telegram bot that:
    - Parses and updates tea catalog data from [teashop.by](http://teashop.by) on a schedule
    - Stores normalized domain data, user profiles, and feedback in PostgreSQL
    - Provides fast, personalized tea suggestions via Telegram with preference capture and history-aware logic
- Success criteria:
    - Users can discover, filter, and get recommendations within 2 seconds p95
    - Daily catalog sync completes within 10 minutes
    - New catalog fields and changes can be added with < 2 hours of development
    - E2E test coverage for core flows ≥ 80%
- Out of scope (v1): Payments, multi-merchant integration, web admin panel, advanced collaborative filtering models

### 2. Requirements

### 2.1 Functional Requirements

- Catalog Parsing
    - Parse categories, subcategories, product names, descriptions, price, packaging options, stock signal if available, image URLs
    - Handle pagination, multi-variant products, locale-specific formatting
    - Scheduled updates: daily at 03:00 local time and on-demand manual trigger
    - Change detection: insert new items, update changed fields, soft-delete absent items
- Data Management
    - PostgreSQL schema for teas, categories, variants, scrape_runs, users, preferences, interactions, feedback, recommendation_events
    - CRUD for tea entities and categories
    - Indices for search by name, category, attributes, price; GIN index for JSONB attributes
- Telegram Bot
    - Commands: /start, /help, /set_preferences, /browse, /search <query>, /suggest, /feedback, /language
    - Onboarding captures language and initial preferences
    - Interactive flows with inline keyboards for filters and pagination
    - Detail view: name, category, price, package options, image, short description, link to source
- Recommendation Engine
    - Hybrid scoring:
        - Rules: match by type, flavor, strength, price range
        - Popularity: recent interactions and positive feedback
        - Lightweight RAG: semantic similarity over tea embeddings to user preference vectors + last positive interactions
    - Learning loop: update preference weights and negative sampling from feedback
- Observability and Ops
    - Structured logs with trace IDs for request flows
    - Metrics: scrape duration, items parsed, error rate, bot latency, suggestion CTR, feedback positivity
    - Alerting thresholds for scraping failures and latency regressions

### 2.2 Non-Functional Requirements

- Performance
    - Bot response p95 ≤ 2s
    - Catalog update ≤ 10 minutes for full run with backoff retries
- Reliability
    - At-least-once update semantics with idempotent upserts
    - Resilient to HTML changes: selector versioning and fallback heuristics
- Security and Privacy
    - Store minimal user data: Telegram ID, preferences, interaction history
    - Secrets via environment variables; no secrets in repo
    - TLS for any external callbacks if used
- Maintainability
    - Modular packages per component
    - Docstrings, type hints, and README per module
    - Parser adapter pattern to support future shops
- Internationalization
    - RU and EN UX copy with fallback to EN
    - Locale-aware price and formatting

### 3. Architecture and Design

### 3.1 High-Level Components

- Parser Service
    - HTTP client with anti-bot politeness, rate limiting, retries
    - HTML parsing with structural versioning
    - Delta detector and upsert pipeline
- Storage Layer (PostgreSQL + SQLAlchemy)
    - Entities: tea, category, variant, image, scrape_run
    - User-centric: user, preference, interaction, feedback, recommendation_event
- Telegram Bot Service
    - Command handlers, conversation flows, validation, rendering
    - Inline keyboards for actions and filters
- Recommendation Service
    - Feature builders: preference vectors, flavor tags, strength buckets, price range normalization
    - Embeddings: precomputed tea vectors; user vectors from preference+history
    - Hybrid ranker: rules + similarity + popularity
- RAG and Retrieval
    - Minimal vector store table in Postgres with pgvector extension OR local FAISS index persisted to disk
    - Embedding model: small, open-source text-embedding model or API-based fallback
- Orchestration
    - Scheduler: cron-compatible job for daily scraping
    - Job status recorded in scrape_runs
- Observability
    - Logging middleware for Telegram and API calls
    - Metrics export via Prometheus client and simple Grafana dashboard json

### 3.2 Data Model (Initial)

- tea(id, name, slug, category_id, subcategory, description, base_price_minor, currency, image_url, attributes_jsonb, source_url, is_active, created_at, updated_at)
- tea_variant(id, tea_id, package_size_grams, price_minor, in_stock, sku, updated_at)
- category(id, name, parent_id)
- scrape_run(id, started_at, finished_at, items_parsed, items_upserted, items_soft_deleted, status, error)
- user_profile(id, telegram_user_id unique, language, created_at)
- user_preference(id, user_id, tea_type, flavor_tags[], strength_level, price_min_minor, price_max_minor, updated_at)
- interaction(id, user_id, tea_id, action enum(view|open|save|dismiss), ts)
- feedback(id, user_id, tea_id, rating int 1..5, comment, ts)
- tea_embedding(tea_id, vector, model, updated_at)
- user_embedding(user_id, vector, model, updated_at)
- recommendation_event(id, user_id, candidate_ids[], chosen_id, algo_version, ts)

### 3.3 APIs and Interfaces

- Internal services exposed via functions/classes, not public HTTP in v1
- Telegram bot handlers encapsulate application services
- Parser publishes upserts via repository layer
- Recommendation interface: get_suggestions(user_id, k, filters)

### 4. Technology Stack

- Language: Python 3.11+
- Package manager: uv or pip + uvlock
- Telegram: python-telegram-bot or aiogram
- Parsing: httpx, selectolax or BeautifulSoup, tenacity for retries
- ORM: SQLAlchemy 2.x + Alembic migrations
- Postgres: 14+ with pgvector extension if using in-DB vectors
- Vector store: pgvector or FAISS local index
- Embeddings: sentence-transformers all-MiniLM-L6-v2 or API fallback
- RAG utilities: simple retriever + re-ranker; optional LangChain interfaces for chains
- Scheduler: APScheduler
- Logging: structlog or stdlib logging with JSON formatter
- Metrics: prometheus-client
- Testing: pytest, pytest-asyncio if needed, vcrpy for HTTP fixtures
- DevEx: Cursor IDE with workspace tasks, test runner, context-aware prompts

### 5. Implementation Plan (Cursor IDE oriented)

### 5.1 Project Layout

- /apps/bot
    - handlers, keyboards, localization, [main.py](http://main.py)
- /apps/parser
    - [client.py](http://client.py), parsers/, [delta.py](http://delta.py), [scheduler.py](http://scheduler.py)
- /apps/reco
    - [features.py](http://features.py), [embed.py](http://embed.py), [retriever.py](http://retriever.py), [ranker.py](http://ranker.py)
- /core
    - [db.py](http://db.py), [models.py](http://models.py), repositories/, unit_of_[work.py](http://work.py)
- /infra
    - [logging.py](http://logging.py), [metrics.py](http://metrics.py), [config.py](http://config.py)
- /migrations
    - alembic scripts
- /tests
    - unit, integration, e2e
- /scripts
    - seed_[data.py](http://data.py), rebuild_[index.py](http://index.py)
- .env.example, docker-compose.yml, Makefile or taskfile

### 5.2 Coding Standards

- mypy, ruff, black
- Strict typing on public interfaces
- Docstrings and module [README.md](http://README.md)
- Cursor IDE task prompts:
    - “Implement parser for category tree with change detection”
    - “Add hybrid ranker with rules + cosine over pgvector”
    - “Write e2e test: onboarding to first recommendation”

### 6. SDLC Phases

### 6.1 Requirements and Analysis

- Finalize fields to parse from [teashop.by](http://teashop.by) and confirm schedule and latency budgets
- Define RU/EN text catalog for bot messages

### 6.2 System Design

- Sequence diagrams: user onboarding, recommend flow, parse-and-upsert
- Data migration plan: Alembic baseline, seed categories
- Failure modes: HTML changes, rate limits, image fetch failures, DB downtime
- Rollback: versioned migrations, feature flags for new parsers

### 6.3 Implementation

- Iteration 1: DB schema, repositories, Alembic, health checks
- Iteration 2: Parser MVP for one category, upsert, delta, scrape_runs
- Iteration 3: Telegram bot onboarding + basic search
- Iteration 4: Embeddings and similarity retriever, hybrid ranker, /suggest
- Iteration 5: Feedback capture and learning loop
- Iteration 6: Scheduler, metrics, alerts, RU/EN

### 6.4 Testing Strategy

- Unit: parsers, repositories, ranker scoring
- Contract-like tests: stable selectors with recorded HTML fixtures
- Integration: Postgres + pgvector, FAISS if used
- E2E: simulated Telegram chat flows with test token
- Performance: load test recommend endpoints, scrape duration profiling
- Security checks: secrets usage, PII scan

### 6.5 Deployment

- Runtime: Dockerized services
- Environments: local dev, staging, prod
- Config: .env with TELEGRAM_TOKEN, DATABASE_URL, EMBEDDING_PROVIDER_KEY
- Migrations auto-run on start; blue/green or canary for parser changes
- Backups: nightly pg_dump and weekly full snapshot
- Observability: Prometheus scrape and Grafana dashboard JSON committed

### 6.6 Maintenance and Continuous Improvement

- Monitor parsing errors; maintain selector map with versions
- Library updates and CVE scan monthly
- Data quality jobs: orphan variants, price anomalies
- A/B test algorithm versions and track CTR, conversion proxy

### 7. Risk Management

- HTML structure drift: mitigated by selector versioning, unit tests on fixtures, and fallback rules
- Rate limiting or bot detection: randomized delays, user-agents, exponential backoff
- Embedding drift or poor recall: monitor offline MAP@K, periodically re-embed, cache hot items
- Multi-language UX inconsistency: snapshot tests for RU/EN messages

### 8. Acceptance Criteria

- User can set preferences, request suggestions, and receive top 5 items with inline actions in ≤ 2s p95
- Daily scrape run completes successfully and updates DB delta
- Positive feedback improves precision@5 within two weeks of interactions
- RU and EN fully supported for core flows

### 9. Deliverables

- Source code with modular structure and documentation
- Docker Compose for bot, parser, Postgres, pgvector
- Alembic migrations and seed scripts
- Grafana dashboard JSON and Prometheus config
- Test suite with CI pipeline
- Runbooks: “Scrape failure,” “Rebuild embeddings,” “Telegram outage”

### 10. Next Steps in Cursor

- Scaffold repo with structure and tooling
- Write initial Alembic migration and repositories
- Implement parser for categories and first product list with fixtures
- Build /start and /set_preferences flows
- Add basic hybrid recommendation and /suggest handler