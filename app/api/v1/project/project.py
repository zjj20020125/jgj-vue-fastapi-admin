from fastapi import APIRouter, Depends, HTTPException
from fastapi import APIRouter, Depends, HTTPException
from typing import List
from tortoise.exceptions import DoesNotExist

from app.schemas.project import Project as ProjectSchema, ProjectCreate, ProjectUpdate, ProjectList
from app.models.admin import User
from app.models.project import Project
from tortoise.expressions import Q
from app.core.dependency import DependAuth

router = APIRouter()


@router.get("/", response_model=ProjectList)
async def get_projects(
    current_user: User = Depends(DependAuth),
    page: int = 1,
    size: int = 10,
    search: str = ""
):
    """
    获取项目列表
    """
    filters = {}
    if search:
        filters = {
            "$or": [
                {"project_name__icontains": search},
                {"product_name__icontains": search},
                {"customer_name__icontains": search}
            ]
        }
    
    query = Project.filter()
    total = await query.count()
    
    if filters:
        query = query.filter(**filters)
    
    items = await query.offset((page-1)*size).limit(size).order_by("-created_at")
    result = {
        "total": total,
        "items": items
    }
    return result


@router.post("/", response_model=ProjectSchema)
async def create_project(
    project: ProjectCreate,
    current_user: User = Depends(DependAuth)
):
    """
    创建项目
    """
    result = await Project.create(**project.dict())
    return result


@router.put("/{project_id}", response_model=ProjectSchema)
async def update_project(
    project_id: int,
    project: ProjectUpdate,
    current_user: User = Depends(DependAuth)
):
    """
    更新项目
    """
    try:
        db_project = await Project.get(id=project_id)
    except DoesNotExist:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    update_data = project.dict(exclude_unset=True)
    db_project.update_from_dict(update_data)
    await db_project.save()
    return db_project


@router.delete("/{project_id}")
async def delete_project(
    project_id: int,
    current_user: User = Depends(DependAuth)
):
    """
    删除项目
    """
    try:
        db_project = await Project.get(id=project_id)
    except DoesNotExist:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    await db_project.delete()
    return {"message": "删除成功"}


@router.get("/{project_id}", response_model=ProjectSchema)
async def get_project(
    project_id: int,
    current_user: User = Depends(DependAuth)
):
    """
    获取单个项目
    """
    try:
        project = await Project.get(id=project_id)
        return project
    except DoesNotExist:
        raise HTTPException(status_code=404, detail="项目不存在")