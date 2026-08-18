from pydantic import BaseModel
from typing import Optional, List
from datetime import date, datetime


class AssetCategoryDict(BaseModel):
    id: Optional[int] = None
    category_code: str
    category_name: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class AssetCategoryDictCreate(BaseModel):
    category_code: str
    category_name: str


class AssetCategoryDictUpdate(BaseModel):
    category_code: Optional[str] = None
    category_name: Optional[str] = None


class FixedAsset(BaseModel):
    id: Optional[int] = None
    asset_code: str
    asset_name: str
    asset_model: Optional[str] = None
    asset_qty: Optional[int] = 1
    dept_name: str
    user_name: Optional[str] = None
    location: str
    entry_date: date
    original_value: Optional[float] = 0.00
    accum_depreciation: Optional[float] = 0.00
    net_value: Optional[float] = 0.00
    is_over_age: Optional[bool] = False
    asset_status: Optional[str] = '在用'
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    data_source: Optional[str] = '结构件事业部计算机明细'

    class Config:
        from_attributes = True


class FixedAssetCreate(BaseModel):
    asset_code: str
    asset_name: str
    asset_model: Optional[str] = None
    asset_qty: Optional[int] = 1
    dept_name: str
    user_name: Optional[str] = None
    location: str
    entry_date: date
    original_value: Optional[float] = 0.00
    accum_depreciation: Optional[float] = 0.00
    net_value: Optional[float] = 0.00
    is_over_age: Optional[bool] = False
    asset_status: Optional[str] = '在用'


class FixedAssetUpdate(BaseModel):
    asset_name: Optional[str] = None
    asset_model: Optional[str] = None
    asset_qty: Optional[int] = None
    dept_name: Optional[str] = None
    user_name: Optional[str] = None
    location: Optional[str] = None
    entry_date: Optional[date] = None
    original_value: Optional[float] = None
    accum_depreciation: Optional[float] = None
    net_value: Optional[float] = None
    is_over_age: Optional[bool] = None
    asset_status: Optional[str] = None


class ImportResult(BaseModel):
    success_count: int
    fail_count: int
    fail_messages: List[str]


class ListResponse(BaseModel):
    data: List[FixedAsset]
    total: int
    page: int
    page_size: int
