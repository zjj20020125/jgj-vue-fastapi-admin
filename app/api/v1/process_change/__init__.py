from fastapi import APIRouter

from .process_change import router

process_change_router = APIRouter()
process_change_router.include_router(router, tags=["工艺变更管理"])

__all__ = ["process_change_router"]
