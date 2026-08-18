"""
项目管理 API 路由
"""
from fastapi import APIRouter

from .dashboard import router as dashboard_router

router = APIRouter()

# 注册子路由
router.include_router(dashboard_router, prefix="/dashboard", tags=["项目总览"])