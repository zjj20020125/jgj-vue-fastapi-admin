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
    GenericExceptionHandle,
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
                "/api/v1/agv-proxy",
                "/api/v1/tools/pdf",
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
    app.add_exception_handler(Exception, GenericExceptionHandle)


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
                    name="用户看板",
                    path="user/kanban",
                    order=2,
                    parent_id=parent_menu.id,
                    icon="material-symbols:bar-chart",
                    is_hidden=False,
                    component="/system/user/kanban",
                    keepalive=False,
                ),
                Menu(
                    menu_type=MenuType.MENU,
                    name="角色管理",
                    path="role",
                    order=3,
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
                    order=4,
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
            
            # 创建质量管理主菜单
            quality_management_menu = await Menu.create(
                menu_type=MenuType.CATALOG,
                name="质量管理",
                path="/quality",
                order=27,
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
                    component="/oa/dashboard",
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
                    component="/oa/workflow-query",
                    keepalive=False,
                ),
                Menu(
                    menu_type=MenuType.MENU,
                    name="人力资源",
                    path="http://172.16.10.45:9080/#/de-link/AVTPtF4j",
                    order=3,
                    parent_id=oa_management_menu.id,
                    icon="material-symbols:people",
                    is_hidden=False,
                    component="/oa/human-resources",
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
        logger.info("Database initialized successfully.")
    except Exception as e:
        logger.error(f"Critical error initializing database: {str(e)}")
        raise


async def init_new_project_menu():
    """创建新制项目菜单（独立于初始化，确保每次启动都检查）"""
    try:
        existing_new_project = await Menu.filter(name="新制项目").first()
        if not existing_new_project:
            logger.info("Creating new project menu...")
            # 创建新制项目主菜单
            new_project_menu = await Menu.create(
                menu_type=MenuType.CATALOG,
                name="新制项目",
                path="/project-management",
                order=25,
                parent_id=0,
                icon="material-symbols:construction",
                is_hidden=False,
                component="Layout",
                keepalive=False,
                redirect="",
            )
            
            # 创建新制项目的子菜单
            new_project_children = [
                Menu(
                    menu_type=MenuType.MENU,
                    name="项目总览",
                    path="dashboard",
                    order=1,
                    parent_id=new_project_menu.id,
                    icon="material-symbols:dashboard",
                    is_hidden=False,
                    component="/project_management/dashboard",
                    keepalive=False,
                ),
                Menu(
                    menu_type=MenuType.MENU,
                    name="项目列表",
                    path="list",
                    order=2,
                    parent_id=new_project_menu.id,
                    icon="material-symbols:list-alt",
                    is_hidden=False,
                    component="/project_management/list",
                    keepalive=False,
                ),
                Menu(
                    menu_type=MenuType.MENU,
                    name="项目详情",
                    path="main",
                    order=3,
                    parent_id=new_project_menu.id,
                    icon="material-symbols:description",
                    is_hidden=False,
                    component="/project_management/main",
                    keepalive=False,
                ),
                Menu(
                    menu_type=MenuType.MENU,
                    name="异常任务",
                    path="abnormal",
                    order=4,
                    parent_id=new_project_menu.id,
                    icon="material-symbols:warning",
                    is_hidden=False,
                    component="/project_management/abnormal",
                    keepalive=False,
                ),
            ]
            await Menu.bulk_create(new_project_children)
            
            # 分配新制项目菜单给所有角色
            admin_role = await Role.filter(name="管理员").first()
            user_role = await Role.filter(name="普通用户").first()
            if admin_role:
                await admin_role.menus.add(new_project_menu, *new_project_children)
            if user_role:
                await user_role.menus.add(new_project_menu, *new_project_children)
            
            logger.info("New project menu created successfully.")
        else:
            # 菜单已存在，检查是否缺少子菜单
            logger.info("New project menu already exists, checking for missing children...")
            
            # 定义需要的所有子菜单
            required_children = [
                {
                    "name": "项目总览",
                    "path": "dashboard",
                    "component": "/project_management/dashboard",
                    "icon": "material-symbols:dashboard",
                    "order": 1
                },
                {
                    "name": "项目列表",
                    "path": "list",
                    "component": "/project_management/list",
                    "icon": "material-symbols:list-alt",
                    "order": 2
                },
                {
                    "name": "项目详情",
                    "path": "main",
                    "component": "/project_management/main",
                    "icon": "material-symbols:description",
                    "order": 3
                },
                {
                    "name": "异常任务",
                    "path": "abnormal",
                    "component": "/project_management/abnormal",
                    "icon": "material-symbols:alert-triangle",
                    "order": 4
                },
            ]
            
            # 检查并创建缺失的子菜单
            for child_menu_def in required_children:
                existing_child = await Menu.filter(
                    name=child_menu_def["name"], 
                    parent_id=existing_new_project.id
                ).first()
                
                if not existing_child:
                    logger.info(f"Creating missing '{child_menu_def['name']}' menu...")
                    new_child_menu = await Menu.create(
                        menu_type=MenuType.MENU,
                        name=child_menu_def["name"],
                        path=child_menu_def["path"],
                        order=child_menu_def["order"],
                        parent_id=existing_new_project.id,
                        icon=child_menu_def["icon"],
                        is_hidden=False,
                        component=child_menu_def["component"],
                        keepalive=False,
                    )
                    
                    # 分配给所有角色
                    admin_role = await Role.filter(name="管理员").first()
                    user_role = await Role.filter(name="普通用户").first()
                    if admin_role:
                        await admin_role.menus.add(new_child_menu)
                    if user_role:
                        await user_role.menus.add(new_child_menu)
                    
                    logger.info(f"Missing '{child_menu_def['name']}' menu created successfully.")
                else:
                    logger.info(f"'{child_menu_def['name']}' menu already exists.")
    except Exception as e:
        logger.error(f"Error creating new project menu: {str(e)}")


async def init_equipment_menu():
    """创建设备管理菜单（独立于初始化，确保每次启动都检查）"""
    try:
        existing_equipment = await Menu.filter(name="设备管理").first()
        if not existing_equipment:
            logger.info("Creating equipment management menu...")
            # 创建设备管理主菜单
            equipment_menu = await Menu.create(
                menu_type=MenuType.CATALOG,
                name="设备管理",
                path="/equipment-management",
                order=26,
                parent_id=0,
                icon="material-symbols:monitor",
                is_hidden=False,
                component="Layout",
                keepalive=False,
                redirect="",
            )
            
            # 创建设备管理的子菜单
            equipment_children = [
                Menu(
                    menu_type=MenuType.MENU,
                    name="办公设备",
                    path="office",
                    order=1,
                    parent_id=equipment_menu.id,
                    icon="material-symbols:laptop",
                    is_hidden=False,
                    component="/equipment_management/office",
                    keepalive=False,
                ),
                Menu(
                    menu_type=MenuType.MENU,
                    name="生产设备",
                    path="https://www.iweldcloud.com/IOTAppServer/login",
                    order=2,
                    parent_id=equipment_menu.id,
                    icon="material-symbols:factory",
                    is_hidden=False,
                    component="",
                    keepalive=False,
                ),
            ]
            await Menu.bulk_create(equipment_children)
            
            # 分配设备管理菜单给所有角色
            admin_role = await Role.filter(name="管理员").first()
            user_role = await Role.filter(name="普通用户").first()
            if admin_role:
                await admin_role.menus.add(equipment_menu, *equipment_children)
            if user_role:
                await user_role.menus.add(equipment_menu, *equipment_children)
            
            logger.info("Equipment management menu created successfully.")
        else:
            logger.info("Equipment management menu already exists, checking production equipment menu...")
            # 更新已存在的生产设备菜单，设置为外部链接
            production_menu = await Menu.filter(name="生产设备", parent_id=existing_equipment.id).first()
            if production_menu:
                needs_update = False
                if production_menu.path != "https://www.iweldcloud.com/IOTAppServer/login":
                    production_menu.path = "https://www.iweldcloud.com/IOTAppServer/login"
                    needs_update = True
                if production_menu.component:
                    production_menu.component = ""
                    needs_update = True
                if needs_update:
                    await production_menu.save()
                    logger.info("Updated production equipment menu to external link.")
                else:
                    logger.info("Production equipment menu already uses external link.")
    except Exception as e:
        logger.error(f"Error creating equipment management menu: {str(e)}")


async def init_production_dynamics_menu():
    """创建生产动态菜单（独立于初始化，确保每次启动都检查）"""
    try:
        existing_production_dynamics = await Menu.filter(name="生产动态").first()
        if not existing_production_dynamics:
            logger.info("Creating production dynamics menu...")
            production_dynamics_menu = await Menu.create(
                menu_type=MenuType.CATALOG,
                name="生产动态",
                path="/production-dynamics",
                order=27,
                parent_id=0,
                icon="material-symbols:activity",
                is_hidden=False,
                component="Layout",
                keepalive=False,
                redirect="",
            )
            
            production_dynamics_children = [
                Menu(
                    menu_type=MenuType.MENU,
                    name="A类物料仓储预警",
                    path="warehouse-warning",
                    order=1,
                    parent_id=production_dynamics_menu.id,
                    icon="material-symbols:inventory-alert",
                    is_hidden=False,
                    component="/production_dynamics/warehouse_warning",
                    keepalive=False,
                ),
            ]
            await Menu.bulk_create(production_dynamics_children)
            
            admin_role = await Role.filter(name="管理员").first()
            user_role = await Role.filter(name="普通用户").first()
            if admin_role:
                await admin_role.menus.add(production_dynamics_menu, *production_dynamics_children)
            if user_role:
                await user_role.menus.add(production_dynamics_menu, *production_dynamics_children)
            
            logger.info("Production dynamics menu created successfully.")
        else:
            logger.info("Production dynamics menu already exists, checking warehouse warning menu...")
            warehouse_warning_menu = await Menu.filter(name="A类物料仓储预警", parent_id=existing_production_dynamics.id).first()
            if not warehouse_warning_menu:
                logger.info("Creating warehouse warning menu...")
                warehouse_warning_menu = await Menu.create(
                    menu_type=MenuType.MENU,
                    name="A类物料仓储预警",
                    path="warehouse-warning",
                    order=1,
                    parent_id=existing_production_dynamics.id,
                    icon="material-symbols:inventory-alert",
                    is_hidden=False,
                    component="/production_dynamics/warehouse_warning",
                    keepalive=False,
                )
                
                admin_role = await Role.filter(name="管理员").first()
                user_role = await Role.filter(name="普通用户").first()
                if admin_role:
                    await admin_role.menus.add(warehouse_warning_menu)
                if user_role:
                    await user_role.menus.add(warehouse_warning_menu)
                
                logger.info("Warehouse warning menu created successfully.")
            else:
                logger.info("Warehouse warning menu already exists.")
    except Exception as e:
        logger.error(f"Error creating production dynamics menu: {str(e)}")


async def init_human_resources_menu():
    try:
        oa_menu = await Menu.filter(name="经营管理").first()
        if oa_menu:
            hr_menu = await Menu.filter(name="人力资源", parent_id=oa_menu.id).first()
            if not hr_menu:
                logger.info("Creating human resources menu...")
                hr_menu = await Menu.create(
                    menu_type=MenuType.MENU,
                    name="人力资源",
                    path="http://172.16.10.45:9080/#/de-link/AVTPtF4j",
                    order=3,
                    parent_id=oa_menu.id,
                    icon="carbon:user",
                    is_hidden=False,
                    component="/oa/human-resources",
                    keepalive=False,
                )
                
                admin_role = await Role.filter(name="管理员").first()
                user_role = await Role.filter(name="普通用户").first()
                if admin_role:
                    await admin_role.menus.add(hr_menu)
                if user_role:
                    await user_role.menus.add(hr_menu)
                
                logger.info("Human resources menu created successfully.")
            else:
                logger.info("Human resources menu already exists, updating icon...")
                hr_menu.icon = "carbon:user"
                await hr_menu.save()
                logger.info("Human resources menu icon updated.")
        else:
            logger.warning("OA management menu not found, skipping human resources menu creation.")
    except Exception as e:
        logger.error(f"Error creating human resources menu: {str(e)}")


async def init_piecework_menu():
    try:
        oa_menu = await Menu.filter(name="经营管理").first()
        if oa_menu:
            piecework_menu = await Menu.filter(name="计件工资", parent_id=oa_menu.id).first()
            if not piecework_menu:
                logger.info("Creating piecework menu...")
                piecework_menu = await Menu.create(
                    menu_type=MenuType.MENU,
                    name="计件工资",
                    path="https://chat.z.ai/space/d19f964c3gn0-art",
                    order=4,
                    parent_id=oa_menu.id,
                    icon="material-symbols:payments",
                    is_hidden=False,
                    component="",
                    keepalive=False,
                )

                admin_role = await Role.filter(name="管理员").first()
                user_role = await Role.filter(name="普通用户").first()
                if admin_role:
                    await admin_role.menus.add(piecework_menu)
                if user_role:
                    await user_role.menus.add(piecework_menu)

                logger.info("Piecework menu created successfully.")
            else:
                logger.info("Piecework menu already exists, updating...")
                piecework_menu.path = "https://chat.z.ai/space/d19f964c3gn0-art"
                piecework_menu.icon = "material-symbols:payments"
                piecework_menu.component = ""
                await piecework_menu.save()
                logger.info("Piecework menu updated.")
        else:
            logger.warning("OA management menu not found, skipping piecework menu creation.")
    except Exception as e:
        logger.error(f"Error creating piecework menu: {str(e)}")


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
        await init_new_project_menu()
    except Exception as e:
        logger.error(f"New project menu initialization failed: {str(e)}")

    try:
        await init_equipment_menu()
    except Exception as e:
        logger.error(f"Equipment menu initialization failed: {str(e)}")

    try:
        await init_production_dynamics_menu()
    except Exception as e:
        logger.error(f"Production dynamics menu initialization failed: {str(e)}")

    try:
        await init_human_resources_menu()
    except Exception as e:
        logger.error(f"Human resources menu initialization failed: {str(e)}")

    try:
        await init_piecework_menu()
    except Exception as e:
        logger.error(f"Piecework menu initialization failed: {str(e)}")

    try:
        await init_apis()
    except Exception as e:
        logger.error(f"API initialization failed: {str(e)}")

    try:
        await init_roles()
    except Exception as e:
        logger.error(f"Role initialization failed: {str(e)}")