from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel as PydanticModel, ConfigDict


# ============ 主表 Schema ============
class ProcessChangeMainBase(PydanticModel):
    change_no: Optional[str] = None
    process_name: str
    initiator: str
    launch_time: datetime
    change_source: Optional[str] = None
    compiler: Optional[str] = None
    current_node: Optional[str] = None
    process_status: Optional[str] = None
    finish_time: Optional[datetime] = None
    product_name_drawing: Optional[str] = None
    change_reason_main: Optional[str] = None
    change_content_main: Optional[str] = None
    distribute_dept: Optional[str] = None
    product_name_drawing2: Optional[str] = None
    change_reason_detail: Optional[str] = None
    handle_internal: Optional[str] = None
    handle_supplier: Optional[str] = None
    handle_customer: Optional[str] = None
    handle_transit: Optional[str] = None
    process_engineering_user: Optional[str] = None
    process_document_user: Optional[str] = None
    process_material_user: Optional[str] = None
    process_semi_user: Optional[str] = None
    process_finished_user: Optional[str] = None
    process_quality_user: Optional[str] = None
    process_logistics_user: Optional[str] = None
    process_aftersale_user: Optional[str] = None
    plan_qty_car: Optional[str] = None
    outsource_plan_qty_car: Optional[str] = None
    material_qty_car: Optional[str] = None
    stock_qty_car: Optional[str] = None
    customer_uninstalled_qty_car: Optional[str] = None


class ProcessChangeMainCreate(ProcessChangeMainBase):
    pass


class ProcessChangeMainUpdate(PydanticModel):
    change_no: Optional[str] = None
    process_name: Optional[str] = None
    initiator: Optional[str] = None
    launch_time: Optional[datetime] = None
    change_source: Optional[str] = None
    compiler: Optional[str] = None
    current_node: Optional[str] = None
    process_status: Optional[str] = None
    finish_time: Optional[datetime] = None
    product_name_drawing: Optional[str] = None
    change_reason_main: Optional[str] = None
    change_content_main: Optional[str] = None
    distribute_dept: Optional[str] = None
    product_name_drawing2: Optional[str] = None
    change_reason_detail: Optional[str] = None
    handle_internal: Optional[str] = None
    handle_supplier: Optional[str] = None
    handle_customer: Optional[str] = None
    handle_transit: Optional[str] = None
    process_engineering_user: Optional[str] = None
    process_document_user: Optional[str] = None
    process_material_user: Optional[str] = None
    process_semi_user: Optional[str] = None
    process_finished_user: Optional[str] = None
    process_quality_user: Optional[str] = None
    process_logistics_user: Optional[str] = None
    process_aftersale_user: Optional[str] = None
    plan_qty_car: Optional[str] = None
    outsource_plan_qty_car: Optional[str] = None
    material_qty_car: Optional[str] = None
    stock_qty_car: Optional[str] = None
    customer_uninstalled_qty_car: Optional[str] = None


class ProcessChangeMainOut(ProcessChangeMainBase):
    change_id: int
    create_time: Optional[datetime] = None
    update_time: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# 别名（与项目其他 schema 命名风格保持一致，便于 controller 导入）
ProcessChangeMain = ProcessChangeMainOut


# ============ 明细表 Schema ============
class ProcessChangeItemBase(PydanticModel):
    change_id: Optional[int] = None
    item_name: Optional[str] = None
    material_spec: Optional[str] = None
    semi_product_name: Optional[str] = None
    finished_product_name: Optional[str] = None
    modify_file_name: Optional[str] = None
    drawing_replace_status: Optional[str] = None
    material_handle_method: Optional[str] = None
    semi_handle_method: Optional[str] = None
    finished_handle_method: Optional[str] = None
    scrap_order_status: Optional[str] = None
    handle_status: Optional[str] = None
    feedback_status: Optional[str] = None
    material_qty: Optional[str] = None
    semi_qty: Optional[str] = None
    finished_qty: Optional[str] = None
    remark: Optional[str] = None


class ProcessChangeItemCreate(ProcessChangeItemBase):
    pass


class ProcessChangeItemUpdate(PydanticModel):
    change_id: Optional[int] = None
    item_name: Optional[str] = None
    material_spec: Optional[str] = None
    semi_product_name: Optional[str] = None
    finished_product_name: Optional[str] = None
    modify_file_name: Optional[str] = None
    drawing_replace_status: Optional[str] = None
    material_handle_method: Optional[str] = None
    semi_handle_method: Optional[str] = None
    finished_handle_method: Optional[str] = None
    scrap_order_status: Optional[str] = None
    handle_status: Optional[str] = None
    feedback_status: Optional[str] = None
    material_qty: Optional[str] = None
    semi_qty: Optional[str] = None
    finished_qty: Optional[str] = None
    remark: Optional[str] = None


class ProcessChangeItemOut(ProcessChangeItemBase):
    item_id: int
    create_time: Optional[datetime] = None
    update_time: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# 别名（与项目其他 schema 命名风格保持一致，便于 controller 导入）
ProcessChangeItem = ProcessChangeItemOut


# ============ 主从表组合 Schema ============
class ProcessChangeWithItemsCreate(PydanticModel):
    """创建主表时附带明细列表"""
    main: ProcessChangeMainCreate
    items: List[ProcessChangeItemCreate] = []


class ProcessChangeWithItemsUpdate(PydanticModel):
    """更新主表时附带明细列表（整体替换明细）"""
    main: ProcessChangeMainUpdate
    items: List[ProcessChangeItemCreate] = []


class ProcessChangeWithItemsOut(PydanticModel):
    """主表 + 明细列表（详情查看）"""
    main: ProcessChangeMainOut
    items: List[ProcessChangeItemOut] = []
