# lead-enrichment-pipeline

An async lead-enrichment service for GTM teams. Hand it an email or a domain and it fans out to multiple data providers (Clearbit, Apollo, People Data Labs), normalizes the responses into one canonical schema, deduplicates against existing records, and persists the result to Postgres so your CRM, scoring engine, or activation jobs can read from a single source of truth.

## The GTM problem this solves

Most go-to-market teams pay for two or three enrichment vendors and stitch the data together with brittle Zapier flows or hand-written scripts. The seams show up as: conflicting firmographic data on the same account, stale `industry` fields, duplicate companies because one provider returns `Acme, Inc.` and another returns `Acme Inc`, and a Salesforce field map that nobody dares touch. This service is the seam — opinionated about how providers get reconciled, idempotent so re-running is safe, and observable so you can prove which provider gave you which value.

## Architecture

```mermaid
flowchart LR
    A[POST /enrich] --> B[FastAPI]
    B --> C[Celery queue<br/>Redis broker]
    C --> D1[Clearbit fetch]
    C --> D2[Apollo fetch]
    C --> D3[PDL fetch]
    D1 --> E[Normalizer<br/>merge + provenance]
    D2 --> E
    D3 --> E
    E --> F[Dedupe<br/>canonical key]
    F --> G[(Postgres)]
    G --> H[GET /companies/:id]
```

## Quick start

```bash
git clone https://github.com/cajacobs198-lang/lead-enrichment-pipeline
cd lead-enrichment-pipeline
cp .env.example .env  # add your provider keys, or leave blank to use mock providers
docker compose up --build

# In another shell:
curl -X POST http://localhost:8000/enrich \
  -H 'Content-Type: application/json' \
  -d '{"domain": "stripe.com"}'
# => {"job_id": "abc123", "status": "queued"}

curl http://localhost:8000/companies/stripe.com
```

## Design choices worth knowing

**Mock providers ship with the repo.** Set `ENRICHMENT_MODE=mock` in `.env` and the service runs end-to-end with no API keys, returning realistic stubbed payloads. This is what makes the project actually clonable for evaluators.

**Provenance, not last-write-wins.** When two providers disagree on `employee_count`, the canonical record stores both values plus the source. The normalizer picks a winner based on a configurable trust ranking (`config.py:PROVIDER_TRUST`), but the raw data isn't thrown away. If you ever need to swap your preferred provider, you don't re-enrich, you re-pick.

**Canonical key for dedupe.** Companies dedupe on a normalized key derived from `(root_domain, country)` rather than name. This means `stripe.com`, `Stripe Inc.`, and `Stripe Payments Europe Ltd` resolve correctly. See `src/enrichment/dedupe.py`.

**Idempotent enrichment.** Re-enriching a domain that already has a recent successful record returns the cached result instead of re-spending API credits. TTL is configurable per provider.

## Layout

```
src/enrichment/
  api.py              FastAPI app, request/response schemas
  worker.py           Celery tasks: enrich_company, enrich_person
  providers/
    base.py           Provider ABC, retry + timeout policy
    clearbit.py       Clearbit Reveal + Enrichment API
    apollo.py         Apollo people + organizations API
    pdl.py            People Data Labs company + person API
    mock.py           Deterministic stub responses for local dev
  normalizer.py       Merge multi-provider responses with provenance
  dedupe.py           Canonical key derivation, fuzzy fallback
  schemas.py          Pydantic models: Company, Person, EnrichmentResult
  db.py               SQLAlchemy session + ORM models
  config.py           Settings via pydantic-settings
tests/
  test_normalizer.py  Provider merge precedence and provenance
  test_dedupe.py      Canonical key edge cases
  test_api.py         FastAPI integration with mock provider
```

## Running tests

```bash
pip install -r requirements.txt -r requirements-dev.txt
pytest -v --cov=src
```

## License

MIT.
