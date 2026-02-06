from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class ProjectBase(BaseModel):
    """项目基础模型"""
    project_name: str
    product_name: str
    product_image: Optional[str] = None
    customer_name: str
    order_status: Optional[str] = None
    milestone_nodes: Optional[dict] = None
    responsible_dept: Optional[str] = None
    planned_start_date: Optional[datetime] = None
    planned_end_date: Optional[datetime] = None
    actual_completion_date: Optional[datetime] = None
    project_leader: Optional[str] = None
    exception_type: Optional[str] = None
    impact_duration: Optional[str] = None
    response_measures: Optional[str] = None
    user_id: Optional[int] = None
    dept_id: Optional[int] = None


class ProjectCreate(ProjectBase):
    """创建项目时的模型"""
    pass


class ProjectUpdate(BaseModel):
    """更新项目时的模型"""
    project_name: Optional[str] = None
    product_name: Optional[str] = None
    product_image: Optional[str] = None
    customer_name: Optional[str] = None
    order_status: Optional[str] = None
    milestone_nodes: Optional[dict] = None
    responsible_dept: Optional[str] = None
    planned_start_date: Optional[datetime] = None
    planned_end_date: Optional[datetime] = None
    actual_completion_date: Optional[datetime] = None
    project_leader: Optional[str] = None
    exception_type: Optional[str] = None
    impact_duration: Optional[str] = None
    response_measures: Optional[str] = None
    user_id: Optional[int] = None
    dept_id: Optional[int] = None


class ProjectInDBBase(ProjectBase):
    """数据库中项目的基本模型"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class Project(ProjectInDBBase):
    """返回给前端的项目模型"""
    pass


class ProjectList(BaseModel):
    """项目列表模型"""
    total: int
    items: List[Project]