"""
新增"工时核定"菜单（点击在新标签页打开 gangou-piecework.html），
并将"多级能管理"改为相同的跳转方式（新标签打开 multi-skill.html）
运行方式: python scripts/add_piecework_menu.py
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

# 前端 dev server 地址，public 下静态 HTML 的访问 URL
BASE_URL = 'http://localhost:3100'


async def upsert_external_menu(parent, name, html_path, icon, order):
    """新增或更新一个外链菜单（点击在新标签页打开 HTML 看板）"""
    target_path = f'{BASE_URL}/{html_path}'
    existing = await Menu.filter(name=name, parent_id=parent.id).first()
    if existing:
        print(f'✓ "{name}"菜单已存在，更新为外链跳转...')
        existing.path = target_path
        existing.component = ''
        existing.menu_type = MenuType.MENU
        existing.icon = icon
        existing.is_hidden = False
        existing.keepalive = False
        await existing.save()
        menu = existing
        print(f'  已更新，id={menu.id}, path={menu.path}')
    else:
        menu = await Menu.create(
            menu_type=MenuType.MENU,
            name=name,
            path=target_path,
            component='',
            order=order,
            parent_id=parent.id,
            icon=icon,
            is_hidden=False,
            keepalive=False,
        )
        print(f'✓ 创建"{name}"菜单成功，id={menu.id}, path={menu.path}')
    return menu


async def add_piecework_menu():
    await Tortoise.init(config=settings.TORTOISE_ORM)

    try:
        oa_menu = await Menu.filter(name='经营管理').first()
        if not oa_menu:
            print('✗ 未找到"经营管理"父级菜单，请先在系统中创建该菜单。')
            return
        print(f'✓ 找到"经营管理"菜单，id={oa_menu.id}')

        # 1) 新增"工时核定"菜单（取现有子菜单最大 order + 1）
        max_order_child = await Menu.filter(parent_id=oa_menu.id).order_by('-order').first()
        next_order = (max_order_child.order + 1) if max_order_child else 1
        print(f'  工时核定 order = {next_order}')
        piecework = await upsert_external_menu(
            oa_menu, '工时核定', 'oa/gangou-piecework.html', 'material-symbols:schedule', next_order
        )

        # 2) 将"多级能管理"改为相同的跳转方式（保留原 order）
        multi = await Menu.filter(name='多级能管理', parent_id=oa_menu.id).first()
        if multi:
            multi_menu = await upsert_external_menu(
                oa_menu, '多级能管理', 'oa/multi-skill.html', 'material-symbols:analytics', multi.order
            )
        else:
            print('✗ 未找到"多级能管理"菜单，跳过修改')
            multi_menu = None

        # 3) 分配给所有角色（幂等：已分配的跳过）
        targets = [piecework] + ([multi_menu] if multi_menu else [])
        roles = await Role.all()
        assigned = 0
        for role in roles:
            for m in targets:
                already = await role.menus.filter(id=m.id).exists()
                if not already:
                    await role.menus.add(m)
                    assigned += 1
        print(f'✓ 角色分配完成（共 {len(roles)} 个角色，新增分配 {assigned} 条）')

        print('\n配置完成！请退出重新登录（或刷新浏览器）后点击菜单，将在新标签页打开 HTML 看板。')

    finally:
        await Tortoise.close_connections()


if __name__ == '__main__':
    asyncio.run(add_piecework_menu())
