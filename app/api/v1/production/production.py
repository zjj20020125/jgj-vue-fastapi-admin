from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from typing import List, Optional
import os

from app.schemas.production import (
    SysWorkCenter, SysWorkCenterCreate, SysWorkCenterUpdate,
    SysSupplier, SysSupplierCreate, SysSupplierUpdate,
    SysMaterial, SysMaterialCreate, SysMaterialUpdate,
    ProductionOrderMain, ProductionOrderMainCreate, ProductionOrderMainUpdate,
    ProductionExceptionDetail, ProductionExceptionDetailCreate, ProductionExceptionDetailUpdate,
    ProductionOverviewStats, ExceptionTypeStats, ExceptionWorkCenterStats,
    ExceptionSupplierStats, ExceptionDailyStats, ListResponse,
    ProductionSectionDetail, ProductionSectionDetailCreate, ProductionSectionDetailUpdate,
    SectionTypeSchema
)
from app.controllers.production import production_controller
from app.core.dependency import DependAuth
from app.schemas.base import Success, SuccessExtra

router = APIRouter(prefix="/production", tags=["生产异常管理"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.get("/overview", dependencies=[DependAuth])
async def get_overview():
    data = await production_controller.get_overview_stats()
    return {"code": 200, "msg": "OK", "data": data}


@router.get("/exception-type-stats", dependencies=[DependAuth])
async def get_exception_type_stats():
    data = await production_controller.get_exception_type_stats()
    return {"code": 200, "msg": "OK", "data": data}


@router.get("/work-center-stats", dependencies=[DependAuth])
async def get_work_center_stats():
    data = await production_controller.get_work_center_stats()
    return {"code": 200, "msg": "OK", "data": data}


@router.get("/supplier-stats", dependencies=[DependAuth])
async def get_supplier_stats():
    data = await production_controller.get_supplier_stats()
    return {"code": 200, "msg": "OK", "data": data}


@router.get("/daily-stats", dependencies=[DependAuth])
async def get_daily_stats(days: int = Query(7, ge=1, le=30)):
    data = await production_controller.get_daily_stats(days)
    return {"code": 200, "msg": "OK", "data": data}


@router.get("/exceptions", dependencies=[DependAuth])
async def list_exceptions(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    exception_type: Optional[str] = Query(None),
    handle_status: Optional[str] = Query(None),
    exception_level: Optional[str] = Query(None),
    work_center_id: Optional[int] = Query(None),
    supplier_id: Optional[int] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None)
):
    total, details = await production_controller.get_exception_list(
        page, page_size, exception_type, handle_status, exception_level,
        work_center_id, supplier_id, start_date, end_date
    )
    return {"code": 200, "msg": "OK", "data": details, "total": total, "page": page, "page_size": page_size}


@router.post("/exceptions", dependencies=[DependAuth])
async def create_exception(exception: ProductionExceptionDetailCreate):
    data = await production_controller.create_exception(exception)
    return {"code": 200, "msg": "OK", "data": data}


@router.get("/exceptions/{exception_id}", dependencies=[DependAuth])
async def get_exception(exception_id: int):
    exception = await production_controller.get_exception_by_id(exception_id)
    if not exception:
        raise HTTPException(status_code=404, detail="异常记录未找到")
    return {"code": 200, "msg": "OK", "data": exception}


@router.put("/exceptions/{exception_id}", dependencies=[DependAuth])
async def update_exception(exception_id: int, exception: ProductionExceptionDetailUpdate):
    data = await production_controller.update_exception(exception_id, exception)
    if not data:
        raise HTTPException(status_code=404, detail="异常记录未找到")
    return {"code": 200, "msg": "OK", "data": data}


@router.delete("/exceptions/{exception_id}", dependencies=[DependAuth])
async def delete_exception(exception_id: int):
    deleted = await production_controller.delete_exception(exception_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="异常记录未找到")
    return {"code": 200, "msg": "OK", "data": {"message": "异常记录删除成功"}}


@router.get("/work-centers", dependencies=[DependAuth])
async def list_work_centers(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    work_center_name: Optional[str] = Query(None)
):
    total, work_centers = await production_controller.get_work_centers(page, page_size, work_center_name)
    return {"code": 200, "msg": "OK", "data": work_centers, "total": total, "page": page, "page_size": page_size}


@router.post("/work-centers", dependencies=[DependAuth])
async def create_work_center(work_center: SysWorkCenterCreate):
    data = await production_controller.create_work_center(work_center)
    return {"code": 200, "msg": "OK", "data": data}


@router.get("/work-centers/{work_center_id}", dependencies=[DependAuth])
async def get_work_center(work_center_id: int):
    work_center = await production_controller.get_work_center_by_id(work_center_id)
    if not work_center:
        raise HTTPException(status_code=404, detail="工作中心未找到")
    return {"code": 200, "msg": "OK", "data": work_center}


@router.put("/work-centers/{work_center_id}", dependencies=[DependAuth])
async def update_work_center(work_center_id: int, work_center: SysWorkCenterUpdate):
    data = await production_controller.update_work_center(work_center_id, work_center)
    if not data:
        raise HTTPException(status_code=404, detail="工作中心未找到")
    return {"code": 200, "msg": "OK", "data": data}


@router.delete("/work-centers/{work_center_id}", dependencies=[DependAuth])
async def delete_work_center(work_center_id: int):
    deleted = await production_controller.delete_work_center(work_center_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="工作中心未找到")
    return {"code": 200, "msg": "OK", "data": {"message": "工作中心删除成功"}}


@router.get("/suppliers", dependencies=[DependAuth])
async def list_suppliers(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    supplier_name: Optional[str] = Query(None)
):
    total, suppliers = await production_controller.get_suppliers(page, page_size, supplier_name)
    return {"code": 200, "msg": "OK", "data": suppliers, "total": total, "page": page, "page_size": page_size}


@router.post("/suppliers", dependencies=[DependAuth])
async def create_supplier(supplier: SysSupplierCreate):
    data = await production_controller.create_supplier(supplier)
    return {"code": 200, "msg": "OK", "data": data}


@router.get("/suppliers/{supplier_id}", dependencies=[DependAuth])
async def get_supplier(supplier_id: int):
    supplier = await production_controller.get_supplier_by_id(supplier_id)
    if not supplier:
        raise HTTPException(status_code=404, detail="供应商未找到")
    return {"code": 200, "msg": "OK", "data": supplier}


@router.put("/suppliers/{supplier_id}", dependencies=[DependAuth])
async def update_supplier(supplier_id: int, supplier: SysSupplierUpdate):
    data = await production_controller.update_supplier(supplier_id, supplier)
    if not data:
        raise HTTPException(status_code=404, detail="供应商未找到")
    return {"code": 200, "msg": "OK", "data": data}


@router.delete("/suppliers/{supplier_id}", dependencies=[DependAuth])
async def delete_supplier(supplier_id: int):
    deleted = await production_controller.delete_supplier(supplier_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="供应商未找到")
    return {"code": 200, "msg": "OK", "data": {"message": "供应商删除成功"}}


@router.get("/materials", dependencies=[DependAuth])
async def list_materials(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    material_name: Optional[str] = Query(None)
):
    total, materials = await production_controller.get_materials(page, page_size, material_name)
    return {"code": 200, "msg": "OK", "data": materials, "total": total, "page": page, "page_size": page_size}


@router.post("/materials", dependencies=[DependAuth])
async def create_material(material: SysMaterialCreate):
    data = await production_controller.create_material(material)
    return {"code": 200, "msg": "OK", "data": data}


@router.get("/materials/{material_id}", dependencies=[DependAuth])
async def get_material(material_id: int):
    material = await production_controller.get_material_by_id(material_id)
    if not material:
        raise HTTPException(status_code=404, detail="物料未找到")
    return {"code": 200, "msg": "OK", "data": material}


@router.put("/materials/{material_id}", dependencies=[DependAuth])
async def update_material(material_id: int, material: SysMaterialUpdate):
    data = await production_controller.update_material(material_id, material)
    if not data:
        raise HTTPException(status_code=404, detail="物料未找到")
    return {"code": 200, "msg": "OK", "data": data}


@router.delete("/materials/{material_id}", dependencies=[DependAuth])
async def delete_material(material_id: int):
    deleted = await production_controller.delete_material(material_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="物料未找到")
    return {"code": 200, "msg": "OK", "data": {"message": "物料删除成功"}}


@router.get("/orders", dependencies=[DependAuth])
async def list_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    order_no: Optional[str] = Query(None),
    project_no: Optional[str] = Query(None)
):
    total, orders = await production_controller.get_orders(page, page_size, order_no, project_no)
    return {"code": 200, "msg": "OK", "data": orders, "total": total, "page": page, "page_size": page_size}


