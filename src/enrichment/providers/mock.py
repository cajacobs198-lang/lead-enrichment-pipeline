from datetime import datetime, timezone
from typing import Optional
from .base import Provider

# Deterministic stubs so the service runs end-to-end with no API keys.
_COMPANIES = {
    "stripe.com": {
        "name": "Stripe",
        "industry": "Payments",
        "employee_count": 8500,
        "annual_revenue": 14_400_000_000,
        "country": "US",
        "description": "Online payment processing for internet businesses.",
        "linkedin_url": "https://www.linkedin.com/company/stripe",
        "technologies": ["Ruby", "Go", "React"],
    },
    "notion.so": {
        "name": "Notion Labs",
        "industry": "Productivity Software",
        "employee_count": 800,
        "annual_revenue": 500_000_000,
        "country": "US",
        "description": "Connected workspace for notes, docs, and tasks.",
        "linkedin_url": "https://www.linkedin.com/company/notionhq",
        "technologies": ["TypeScript", "React", "Rust"],
    },
}

_PEOPLE = {
    "patrick@stripe.com": {
        "full_name": "Patrick Collison",
        "title": "CEO",
        "seniority": "executive",
        "company_domain": "stripe.com",
        "linkedin_url": "https://www.linkedin.com/in/patrickcollison",
    },
}


class MockProvider(Provider):
    name = "mock"

    async def fetch_company(self, domain: str) -> Optional[dict]:
        if domain not in _COMPANIES:
            return None
        return {**_COMPANIES[domain], "_fetched_at": datetime.now(timezone.utc)}

    async def fetch_person(self, email: str) -> Optional[dict]:
        if email not in _PEOPLE:
            return None
        return {**_PEOPLE[email], "_fetched_at": datetime.now(timezone.utc)}
