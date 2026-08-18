from fastapi import APIRouter

from .pdf_tools import router as pdf_router
from .common_tools import router as common_router
from .data_tools import router as data_router

tools_router = APIRouter()
tools_router.include_router(pdf_router, prefix="/tools", tags=["办公工具"])
tools_router.include_router(common_router, prefix="/tools", tags=["通用工具"])
tools_router.include_router(data_router, prefix="/tools", tags=["数据导入工具"])

__all__ = ["tools_router"]
