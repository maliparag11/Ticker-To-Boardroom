from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class SourceItem(BaseModel):
    type: str
    name: str
    url: str
    title: str = ""


class MarketSnapshot(BaseModel):
    market_cap: Optional[Any] = None
    current_price: Optional[Any] = None
    sector: Optional[str] = None
    industry: Optional[str] = None


class EvidenceItem(BaseModel):
    label: str
    detail: str
    source_name: str
    source_url: str


class CompanyDatabase(BaseModel):
    ticker: str
    company_name: str
    cik: str
    brand_summary: str
    business_model: str
    key_metrics: Dict[str, Any]
    market_snapshot: MarketSnapshot
    risks: List[str]
    opportunities: List[str]
    evidence_locker: List[EvidenceItem]
    filings: Dict[str, Any]
    sources: List[SourceItem]
    errors: List[str]
    status: str