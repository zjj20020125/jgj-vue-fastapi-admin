import shutil

from aerich import Command
from fastapi import FastAPI
from fastapi.middleware import Middleware
from fastapi.middleware.cors import CORSMiddleware
from tortoise.expressions import Q

from app.api import api_router
from app.controllers.api import api_controller
from app.controllers.user import UserCreate, user_controller
from app.core.exceptions import (
    DoesNotExist,
    DoesNotExistHandle,
    HTTPException,
    HttpExcHandle,
    IntegrityError,
    IntegrityHandle,
    RequestValidationError,
    RequestValidationHandle,
    ResponseValidationError,
    ResponseValidationHandle,
)
from app.log import logger
from app.models.admin import Api, Menu, Role
from app.schemas.menus import MenuType
from app.settings.config import settings

from .middlewares import BackGroundTaskMiddleware, HttpAuditLogMiddleware


def make_middlewares():
    middleware = [
        Middleware(
            CORSMiddleware,
            allow_origins=settings.CORS_ORIGINS,
            allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
            allow_methods=settings.CORS_ALLOW_METHODS,
            allow_headers=settings.CORS_ALLOW_HEADERS,
        ),
        Middleware(BackGroundTaskMiddleware),
        Middleware(
            HttpAuditLogMiddleware,
            methods=["GET", "POST", "PUT", "DELETE"],
            exclude_paths=[
                "/api/v1/base/access_token",
                "/docs",
                "/openapi.json",
            ],
        ),
    ]
    return middleware


def register_exceptions(app: FastAPI):
    app.add_exception_handler(DoesNotExist, DoesNotExistHandle)
    app.add_exception_handler(HTTPException, HttpExcHandle)
    app.add_exception_handler(IntegrityError, IntegrityHandle)
    app.add_exception_handler(RequestValidationError, RequestValidationHandle)
    app.add_exception_handler(ResponseValidationError, ResponseValidationHandle)


def register_routers(app: FastAPI, prefix: str = "/api"):
    app.include_router(api_router, prefix=prefix)


async def init_superuser():
    try:
        # 检查是否存在任何用户
        user_exists = await user_controller.model.exists()
        if not user_exists:
            logger.info("Creating initial superuser...")
            await user_controller.create_user(
                UserCreate(
                    username="admin",
                    email="admin@admin.com",
                    password="123456",
                    is_active=True,
                    is_superuser=True,
                )
            )
            logger.info("Superuser created successfully.")
        else:
            logger.info("Superuser already exists.")
    except Exception as e:
        logger.error(f"Error initializing superuser: {str(e)}")
        raise


