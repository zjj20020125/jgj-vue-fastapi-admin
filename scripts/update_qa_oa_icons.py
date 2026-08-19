"""
更新质量管理和经营管理菜单图标
"""
import sys
import os
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
os.chdir(project_root)

import asyncio
from app.models.admin import Menu
from tortoise import Tortoise
from app.settings.config import settings


async def update_icons():
    """更新菜单图标"""
    try:
        await Tortoise.init(config=settings.TORTOISE_ORM)
        
        print("正在更新菜单图标...")
        
        # 更新质量管理图标
        quality_menu = await Menu.filter(name="质量管理").first()
        if quality_menu:
            old_icon = quality_menu.icon
            quality_menu.icon = "carbon:checkmark"
            await quality_menu.save()
            print(f"✓ 质量管理: {old_icon} -> {quality_menu.icon}")
        
        # 更新经营管理图标
        oa_menu = await Menu.filter(name="经营管理").first()
        if oa_menu:
            old_icon = oa_menu.icon
            oa_menu.icon = "carbon:chart-bar"
            await oa_menu.save()
            print(f"✓ 经营管理: {old_icon} -> {oa_menu.icon}")
        
        print("\n✅ 图标更新完成！请刷新浏览器查看。")
        
    except Exception as e:
        print(f"\n❌ 错误：{str(e)}")
    finally:
        await Tortoise.close_connections()


if __name__ == "__main__":
    asyncio.run(update_icons())
