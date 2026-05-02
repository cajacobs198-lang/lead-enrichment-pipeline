from datetime import datetime, timezone
from typing import Optional
import httpx
from .base import Provider


class PDLProvider(Provider):
    name = "pdl"
    base = "https://api.peopledatalabs.com/v5"

    async def fetch_company(self, domain: str) -> Optional[dict]:
        if not self.api_key:
            return None
        try:
            r = await self._get(
                f"{self.base}/company/enrich",
                params={"website": domain},
                headers={"X-Api-Key": self.api_key},
            )
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                return None
            raise
        d = r.json()
        return {
            "name": d.get("name") or d.get("display_name"),
            "industry": d.get("industry"),
            "employee_count": d.get("employee_count"),
            "annual_revenue": d.get("inferred_revenue"),
            "country": (d.get("location") or {}).get("country"),
            "description": d.get("summary"),
            "linkedin_url": d.get("linkedin_url"),
            "technologies": d.get("technologies") or [],
            "_fetched_at": datetime.now(timezone.utc),
        }

    async def fetch_person(self, email: str) -> Optional[dict]:
        if not self.api_key:
            return None
        try:
            r = await self._get(
                f"{self.base}/person/enrich",
                params={"email": email},
                headers={"X-Api-Key": self.api_key},
            )
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                return None
            raise
        d = (r.json() or {}).get("data") or {}
        if not d:
            return None
        return {
            "full_name": d.get("full_name"),
            "title": (d.get("job_title") or None),
            "seniority": d.get("job_title_levels", [None])[0] if d.get("job_title_levels") else None,
            "company_domain": d.get("job_company_website"),
            "linkedin_url": d.get("linkedin_url"),
            "_fetched_at": datetime.now(timezone.utc),
        }
