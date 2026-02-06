from fastapi import APIRouter, Query
from typing import List, Optional

from app.controllers.project_main import project_main_controller
from app.schemas.project_main import ProjectMainOut, ProjectMainCreate, ProjectMainUpdate
from app.schemas.base import Success
from app.log import logger

router = APIRouter()


@router.get("/{obj_id}", summary="获取项目主表详情")
async def get_project_main(obj_id: int):
    obj = await project_main_controller.get(obj_id)
    return Success(data=obj)


@router.get("/list", summary="获取项目主表列表")
async def get_project_main_list(
    project_name: str = Query(None, description="项目名称"),
    project_manager: str = Query(None, description="项目经理"),
    project_number: str = Query(None, description="项目序号"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量")
):
    q = {}
    if project_name:
        q["project_name__icontains"] = project_name
    if project_manager:
        q["project_manager__icontains"] = project_manager
    if project_number:
        q["project_number__icontains"] = project_number

    objs, total = await project_main_controller.get_multi(q=q, offset=(page - 1) * page_size, limit=page_size)
    return Success(data={
        "objs": objs,
        "total": total,
        "page": page,
        "page_size": page_size
    })


@router.post("/create", summary="创建项目主表")
async def create_project_main(obj_in: ProjectMainCreate):
    # 检查项目序号是否已存在
    existing = await project_main_controller.get_by_project_number(obj_in.project_number)
    if existing:
        from app.schemas.base import Fail
        return Fail(msg="项目序号已存在")
    
    obj = await project_main_controller.create(obj_in)
    logger.info(f"创建项目主表: {obj.project_name}")
    return Success(data=obj)


@router.post("/update", summary="更新项目主表")
async def update_project_main(obj_in: ProjectMainUpdate):
    if obj_in.project_number:
        # 检查项目序号是否与其他项目冲突
        existing = await project_main_controller.get_by_project_number(obj_in.project_number)
        if existing and existing.id != obj_in.id:
            from app.schemas.base import Fail
            return Fail(msg="项目序号已存在")
    
    obj = await project_main_controller.update(obj_in.id, obj_in)
    logger.info(f"更新项目主表: {obj.project_name}")
    return Success(data=obj)


@router.delete("/delete", summary="删除项目主表")
async def delete_project_main(id: int):
    obj = await project_main_controller.get(id)
    if not obj:
        from app.schemas.base import Fail
        return Fail(msg="项目不存在")
    
    await project_main_controller.delete(id)
    logger.info(f"删除项目主表: {obj.project_name}")
    return Success(msg="删除成功")