@router.post("/orders", dependencies=[DependAuth])
async def create_order(order: ProductionOrderMainCreate):
    data = await production_controller.create_order(order)
    return {"code": 200, "msg": "OK", "data": data}


@router.get("/orders/{order_id}", dependencies=[DependAuth])
async def get_order(order_id: int):
    order = await production_controller.get_order_by_id(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="生产订单未找到")
    return {"code": 200, "msg": "OK", "data": order}


@router.put("/orders/{order_id}", dependencies=[DependAuth])
async def update_order(order_id: int, order: ProductionOrderMainUpdate):
    data = await production_controller.update_order(order_id, order)
    if not data:
        raise HTTPException(status_code=404, detail="生产订单未找到")
    return {"code": 200, "msg": "OK", "data": data}


@router.delete("/orders/{order_id}", dependencies=[DependAuth])
async def delete_order(order_id: int):
    deleted = await production_controller.delete_order(order_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="生产订单未找到")
    return {"code": 200, "msg": "OK", "data": {"message": "生产订单删除成功"}}


@router.get("/section-types", dependencies=[DependAuth])
async def get_section_types():
    data = await production_controller.get_section_types()
    return {"code": 200, "msg": "OK", "data": data}


@router.get("/section-details", dependencies=[DependAuth])
async def list_section_details(
    section_type: str = Query(..., description="版块类型"),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=10000),
    keyword: Optional[str] = Query(None)
):
    total, details = await production_controller.get_section_details(
        section_type, page, page_size, keyword
    )
    return {"code": 200, "msg": "OK", "data": details, "total": total, "page": page, "page_size": page_size}


