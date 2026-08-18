from fastapi import APIRouter, HTTPException, Query, UploadFile, File
from typing import Optional
from app.schemas.quotation import (
    QuotationProduct, QuotationProductCreate, QuotationProductUpdate,
    ImportResult, ListResponse
)
from app.controllers import quotation as quotation_controller
from app.core.dependency import DependAuth
from app.schemas.base import Success

router = APIRouter(prefix="/quotation", tags=["报价管理"])


@router.get("/list", dependencies=[DependAuth])
async def list_quotations(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    name: Optional[str] = Query(None),
    material: Optional[str] = Query(None),
):
    total, products = await quotation_controller.get_quotation_list(page, page_size, name, material)
    return Success(data=ListResponse(data=products, total=total, page=page, page_size=page_size))


@router.get("/{product_id}", dependencies=[DependAuth])
async def get_quotation(product_id: int):
    product = await quotation_controller.get_quotation_by_id(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="报价记录未找到")
    return Success(data=product)


@router.post("/", dependencies=[DependAuth])
async def create_quotation(data: QuotationProductCreate):
    product = await quotation_controller.create_quotation(data)
    return Success(data=product)


@router.put("/{product_id}", dependencies=[DependAuth])
async def update_quotation(product_id: int, data: QuotationProductUpdate):
    product = await quotation_controller.update_quotation(product_id, data)
    if not product:
        raise HTTPException(status_code=404, detail="报价记录未找到")
    return Success(data=product)


@router.delete("/{product_id}", dependencies=[DependAuth])
async def delete_quotation(product_id: int):
    deleted = await quotation_controller.delete_quotation(product_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="报价记录未找到")
    return Success(data={"message": "删除成功"})


@router.post("/import", dependencies=[DependAuth])
async def import_quotations(file: UploadFile = File(...)):
    if not file.filename.endswith(('.xls', '.xlsx')):
        raise HTTPException(status_code=400, detail="请上传Excel文件（.xls或.xlsx格式）")
    result = await quotation_controller.import_quotations(file)
    return Success(data=result)


@router.delete("/all", dependencies=[DependAuth])
async def delete_all_quotations():
    result = await quotation_controller.delete_all_quotations()
    return Success(data=result)
