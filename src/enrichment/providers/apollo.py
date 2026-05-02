from datetime import datetime, timezone
from typing import Optional
import httpx
from .base import Provider


class ApolloProvider(Provider):
    name = "apollo"
    base = "https://api.apollo.io/v1"

    async def fetch_company(self, domain: str) -> Optional[dict]:
        if not self.api_key:
            return None
        async with httpx.AsyncClient(timeout=self.timeout_s) as client:
            r = await client.post(
                f"{self.base}/organizations/enrich",
                params={"api_key": self.api_key, "domain": domain},
            )
            if r.status_code == 404:
                return None
            r.raise_for_status()
        d = r.json().get("organization") or {}
        if not d:
            return None
        return {
            "name": d.get("name"),
            "industry": d.get("industry"),
            "employee_count": d.get("estimated_num_employees"),
            "annual_revenue": d.get("annual_revenue"),
            "country": d.get("country"),
            "description": d.get("short_description"),
            "linkedin_url": d.get("linkedin_url"),
            "technologies": [t.get("name") for t in d.get("technologies", [])],
            "_fetched_at": datetime.now(timezone.utc),
        }

    async def fetch_person(self, email: str) -> Optional[dict]:
        if not self.api_key:
            return None
        async with httpx.AsyncClient(timeout=self.timeout_s) as client:
            r = await client.post(
                f"{self.base}/people/match",
                params={"api_key": self.api_key, "email": email},
            )
            if r.status_code == 404:
                return None
            r.raise_for_status()
        p = r.json().get("person") or {}
        if not p:
            return None
        return {
            "full_name": p.get("name"),
            "title": p.get("title"),
            "seniority": p.get("seniority"),
            "company_domain": (p.get("organization") or {}).get("primary_domain"),
            "linkedin_url": p.get("linkedin_url"),
            "_fetched_at": datetime.now(timezone.utc),
        }
