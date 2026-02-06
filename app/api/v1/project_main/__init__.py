from fastapi import APIRouter

from .project_main import router

project_main_router = APIRouter()
project_main_router.include_router(router, tags=["项目主表模块"])

__all__ = ["project_main_router"]