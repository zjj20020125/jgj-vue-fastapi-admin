"""
为角色分配所有菜单权限
"""
import sys
import os
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
os.chdir(project_root)

import asyncio
from app.models.admin import Role, Menu
from tortoise import Tortoise
from app.settings.config import settings


async def assign_menus_to_roles():
    """为角色分配菜单"""
    try:
        await Tortoise.init(config=settings.TORTOISE_ORM)
        
        print("=" * 100)
        print("为角色分配菜单权限".center(100))
        print("=" * 100)
        
        # 获取所有菜单
        all_menus = await Menu.all()
        print(f"\n📋 数据库中的菜单总数: {len(all_menus)}")
        
        # 获取所有角色
        roles = await Role.all()
        print(f"👥 角色总数: {len(roles)}\n")
        
        for role in roles:
            print(f"处理角色: {role.name}")
            
            # 获取当前角色的菜单
            current_menus = await role.menus.all()
            print(f"  当前菜单数: {len(current_menus)}")
            
            # 清除旧的菜单关联
            await role.menus.clear()
            print(f"  已清除旧菜单关联")
            
            # 分配所有菜单
            await role.menus.add(*all_menus)
            
            # 验证
            new_menu_count = await role.menus.all().count()
            print(f"  ✓ 新菜单数: {new_menu_count}")
            print()
        
        print("=" * 100)
        print("✅ 所有角色的菜单权限已更新！")
        print("请退出登录并重新登录以查看新菜单。")
        print("=" * 100)
        
    except Exception as e:
        print(f"\n❌ 错误：{str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        await Tortoise.close_connections()


if __name__ == "__main__":
    asyncio.run(assign_menus_to_roles())
