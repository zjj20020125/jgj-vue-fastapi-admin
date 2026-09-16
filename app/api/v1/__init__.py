from fastapi import APIRouter

from app.core.dependency import DependPermission, DependAuth

from .apis import apis_router
from .auditlog import auditlog_router
from .base import base_router
from .depts import depts_router
from .menus import menus_router
from .project_main import project_main_router
from .quality import quality_issue
from .roles import roles_router
from .users import users_router
from .projects import router as projects_router
from .upload import upload_router
from .jgjncr import jgjncr_router
from .lcoa import router as lcoa_router
from .tools import tools_router
from .honor import honor_router
from .production import production_router
from .equipment import equipment_router
from .fixed_asset import fixed_asset_router
from .quotation import quotation_router
from .production.agv_proxy import router as agv_proxy_router
from .dashboard import router as dashboard_router
from .process_change import process_change_router
from .bom import router as bom_router

v1_router = APIRouter()

v1_router.include_router(base_router, prefix="/base")
v1_router.include_router(users_router, prefix="/user", dependencies=[DependPermission])
v1_router.include_router(roles_router, prefix="/role", dependencies=[DependPermission])
v1_router.include_router(menus_router, prefix="/menu", dependencies=[DependPermission])
v1_router.include_router(apis_router, prefix="/api", dependencies=[DependPermission])
v1_router.include_router(depts_router, prefix="/dept", dependencies=[DependPermission])
v1_router.include_router(auditlog_router, prefix="/auditlog", dependencies=[DependPermission])
v1_router.include_router(quality_issue.router, prefix="/quality_issue", dependencies=[DependPermission])
v1_router.include_router(project_main_router, prefix="/project-main", dependencies=[DependPermission])
v1_router.include_router(projects_router, prefix="/projects", dependencies=[DependAuth])  # 暂时使用 DependAuth
v1_router.include_router(upload_router, prefix="/upload", dependencies=[DependPermission])
v1_router.include_router(jgjncr_router, prefix="/jgjncr", dependencies=[DependPermission])
v1_router.include_router(lcoa_router, prefix="/lcoa", dependencies=[DependPermission])
v1_router.include_router(tools_router, prefix="", dependencies=[DependPermission])
v1_router.include_router(honor_router, prefix="", dependencies=[DependAuth])
v1_router.include_router(production_router, prefix="", dependencies=[DependAuth])
v1_router.include_router(equipment_router, prefix="", dependencies=[DependAuth])
v1_router.include_router(fixed_asset_router, prefix="", dependencies=[DependAuth])
v1_router.include_router(quotation_router, prefix="", dependencies=[DependAuth])
v1_router.include_router(agv_proxy_router, prefix="")
v1_router.include_router(dashboard_router, prefix="/dashboard", dependencies=[DependAuth])
v1_router.include_router(process_change_router, prefix="/process-change", dependencies=[DependAuth])
v1_router.include_router(bom_router, prefix="", dependencies=[DependAuth])