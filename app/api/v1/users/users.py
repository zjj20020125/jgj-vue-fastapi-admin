import logging

from fastapi import APIRouter, Body, Query
from tortoise.expressions import Q

from app.controllers.dept import dept_controller
from app.controllers.users import users_controller
from app.schemas.base import Fail, Success, SuccessExtra
from app.schemas.users import *

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/list", summary="查看用户列表")
async def list_user(
    page: int = Query(1, description="页码"),
    page_size: int = Query(10, description="每页数量"),
    name: str = Query("", description="用户姓名，用于搜索"),
    emp_number: str = Query("", description="员工编号，用于搜索"),
    department: str = Query("", description="部门"),
    dept_id: int = Query(None, description="部门ID"),
):
    q = Q()
    if name:
        q &= Q(name__contains=name)
    if emp_number:
        q &= Q(emp_number__contains=emp_number)
    if department:
        q &= Q(department__contains=department)
    if dept_id is not None:
        q &= Q(dept_id=dept_id)
    total, user_objs = await users_controller.list(page=page, page_size=page_size, search=q)
    data = [await obj.to_dict(m2m=True, exclude_fields=["password_hash"]) for obj in user_objs]
    for item in data:
        dept_id = item.pop("dept_id", None)
        item["dept"] = await (await dept_controller.get(id=dept_id)).to_dict() if dept_id else {}

    return SuccessExtra(data=data, total=total, page=page, page_size=page_size)


@router.get("/get", summary="查看用户")
async def get_user(
    user_id: int = Query(..., description="用户ID"),
):
    user_obj = await users_controller.get(id=user_id)
    user_dict = await user_obj.to_dict(exclude_fields=["password_hash"])
    return Success(data=user_dict)


@router.post("/create", summary="创建用户")
async def create_user(
    user_in: UserCreate,
):
    user = await users_controller.get_by_email(user_in.email)
    if user:
        return Fail(code=400, msg="The user with this email already exists in the system.")
    new_user = await users_controller.create_user(obj_in=user_in)
    await users_controller.update_roles(new_user, user_in.role_ids)
    return Success(msg="Created Successfully")


@router.post("/update", summary="更新用户")
async def update_user(
    user_in: UserUpdate,
):
    user = await users_controller.update(id=user_in.id, obj_in=user_in)
    await users_controller.update_roles(user, user_in.role_ids)
    return Success(msg="Updated Successfully")


@router.delete("/delete", summary="删除用户")
async def delete_user(
    user_id: int = Query(..., description="用户ID"),
):
    await users_controller.remove(id=user_id)
    return Success(msg="Deleted Successfully")


@router.post("/reset_password", summary="重置密码")
async def reset_password(user_id: int = Body(..., description="用户ID", embed=True)):
    await users_controller.reset_password(user_id)
    return Success(msg="密码已重置为123456")


@router.get("/filter_options", summary="获取用户筛选选项")
async def get_filter_options():
    from app.controllers.role import role_controller
    
    q = Q()
    # 获取所有用户数据
    total, user_objs = await users_controller.list(page=1, page_size=10000, search=q)
    
    departments = set()
    positions = set()
    emp_numbers = set()
    names = set()
    roles = set()
    
    for user in user_objs:
        if user.department:
            departments.add(user.department)
        if user.position:
            positions.add(user.position)
        if user.emp_number:
            emp_numbers.add(user.emp_number)
        if user.name:
            names.add(user.name)
        # 获取用户的角色名称
        user_roles = await user.roles.all()
        for role in user_roles:
            roles.add(role.name)
    
    return Success(data={
        "departments": sorted(list(departments)),
        "positions": sorted(list(positions)),
        "emp_numbers": sorted(list(emp_numbers)),
        "names": sorted(list(names)),
        "roles": sorted(list(roles)),
    })


