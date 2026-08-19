"""
添加外部链接菜单到数据库
运行方式: python scripts/add_external_links.py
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


async def add_external_links():
    """添加三个外部链接菜单"""
    
    # 初始化数据库连接
    await Tortoise.init(config=settings.TORTOISE_ORM)
    await Tortoise.generate_schemas()
    
    print("开始添加外部链接菜单...")
    
    # 检查是否已存在这些菜单
    existing_homepage = await Menu.filter(path="http://172.16.33.192:3000/homepage").first()
    existing_ncr = await Menu.filter(path="http://172.16.33.192:3000/ncr-enhanced").first()
    existing_feedback = await Menu.filter(path="http://172.16.33.192:3000/customer-feedback").first()
    
    if existing_homepage or existing_ncr or existing_feedback:
        print("外部链接菜单已存在，跳过创建")
        return
    
    # 获取最大的 order 值，确保新菜单排在最后
    max_order_menu = await Menu.filter(parent_id=0).order_by("-order").first()
    next_order = (max_order_menu.order + 1) if max_order_menu else 1
    
    # 创建三个外部链接菜单
    external_menus = [
        Menu(
            menu_type=MenuType.MENU,
            name="项目总览",
            path="http://172.16.33.192:3000/homepage",
            order=next_order,
            parent_id=0,
            icon="material-symbols:overview",
            is_hidden=False,
            component="",  # 外部链接不需要组件
            keepalive=False,
            redirect="",
        ),
        Menu(
            menu_type=MenuType.MENU,
            name="NCR总览",
            path="http://172.16.33.192:3000/ncr-enhanced",
            order=next_order + 1,
            parent_id=0,
            icon="material-symbols:fact-check",
            is_hidden=False,
            component="",  # 外部链接不需要组件
            keepalive=False,
            redirect="",
        ),
        Menu(
            menu_type=MenuType.MENU,
            name="客户反馈",
            path="http://172.16.33.192:3000/customer-feedback",
            order=next_order + 2,
            parent_id=0,
            icon="material-symbols:feedback",
            is_hidden=False,
            component="",  # 外部链接不需要组件
            keepalive=False,
            redirect="",
        ),
    ]
    
    # 批量创建菜单
    await Menu.bulk_create(external_menus)
    
    print("✓ 成功添加3个外部链接菜单:")
    print("  1. 项目总览 - http://172.16.33.192:3000/homepage")
    print("  2. NCR总览 - http://172.16.33.192:3000/ncr-enhanced")
    print("  3. 客户反馈 - http://172.16.33.192:3000/customer-feedback")
    print("\n请重启后端服务使更改生效")
    
    # 关闭数据库连接
    await Tortoise.close_connections()


if __name__ == "__main__":
    asyncio.run(add_external_links())
