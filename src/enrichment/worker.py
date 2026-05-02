import asyncio
from celery import Celery
from .config import settings
from .providers import ClearbitProvider, ApolloProvider, PDLProvider, MockProvider
from .normalizer import merge
from .db import session_factory, CompanyRow

celery_app = Celery("enrichment", broker=settings().redis_url, backend=settings().redis_url)


def _providers():
    if settings().enrichment_mode == "mock":
        return [MockProvider()]
    return [
        ClearbitProvider(settings().clearbit_api_key),
        ApolloProvider(settings().apollo_api_key),
        PDLProvider(settings().pdl_api_key),
    ]


async def _enrich_async(domain: str) -> dict:
    payloads = {}
    for p in _providers():
        try:
            payloads[p.name] = await p.fetch_company(domain)
        except Exception as e:  # noqa: BLE001
            payloads[p.name] = None
            print(f"provider {p.name} failed: {e}")
    company = merge(domain, payloads)
    Session = session_factory()
    with Session() as s:
        row = s.get(CompanyRow, company.canonical_key)
        data = company.model_dump(mode="json")
        if row:
            for k, v in data.items():
                setattr(row, k, v)
        else:
            s.add(CompanyRow(**data))
        s.commit()
    return data


@celery_app.task(name="enrich_company")
def enrich_company(domain: str) -> dict:
    return asyncio.run(_enrich_async(domain))
