"""
在"经营管理"菜单下添加"多级能管理"子菜单
点击后通过 iframe 嵌入 public/oa/multi-skill.html 看板
运行方式: python scripts/add_multi_skill_menu.py
"""
import sys
import os
from pathlib import Path
import asyncio

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
os.chdir(project_root)

from tortoise import Tortoise
from app.models.admin import Menu, Role
from app.schemas.menus import MenuType
from app.settings.config import settings


async def add_multi_skill_menu():
    await Tortoise.init(config=settings.TORTOISE_ORM)

    try:
        # 查找"经营管理"父级菜单
        oa_menu = await Menu.filter(name='经营管理').first()
        if not oa_menu:
            print('✗ 未找到"经营管理"父级菜单，请先在系统中创建该菜单。')
            return

        print(f'✓ 找到"经营管理"菜单，id={oa_menu.id}，path={oa_menu.path}')

        # 检查"多级能管理"子菜单是否已存在
        existing = await Menu.filter(name='多级能管理', parent_id=oa_menu.id).first()
        if existing:
            print('✓ "多级能管理"菜单已存在，更新配置...')
            existing.path = 'multi-skill'
            existing.component = '/oa/multi-skill'
            existing.menu_type = MenuType.MENU
            existing.icon = 'material-symbols:analytics'
            existing.is_hidden = False
            existing.keepalive = False
            await existing.save()
            menu = existing
            print(f'  已更新，id={menu.id}')
        else:
            # 计算新菜单 order：取现有子菜单最大 order + 1
            max_order_child = await Menu.filter(parent_id=oa_menu.id).order_by('-order').first()
            next_order = (max_order_child.order + 1) if max_order_child else 1
            print(f'  新菜单 order = {next_order}')

            menu = await Menu.create(
                menu_type=MenuType.MENU,
                name='多级能管理',
                path='multi-skill',
                component='/oa/multi-skill',
                order=next_order,
                parent_id=oa_menu.id,
                icon='material-symbols:analytics',
                is_hidden=False,
                keepalive=False,
            )
            print(f'✓ 创建"多级能管理"菜单成功，id={menu.id}')

        # 分配给所有角色（幂等：已分配的跳过）
        roles = await Role.all()
        assigned = 0
        for role in roles:
            already = await role.menus.filter(id=menu.id).exists()
            if not already:
                await role.menus.add(menu)
                assigned += 1
        print(f'✓ 已将菜单分配给 {assigned} 个角色（共 {len(roles)} 个角色）')

        print('\n"多级能管理"菜单配置完成！请退出登录后重新登录（或刷新浏览器）查看。')

    finally:
        await Tortoise.close_connections()


if __name__ == '__main__':
    asyncio.run(add_multi_skill_menu())
