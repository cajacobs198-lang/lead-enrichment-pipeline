from datetime import datetime, timezone
from typing import Optional
import httpx
from .base import Provider


class ClearbitProvider(Provider):
    name = "clearbit"
    base = "https://company.clearbit.com/v2"

    async def fetch_company(self, domain: str) -> Optional[dict]:
        if not self.api_key:
            return None
        try:
            r = await self._get(
                f"{self.base}/companies/find",
                params={"domain": domain},
                auth=(self.api_key, ""),
            )
        except httpx.HTTPStatusError as e:
            if e.response.status_code in (404, 422):
                return None
            raise
        d = r.json()
        return {
            "name": d.get("name"),
            "industry": (d.get("category") or {}).get("industry"),
            "employee_count": (d.get("metrics") or {}).get("employees"),
            "annual_revenue": (d.get("metrics") or {}).get("annualRevenue"),
            "country": (d.get("geo") or {}).get("country"),
            "description": d.get("description"),
            "linkedin_url": (d.get("linkedin") or {}).get("handle"),
            "technologies": d.get("tech") or [],
            "_fetched_at": datetime.now(timezone.utc),
        }

    async def fetch_person(self, email: str) -> Optional[dict]:
        if not self.api_key:
            return None
        try:
            r = await self._get(
                "https://person.clearbit.com/v2/people/find",
                params={"email": email},
                auth=(self.api_key, ""),
            )
        except httpx.HTTPStatusError as e:
            if e.response.status_code in (404, 422):
                return None
            raise
        d = r.json()
        name = (d.get("name") or {}).get("fullName")
        return {
            "full_name": name,
            "title": (d.get("employment") or {}).get("title"),
            "seniority": (d.get("employment") or {}).get("seniority"),
            "company_domain": (d.get("employment") or {}).get("domain"),
            "linkedin_url": (d.get("linkedin") or {}).get("handle"),
            "_fetched_at": datetime.now(timezone.utc),
        }
