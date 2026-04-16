from pydantic import BaseModel
from typing import Optional

class RoleBase(BaseModel):
    name: str
    code: str
    description: Optional[str] = None
    is_engineering: bool = False
    senior_coefficient: int = 5

class RoleCreate(RoleBase):
    pass

class RoleUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None
    is_engineering: Optional[bool] = None
    senior_coefficient: Optional[int] = None

class RoleResponse(RoleBase):
    id: int
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    class Config:
        from_attributes = True