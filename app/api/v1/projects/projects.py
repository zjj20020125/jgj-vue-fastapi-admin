from fastapi import APIRouter, Depends, HTTPException
from typing import List
from tortoise.exceptions import DoesNotExist

from app.schemas.projects import Projects as ProjectsSchema, ProjectsCreate, ProjectsUpdate, ProjectsList
from app.models.admin import User
from app.models.projects import Projects
from tortoise.expressions import Q
from app.core.dependency import DependAuth

router = APIRouter()


@router.get("/", response_model=ProjectsList)
async def get_projects(
    current_user: User = DependAuth,
    page: int = 1,
    size: int = 10,
    search: str = ""
):
    """
    获取项目列表（使用projects表）
    """
    filters = {}
    if search:
        filters = {
            "$or": [
                {"project_name__icontains": search},
                {"project_manager__icontains": search},
                {"project_serial_number__icontains": search}
            ]
        }
    
    query = Projects.filter()
    total = await query.count()
    
    if filters:
        query = query.filter(**filters)
    
    items = await query.offset((page-1)*size).limit(size).order_by("-created_at")
    result = {
        "total": total,
        "items": items
    }
    return result


@router.post("/", response_model=ProjectsSchema)
async def create_project(
    project: ProjectsCreate,
    current_user: User = DependAuth
):
    """
    创建项目
    """
    result = await Projects.create(**project.model_dump())
    return result


@router.put("/{project_id}", response_model=ProjectsSchema)
async def update_project(
    project_id: int,
    project: ProjectsUpdate,
    current_user: User = DependAuth
):
    """
    更新项目
    """
    try:
        db_project = await Projects.get(project_id=project_id)
    except DoesNotExist:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    update_data = project.model_dump(exclude_unset=True)
    db_project.update_from_dict(update_data)
    await db_project.save()
    return db_project


@router.delete("/{project_id}")
async def delete_project(
    project_id: int,
    current_user: User = DependAuth
):
    """
    删除项目
    """
    try:
        db_project = await Projects.get(project_id=project_id)
    except DoesNotExist:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    await db_project.delete()
    return {"message": "删除成功"}


@router.get("/{project_id}", response_model=ProjectsSchema)
async def get_project(
    project_id: int,
    current_user: User = DependAuth
):
    """
    获取单个项目
    """
    try:
        project = await Projects.get(project_id=project_id)
        return project
    except DoesNotExist:
        raise HTTPException(status_code=404, detail="项目不存在")