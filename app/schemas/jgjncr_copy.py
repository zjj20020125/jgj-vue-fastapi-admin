from datetime import date, datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class JgjNcrCreate(BaseModel):
    """创建NCR记录"""
    ncr_number: str = Field(..., description="NCR编号")
    project_name: str = Field(..., description="项目名称")
    product_name: str = Field(..., description="产品名称")
    supplier_name: Optional[str] = Field(None, description="供应商名称")
    defect_type: str = Field(..., description="缺陷类型")
    defect_description: str = Field(..., description="缺陷描述")
    defect_location: Optional[str] = Field(None, description="缺陷位置")
    defect_photos: Optional[str] = Field(None, description="缺陷照片（JSON格式）")
    discovery_date: date = Field(..., description="发现问题日期")
    inspection_date: Optional[date] = Field(None, description="检验日期")
    inspector: str = Field(..., description="检验员")
    responsible_department: str = Field(..., description="责任部门")
    responsible_person: Optional[str] = Field(None, description="责任人")
    status: str = Field("待处理", description="状态")
    priority: str = Field("中", description="优先级")
    corrective_action: Optional[str] = Field(None, description="纠正措施")
    preventive_action: Optional[str] = Field(None, description="预防措施")
    action_deadline: Optional[date] = Field(None, description="措施截止日期")
    cost_impact: Optional[float] = Field(None, description="成本影响")
    rework_hours: Optional[float] = Field(None, description="返工工时")


class JgjNcrUpdate(BaseModel):
    """更新NCR记录"""
    project_name: Optional[str] = None
    product_name: Optional[str] = None
    supplier_name: Optional[str] = None
    defect_type: Optional[str] = None
    defect_description: Optional[str] = None
    defect_location: Optional[str] = None
    defect_photos: Optional[str] = None
    discovery_date: Optional[date] = None
    inspection_date: Optional[date] = None
    inspector: Optional[str] = None
    responsible_department: Optional[str] = None
    responsible_person: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    corrective_action: Optional[str] = None
    preventive_action: Optional[str] = None
    action_deadline: Optional[date] = None
    verification_result: Optional[str] = None
    verified_by: Optional[str] = None
    verification_date: Optional[date] = None
    cost_impact: Optional[float] = None
    rework_hours: Optional[float] = None
    closure_date: Optional[date] = None
    closed_by: Optional[str] = None
    closure_remarks: Optional[str] = None
    is_active: Optional[bool] = None


class JgjNcrHistoryItem(BaseModel):
    """NCR历史记录项"""
    id: int
    field_name: str
    old_value: Optional[str]
    new_value: Optional[str]
    changed_by: Optional[str]
    changed_at: datetime
    change_reason: Optional[str]


class JgjNcr(BaseModel):
    """NCR基本信息"""
    id: int
    ncr_number: str
    project_name: str
    product_name: str
    supplier_name: Optional[str]
    defect_type: str
    defect_description: str
    defect_location: Optional[str]
    defect_photos: Optional[str]
    discovery_date: date
    inspection_date: Optional[date]
    inspector: str
    responsible_department: str
    responsible_person: Optional[str]
    status: str
    priority: str
    corrective_action: Optional[str]
    preventive_action: Optional[str]
    action_deadline: Optional[date]
    verification_result: Optional[str]
    verified_by: Optional[str]
    verification_date: Optional[date]
    cost_impact: Optional[float]
    rework_hours: Optional[float]
    closure_date: Optional[date]
    closed_by: Optional[str]
    closure_remarks: Optional[str]
    is_active: bool
    source_system: str
    created_at: datetime
    updated_at: datetime


class JgjNcrWithHistory(JgjNcr):
    """带历史记录的NCR信息"""
    histories: List[JgjNcrHistoryItem] = []


class JgjNcrListResponse(BaseModel):
    """NCR列表响应"""
    data: List[JgjNcr]
    total: int
    page: int
    page_size: int


class JgjNcrStatistics(BaseModel):
    """NCR统计信息"""
    total_count: int
    pending_count: int
    processing_count: int
    completed_count: int
    closed_count: int
    high_priority_count: int
    medium_priority_count: int
    low_priority_count: int
    avg_resolution_days: Optional[float]
    cost_impact_total: Optional[float]