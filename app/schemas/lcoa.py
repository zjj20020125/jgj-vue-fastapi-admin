"""
LCOA 系统数据 Schema
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class LcoaBase(BaseModel):
    """LCOA 基础 Schema"""
    extracted_date: Optional[str] = None
    process_node_id: Optional[str] = None
    process_id: Optional[str] = None
    process_title: Optional[str] = None
    process_name: Optional[str] = None
    process_type: Optional[str] = None
    branch: Optional[str] = None
    department: Optional[str] = None
    node_operator: Optional[str] = None
    node_operation_type: Optional[str] = None
    node_name: Optional[str] = None
    first_receive_time: Optional[str] = None
    last_process_time: Optional[str] = None
    total_duration: Optional[str] = None
    total_timeout: Optional[str] = None


class LcoaCreate(LcoaBase):
    """创建 LCOA 记录"""
    pass


class LcoaUpdate(LcoaBase):
    """更新 LCOA 记录"""
    pass


class LcoaResponse(LcoaBase):
    """LCOA 响应"""
    id: int
    
    class Config:
        from_attributes = True


class SysNodealBase(BaseModel):
    """SysNodeal 基础 Schema"""
    extracted_date: Optional[str] = None
    process_node_id: Optional[str] = None
    process_id: Optional[str] = None
    process_title: Optional[str] = None
    process_name: Optional[str] = None
    process_type: Optional[str] = None
    branch: Optional[str] = None
    department: Optional[str] = None
    node_operator: Optional[str] = None
    node_operation_type: Optional[str] = None
    node_name: Optional[str] = None
    first_receive_time: Optional[str] = None
    last_process_time: Optional[str] = None
    total_duration: Optional[str] = None
    total_timeout: Optional[str] = None


class SysNodealCreate(SysNodealBase):
    """创建 SysNodeal 记录"""
    pass


class SysNodealUpdate(SysNodealBase):
    """更新 SysNodeal 记录"""
    pass


class SysNodealResponse(SysNodealBase):
    """SysNodeal 响应"""
    id: int
    
    class Config:
        from_attributes = True


class SysClubBase(BaseModel):
    """SysClub 基础 Schema"""
    extracted_date: Optional[str] = None
    department: Optional[str] = None
    personnel_count: Optional[str] = None
    timeout_count: Optional[str] = None


class SysClubCreate(SysClubBase):
    """创建 SysClub 记录"""
    pass


class SysClubUpdate(SysClubBase):
    """更新 SysClub 记录"""
    pass


class SysClubResponse(SysClubBase):
    """SysClub 响应"""
    id: int
    
    class Config:
        from_attributes = True


class SysXiangxiBase(BaseModel):
    """SysXiangxi 基础 Schema"""
    extracted_date: Optional[str] = None
    node_operator: Optional[str] = None
    department: Optional[str] = None
    node_operation_type: Optional[str] = None
    quantity: Optional[str] = None


class SysXiangxiCreate(SysXiangxiBase):
    """创建 SysXiangxi 记录"""
    pass


class SysXiangxiUpdate(SysXiangxiBase):
    """更新 SysXiangxi 记录"""
    pass


class SysXiangxiResponse(SysXiangxiBase):
    """SysXiangxi 响应"""
    id: int
    
    class Config:
        from_attributes = True


# 统计响应 Schema
class CountResponse(BaseModel):
    """数量统计响应"""
    total: int


class LatestDateResponse(BaseModel):
    """最新日期响应"""
    latest_date: str


class DailyStatsItem(BaseModel):
    """每日统计项"""
    date: str
    count: int


class XiangxiDetailItem(BaseModel):
    """详细信息项 (适配前端字段)"""
    shi_jian: Optional[str] = Field(None, alias="时间")
    xing_ming: Optional[str] = Field(None, alias="姓名")
    bu_men: Optional[str] = Field(None, alias="部门")
    liu_cheng_zhuang_tai: Optional[str] = Field(None, alias="流程状态")
    shu_liang: Optional[str] = Field(None, alias="数量")
