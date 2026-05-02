from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field


class ProvenancedValue(BaseModel):
    """A field value plus the provider that supplied it."""
    value: Any
    source: str
    fetched_at: datetime


class Company(BaseModel):
    canonical_key: str
    domain: str
    name: Optional[str] = None
    industry: Optional[str] = None
    employee_count: Optional[int] = None
    annual_revenue: Optional[int] = None
    country: Optional[str] = None
    description: Optional[str] = None
    linkedin_url: Optional[str] = None
    technologies: list[str] = Field(default_factory=list)
    provenance: dict[str, ProvenancedValue] = Field(default_factory=dict)
    enriched_at: datetime


class Person(BaseModel):
    email: str
    full_name: Optional[str] = None
    title: Optional[str] = None
    seniority: Optional[str] = None
    company_domain: Optional[str] = None
    linkedin_url: Optional[str] = None
    provenance: dict[str, ProvenancedValue] = Field(default_factory=dict)
    enriched_at: datetime


class EnrichmentRequest(BaseModel):
    email: Optional[str] = None
    domain: Optional[str] = None


class EnrichmentResponse(BaseModel):
    job_id: str
    status: str