@router.post("/import", dependencies=[DependAuth])
async def import_production_data(file: UploadFile = File(...)):
    print(f"=== 收到导入请求 ===")
    print(f"文件名: {file.filename}")
    print(f"文件大小: {file.size}")
    
    file_ext = os.path.splitext(file.filename)[1].lower()
    print(f"文件扩展名: {file_ext}")
    
    if file_ext not in ['.xls', '.xlsx']:
        raise HTTPException(status_code=400, detail="只支持Excel文件(.xls, .xlsx)")
    
    import uuid
    safe_filename = f"{uuid.uuid4().hex}{file_ext}"
    file_path = os.path.join(UPLOAD_DIR, safe_filename)
    print(f"保存路径: {file_path}")
    
    try:
        content = await file.read()
        print(f"读取文件内容大小: {len(content)} bytes")
        
        with open(file_path, "wb") as buffer:
            buffer.write(content)
        print("文件保存成功")
        
        if not os.path.exists(file_path):
            raise Exception("文件保存后不存在")
        
        print("开始调用导入函数...")
        result = await production_controller.import_from_excel(file_path)
        print(f"导入结果: {result}")
        
        if result["success"]:
            return {"code": 200, "msg": "OK", "data": result}
        else:
            raise HTTPException(status_code=400, detail=result["message"])
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_detail = f"导入失败: {str(e)}\n{traceback.format_exc()}"
        print(error_detail)
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
                print("临时文件已删除")
            except:
                print("删除临时文件失败")


