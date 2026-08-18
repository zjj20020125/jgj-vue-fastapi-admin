from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class QuotationProductBase(BaseModel):
    name: str
    customer_name: Optional[str] = None
    drawing_no: Optional[str] = None
    product_category: Optional[str] = None
    material: Optional[str] = None
    quantity: Optional[int] = 1
    net_weight: Optional[float] = None
    packaging_plan: Optional[str] = None
    has_moq: Optional[str] = None
    remark: Optional[str] = None

    finance_backlog_price: Optional[float] = None
    finance_outsourced: Optional[float] = None
    finance_profile: Optional[float] = None
    finance_plate: Optional[float] = None
    finance_material_total: Optional[float] = None
    finance_processing: Optional[float] = None
    finance_surface: Optional[float] = None
    finance_direct_cost: Optional[float] = None
    finance_manufacturing: Optional[float] = None
    finance_packaging: Optional[float] = None
    finance_transport: Optional[float] = None
    finance_unit_cost: Optional[float] = None
    finance_one_time_fee: Optional[float] = None
    finance_market_ratio: Optional[float] = None

    marketing_direct_cost: Optional[float] = None
    marketing_manufacturing: Optional[float] = None
    marketing_packaging: Optional[float] = None
    marketing_transport: Optional[float] = None
    marketing_unit_cost: Optional[float] = None


class QuotationProductCreate(QuotationProductBase):
    pass


class QuotationProductUpdate(BaseModel):
    name: Optional[str] = None
    customer_name: Optional[str] = None
    drawing_no: Optional[str] = None
    product_category: Optional[str] = None
    material: Optional[str] = None
    quantity: Optional[int] = None
    net_weight: Optional[float] = None
    packaging_plan: Optional[str] = None
    has_moq: Optional[str] = None
    remark: Optional[str] = None
    finance_backlog_price: Optional[float] = None
    finance_outsourced: Optional[float] = None
    finance_profile: Optional[float] = None
    finance_plate: Optional[float] = None
    finance_material_total: Optional[float] = None
    finance_processing: Optional[float] = None
    finance_surface: Optional[float] = None
    finance_direct_cost: Optional[float] = None
    finance_manufacturing: Optional[float] = None
    finance_packaging: Optional[float] = None
    finance_transport: Optional[float] = None
    finance_unit_cost: Optional[float] = None
    finance_one_time_fee: Optional[float] = None
    finance_market_ratio: Optional[float] = None
    marketing_direct_cost: Optional[float] = None
    marketing_manufacturing: Optional[float] = None
    marketing_packaging: Optional[float] = None
    marketing_transport: Optional[float] = None
    marketing_unit_cost: Optional[float] = None


class QuotationProduct(BaseModel):
    id: Optional[int] = None
    name: str
    customer_name: Optional[str] = None
    drawing_no: Optional[str] = None
    product_category: Optional[str] = None
    material: Optional[str] = None
    quantity: Optional[int] = 1
    net_weight: Optional[float] = None
    packaging_plan: Optional[str] = None
    has_moq: Optional[str] = None
    remark: Optional[str] = None
    finance_backlog_price: Optional[float] = None
    finance_outsourced: Optional[float] = None
    finance_profile: Optional[float] = None
    finance_plate: Optional[float] = None
    finance_material_total: Optional[float] = None
    finance_processing: Optional[float] = None
    finance_surface: Optional[float] = None
    finance_direct_cost: Optional[float] = None
    finance_manufacturing: Optional[float] = None
    finance_packaging: Optional[float] = None
    finance_transport: Optional[float] = None
    finance_unit_cost: Optional[float] = None
    finance_one_time_fee: Optional[float] = None
    finance_market_ratio: Optional[float] = None
    marketing_direct_cost: Optional[float] = None
    marketing_manufacturing: Optional[float] = None
    marketing_packaging: Optional[float] = None
    marketing_transport: Optional[float] = None
    marketing_unit_cost: Optional[float] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ImportResult(BaseModel):
    success_count: int
    fail_count: int
    fail_messages: List[str]


class ListResponse(BaseModel):
    data: List[QuotationProduct]
    total: int
    page: int
    page_size: int
