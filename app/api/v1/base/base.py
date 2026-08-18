from datetime import datetime, timedelta, timezone

from fastapi import APIRouter

from app.controllers.user import user_controller
from app.core.ctx import CTX_USER_ID, CTX_IS_ADMIN_USER
from app.core.dependency import DependAuth
from app.models.admin import Api, Menu, Role, User, Users
from app.schemas.base import Fail, Success
from app.schemas.login import *
from app.schemas.users import UpdatePassword
from app.settings import settings
from app.utils.jwt_utils import create_access_token
from app.utils.password import get_password_hash, verify_password
from app.log import logger

router = APIRouter()


@router.post("/access_token", summary="获取token")
async def login_access_token(credentials: CredentialsSchema):
    user = await user_controller.authenticate(credentials)
    
    # 判断是管理员用户还是普通员工
    is_admin_user = isinstance(user, User)
    is_superuser = user.is_superuser if hasattr(user, 'is_superuser') else False
    
    # 更新最后登录时间
    if is_admin_user:
        await user_controller.update_last_login(user.id)
    else:
        from app.controllers.users import users_controller
        await users_controller.update_last_login(user.id)
    
    access_token_expires = timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    expire = datetime.now(timezone.utc) + access_token_expires

    # 获取用户名（不同表字段名不同）
    username = user.username if hasattr(user, 'username') else user.emp_number
    
    data = JWTOut(
        access_token=create_access_token(
            data=JWTPayload(
                user_id=user.id,
                username=username,
                is_superuser=is_superuser,
                is_admin_user=is_admin_user,
                exp=expire,
            )
        ),
        username=username,
    )
    return Success(data=data.model_dump())


@router.get("/userinfo", summary="查看用户信息", dependencies=[DependAuth])
async def get_userinfo():
    user_id = CTX_USER_ID.get()
    is_admin_user = CTX_IS_ADMIN_USER.get()
    
    if is_admin_user:
        user_obj = await User.filter(id=user_id).first()
        data = await user_obj.to_dict(exclude_fields=["password"])
        data["name"] = user_obj.alias if user_obj.alias else user_obj.username
        data["department"] = ""
        data["position"] = ""
        data["emp_number"] = ""
    else:
        from app.controllers.users import users_controller
        user_obj = await users_controller.get(id=user_id)
        data = await user_obj.to_dict(exclude_fields=["password_hash"])
        data["username"] = user_obj.emp_number
        data["alias"] = user_obj.name
    
    data["avatar"] = "https://avatars.githubusercontent.com/u/54677442?v=4"
    return Success(data=data)


@router.get("/usermenu", summary="查看用户菜单", dependencies=[DependAuth])
async def get_user_menu():
    user_id = CTX_USER_ID.get()
    is_admin_user = CTX_IS_ADMIN_USER.get()
    logger.info(f"获取用户菜单，用户ID: {user_id}, 是否管理员: {is_admin_user}")
    
    # 根据用户类型获取用户对象
    if is_admin_user:
        user_obj = await User.filter(id=user_id).first()
    else:
        user_obj = await Users.filter(id=user_id).first()
    
    # 优化查询：一次性获取所有相关数据
    if getattr(user_obj, 'is_superuser', False):
        # 超级用户获取所有菜单
        logger.info("用户是超级用户，获取所有菜单")
        menus = await Menu.all()
    else:
        # 普通用户通过角色获取菜单
        logger.info("用户是普通用户，通过角色获取菜单")
        role_objs = await user_obj.roles if hasattr(user_obj, 'roles') else []
        menu_ids = set()
        for role_obj in role_objs:
            role_menus = await role_obj.menus
            for menu in role_menus:
                menu_ids.add(menu.id)
        menus = await Menu.filter(id__in=list(menu_ids))
    
    # 构建菜单树结构（递归）
    menu_dict_list = []
    parent_menus = [menu for menu in menus if menu.parent_id == 0]
    
    async def build_menu_tree(menu_obj):
        """递归构建菜单树"""
        menu_dict = await menu_obj.to_dict()
        # 查找当前菜单的子菜单
        child_menus = [menu for menu in menus if menu.parent_id == menu_obj.id]
        if child_menus:
            menu_dict["children"] = []
            for child_menu in child_menus:
                child_dict = await build_menu_tree(child_menu)
                menu_dict["children"].append(child_dict)
        else:
            menu_dict["children"] = []
        return menu_dict
    
    for parent_menu in parent_menus:
        menu_dict = await build_menu_tree(parent_menu)
        menu_dict_list.append(menu_dict)
    
    logger.info(f"返回 {len(menu_dict_list)} 个父级菜单")
    return Success(data=menu_dict_list)


@router.get("/userapi", summary="查看用户API", dependencies=[DependAuth])
async def get_user_api():
    user_id = CTX_USER_ID.get()
    is_admin_user = CTX_IS_ADMIN_USER.get()
    logger.info(f"获取用户API权限，用户ID: {user_id}, 是否管理员: {is_admin_user}")
    
    # 根据用户类型获取用户对象
    if is_admin_user:
        user_obj = await User.filter(id=user_id).first()
    else:
        user_obj = await Users.filter(id=user_id).first()
    
    if getattr(user_obj, 'is_superuser', False):
        api_objs: list[Api] = await Api.all()
        apis = [api.method.lower() + api.path for api in api_objs]
        logger.info(f"超级用户，返回 {len(apis)} 个API权限")
        return Success(data=apis)
    
    role_objs: list[Role] = await user_obj.roles if hasattr(user_obj, 'roles') else []
    apis = []
    for role_obj in role_objs:
        api_objs: list[Api] = await role_obj.apis
        apis.extend([api.method.lower() + api.path for api in api_objs])
    apis = list(set(apis))
    logger.info(f"普通用户，返回 {len(apis)} 个API权限")
    return Success(data=apis)


@router.post("/update_password", summary="修改密码", dependencies=[DependAuth])
async def update_user_password(req_in: UpdatePassword):
    user_id = CTX_USER_ID.get()
    is_admin_user = CTX_IS_ADMIN_USER.get()
    
    if is_admin_user:
        user = await User.filter(id=user_id).first()
        verified = verify_password(req_in.old_password, user.password)
        if not verified:
            return Fail(msg="旧密码验证错误！")
        user.password = get_password_hash(req_in.new_password)
        await user.save()
    else:
        from app.controllers.users import users_controller
        user = await users_controller.get(id=user_id)
        verified = verify_password(req_in.old_password, user.password_hash)
        if not verified:
            return Fail(msg="旧密码验证错误！")
        user.password_hash = get_password_hash(req_in.new_password)
        await user.save()
    
    return Success(msg="修改成功")