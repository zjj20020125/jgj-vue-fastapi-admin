from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime


class OfficeEquipmentBase(BaseModel):
    equipment_code: str = Field(..., description='设备编码')
    equipment_name: str = Field(..., description='设备名称')
    model: Optional[str] = Field(None, description='型号规格')
    brand: Optional[str] = Field(None, description='品牌')
    purchase_date: Optional[date] = Field(None, description='购入日期')
    purchase_price: Optional[float] = Field(None, description='购入价格')
    location: Optional[str] = Field(None, description='存放位置')
    status: Optional[str] = Field('normal', description='设备状态：normal/repair/scrapped')
    keeper: Optional[str] = Field(None, description='保管人')
    keeper_job_number: Optional[str] = Field(None, description='保管人工号')
    dept_id: Optional[int] = Field(None, description='所属部门ID')
    dept_name: Optional[str] = Field(None, description='所属部门')
    supplier: Optional[str] = Field(None, description='供应商')
    warranty_end_date: Optional[date] = Field(None, description='保修截止日期')
    asset_number: Optional[str] = Field(None, description='资产编号')
    remark: Optional[str] = Field(None, description='备注')


class OfficeEquipmentCreate(OfficeEquipmentBase):
    pass


class OfficeEquipmentUpdate(OfficeEquipmentBase):
    is_valid: Optional[bool] = Field(True, description='是否有效')


class OfficeEquipment(OfficeEquipmentBase):
    id: int = Field(..., description='设备ID')
    is_valid: bool = Field(True, description='是否有效')
    create_time: datetime = Field(..., description='创建时间')
    update_time: datetime = Field(..., description='更新时间')

    class Config:
        from_attributes = True


class EquipmentRepairBase(BaseModel):
    equipment_id: int = Field(..., description='设备ID')
    applicant: str = Field(..., description='申请人')
    applicant_job_number: str = Field(..., description='申请人工号')
    apply_date: Optional[date] = Field(None, description='申请日期')
    problem_description: str = Field(..., description='故障描述')
    repair_company: Optional[str] = Field(None, description='维修单位')
    repair_cost: Optional[float] = Field(None, description='维修费用')
    repair_date: Optional[date] = Field(None, description='维修日期')
    completion_date: Optional[date] = Field(None, description='完成日期')
    repair_result: Optional[str] = Field(None, description='维修结果')
    remark: Optional[str] = Field(None, description='备注')


class EquipmentRepairCreate(EquipmentRepairBase):
    pass


class EquipmentRepairUpdate(BaseModel):
    status: Optional[str] = Field(None, description='维修状态：pending/processing/completed/cancelled')
    repair_company: Optional[str] = Field(None, description='维修单位')
    repair_cost: Optional[float] = Field(None, description='维修费用')
    repair_date: Optional[date] = Field(None, description='维修日期')
    completion_date: Optional[date] = Field(None, description='完成日期')
    repair_result: Optional[str] = Field(None, description='维修结果')
    remark: Optional[str] = Field(None, description='备注')


class EquipmentRepair(EquipmentRepairBase):
    id: int = Field(..., description='维修记录ID')
    equipment_code: str = Field(..., description='设备编码')
    equipment_name: str = Field(..., description='设备名称')
    status: str = Field('pending', description='维修状态')
    is_valid: bool = Field(True, description='是否有效')
    create_time: datetime = Field(..., description='创建时间')
    update_time: datetime = Field(..., description='更新时间')

    class Config:
        from_attributes = True


class EquipmentApplyBase(BaseModel):
    apply_type: str = Field(..., description='申请类型：new/replacement/transfer')
    equipment_name: str = Field(..., description='设备名称')
    model: Optional[str] = Field(None, description='型号规格')
    brand: Optional[str] = Field(None, description='品牌')
    quantity: Optional[int] = Field(1, description='数量')
    applicant: str = Field(..., description='申请人')
    applicant_job_number: str = Field(..., description='申请人工号')
    dept_id: Optional[int] = Field(None, description='所属部门ID')
    dept_name: Optional[str] = Field(None, description='所属部门')
    apply_date: Optional[date] = Field(None, description='申请日期')
    reason: str = Field(..., description='申请理由')


class EquipmentApplyCreate(EquipmentApplyBase):
    pass


class EquipmentApplyUpdate(BaseModel):
    status: Optional[str] = Field(None, description='申请状态：pending/approved/rejected/purchased/issued/cancelled')
    approver: Optional[str] = Field(None, description='审批人')
    approve_date: Optional[date] = Field(None, description='审批日期')
    approve_comment: Optional[str] = Field(None, description='审批意见')
    purchase_date: Optional[date] = Field(None, description='采购日期')
    purchase_price: Optional[float] = Field(None, description='采购价格')
    supplier: Optional[str] = Field(None, description='供应商')
    issue_date: Optional[date] = Field(None, description='发放日期')
    equipment_id: Optional[int] = Field(None, description='关联设备ID')
    remark: Optional[str] = Field(None, description='备注')


class EquipmentApply(EquipmentApplyBase):
    id: int = Field(..., description='申请记录ID')
    status: str = Field('pending', description='申请状态')
    approver: Optional[str] = Field(None, description='审批人')
    approve_date: Optional[date] = Field(None, description='审批日期')
    approve_comment: Optional[str] = Field(None, description='审批意见')
    purchase_date: Optional[date] = Field(None, description='采购日期')
    purchase_price: Optional[float] = Field(None, description='采购价格')
    supplier: Optional[str] = Field(None, description='供应商')
    issue_date: Optional[date] = Field(None, description='发放日期')
    equipment_id: Optional[int] = Field(None, description='关联设备ID')
    remark: Optional[str] = Field(None, description='备注')
    is_valid: bool = Field(True, description='是否有效')
    create_time: datetime = Field(..., description='创建时间')
    update_time: datetime = Field(..., description='更新时间')

    class Config:
        from_attributes = True


class EquipmentOverviewStats(BaseModel):
    total_equipment: int = Field(..., description='设备总数')
    normal_count: int = Field(..., description='正常使用数量')
    repair_count: int = Field(..., description='维修中数量')
    scrapped_count: int = Field(..., description='已报废数量')
    total_value: float = Field(..., description='设备总价值')
    pending_repair: int = Field(..., description='待维修申请数')
    pending_apply: int = Field(..., description='待审批申请数')


class ListResponse(BaseModel):
    data: List = Field(..., description='数据列表')
    total: int = Field(..., description='总条数')
    page: int = Field(..., description='当前页')
    page_size: int = Field(..., description='每页条数')