from datetime import datetime, timezone
from .schemas import Company, ProvenancedValue
from .dedupe import canonical_key
from .config import settings

FIELDS = (
    "name", "industry", "employee_count", "annual_revenue",
    "country", "description", "linkedin_url",
)


def merge(domain: str, provider_payloads: dict[str, dict | None]) -> Company:
    """Reconcile multiple provider payloads into a single canonical Company.

    For scalar fields, the highest-trust provider that supplied a non-empty
    value wins. Provenance is stored for every field so downstream systems
    can introspect *which* provider gave them what.

    For list fields (technologies), values are unioned and de-duplicated.
    """
    trust = settings().provider_trust
    chosen: dict[str, tuple[int, str, object]] = {}
    technologies: set[str] = set()
    provenance: dict[str, ProvenancedValue] = {}
    fetched_at = datetime.now(timezone.utc)

    for source, payload in provider_payloads.items():
        if not payload:
            continue
        score = trust.get(source, 0)
        for f in FIELDS:
            v = payload.get(f)
            if v in (None, "", 0):
                continue
            current = chosen.get(f)
            if current is None or score > current[0]:
                chosen[f] = (score, source, v)
        for t in payload.get("technologies") or []:
            if t:
                technologies.add(t)

    out = {f: chosen[f][2] if f in chosen else None for f in FIELDS}
    for f, (_, src, val) in chosen.items():
        provenance[f] = ProvenancedValue(value=val, source=src, fetched_at=fetched_at)

    return Company(
        canonical_key=canonical_key(domain, out.get("country")),
        domain=domain,
        technologies=sorted(technologies),
        provenance=provenance,
        enriched_at=fetched_at,
        **out,
    )
