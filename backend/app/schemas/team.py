from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class TeamBase(BaseModel):
    name: str
    description: Optional[str] = None
    service_code: str
    unit_rate: float
    unit_rate_jan: Optional[float] = None
    unit_rate_feb: Optional[float] = None
    unit_rate_mar: Optional[float] = None
    unit_rate_apr: Optional[float] = None
    unit_rate_may: Optional[float] = None
    unit_rate_jun: Optional[float] = None
    unit_rate_jul: Optional[float] = None
    unit_rate_aug: Optional[float] = None
    unit_rate_sep: Optional[float] = None
    unit_rate_oct: Optional[float] = None
    unit_rate_nov: Optional[float] = None
    unit_rate_dec: Optional[float] = None
    factor: float = 144.0
    country: str
    vat: float = 0.0
    year: int


class TeamCreate(TeamBase):
    pass


class TeamUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    service_code: Optional[str] = None
    unit_rate: Optional[float] = None
    unit_rate_jan: Optional[float] = None
    unit_rate_feb: Optional[float] = None
    unit_rate_mar: Optional[float] = None
    unit_rate_apr: Optional[float] = None
    unit_rate_may: Optional[float] = None
    unit_rate_jun: Optional[float] = None
    unit_rate_jul: Optional[float] = None
    unit_rate_aug: Optional[float] = None
    unit_rate_sep: Optional[float] = None
    unit_rate_oct: Optional[float] = None
    unit_rate_nov: Optional[float] = None
    unit_rate_dec: Optional[float] = None
    factor: Optional[float] = None
    country: Optional[str] = None
    vat: Optional[float] = None
    year: Optional[int] = None


class TeamResponse(TeamBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True