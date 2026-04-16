from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class PioneerBase(BaseModel):
    fte_id: int
    team_id: int
    project_id: int
    year: int
    jan_pct: float = 0.0
    feb_pct: float = 0.0
    mar_pct: float = 0.0
    apr_pct: float = 0.0
    may_pct: float = 0.0
    jun_pct: float = 0.0
    jul_pct: float = 0.0
    aug_pct: float = 0.0
    sep_pct: float = 0.0
    oct_pct: float = 0.0
    nov_pct: float = 0.0
    dec_pct: float = 0.0
    remark: Optional[str] = None


class PioneerCreate(PioneerBase):
    pass


class PioneerUpdate(BaseModel):
    fte_id: Optional[int] = None
    team_id: Optional[int] = None
    project_id: Optional[int] = None
    year: Optional[int] = None
    jan_pct: Optional[float] = None
    feb_pct: Optional[float] = None
    mar_pct: Optional[float] = None
    apr_pct: Optional[float] = None
    may_pct: Optional[float] = None
    jun_pct: Optional[float] = None
    jul_pct: Optional[float] = None
    aug_pct: Optional[float] = None
    sep_pct: Optional[float] = None
    oct_pct: Optional[float] = None
    nov_pct: Optional[float] = None
    dec_pct: Optional[float] = None
    remark: Optional[str] = None


class PioneerResponse(PioneerBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    fte_name: Optional[str] = None
    fte_staff_id: Optional[str] = None
    fte_role: Optional[str] = None
    fte_country: Optional[str] = None
    fte_service_code: Optional[str] = None
    team_name: Optional[str] = None
    team_service_code: Optional[str] = None
    team_country: Optional[str] = None
    team_unit_rate: Optional[float] = None
    project_name: Optional[str] = None
    project_bp: Optional[str] = None
    project_country: Optional[str] = None

    class Config:
        from_attributes = True


class PioneerDetailResponse(BaseModel):
    id: int
    fte_id: int
    fte_name: str
    fte_staff_id: str
    fte_role: str
    fte_country: str
    fte_service_code: str
    team_id: int
    team_name: str
    team_service_code: str
    team_country: str
    team_unit_rate: float
    team_vat: float
    project_id: int
    project_name: str
    project_bp: str
    project_country: str
    project_vat: float
    year: int
    jan_pct: float
    feb_pct: float
    mar_pct: float
    apr_pct: float
    may_pct: float
    jun_pct: float
    jul_pct: float
    aug_pct: float
    sep_pct: float
    oct_pct: float
    nov_pct: float
    dec_pct: float
    remark: Optional[str] = None


class FTEPioneerReportItem(BaseModel):
    fte_name: str
    staff_id: str
    team_name: str
    role: str
    service_code: str
    country: str
    project_name: str
    bp: str
    jan_pct: float
    feb_pct: float
    mar_pct: float
    apr_pct: float
    may_pct: float
    jun_pct: float
    jul_pct: float
    aug_pct: float
    sep_pct: float
    oct_pct: float
    nov_pct: float
    dec_pct: float
    total_pct: float
    jan_amount: float
    feb_amount: float
    mar_amount: float
    apr_amount: float
    may_amount: float
    jun_amount: float
    jul_amount: float
    aug_amount: float
    sep_amount: float
    oct_amount: float
    nov_amount: float
    dec_amount: float
    total_amount: float


class TeamPioneerReportItem(BaseModel):
    team_name: str
    service_code: str
    country: str
    project_name: str
    bp: str
    fte_name: str
    staff_id: str
    role: str
    jan_pct: float
    feb_pct: float
    mar_pct: float
    apr_pct: float
    may_pct: float
    jun_pct: float
    jul_pct: float
    aug_pct: float
    sep_pct: float
    oct_pct: float
    nov_pct: float
    dec_pct: float
    total_pct: float
    jan_amount: float
    feb_amount: float
    mar_amount: float
    apr_amount: float
    may_amount: float
    jun_amount: float
    jul_amount: float
    aug_amount: float
    sep_amount: float
    oct_amount: float
    nov_amount: float
    dec_amount: float
    total_amount: float


class AllocationGeneratorRequest(BaseModel):
    project_id: int
    difficulty: int
    fte_ids: List[int]


class GeneratedAllocationItem(BaseModel):
    fte_id: int
    fte_name: str
    staff_id: str
    team_id: int
    team_name: str
    role: str
    senior_coefficient: int
    project_id: int
    project_name: str
    bp: str
    year: int
    jan_pct: float
    feb_pct: float
    mar_pct: float
    apr_pct: float
    may_pct: float
    jun_pct: float
    jul_pct: float
    aug_pct: float
    sep_pct: float
    oct_pct: float
    nov_pct: float
    dec_pct: float
    total_pct: float
    jan_amount: float
    feb_amount: float
    mar_amount: float
    apr_amount: float
    may_amount: float
    jun_amount: float
    jul_amount: float
    aug_amount: float
    sep_amount: float
    oct_amount: float
    nov_amount: float
    dec_amount: float
    total_amount: float


class AllocationGeneratorResponse(BaseModel):
    project_name: str
    project_bp: str
    project_start: str
    project_end: str
    project_total_cost: float
    total_allocation_cost: float
    items: List[GeneratedAllocationItem]