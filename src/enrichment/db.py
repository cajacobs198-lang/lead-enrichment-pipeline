from datetime import datetime
from sqlalchemy import String, Integer, DateTime, JSON, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from .config import settings


class Base(DeclarativeBase):
    pass


class CompanyRow(Base):
    __tablename__ = "companies"
    canonical_key: Mapped[str] = mapped_column(String(256), primary_key=True)
    domain: Mapped[str] = mapped_column(String(256), index=True)
    name: Mapped[str | None] = mapped_column(String(512))
    industry: Mapped[str | None] = mapped_column(String(256))
    employee_count: Mapped[int | None] = mapped_column(Integer)
    annual_revenue: Mapped[int | None] = mapped_column(Integer)
    country: Mapped[str | None] = mapped_column(String(8))
    description: Mapped[str | None] = mapped_column(String(4096))
    linkedin_url: Mapped[str | None] = mapped_column(String(512))
    technologies: Mapped[list] = mapped_column(JSON, default=list)
    provenance: Mapped[dict] = mapped_column(JSON, default=dict)
    enriched_at: Mapped[datetime] = mapped_column(DateTime)


_engine = None
_Session = None


def session_factory():
    global _engine, _Session
    if _engine is None:
        _engine = create_engine(settings().database_url, future=True)
        Base.metadata.create_all(_engine)
        _Session = sessionmaker(_engine, expire_on_commit=False)
    return _Session
