from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from app.schemas.equipment import (
    OfficeEquipment, OfficeEquipmentCreate, OfficeEquipmentUpdate,
    EquipmentRepair, EquipmentRepairCreate, EquipmentRepairUpdate,
    EquipmentApply, EquipmentApplyCreate, EquipmentApplyUpdate,
    EquipmentOverviewStats, ListResponse
)
from app.controllers import equipment as equipment_controller
from app.core.dependency import DependAuth
from app.schemas.base import Success

router = APIRouter(prefix="/equipment", tags=["设备管理"])


@router.get("/overview", dependencies=[DependAuth])
async def get_overview():
    data = await equipment_controller.get_overview_stats()
    return Success(data=data)


@router.get("/status-stats", dependencies=[DependAuth])
async def get_status_stats():
    data = await equipment_controller.get_status_stats()
    return Success(data=data)


@router.get("/dept-stats", dependencies=[DependAuth])
async def get_dept_stats():
    data = await equipment_controller.get_dept_stats()
    return Success(data=data)


@router.get("/list", dependencies=[DependAuth])
async def list_equipment(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    equipment_name: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    dept_id: Optional[int] = Query(None),
    location: Optional[str] = Query(None)
):
    total, equipments = await equipment_controller.get_equipment_list(page, page_size, equipment_name, status, dept_id, location)
    return Success(data=ListResponse(data=equipments, total=total, page=page, page_size=page_size))


@router.post("/", dependencies=[DependAuth])
async def create_equipment(equipment: OfficeEquipmentCreate):
    data = await equipment_controller.create_equipment(equipment)
    return Success(data=data)


@router.get("/{equipment_id}", dependencies=[DependAuth])
async def get_equipment(equipment_id: int):
    equipment = await equipment_controller.get_equipment_by_id(equipment_id)
    if not equipment:
        raise HTTPException(status_code=404, detail="设备未找到")
    return Success(data=equipment)


@router.put("/{equipment_id}", dependencies=[DependAuth])
async def update_equipment(equipment_id: int, equipment: OfficeEquipmentUpdate):
    eq = await equipment_controller.update_equipment(equipment_id, equipment)
    if not eq:
        raise HTTPException(status_code=404, detail="设备未找到")
    return Success(data=eq)


@router.delete("/{equipment_id}", dependencies=[DependAuth])
async def delete_equipment(equipment_id: int):
    deleted = await equipment_controller.delete_equipment(equipment_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="设备未找到")
    return Success(data={"message": "设备删除成功"})


@router.get("/repair/list", dependencies=[DependAuth])
async def list_repair(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    equipment_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    applicant: Optional[str] = Query(None)
):
    total, repairs = await equipment_controller.get_repair_list(page, page_size, equipment_id, status, applicant)
    return Success(data=ListResponse(data=repairs, total=total, page=page, page_size=page_size))


@router.post("/repair", dependencies=[DependAuth])
async def create_repair(repair: EquipmentRepairCreate):
    data = await equipment_controller.create_repair(repair)
    if not data:
        raise HTTPException(status_code=404, detail="设备未找到")
    return Success(data=data)


@router.get("/repair/{repair_id}", dependencies=[DependAuth])
async def get_repair(repair_id: int):
    repair = await equipment_controller.get_repair_by_id(repair_id)
    if not repair:
        raise HTTPException(status_code=404, detail="维修记录未找到")
    return Success(data=repair)


@router.put("/repair/{repair_id}", dependencies=[DependAuth])
async def update_repair(repair_id: int, repair: EquipmentRepairUpdate):
    rep = await equipment_controller.update_repair(repair_id, repair)
    if not rep:
        raise HTTPException(status_code=404, detail="维修记录未找到")
    return Success(data=rep)


@router.delete("/repair/{repair_id}", dependencies=[DependAuth])
async def delete_repair(repair_id: int):
    deleted = await equipment_controller.delete_repair(repair_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="维修记录未找到")
    return Success(data={"message": "维修记录删除成功"})


@router.get("/apply/list", dependencies=[DependAuth])
async def list_apply(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    apply_type: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    applicant: Optional[str] = Query(None)
):
    total, applies = await equipment_controller.get_apply_list(page, page_size, apply_type, status, applicant)
    return Success(data=ListResponse(data=applies, total=total, page=page, page_size=page_size))


@router.post("/apply", dependencies=[DependAuth])
async def create_apply(apply: EquipmentApplyCreate):
    data = await equipment_controller.create_apply(apply)
    return Success(data=data)


@router.get("/apply/{apply_id}", dependencies=[DependAuth])
async def get_apply(apply_id: int):
    apply = await equipment_controller.get_apply_by_id(apply_id)
    if not apply:
        raise HTTPException(status_code=404, detail="申请记录未找到")
    return Success(data=apply)


@router.put("/apply/{apply_id}", dependencies=[DependAuth])
async def update_apply(apply_id: int, apply: EquipmentApplyUpdate):
    app = await equipment_controller.update_apply(apply_id, apply)
    if not app:
        raise HTTPException(status_code=404, detail="申请记录未找到")
    return Success(data=app)


@router.delete("/apply/{apply_id}", dependencies=[DependAuth])
async def delete_apply(apply_id: int):
    deleted = await equipment_controller.delete_apply(apply_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="申请记录未找到")
    return Success(data={"message": "申请记录删除成功"})