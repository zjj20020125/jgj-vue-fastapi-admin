from pydantic import BaseModel as PydanticModel
from typing import Optional
from datetime import datetime


class ProjectMainBase(PydanticModel):
    project_name: str
    project_manager: str
    estimated_start_date: Optional[datetime] = None
    estimated_completion_date: Optional[datetime] = None
    project_number: str


class ProjectMainCreate(ProjectMainBase):
    pass


class ProjectMainUpdate(PydanticModel):
    project_name: Optional[str] = None
    project_manager: Optional[str] = None
    estimated_start_date: Optional[datetime] = None
    estimated_completion_date: Optional[datetime] = None
    project_number: Optional[str] = None


class ProjectMainOut(ProjectMainBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True