async def init_menus():
    try:
        menus = await Menu.exists()
        if not menus:
            logger.info("Creating initial menus...")
            parent_menu = await Menu.create(
                menu_type=MenuType.CATALOG,
                name="系统管理",
                path="/system",
                order=1,
                parent_id=0,
                icon="carbon:gui-management",
                is_hidden=False,
                component="Layout",
                keepalive=False,
                redirect="/system/user",
            )
            children_menu = [
                Menu(
                    menu_type=MenuType.MENU,
                    name="用户管理",
                    path="user",
                    order=1,
                    parent_id=parent_menu.id,
                    icon="material-symbols:person-outline-rounded",
                    is_hidden=False,
                    component="/system/user",
                    keepalive=False,
                ),
                Menu(
                    menu_type=MenuType.MENU,
                    name="角色管理",
                    path="role",
                    order=2,
                    parent_id=parent_menu.id,
                    icon="carbon:user-role",
                    is_hidden=False,
                    component="/system/role",
                    keepalive=False,
                ),
                Menu(
                    menu_type=MenuType.MENU,
                    name="菜单管理",
                    path="menu",
                    order=3,
                    parent_id=parent_menu.id,
                    icon="material-symbols:list-alt-outline",
                    is_hidden=False,
                    component="/system/menu",
                    keepalive=False,
                ),
                Menu(
                    menu_type=MenuType.MENU,
                    name="API管理",
                    path="api",
                    order=4,
                    parent_id=parent_menu.id,
                    icon="ant-design:api-outlined",
                    is_hidden=False,
                    component="/system/api",
                    keepalive=False,
                ),
                Menu(
                    menu_type=MenuType.MENU,
                    name="部门管理",
                    path="dept",
                    order=5,
                    parent_id=parent_menu.id,
                    icon="mingcute:department-line",
                    is_hidden=False,
                    component="/system/dept",
                    keepalive=False,
                ),
                Menu(
                    menu_type=MenuType.MENU,
                    name="审计日志",
                    path="auditlog",
                    order=6,
                    parent_id=parent_menu.id,
                    icon="ph:clipboard-text-bold",
                    is_hidden=False,
                    component="/system/auditlog",
                    keepalive=False,
                ),
            ]
            await Menu.bulk_create(children_menu)
            # 创建新制项目管理主菜单
            project_management_menu = await Menu.create(
                menu_type=MenuType.CATALOG,
                name="新制项目管理",
                path="/new_project",
                order=2,
                parent_id=0,
                icon="carbon:task",
                is_hidden=False,
                component="Layout",
                keepalive=False,
                redirect="",
            )
            
            # 创建新制项目管理的子菜单
            project_management_children = [
                Menu(
                    menu_type=MenuType.MENU,
                    name="项目列表",
                    path="list",
                    order=1,
                    parent_id=project_management_menu.id,
                    icon="material-symbols:list-alt",
                    is_hidden=False,
                    component="/new_project/list",  # 使用新的项目列表页面
                    keepalive=False,
                ),
                Menu(
                    menu_type=MenuType.MENU,
                    name="项目总览",
                    path="main",
                    order=2,
                    parent_id=project_management_menu.id,
                    icon="material-symbols:dashboard-outline",
                    is_hidden=False,
                    component="/new_project/main",  # 使用新的项目总览页面
                    keepalive=False,
                ),
                Menu(
                    menu_type=MenuType.MENU,
                    name="项目进度",
                    path="process",
                    order=3,
                    parent_id=project_management_menu.id,
                    icon="material-symbols:timeline",
                    is_hidden=False,
                    component="/new_project/process",  # 使用新的项目进度页面
                    keepalive=False,
                ),
                Menu(
                    menu_type=MenuType.MENU,
                    name="项目报告",
                    path="report",
                    order=4,
                    parent_id=project_management_menu.id,
                    icon="material-symbols:analytics",
                    is_hidden=False,
                    component="/new_project/report",  # 使用新的项目报告页面
                    keepalive=False,
                ),
                Menu(
                    menu_type=MenuType.MENU,
                    name="项目视图",
                    path="views",
                    order=5,
                    parent_id=project_management_menu.id,
                    icon="material-symbols:table-chart",
                    is_hidden=False,
                    component="/new_project/views",  # 使用新的项目视图页面
                    keepalive=False,
                ),
            ]
            await Menu.bulk_create(project_management_children)
            
            # 创建质量管理主菜单
            quality_management_menu = await Menu.create(
                menu_type=MenuType.CATALOG,
                name="质量管理",
                path="/quality",
                order=3,
                parent_id=0,
                icon="carbon:quality-standards",
                is_hidden=False,
                component="Layout",
                keepalive=False,
                redirect="",
            )
            
            # 创建质量管理的子菜单
            quality_management_children = [
                Menu(
                    menu_type=MenuType.MENU,
                    name="NCR总览",
                    path="ncr-overview",
                    order=1,
                    parent_id=quality_management_menu.id,
                    icon="carbon:report",
                    is_hidden=False,
                    component="/quality/ncr-overview",  # 质量管理NCR总览页面
                    keepalive=False,
                ),
                Menu(
                    menu_type=MenuType.MENU,
                    name="文件上传",
                    path="document-upload",
                    order=2,
                    parent_id=quality_management_menu.id,
                    icon="carbon:document-add",
                    is_hidden=False,
                    component="/quality/document-upload",  # 质量管理文件上传页面
                    keepalive=False,
                ),
                Menu(
                    menu_type=MenuType.MENU,
                    name="质量问题",
                    path="quality-issue",
                    order=3,
                    parent_id=quality_management_menu.id,
                    icon="carbon:warning",
                    is_hidden=False,
                    component="/quality/quality-issue",  # 质量管理问题页面
                    keepalive=False,
                ),
            ]
            await Menu.bulk_create(quality_management_children)
            
            # 创建OA管理主菜单
            oa_management_menu = await Menu.create(
                menu_type=MenuType.CATALOG,
                name="OA管理",
                path="/oa",
                order=4,
                parent_id=0,
                icon="carbon:ibm-watson-workspace",
                is_hidden=False,
                component="Layout",
                keepalive=False,
                redirect="",
            )
            
            # 创建OA管理的子菜单
            oa_management_children = [
                Menu(
                    menu_type=MenuType.MENU,
                    name="OA数据看板",
                    path="dashboard",
                    order=1,
                    parent_id=oa_management_menu.id,
                    icon="carbon:dashboard",
                    is_hidden=False,
                    component="/oa/dashboard",  # OA数据看板页面
                    keepalive=False,
                ),
                Menu(
                    menu_type=MenuType.MENU,
                    name="流程查询",
                    path="workflow-query",
                    order=2,
                    parent_id=oa_management_menu.id,
                    icon="carbon:task",
                    is_hidden=False,
                    component="/oa/workflow-query",  # OA流程查询页面
                    keepalive=False,
                ),
            ]
            await Menu.bulk_create(oa_management_children)
            
            # 创建基础数据管理主菜单
            basedata_management_menu = await Menu.create(
                menu_type=MenuType.CATALOG,
                name="基础数据管理",
                path="/basedata",
                order=5,
                parent_id=0,
                icon="carbon:data-base",
                is_hidden=False,
                component="Layout",
                keepalive=False,
                redirect="",
            )
            
            # 创建基础数据管理的子菜单
            basedata_management_children = [
                Menu(
                    menu_type=MenuType.MENU,
                    name="物料基础定义",
                    path="material_basic_definition",
                    order=1,
                    parent_id=basedata_management_menu.id,
                    icon="mdi:format-list-bulleted",
                    is_hidden=False,
                    component="/basedata/material_basic_definition",  # 物料基础定义页面
                    keepalive=False,
                ),
                Menu(
                    menu_type=MenuType.MENU,
                    name="BOM管理",
                    path="bom_management",
                    order=2,
                    parent_id=basedata_management_menu.id,
                    icon="mdi:format-list-checkbox",
                    is_hidden=False,
                    component="/basedata/bom_management",  # BOM管理页面
                    keepalive=False,
                ),
                Menu(
                    menu_type=MenuType.MENU,
                    name="工艺路线管理",
                    path="process_route_management",
                    order=3,
                    parent_id=basedata_management_menu.id,
                    icon="mdi:route-variant",
                    is_hidden=False,
                    component="/basedata/process_route_management",  # 工艺路线管理页面
                    keepalive=False,
                ),
                Menu(
                    menu_type=MenuType.MENU,
                    name="图纸文档处理",
                    path="drawing_document_processing",
                    order=4,
                    parent_id=basedata_management_menu.id,
                    icon="mdi:file-document-multiple-outline",
                    is_hidden=False,
                    component="/basedata/drawing_document_processing",  # 图纸文档处理页面
                    keepalive=False,
                ),
            ]
            await Menu.bulk_create(basedata_management_children)
            
            logger.info("Menus created successfully.")
        else:
            logger.info("Menus already exist.")
    except Exception as e:
        logger.error(f"Error initializing menus: {str(e)}")
        raise


