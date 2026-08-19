"""
更新菜单图标的脚本
"""
import sys
import os
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
os.chdir(project_root)

import asyncio
from app.models.admin import Menu
from tortoise import Tortoise
from app.settings.config import settings


async def update_menu_icons():
    """更新质量管理和经营管理的图标"""
    try:
        # 初始化数据库连接
        await Tortoise.init(config=settings.TORTOISE_ORM)
        
        print("正在更新菜单图标...")
        
        # 更新质量管理菜单图标
        quality_menu = await Menu.filter(name="质量管理").first()
        if quality_menu:
            quality_menu.icon = "carbon:quality-standards"
            await quality_menu.save()
            print(f"✓ 质量管理菜单图标已更新：{quality_menu.icon}")
        else:
            print("✗ 未找到质量管理菜单")
        
        # 更新经营管理菜单图标
        oa_menu = await Menu.filter(name="经营管理").first()
        if oa_menu:
            oa_menu.icon = "carbon:ibm-watson-workspace"
            await oa_menu.save()
            print(f"✓ 经营管理菜单图标已更新：{oa_menu.icon}")
        else:
            print("✗ 未找到经营管理菜单")
        
        print("\n图标更新完成！请刷新浏览器查看效果。")
        
    except Exception as e:
        print(f"\n❌ 错误：{str(e)}")
        raise
    finally:
        await Tortoise.close_connections()


if __name__ == "__main__":
    print("=" * 60)
    print("菜单图标更新工具".center(60))
    print("=" * 60)
    print("\n此工具将更新质量管理和经营管理的图标。\n")
    
    asyncio.run(update_menu_icons())