# ========== 仓储预警 API ==========

from app.models.production import WarehouseInventory
from tortoise.functions import Sum, Count
from tortoise.expressions import Q


@router.get("/warehouse/overview", dependencies=[DependAuth])
async def warehouse_overview():
    """仓储预警概览统计"""
    total_items = await WarehouseInventory.all().count()
    zero_qty_items = await WarehouseInventory.filter(quantity=0).count()
    in_stock_items = total_items - zero_qty_items

    # 按物料分类统计
    category_stats_raw = await WarehouseInventory.all().annotate(
        total_qty=Sum('quantity'),
        item_count=Count('id')
    ).group_by('material_category').values('material_category', 'total_qty', 'item_count')

    # 按仓库统计
    warehouse_stats_raw = await WarehouseInventory.all().annotate(
        total_qty=Sum('quantity'),
        item_count=Count('id')
    ).group_by('warehouse').values('warehouse', 'total_qty', 'item_count')

    # 按库存组织统计
    org_stats_raw = await WarehouseInventory.all().annotate(
        total_qty=Sum('quantity'),
        item_count=Count('id')
    ).group_by('inventory_org').values('inventory_org', 'total_qty', 'item_count')

    # 按项目统计
    project_stats_raw = await WarehouseInventory.all().annotate(
        total_qty=Sum('quantity'),
        item_count=Count('id')
    ).group_by('project').values('project', 'total_qty', 'item_count')

    return {
        "code": 200, "msg": "OK",
        "data": {
            "total_items": total_items,
            "zero_qty_items": zero_qty_items,
            "in_stock_items": in_stock_items,
            "zero_qty_ratio": round(zero_qty_items / total_items * 100, 1) if total_items else 0,
            "category_stats": category_stats_raw,
            "warehouse_stats": warehouse_stats_raw,
            "org_stats": org_stats_raw,
            "project_stats": project_stats_raw,
        }
    }


@router.get("/warehouse/list", dependencies=[DependAuth])
async def warehouse_list(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=200),
    material_category: Optional[str] = Query(None),
    warehouse: Optional[str] = Query(None),
    inventory_org: Optional[str] = Query(None),
    project: Optional[str] = Query(None),
    zero_only: bool = Query(False),
    keyword: Optional[str] = Query(None),
):
    """仓储库存明细列表"""
    queryset = WarehouseInventory.all()
    if material_category:
        queryset = queryset.filter(material_category=material_category)
    if warehouse:
        queryset = queryset.filter(warehouse=warehouse)
    if inventory_org:
        queryset = queryset.filter(inventory_org=inventory_org)
    if project:
        queryset = queryset.filter(project=project)
    if zero_only:
        queryset = queryset.filter(quantity=0)
    if keyword:
        queryset = queryset.filter(
            Q(material_name__contains=keyword) | Q(material_short__contains=keyword) | Q(spec_model__contains=keyword)
        )

    total = await queryset.count()
    items = await queryset.offset((page - 1) * page_size).limit(page_size).order_by('material_category', '-quantity')

    data = []
    for item in items:
        data.append({
            "id": item.id,
            "material_category": item.material_category,
            "material_code": item.material_code,
            "material_name": item.material_name,
            "material_short": item.material_short,
            "spec_model": item.spec_model,
            "unit": item.unit,
            "quantity": item.quantity,
            "warehouse": item.warehouse,
            "inventory_org": item.inventory_org,
            "project": item.project,
        })

    return {"code": 200, "msg": "OK", "data": data, "total": total, "page": page, "page_size": page_size}
