from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class FTEBase(BaseModel):
    name: str
    staff_id: str
    country: str
    team_id: int
    role: str
    service_code: str


class FTECreate(FTEBase):
    pass


class FTEUpdate(BaseModel):
    name: Optional[str] = None
    staff_id: Optional[str] = None
    country: Optional[str] = None
    team_id: Optional[int] = None
    role: Optional[str] = None
    service_code: Optional[str] = None


class FTEResponse(FTEBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    team_name: Optional[str] = None

    class Config:
        from_attributes = True