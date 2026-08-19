"""
添加人员在线监测菜单到数据库
运行方式: python scripts/add_personnel_monitoring_menu.py
"""
import sys
import os
# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
from tortoise import Tortoise
from app.models.admin import Menu
from app.schemas.menus import MenuType
from app.settings.config import settings


async def add_personnel_menu():
    """添加人员在线监测菜单"""
    
    # 初始化数据库连接
    await Tortoise.init(config=settings.TORTOISE_ORM)
    await Tortoise.generate_schemas()
    
    print("开始添加人员在线监测菜单...")
    
    # 检查是否已存在这个菜单
    existing_menu = await Menu.filter(name="人员在线监测").first()
    
    if existing_menu:
        print("人员在线监测菜单已存在，跳过创建")
        await Tortoise.close_connections()
        return
    
    # 获取最大的 order 值，确保新菜单排在最后
    max_order_menu = await Menu.filter(parent_id=0).order_by("-order").first()
    next_order = (max_order_menu.order + 1) if max_order_menu else 1
    
    # 创建人员在线监测菜单
    personnel_menu = await Menu.create(
        menu_type=MenuType.MENU,
        name="人员在线监测",
        path="/personnel/monitoring",
        order=next_order,
        parent_id=0,
        icon="material-symbols:visibility",
        is_hidden=False,
        component="/personnel/monitoring",  # Vue 组件路径
        keepalive=False,
        redirect="",
    )
    
    print("✓ 成功添加人员在线监测菜单:")
    print(f"  - 名称: 人员在线监测")
    print(f"  - 路径: /personnel/monitoring")
    print(f"  - 图标: material-symbols:visibility")
    print(f"  - 排序: {next_order}")
    print("\n请刷新前端页面或重新登录以查看新菜单")
    
    # 关闭数据库连接
    await Tortoise.close_connections()


if __name__ == "__main__":
    asyncio.run(add_personnel_menu())
