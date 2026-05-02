from fastapi import FastAPI, HTTPException
from .schemas import EnrichmentRequest, EnrichmentResponse
from .worker import enrich_company
from .db import session_factory, CompanyRow
from .dedupe import root_domain

app = FastAPI(title="Lead Enrichment API", version="0.1.0")


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/enrich", response_model=EnrichmentResponse)
def enrich(req: EnrichmentRequest):
    if not (req.email or req.domain):
        raise HTTPException(400, "email or domain required")
    domain = req.domain or req.email.split("@", 1)[1]
    domain = root_domain(domain)
    job = enrich_company.delay(domain)
    return EnrichmentResponse(job_id=job.id, status="queued")


@app.post("/enrich/sync")
def enrich_sync(req: EnrichmentRequest):
    """Convenience endpoint for tests/demos: runs synchronously, no Celery."""
    if not (req.email or req.domain):
        raise HTTPException(400, "email or domain required")
    domain = req.domain or req.email.split("@", 1)[1]
    domain = root_domain(domain)
    return enrich_company(domain)


@app.get("/companies/{domain}")
def get_company(domain: str):
    Session = session_factory()
    with Session() as s:
        rows = s.query(CompanyRow).filter_by(domain=root_domain(domain)).all()
        if not rows:
            raise HTTPException(404, "not found")
        return [
            {c.name: getattr(r, c.name) for c in r.__table__.columns}
            for r in rows
        ]
