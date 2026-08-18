from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime


class SysWorkCenterBase(BaseModel):
    work_center_code: str = Field(..., description='工作中心编码')
    work_center_name: str = Field(..., description='工作中心名称')
    dept_name: Optional[str] = Field(None, description='所属部门')


class SysWorkCenterCreate(SysWorkCenterBase):
    pass


class SysWorkCenterUpdate(SysWorkCenterBase):
    is_valid: Optional[bool] = Field(True, description='是否有效')


class SysWorkCenter(SysWorkCenterBase):
    work_center_id: int = Field(..., description='工作中心ID')
    is_valid: bool = Field(True, description='是否有效')
    create_time: datetime = Field(..., description='创建时间')
    update_time: datetime = Field(..., description='更新时间')

    class Config:
        from_attributes = True


class SysSupplierBase(BaseModel):
    supplier_code: str = Field(..., description='供应商编码')
    supplier_name: str = Field(..., description='供应商名称')
    contact_person: Optional[str] = Field(None, description='联系人')


class SysSupplierCreate(SysSupplierBase):
    pass


class SysSupplierUpdate(SysSupplierBase):
    is_valid: Optional[bool] = Field(True, description='是否有效')


class SysSupplier(SysSupplierBase):
    supplier_id: int = Field(..., description='供应商ID')
    is_valid: bool = Field(True, description='是否有效')
    create_time: datetime = Field(..., description='创建时间')
    update_time: datetime = Field(..., description='更新时间')

    class Config:
        from_attributes = True


class SysMaterialBase(BaseModel):
    material_code: str = Field(..., description='物料编码')
    material_name: str = Field(..., description='物料名称')
    spec: Optional[str] = Field(None, description='规格型号')
    unit: Optional[str] = Field(None, description='单位')


class SysMaterialCreate(SysMaterialBase):
    pass


class SysMaterialUpdate(SysMaterialBase):
    is_valid: Optional[bool] = Field(True, description='是否有效')


class SysMaterial(SysMaterialBase):
    material_id: int = Field(..., description='物料ID')
    is_valid: bool = Field(True, description='是否有效')
    create_time: datetime = Field(..., description='创建时间')
    update_time: datetime = Field(..., description='更新时间')

    class Config:
        from_attributes = True


class ProductionOrderMainBase(BaseModel):
    order_no: str = Field(..., description='单据编号/生产订单号')
    project_no: Optional[str] = Field(None, description='项目号')
    project_name: Optional[str] = Field(None, description='项目名称')
    product_code: Optional[str] = Field(None, description='产品编码')
    product_name: Optional[str] = Field(None, description='产品名称')
    car_no: Optional[str] = Field(None, description='车号')
    order_qty: Optional[int] = Field(None, description='订单数量')
    work_center_id: Optional[int] = Field(None, description='工作中心ID')
    work_center_name: Optional[str] = Field(None, description='工作中心名称')
    order_status: Optional[str] = Field(None, description='单据状态')
    actual_start_date: Optional[date] = Field(None, description='实际开工日期')


class ProductionOrderMainCreate(ProductionOrderMainBase):
    pass


class ProductionOrderMainUpdate(ProductionOrderMainBase):
    pass


class ProductionOrderMain(ProductionOrderMainBase):
    order_id: int = Field(..., description='订单ID')
    create_time: datetime = Field(..., description='创建时间')
    update_time: datetime = Field(..., description='更新时间')

    class Config:
        from_attributes = True


class ProductionExceptionDetailBase(BaseModel):
    exception_type: str = Field(..., description='异常类型')
    exception_level: Optional[str] = Field('一般', description='异常等级：一般/重要/紧急')
    order_id: Optional[int] = Field(None, description='关联生产订单ID')
    order_no: str = Field(..., description='单据编号')
    project_no: Optional[str] = Field(None, description='项目号')
    project_name: Optional[str] = Field(None, description='项目名称')
    material_id: Optional[int] = Field(None, description='关联物料ID')
    material_code: Optional[str] = Field(None, description='物料编码')
    material_name: Optional[str] = Field(None, description='物料名称')
    work_center_id: Optional[int] = Field(None, description='关联工作中心ID')
    work_center_name: Optional[str] = Field(None, description='工作中心名称')
    supplier_id: Optional[int] = Field(None, description='关联供应商ID')
    supplier_name: Optional[str] = Field(None, description='供应商名称')
    exception_desc: Optional[str] = Field(None, description='异常描述')
    exception_qty: Optional[int] = Field(None, description='异常数量/项数')
    exception_days: Optional[int] = Field(None, description='异常天数/超期天数')
    confirm_date: Optional[date] = Field(None, description='异常确认日期')
    handle_status: Optional[str] = Field('未处理', description='处理状态：未处理/处理中/已闭环')
    handle_result: Optional[str] = Field(None, description='处理结果')
    source_sheet: str = Field(..., description='数据来源Sheet')


class ProductionExceptionDetailCreate(ProductionExceptionDetailBase):
    pass


class ProductionExceptionDetailUpdate(ProductionExceptionDetailBase):
    pass


class ProductionExceptionDetail(ProductionExceptionDetailBase):
    exception_id: int = Field(..., description='异常记录ID')
    create_time: datetime = Field(..., description='创建时间')
    update_time: datetime = Field(..., description='更新时间')

    class Config:
        from_attributes = True


class ProductionOverviewStats(BaseModel):
    total_exceptions: int = Field(0, description='异常总数')
    pending_count: int = Field(0, description='未处理数量')
    processing_count: int = Field(0, description='处理中数量')
    closed_count: int = Field(0, description='已闭环数量')
    general_count: int = Field(0, description='一般等级数量')
    important_count: int = Field(0, description='重要等级数量')
    urgent_count: int = Field(0, description='紧急等级数量')
    total_orders: int = Field(0, description='生产订单总数')
    total_work_centers: int = Field(0, description='工作中心总数')


class ExceptionTypeStats(BaseModel):
    exception_type: str = Field(..., description='异常类型')
    count: int = Field(0, description='数量')
    pending_count: int = Field(0, description='未处理数量')


class ExceptionWorkCenterStats(BaseModel):
    work_center_name: str = Field(..., description='工作中心名称')
    count: int = Field(0, description='异常数量')


class ExceptionSupplierStats(BaseModel):
    supplier_name: str = Field(..., description='供应商名称')
    count: int = Field(0, description='异常数量')


class ExceptionDailyStats(BaseModel):
    date: str = Field(..., description='日期')
    count: int = Field(0, description='异常数量')


class ProductionSectionDetailBase(BaseModel):
    section_type: str = Field(..., description='版块类型')
    order_no: Optional[str] = Field(None, description='单据编号')
    data: Optional[dict] = Field(default=dict, description='原始数据JSON')


class ProductionSectionDetailCreate(ProductionSectionDetailBase):
    pass


class ProductionSectionDetailUpdate(ProductionSectionDetailBase):
    pass


class ProductionSectionDetail(ProductionSectionDetailBase):
    detail_id: int = Field(..., description='版块明细ID')
    create_time: datetime = Field(..., description='创建时间')
    update_time: datetime = Field(..., description='更新时间')

    class Config:
        from_attributes = True


class SectionTypeSchema(BaseModel):
    section_type: str = Field(..., description='版块类型')
    count: int = Field(0, description='数量')
    columns: Optional[list] = Field(default=list, description='列配置')


class ListResponse(BaseModel):
    data: List = Field(..., description='数据列表')
    total: int = Field(..., description='总数')
    page: int = Field(..., description='页码')
    page_size: int = Field(..., description='每页大小')