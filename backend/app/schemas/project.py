from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ProjectBase(BaseModel):
    name: str
    description: Optional[str] = None
    start_date: str
    end_date: str
    bp: str
    clarity_id: Optional[str] = None
    status: str = 'Active'
    total_hcm: float = 0.0
    total_cost: float = 0.0
    market: str
    country: str
    vat: float = 0.0


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    bp: Optional[str] = None
    clarity_id: Optional[str] = None
    status: Optional[str] = None
    total_hcm: Optional[float] = None
    total_cost: Optional[float] = None
    market: Optional[str] = None
    country: Optional[str] = None
    vat: Optional[float] = None


class ProjectResponse(ProjectBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True