from fastapi import APIRouter, Query, Body

from app.controllers.dept import dept_controller
from app.schemas import Success
from app.schemas.depts import *
from app.models.admin import DeptRole, Role

router = APIRouter()


@router.get("/list", summary="查看部门列表")
async def list_dept(
    name: str = Query(None, description="部门名称"),
):
    dept_tree = await dept_controller.get_dept_tree(name)
    return Success(data=dept_tree)


@router.get("/get", summary="查看部门")
async def get_dept(
    id: int = Query(..., description="部门ID"),
):
    dept_obj = await dept_controller.get(id=id)
    data = await dept_obj.to_dict()
    return Success(data=data)


@router.post("/create", summary="创建部门")
async def create_dept(
    dept_in: DeptCreate,
):
    await dept_controller.create_dept(obj_in=dept_in)
    return Success(msg="Created Successfully")


@router.post("/update", summary="更新部门")
async def update_dept(
    dept_in: DeptUpdate,
):
    await dept_controller.update_dept(obj_in=dept_in)
    return Success(msg="Update Successfully")


@router.delete("/delete", summary="删除部门")
async def delete_dept(
    dept_id: int = Query(..., description="部门ID"),
):
    await dept_controller.delete_dept(dept_id=dept_id)
    return Success(msg="Deleted Success")


@router.get("/permissions", summary="获取部门权限")
async def get_dept_permissions(
    dept_id: int = Query(..., description="部门ID"),
):
    dept_roles = await DeptRole.filter(dept_id=dept_id).prefetch_related('role')
    roles = [await dr.role.to_dict() for dr in dept_roles]
    return Success(data=roles)


@router.post("/permissions", summary="分配部门权限")
async def assign_dept_permissions(
    dept_id: int = Query(..., description="部门ID"),
    role_ids: list[int] = Body(..., description="角色ID列表"),
):
    await DeptRole.filter(dept_id=dept_id).delete()
    
    for role_id in role_ids:
        await DeptRole.create(dept_id=dept_id, role_id=role_id)
    
    return Success(msg="权限分配成功")


@router.get("/all-roles", summary="获取所有角色列表")
async def get_all_roles():
    roles = await Role.all()
    roles_dict = [await role.to_dict() for role in roles]
    return Success(data=roles_dict)