@router.get("/kanban", summary="获取用户看板数据")
async def get_user_kanban():
    """获取用户管理看板数据，包括统计信息和用户列表"""
    try:
        q = Q()
        # 获取所有用户数据
        total, user_objs = await users_controller.list(page=1, page_size=10000, search=q)
        
        # 统计数据
        active_count = 0
        inactive_count = 0
        manager_count = 0
        dept_count = {}
        position_count = {}  # 职位统计
        
        users_data = []
        
        for user in user_objs:
            user_dict = await user.to_dict(exclude_fields=["password_hash"])
            
            # 状态统计
            if user.is_active:
                active_count += 1
            else:
                inactive_count += 1
            
            # 角色统计（项目经理）
            user_roles = await user.roles.all()
            role_names = [role.name for role in user_roles]
            if '项目经理' in role_names or user.role == 'manager':
                manager_count += 1
            
            # 部门统计 - 简化部门名称，只取中间级别（第二级）
            dept = user.department or '未分配'
            # 如果部门名称包含分隔符，取第二级部门
            if '-' in dept:
                parts = dept.split('-')
                if len(parts) >= 2:
                    # 取第二级部门（如：钢构件车间、铝合金车间、制造管理部等）
                    dept = parts[1].strip()
            elif '/' in dept:
                parts = dept.split('/')
                if len(parts) >= 2:
                    dept = parts[1].strip()
            elif '\\' in dept:
                parts = dept.split('\\')
                if len(parts) >= 2:
                    dept = parts[1].strip()
            
            dept_count[dept] = dept_count.get(dept, 0) + 1
            
            # 职位统计 - 进行统型归类
            position = user.position or '未分配'
            # 职位归类函数
            def normalize_position(pos):
                if not pos:
                    return '未分配'
                
                # 按优先级匹配职位关键词
                position_keywords = [
                    ('数控操作工', '车间生产人员'),  # 数控操作工归入车间生产人员
                    ('主办', '主办'),
                    ('主管', '主管'),
                    ('钳工', '车间生产人员'),
                    ('焊工', '车间生产人员'),
                    ('铆工', '车间生产人员'),
                    ('打磨工', '车间生产人员'),
                    ('装配', '车间生产人员'),
                    ('旋压工', '车间生产人员'),
                    ('压型', '车间生产人员'),
                    ('工程师', '工程师'),
                    ('技术员', '技术员'),
                    ('经理', '经理'),
                    ('管理员', '管理员'),
                    ('主任', '主任'),
                    ('助理', '助理'),
                    ('专员', '专员'),
                    ('总监', '总监'),
                ]
                
                for keyword, standard_name in position_keywords:
                    if keyword in pos:
                        return standard_name
                
                return pos
            
            normalized_position = normalize_position(position)
            position_count[normalized_position] = position_count.get(normalized_position, 0) + 1
            
            # 用户数据
            users_data.append({
                "id": user.id,
                "name": user.name,
                "department": user.department or '',
                "position": user.position or '',
                "normalized_position": normalized_position,  # 添加归类的职位
                "role": user.role,
                "role_names": role_names,
                "is_active": user.is_active,
                "last_login": user.last_login.strftime('%Y-%m-%d %H:%M') if user.last_login else '',
                "email": user.email or '',
                "phone": user.phone or '',
                "emp_number": user.emp_number or '',
            })
        
        # 按最后登录时间排序
        users_data.sort(key=lambda x: x['last_login'] or '', reverse=True)
        
        # 部门分布数据
        dept_data = []
        for dept, count in dept_count.items():
            dept_data.append({
                "name": dept,
                "count": count,
                "percentage": round((count / total) * 100, 1)
            })
        dept_data.sort(key=lambda x: x['count'], reverse=True)
        
        # 职位分布数据
        position_data = []
        for position, count in position_count.items():
            position_data.append({
                "name": position,
                "count": count,
                "percentage": round((count / total) * 100, 1)
            })
        position_data.sort(key=lambda x: x['count'], reverse=True)
        
        return Success(data={
            "stats": {
                "total": total,
                "active": active_count,
                "inactive": inactive_count,
                "managers": manager_count
            },
            "dept_distribution": dept_data,
            "position_distribution": position_data,
            "users": users_data
        })
    
    except Exception as e:
        logger.error(f"获取用户看板数据失败: {e}")
        return Fail(code=500, msg="获取数据失败")
