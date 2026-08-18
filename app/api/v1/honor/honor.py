from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from app.schemas.honor import (
    SysDepartment, SysDepartmentCreate, SysDepartmentUpdate,
    SysEmployee, SysEmployeeCreate, SysEmployeeUpdate,
    DictHonorLevel, DictHonorLevelCreate, DictHonorLevelUpdate,
    HonorInfo, HonorInfoCreate, HonorInfoUpdate,
    HonorPersonalDetail, HonorPersonalDetailCreate, HonorPersonalDetailUpdate,
    HonorCollectiveDetail, HonorCollectiveDetailCreate, HonorCollectiveDetailUpdate,
    HonorOverviewStats, HonorYearStats, HonorDeptStats, HonorRankingItem, ListResponse
)
from app.controllers import honor as honor_controller
from app.core.dependency import DependAuth
from app.schemas.base import Success

router = APIRouter(prefix="/honor", tags=["荣誉管理"])


@router.get("/overview", dependencies=[DependAuth])
async def get_overview():
    data = await honor_controller.get_overview_stats()
    return Success(data=data)


@router.get("/year-stats", dependencies=[DependAuth])
async def get_year_stats(
    start_year: int = Query(2018, ge=2000),
    end_year: int = Query(2025, le=2050)
):
    data = await honor_controller.get_year_stats(start_year, end_year)
    return Success(data=data)


@router.get("/dept-stats", dependencies=[DependAuth])
async def get_dept_stats():
    data = await honor_controller.get_dept_stats()
    return Success(data=data)


@router.get("/personal-ranking", dependencies=[DependAuth])
async def get_personal_ranking(
    limit: int = Query(10, ge=1, le=50)
):
    data = await honor_controller.get_personal_ranking(limit)
    return Success(data=data)


@router.get("/collective-ranking", dependencies=[DependAuth])
async def get_collective_ranking(
    limit: int = Query(10, ge=1, le=50)
):
    data = await honor_controller.get_collective_ranking(limit)
    return Success(data=data)


@router.get("/high-level", dependencies=[DependAuth])
async def get_high_level_honors():
    data = await honor_controller.get_high_level_honors()
    return Success(data=data)


@router.get("/personal-level-stats", dependencies=[DependAuth])
async def get_personal_level_stats():
    data = await honor_controller.get_personal_level_stats()
    return Success(data=data)


@router.get("/personal-dept-stats", dependencies=[DependAuth])
async def get_personal_dept_stats():
    data = await honor_controller.get_personal_dept_stats()
    return Success(data=data)


@router.get("/collective-level-stats", dependencies=[DependAuth])
async def get_collective_level_stats():
    data = await honor_controller.get_collective_level_stats()
    return Success(data=data)


@router.get("/collective-dept-stats", dependencies=[DependAuth])
async def get_collective_dept_stats():
    data = await honor_controller.get_collective_dept_stats()
    return Success(data=data)


@router.get("/departments", dependencies=[DependAuth])
async def list_departments(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    dept_name: Optional[str] = Query(None),
    dept_type: Optional[str] = Query(None)
):
    total, departments = await honor_controller.get_departments(page, page_size, dept_name, dept_type)
    return Success(data=ListResponse(data=departments, total=total, page=page, page_size=page_size))


@router.post("/departments", dependencies=[DependAuth])
async def create_department(department: SysDepartmentCreate):
    data = await honor_controller.create_department(department)
    return Success(data=data)


@router.get("/departments/{dept_id}", dependencies=[DependAuth])
async def get_department(dept_id: int):
    dept = await honor_controller.get_department_by_id(dept_id)
    if not dept:
        raise HTTPException(status_code=404, detail="部门未找到")
    return Success(data=dept)


@router.put("/departments/{dept_id}", dependencies=[DependAuth])
async def update_department(dept_id: int, department: SysDepartmentUpdate):
    dept = await honor_controller.update_department(dept_id, department)
    if not dept:
        raise HTTPException(status_code=404, detail="部门未找到")
    return Success(data=dept)


@router.delete("/departments/{dept_id}", dependencies=[DependAuth])
async def delete_department(dept_id: int):
    deleted = await honor_controller.delete_department(dept_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="部门未找到")
    return Success(data={"message": "部门删除成功"})


@router.get("/employees", dependencies=[DependAuth])
async def list_employees(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    job_number: Optional[str] = Query(None),
    emp_name: Optional[str] = Query(None),
    dept_id: Optional[int] = Query(None)
):
    total, employees = await honor_controller.get_employees(page, page_size, job_number, emp_name, dept_id)
    return Success(data=ListResponse(data=employees, total=total, page=page, page_size=page_size))


@router.post("/employees", dependencies=[DependAuth])
async def create_employee(employee: SysEmployeeCreate):
    data = await honor_controller.create_employee(employee)
    return Success(data=data)


@router.get("/employees/{emp_id}", dependencies=[DependAuth])
async def get_employee(emp_id: int):
    emp = await honor_controller.get_employee_by_id(emp_id)
    if not emp:
        raise HTTPException(status_code=404, detail="员工未找到")
    return Success(data=emp)


@router.put("/employees/{emp_id}", dependencies=[DependAuth])
async def update_employee(emp_id: int, employee: SysEmployeeUpdate):
    emp = await honor_controller.update_employee(emp_id, employee)
    if not emp:
        raise HTTPException(status_code=404, detail="员工未找到")
    return Success(data=emp)


@router.delete("/employees/{emp_id}", dependencies=[DependAuth])
async def delete_employee(emp_id: int):
    deleted = await honor_controller.delete_employee(emp_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="员工未找到")
    return Success(data={"message": "员工删除成功"})


