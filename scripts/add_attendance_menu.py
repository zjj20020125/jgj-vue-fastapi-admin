"""
在"经营管理"菜单下新增"考勤管理"子菜单（iframe 嵌入 https://bcmpuh8v.html2.link/）
同时将"人力资源"菜单的 path 从外部 BI 链接改为内部路径，使其加载本地 peopleV3.html
运行方式: python scripts/add_attendance_menu.py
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


async def main():
    await Tortoise.init(config=settings.TORTOISE_ORM)

    try:
        # 1. 查找"经营管理"父级菜单
        oa_menu = await Menu.filter(name='经营管理').first()
        if not oa_menu:
            print('✗ 未找到"经营管理"父级菜单，请先在系统中创建该菜单。')
            return

        print(f'✓ 找到"经营管理"菜单，id={oa_menu.id}，path={oa_menu.path}')

        # 2. 新增/更新"考勤管理"子菜单
        attendance = await Menu.filter(name='考勤管理', parent_id=oa_menu.id).first()
        if attendance:
            print('✓ "考勤管理"菜单已存在，更新配置...')
            attendance.path = 'attendance'
            attendance.component = '/oa/attendance'
            attendance.menu_type = MenuType.MENU
            attendance.icon = 'material-symbols:calendar-month'
            attendance.is_hidden = False
            attendance.keepalive = False
            await attendance.save()
            print(f'  已更新，id={attendance.id}')
            menu = attendance
        else:
            max_order_child = await Menu.filter(parent_id=oa_menu.id).order_by('-order').first()
            next_order = (max_order_child.order + 1) if max_order_child else 1
            print(f'  新菜单 order = {next_order}')

            menu = await Menu.create(
                menu_type=MenuType.MENU,
                name='考勤管理',
                path='attendance',
                component='/oa/attendance',
                order=next_order,
                parent_id=oa_menu.id,
                icon='material-symbols:calendar-month',
                is_hidden=False,
                keepalive=False,
            )
            print(f'✓ 创建"考勤管理"菜单成功，id={menu.id}')

        # 3. 更新"人力资源"菜单：path 从外部 BI 链接改为内部路径
        hr_menu = await Menu.filter(name='人力资源', parent_id=oa_menu.id).first()
        if hr_menu:
            print(f'✓ 找到"人力资源"菜单，原 path={hr_menu.path}，改为内部路径...')
            hr_menu.path = 'human-resources'
            hr_menu.component = '/oa/human-resources'
            hr_menu.menu_type = MenuType.MENU
            hr_menu.is_hidden = False
            await hr_menu.save()
            print(f'  已更新，id={hr_menu.id}，path={hr_menu.path}')
        else:
            print('! 未找到"人力资源"菜单，跳过更新（可能尚未创建）')

        # 4. 分配考勤管理菜单给所有角色（幂等）
        roles = await Role.all()
        assigned = 0
        for role in roles:
            already = await role.menus.filter(id=menu.id).exists()
            if not already:
                await role.menus.add(menu)
                assigned += 1
        print(f'✓ 已将"考勤管理"菜单分配给 {assigned} 个角色（共 {len(roles)} 个角色）')

        print('\n配置完成！请退出登录后重新登录（或刷新浏览器）查看。')

    finally:
        await Tortoise.close_connections()


if __name__ == '__main__':
    asyncio.run(main())
