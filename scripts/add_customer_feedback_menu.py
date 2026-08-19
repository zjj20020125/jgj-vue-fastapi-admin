import sys
import os
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
os.chdir(project_root)

import asyncio
from app.models.admin import Menu
from app.schemas.menus import MenuType
from tortoise import Tortoise
from app.settings.config import settings

async def add_customer_feedback_menu():
    """添加客户反馈菜单"""
    try:
        await Tortoise.init(config=settings.TORTOISE_ORM)
        
        # 查找质量管理主菜单
        quality_menu = await Menu.filter(name="质量管理").first()
        if not quality_menu:
            print("❌ 未找到质量管理主菜单")
            return
        
        # 检查是否已存在客户反馈菜单
        existing = await Menu.filter(name="客户反馈", parent_id=quality_menu.id).first()
        if existing:
            print("✅ 客户反馈菜单已存在")
            return
        
        # 创建客户反馈菜单
        new_menu = await Menu.create(
            menu_type=MenuType.MENU,
            name="客户反馈",
            path="customer-feedback",
            order=4,
            parent_id=quality_menu.id,
            icon="carbon:customer-service",
            is_hidden=False,
            component="/quality/customer-feedback",
            keepalive=False,
        )
        
        print(f"✅ 成功创建客户反馈菜单，ID: {new_menu.id}")
        print("\n请重启后端服务以查看新菜单！")
        
    except Exception as e:
        print(f"\n❌ 错误：{str(e)}")
        raise
    finally:
        await Tortoise.close_connections()

if __name__ == "__main__":
    asyncio.run(add_customer_feedback_menu())