async def init_apis():
    try:
        apis = await api_controller.model.exists()
        if not apis:
            logger.info("Refreshing APIs...")
            await api_controller.refresh_api()
            logger.info("APIs refreshed successfully.")
        else:
            logger.info("APIs already exist.")
    except Exception as e:
        logger.error(f"Error initializing APIs: {str(e)}")
        raise


async def init_db():
    try:
        logger.info("Initializing database...")
        # 简化数据库初始化，跳过可能有问题的迁移步骤
        from tortoise import Tortoise
        await Tortoise.init(config=settings.TORTOISE_ORM)
        # 只生成当前模型的表结构，而不使用 aerich 进行迁移
        await Tortoise.generate_schemas()
        logger.info("Database initialized successfully.")
    except Exception as e:
        logger.error(f"Critical error initializing database: {str(e)}")
        raise


async def init_roles():
    try:
        roles = await Role.exists()
        if not roles:
            logger.info("Creating initial roles...")
            admin_role = await Role.create(
                name="管理员",
                desc="管理员角色",
            )
            user_role = await Role.create(
                name="普通用户",
                desc="普通用户角色",
            )

            # 分配所有API给管理员角色
            all_apis = await Api.all()
            await admin_role.apis.add(*all_apis)
            # 分配所有菜单给管理员和普通用户
            all_menus = await Menu.all()
            await admin_role.menus.add(*all_menus)
            await user_role.menus.add(*all_menus)

            # 为普通用户分配基本API
            basic_apis = await Api.filter(Q(method__in=["GET"]) | Q(tags="基础模块"))
            await user_role.apis.add(*basic_apis)
            logger.info("Roles created successfully.")
        else:
            logger.info("Roles already exist.")
    except Exception as e:
        logger.error(f"Error initializing roles: {str(e)}")
        raise


async def init_data():
    # 分步骤初始化数据，避免长时间阻塞
    try:
        await init_db()
    except Exception as e:
        logger.error(f"Database initialization failed: {str(e)}")
        # 对于数据库初始化错误，我们仍尝试继续其他初始化
        logger.info("Continuing with other initializations...")

    try:
        await init_superuser()
    except Exception as e:
        logger.error(f"Superuser initialization failed: {str(e)}")
        # 即使超级用户创建失败也不应阻止其他初始化

    try:
        await init_menus()
    except Exception as e:
        logger.error(f"Menu initialization failed: {str(e)}")

    try:
        await init_apis()
    except Exception as e:
        logger.error(f"API initialization failed: {str(e)}")

    try:
        await init_roles()
    except Exception as e:
        logger.error(f"Role initialization failed: {str(e)}")