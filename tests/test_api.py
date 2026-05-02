import os
os.environ["ENRICHMENT_MODE"] = "mock"
os.environ["DATABASE_URL"] = "sqlite:///./test_api.db"

from fastapi.testclient import TestClient
from enrichment.api import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"ok": True}


def test_sync_enrich_known_domain():
    r = client.post("/enrich/sync", json={"domain": "stripe.com"})
    assert r.status_code == 200
    body = r.json()
    assert body["name"] == "Stripe"
    assert body["industry"] == "Payments"
    assert body["canonical_key"] == "stripe.com|us"


def test_sync_enrich_unknown_domain_returns_skeleton():
    r = client.post("/enrich/sync", json={"domain": "does-not-exist-xyz.com"})
    assert r.status_code == 200
    body = r.json()
    assert body["name"] is None
    assert body["canonical_key"].startswith("does-not-exist-xyz.com")


def test_email_resolves_to_domain():
    r = client.post("/enrich/sync", json={"email": "patrick@stripe.com"})
    assert r.status_code == 200
    assert r.json()["domain"] == "stripe.com"


def test_missing_input_400():
    r = client.post("/enrich/sync", json={})
    assert r.status_code == 400
