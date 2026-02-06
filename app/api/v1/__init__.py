from fastapi import APIRouter

from app.core.dependency import DependPermission

from .apis import apis_router
from .auditlog import auditlog_router
from .base import base_router
from .depts import depts_router
from .menus import menus_router
from .project_main import project_main_router
from .quality import quality_issue
from .roles import roles_router
from .users import users_router
from .projects import projects_router
from .upload import upload_router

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
v1_router.include_router(projects_router, prefix="/projects", dependencies=[DependPermission])
v1_router.include_router(upload_router, prefix="/upload", dependencies=[DependPermission])