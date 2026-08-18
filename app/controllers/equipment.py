from typing import List, Optional, Tuple
from datetime import date
from app.models.equipment import OfficeEquipment, EquipmentRepair, EquipmentApply
from app.schemas.equipment import (
    OfficeEquipmentCreate, OfficeEquipmentUpdate,
    EquipmentRepairCreate, EquipmentRepairUpdate,
    EquipmentApplyCreate, EquipmentApplyUpdate,
    EquipmentOverviewStats
)


async def get_overview_stats() -> EquipmentOverviewStats:
    total_equipment = await OfficeEquipment.filter(is_valid=True).count()
    normal_count = await OfficeEquipment.filter(is_valid=True, status='normal').count()
    repair_count = await OfficeEquipment.filter(is_valid=True, status='repair').count()
    scrapped_count = await OfficeEquipment.filter(is_valid=True, status='scrapped').count()
    
    total_value = 0
    equipments = await OfficeEquipment.filter(is_valid=True).all()
    for eq in equipments:
        if eq.purchase_price:
            total_value += float(eq.purchase_price)
    
    pending_repair = await EquipmentRepair.filter(is_valid=True, status='pending').count()
    pending_apply = await EquipmentApply.filter(is_valid=True, status='pending').count()
    
    return EquipmentOverviewStats(
        total_equipment=total_equipment,
        normal_count=normal_count,
        repair_count=repair_count,
        scrapped_count=scrapped_count,
        total_value=total_value,
        pending_repair=pending_repair,
        pending_apply=pending_apply
    )


async def get_equipment_list(page: int = 1, page_size: int = 10,
                             equipment_name: Optional[str] = None,
                             status: Optional[str] = None,
                             dept_id: Optional[int] = None,
                             location: Optional[str] = None) -> Tuple[int, List[OfficeEquipment]]:
    try:
        query = OfficeEquipment.filter(is_valid=True)
        if equipment_name:
            query = query.filter(equipment_name__icontains=equipment_name)
        if status:
            query = query.filter(status=status)
        if dept_id:
            query = query.filter(dept_id=dept_id)
        if location:
            query = query.filter(location__icontains=location)
        
        total = await query.count()
        equipments = await query.offset((page - 1) * page_size).limit(page_size).order_by('-create_time')
        return total, equipments
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"get_equipment_list error: {str(e)}")
        raise


async def get_equipment_by_id(equipment_id: int) -> Optional[OfficeEquipment]:
    return await OfficeEquipment.get_or_none(id=equipment_id, is_valid=True)


async def create_equipment(equipment: OfficeEquipmentCreate) -> OfficeEquipment:
    return await OfficeEquipment.create(**equipment.model_dump())


async def update_equipment(equipment_id: int, equipment: OfficeEquipmentUpdate) -> Optional[OfficeEquipment]:
    eq = await OfficeEquipment.get_or_none(id=equipment_id)
    if not eq:
        return None
    await eq.update_from_dict(equipment.model_dump(exclude_unset=True))
    await eq.save()
    return eq


async def delete_equipment(equipment_id: int) -> bool:
    eq = await OfficeEquipment.get_or_none(id=equipment_id)
    if not eq:
        return False
    eq.is_valid = False
    await eq.save()
    return True


async def get_repair_list(page: int = 1, page_size: int = 10,
                          equipment_id: Optional[int] = None,
                          status: Optional[str] = None,
                          applicant: Optional[str] = None) -> Tuple[int, List[EquipmentRepair]]:
    query = EquipmentRepair.filter(is_valid=True)
    if equipment_id:
        query = query.filter(equipment_id=equipment_id)
    if status:
        query = query.filter(status=status)
    if applicant:
        query = query.filter(applicant__icontains=applicant)
    
    total = await query.count()
    repairs = await query.offset((page - 1) * page_size).limit(page_size).order_by('-create_time')
    return total, repairs