@router.get("/honor-levels", dependencies=[DependAuth])
async def list_honor_levels():
    data = await honor_controller.get_honor_levels()
    return Success(data=data)


@router.post("/honor-levels", dependencies=[DependAuth])
async def create_honor_level(level: DictHonorLevelCreate):
    data = await honor_controller.create_honor_level(level)
    return Success(data=data)


@router.put("/honor-levels/{level_id}", dependencies=[DependAuth])
async def update_honor_level(level_id: int, level: DictHonorLevelUpdate):
    lvl = await honor_controller.update_honor_level(level_id, level)
    if not lvl:
        raise HTTPException(status_code=404, detail="荣誉等级未找到")
    return Success(data=lvl)


@router.get("/honor-info", dependencies=[DependAuth])
async def list_honor_info(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    honor_name: Optional[str] = Query(None),
    level_id: Optional[int] = Query(None)
):
    total, honors = await honor_controller.get_honor_info_list(page, page_size, honor_name, level_id)
    return Success(data=ListResponse(data=honors, total=total, page=page, page_size=page_size))


@router.post("/honor-info", dependencies=[DependAuth])
async def create_honor_info(honor: HonorInfoCreate):
    data = await honor_controller.create_honor_info(honor)
    return Success(data=data)


@router.get("/honor-info/{honor_id}", dependencies=[DependAuth])
async def get_honor_info(honor_id: int):
    honor = await honor_controller.get_honor_info_by_id(honor_id)
    if not honor:
        raise HTTPException(status_code=404, detail="荣誉信息未找到")
    return Success(data=honor)


@router.put("/honor-info/{honor_id}", dependencies=[DependAuth])
async def update_honor_info(honor_id: int, honor: HonorInfoUpdate):
    h = await honor_controller.update_honor_info(honor_id, honor)
    if not h:
        raise HTTPException(status_code=404, detail="荣誉信息未找到")
    return Success(data=h)


@router.delete("/honor-info/{honor_id}", dependencies=[DependAuth])
async def delete_honor_info(honor_id: int):
    deleted = await honor_controller.delete_honor_info(honor_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="荣誉信息未找到")
    return Success(data={"message": "荣誉信息删除成功"})


@router.get("/personal-details", dependencies=[DependAuth])
async def list_personal_details(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=10000),
    keyword: Optional[str] = Query(None),
    job_number: Optional[str] = Query(None),
    honor_id: Optional[int] = Query(None),
    year: Optional[int] = Query(None),
    dept_id: Optional[int] = Query(None)
):
    total, details = await honor_controller.get_personal_details(page, page_size, keyword, job_number, honor_id, year, dept_id)
    return Success(data=ListResponse(data=details, total=total, page=page, page_size=page_size))


@router.post("/personal-details", dependencies=[DependAuth])
async def create_personal_detail(detail: HonorPersonalDetailCreate):
    data = await honor_controller.create_personal_detail(detail)
    return Success(data=data)


@router.get("/personal-details/{detail_id}", dependencies=[DependAuth])
async def get_personal_detail(detail_id: int):
    detail = await honor_controller.get_personal_detail(detail_id)
    if not detail:
        raise HTTPException(status_code=404, detail="个人荣誉明细未找到")
    return Success(data=detail)


@router.put("/personal-details/{detail_id}", dependencies=[DependAuth])
async def update_personal_detail(detail_id: int, detail: HonorPersonalDetailUpdate):
    d = await honor_controller.update_personal_detail(detail_id, detail)
    if not d:
        raise HTTPException(status_code=404, detail="个人荣誉明细未找到")
    return Success(data=d)


@router.delete("/personal-details/{detail_id}", dependencies=[DependAuth])
async def delete_personal_detail(detail_id: int):
    deleted = await honor_controller.delete_personal_detail(detail_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="个人荣誉明细未找到")
    return Success(data={"message": "个人荣誉明细删除成功"})


@router.get("/collective-details", dependencies=[DependAuth])
async def list_collective_details(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=10000),
    keyword: Optional[str] = Query(None),
    collective_name: Optional[str] = Query(None),
    honor_id: Optional[int] = Query(None),
    year: Optional[int] = Query(None),
    dept_id: Optional[int] = Query(None)
):
    total, details = await honor_controller.get_collective_details(page, page_size, keyword, collective_name, honor_id, year, dept_id)
    return Success(data=ListResponse(data=details, total=total, page=page, page_size=page_size))


@router.post("/collective-details", dependencies=[DependAuth])
async def create_collective_detail(detail: HonorCollectiveDetailCreate):
    data = await honor_controller.create_collective_detail(detail)
    return Success(data=data)


@router.get("/collective-details/{detail_id}", dependencies=[DependAuth])
async def get_collective_detail(detail_id: int):
    detail = await honor_controller.get_collective_detail(detail_id)
    if not detail:
        raise HTTPException(status_code=404, detail="集体荣誉明细未找到")
    return Success(data=detail)


@router.put("/collective-details/{detail_id}", dependencies=[DependAuth])
async def update_collective_detail(detail_id: int, detail: HonorCollectiveDetailUpdate):
    d = await honor_controller.update_collective_detail(detail_id, detail)
    if not d:
        raise HTTPException(status_code=404, detail="集体荣誉明细未找到")
    return Success(data=d)


@router.delete("/collective-details/{detail_id}", dependencies=[DependAuth])
async def delete_collective_detail(detail_id: int):
    deleted = await honor_controller.delete_collective_detail(detail_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="集体荣誉明细未找到")
    return Success(data={"message": "集体荣誉明细删除成功"})