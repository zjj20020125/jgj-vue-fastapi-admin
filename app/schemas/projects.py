from datetime import datetime, date
from typing import List, Optional
from pydantic import BaseModel


class ProjectsBase(BaseModel):
    """Projects基础模型"""
    project_serial_number: Optional[str] = None
    project_name: str
    project_manager: Optional[str] = None
    planned_start_date: Optional[date] = None
    planned_end_date: Optional[date] = None
    actual_end_date: Optional[datetime] = None
    project_status: Optional[str] = None


class ProjectsCreate(ProjectsBase):
    """创建项目时的模型"""
    pass


class ProjectsUpdate(BaseModel):
    """更新项目时的模型"""
    project_serial_number: Optional[str] = None
    project_name: Optional[str] = None
    project_manager: Optional[str] = None
    planned_start_date: Optional[date] = None
    planned_end_date: Optional[date] = None
    actual_end_date: Optional[datetime] = None
    project_status: Optional[str] = None


class ProjectsInDBBase(ProjectsBase):
    """数据库中项目的基本模型"""
    project_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class Projects(ProjectsInDBBase):
    """返回给前端的项目模型"""
    pass


class ProjectsList(BaseModel):
    """项目列表模型"""
    total: int
    items: List[Projects]