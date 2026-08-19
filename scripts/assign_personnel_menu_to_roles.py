"""
为所有角色分配人员在线监测菜单权限
运行方式: python scripts/assign_personnel_menu_to_roles.py
"""
import sys
import os
sys.path.insert(0, '.')

import asyncio
from tortoise import Tortoise
from app.models.admin import Menu, Role
from app.settings.config import settings


async def assign_menu_to_all_roles():
    """将人员在线监测菜单分配给所有角色"""
    
    await Tortoise.init(config=settings.TORTOISE_ORM)
    await Tortoise.generate_schemas()
    
    print("开始分配人员在线监测菜单权限...")
    
    # 查找人员在线监测菜单
    menu = await Menu.filter(name="人员在线监测").first()
    if not menu:
        print("❌ 未找到人员在线监测菜单")
        await Tortoise.close_connections()
        return
    
    print(f"✓ 找到菜单: {menu.name} (ID: {menu.id})")
    
    # 获取所有角色
    roles = await Role.all()
    print(f"\n找到 {len(roles)} 个角色")
    
    # 为每个角色分配菜单
    for role in roles:
        # 检查是否已经关联
        existing = await Role.filter(id=role.id, menus__id=menu.id).first()
        
        if existing:
            print(f"  - 角色 [{role.name}] 已拥有该菜单权限")
        else:
            # 添加菜单到角色
            await role.menus.add(menu)
            print(f"  ✓ 已为角色 [{role.name}] 分配权限")
    
    print("\n✅ 权限分配完成！")
    print("\n请执行以下操作之一使更改生效：")
    print("  1. 退出登录并重新登录")
    print("  2. 或者刷新浏览器页面（Ctrl+F5）")
    
    await Tortoise.close_connections()


if __name__ == "__main__":
    asyncio.run(assign_menu_to_all_roles())
