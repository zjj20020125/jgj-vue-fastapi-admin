from fastapi import APIRouter

from .jgjncr import router

jgjncr_router = APIRouter()
jgjncr_router.include_router(router, tags=["JGJ NCR管理"])

__all__ = ["jgjncr_router"]