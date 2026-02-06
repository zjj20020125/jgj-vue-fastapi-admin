from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime


class QualityIssueBase(BaseModel):
    """质量问题基础模型"""
    sequence_number: str = Field(..., alias='sequenceNumber', description="序号", max_length=50)
    project_name: str = Field(..., alias='projectName', description="项目名称", max_length=200)
    car_number: str = Field(..., alias='carNumber', description="车号", max_length=100)
    process_step: str = Field(..., alias='processStep', description="工序", max_length=100)
    defect_count: int = Field(..., alias='defectCount', description="缺陷个数", ge=0)
    defect_photos: Optional[str] = Field(None, alias='defectPhotos', description="缺陷照片（JSON格式存储）")
    rework_personnel: str = Field(..., alias='reworkPersonnel', description="返工人员", max_length=50)
    retest_personnel: str = Field(..., alias='retestPersonnel', description="复探人员", max_length=50)
    retest_result: Optional[str] = Field(None, alias='retestResult', description="复探结果")

    @field_validator('defect_photos', mode='before')
    @classmethod
    def validate_defect_photos(cls, v):
        if v is None:
            return '[]'
        if isinstance(v, str):
            return v  # 已经是字符串，直接返回
        if isinstance(v, (list, dict)):
            import json
            return json.dumps(v)  # 转换为JSON字符串
        return str(v)

    class Config:
        populate_by_name = True  # 允许使用别名和原始字段名


class QualityIssueCreate(QualityIssueBase):
    """创建质量问题模型"""
    pass


class QualityIssueUpdate(BaseModel):
    """更新质量问题模型"""
    sequence_number: Optional[str] = Field(None, alias='sequenceNumber', description="序号", max_length=50)
    project_name: Optional[str] = Field(None, alias='projectName', description="项目名称", max_length=200)
    car_number: Optional[str] = Field(None, alias='carNumber', description="车号", max_length=100)
    process_step: Optional[str] = Field(None, alias='processStep', description="工序", max_length=100)
    defect_count: Optional[int] = Field(None, alias='defectCount', description="缺陷个数", ge=0)
    defect_photos: Optional[str] = Field(None, alias='defectPhotos', description="缺陷照片（JSON格式存储）")
    rework_personnel: Optional[str] = Field(None, alias='reworkPersonnel', description="返工人员", max_length=50)
    retest_personnel: Optional[str] = Field(None, alias='retestPersonnel', description="复探人员", max_length=50)
    retest_result: Optional[str] = Field(None, alias='retestResult', description="复探结果")
    is_active: Optional[bool] = Field(None, alias='isActive', description="是否激活")

    @field_validator('defect_photos', mode='before')
    @classmethod
    def validate_defect_photos(cls, v):
        if v is None:
            return '[]'
        if isinstance(v, str):
            return v  # 已经是字符串，直接返回
        if isinstance(v, (list, dict)):
            import json
            return json.dumps(v)  # 转换为JSON字符串
        return str(v)

    class Config:
        populate_by_name = True  # 允许使用别名和原始字段名


class QualityIssueInDBBase(QualityIssueBase):
    """数据库中的质量问题基础模型"""
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
        populate_by_name = True  # 允许使用别名和原始字段名


class QualityIssue(QualityIssueInDBBase):
    """质量问题响应模型"""
    pass


class QualityIssueHistoryItem(BaseModel):
    """质量问题历史记录项"""
    id: int
    quality_issue_id: int
    field_name: str
    old_value: Optional[str]
    new_value: Optional[str]
    changed_by: Optional[str]
    changed_at: datetime


class QualityIssueWithHistory(QualityIssue):
    """包含历史记录的质量问题模型"""
    histories: List[QualityIssueHistoryItem] = []


class QualityIssueListResponse(BaseModel):
    """质量问题列表响应"""
    data: List[QualityIssue]
    total: int
    page: int
    page_size: int