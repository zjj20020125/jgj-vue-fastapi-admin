from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from typing import List, Optional
from app.schemas.fixed_asset import (
    FixedAsset, FixedAssetCreate, FixedAssetUpdate,
    AssetCategoryDict, AssetCategoryDictCreate, AssetCategoryDictUpdate,
    ImportResult, ListResponse
)
from app.controllers import fixed_asset as fixed_asset_controller
from app.models.fixed_asset import AssetCategoryDict as AssetCategoryDictModel, FixedAsset as FixedAssetModel
from app.core.dependency import DependAuth
from app.schemas.base import Success

router = APIRouter(prefix="/fixed-asset", tags=["固定资产管理"])


@router.get("/overview", dependencies=[DependAuth])
async def get_overview():
    data = await fixed_asset_controller.get_overview_stats()
    return Success(data=data)


@router.get("/status-stats", dependencies=[DependAuth])
async def get_status_stats():
    data = await fixed_asset_controller.get_status_stats()
    return Success(data=data)


@router.get("/dept-stats", dependencies=[DependAuth])
async def get_dept_stats():
    data = await fixed_asset_controller.get_dept_stats()
    return Success(data=data)


@router.get("/list", dependencies=[DependAuth])
async def list_assets(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    asset_name: Optional[str] = Query(None),
    dept_name: Optional[str] = Query(None),
    asset_status: Optional[str] = Query(None),
    is_over_age: Optional[bool] = Query(None)
):
    total, assets = await fixed_asset_controller.get_asset_list(page, page_size, asset_name, dept_name, asset_status, is_over_age)
    return Success(data=ListResponse(data=assets, total=total, page=page, page_size=page_size))


@router.post("/", dependencies=[DependAuth])
async def create_asset(asset: FixedAssetCreate):
    data = await fixed_asset_controller.create_asset(asset)
    return Success(data=data)


@router.get("/{asset_id}", dependencies=[DependAuth])
async def get_asset(asset_id: int):
    asset = await fixed_asset_controller.get_asset_by_id(asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="资产未找到")
    return Success(data=asset)


@router.put("/{asset_id}", dependencies=[DependAuth])
async def update_asset(asset_id: int, asset: FixedAssetUpdate):
    asset_obj = await fixed_asset_controller.update_asset(asset_id, asset)
    if not asset_obj:
        raise HTTPException(status_code=404, detail="资产未找到")
    return Success(data=asset_obj)


@router.delete("/{asset_id}", dependencies=[DependAuth])
async def delete_asset(asset_id: int):
    deleted = await fixed_asset_controller.delete_asset(asset_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="资产未找到")
    return Success(data={"message": "资产删除成功"})


@router.post("/import", dependencies=[DependAuth])
async def import_assets(file: UploadFile = File(...)):
    if not file.filename.endswith(('.xls', '.xlsx')):
        raise HTTPException(status_code=400, detail="请上传Excel文件（.xls或.xlsx格式）")
    result = await fixed_asset_controller.import_assets(file)
    return Success(data=result)


@router.get("/category/list", dependencies=[DependAuth])
async def list_categories():
    categories = await fixed_asset_controller.get_category_list()
    return Success(data=categories)


@router.post("/category", dependencies=[DependAuth])
async def create_category(category: AssetCategoryDictCreate):
    data = await AssetCategoryDictModel.create(**category.model_dump())
    return Success(data=data)


@router.get("/category/{category_id}", dependencies=[DependAuth])
async def get_category(category_id: int):
    category = await AssetCategoryDictModel.get_or_none(id=category_id)
    if not category:
        raise HTTPException(status_code=404, detail="分类未找到")
    return Success(data=category)


@router.put("/category/{category_id}", dependencies=[DependAuth])
async def update_category(category_id: int, category: AssetCategoryDictUpdate):
    cat = await AssetCategoryDictModel.get_or_none(id=category_id)
    if not cat:
        raise HTTPException(status_code=404, detail="分类未找到")
    await cat.update_from_dict(category.model_dump(exclude_unset=True))
    await cat.save()
    return Success(data=cat)


@router.delete("/category/{category_id}", dependencies=[DependAuth])
async def delete_category(category_id: int):
    cat = await AssetCategoryDictModel.get_or_none(id=category_id)
    if not cat:
        raise HTTPException(status_code=404, detail="分类未找到")
    await cat.delete()
    return Success(data={"message": "分类删除成功"})