async def get_repair_by_id(repair_id: int) -> Optional[EquipmentRepair]:
    return await EquipmentRepair.get_or_none(id=repair_id, is_valid=True)


async def create_repair(repair: EquipmentRepairCreate) -> EquipmentRepair:
    equipment = await OfficeEquipment.get_or_none(id=repair.equipment_id)
    if equipment:
        equipment.status = 'repair'
        await equipment.save()
        
        return await EquipmentRepair.create(
            equipment_code=equipment.equipment_code,
            equipment_name=equipment.equipment_name,
            **repair.model_dump()
        )
    return None


async def update_repair(repair_id: int, repair: EquipmentRepairUpdate) -> Optional[EquipmentRepair]:
    rep = await EquipmentRepair.get_or_none(id=repair_id)
    if not rep:
        return None
    
    await rep.update_from_dict(repair.model_dump(exclude_unset=True))
    await rep.save()
    
    if repair.status == 'completed':
        equipment = await OfficeEquipment.get_or_none(id=rep.equipment_id)
        if equipment:
            equipment.status = 'normal'
            await equipment.save()
    
    return rep


async def delete_repair(repair_id: int) -> bool:
    rep = await EquipmentRepair.get_or_none(id=repair_id)
    if not rep:
        return False
    rep.is_valid = False
    await rep.save()
    return True


async def get_apply_list(page: int = 1, page_size: int = 10,
                         apply_type: Optional[str] = None,
                         status: Optional[str] = None,
                         applicant: Optional[str] = None) -> Tuple[int, List[EquipmentApply]]:
    query = EquipmentApply.filter(is_valid=True)
    if apply_type:
        query = query.filter(apply_type=apply_type)
    if status:
        query = query.filter(status=status)
    if applicant:
        query = query.filter(applicant__icontains=applicant)
    
    total = await query.count()
    applies = await query.offset((page - 1) * page_size).limit(page_size).order_by('-create_time')
    return total, applies


async def get_apply_by_id(apply_id: int) -> Optional[EquipmentApply]:
    return await EquipmentApply.get_or_none(id=apply_id, is_valid=True)


async def create_apply(apply: EquipmentApplyCreate) -> EquipmentApply:
    return await EquipmentApply.create(**apply.model_dump())


async def update_apply(apply_id: int, apply: EquipmentApplyUpdate) -> Optional[EquipmentApply]:
    app = await EquipmentApply.get_or_none(id=apply_id)
    if not app:
        return None
    
    await app.update_from_dict(apply.model_dump(exclude_unset=True))
    await app.save()
    return app


async def delete_apply(apply_id: int) -> bool:
    app = await EquipmentApply.get_or_none(id=apply_id)
    if not app:
        return False
    app.is_valid = False
    await app.save()
    return True


async def get_status_stats() -> List[dict]:
    status_map = {
        'normal': '正常使用',
        'repair': '维修中',
        'scrapped': '已报废'
    }
    results = []
    for status_code, status_name in status_map.items():
        count = await OfficeEquipment.filter(is_valid=True, status=status_code).count()
        results.append({
            'status_code': status_code,
            'status_name': status_name,
            'count': count
        })
    return results


async def get_dept_stats() -> List[dict]:
    from app.models.honor import SysDepartment
    depts = await SysDepartment.filter(is_valid=True)
    results = []
    for dept in depts:
        count = await OfficeEquipment.filter(is_valid=True, dept_name=dept.dept_name).count()
        if count > 0:
            total_value = 0
            equipments = await OfficeEquipment.filter(is_valid=True, dept_name=dept.dept_name).all()
            for eq in equipments:
                if eq.purchase_price:
                    total_value += float(eq.purchase_price)
            results.append({
                'dept_id': dept.id,
                'dept_name': dept.dept_name,
                'count': count,
                'total_value': total_value
            })
    return sorted(results, key=lambda x: x['count'], reverse=True)