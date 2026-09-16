"""
将"考勤管理"菜单改为外部链接，点击后 window.open 跳转到 https://bcmpuh8v.html2.link/
运行方式: python scripts/update_attendance_external.py
"""
import sys
import os
from pathlib import Path
import asyncio

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
os.chdir(project_root)

from tortoise import Tortoise
from app.models.admin import Menu
from app.settings.config import settings


async def main():
    await Tortoise.init(config=settings.TORTOISE_ORM)

    menu = await Menu.filter(name='考勤管理').first()
    if not menu:
        print('✗ 未找到"考勤管理"菜单')
        await Tortoise.close_connections()
        return

    old_path = menu.path
    menu.path = 'https://bcmpuh8v.html2.link/'
    menu.component = ''
    await menu.save()
    print(f'✓ 考勤管理菜单(id={menu.id})已改为外部链接')
    print(f'  path: {old_path} -> {menu.path}')
    print(f'  component: -> (空，点击时 window.open 跳转)')

    await Tortoise.close_connections()


asyncio.run(main())
