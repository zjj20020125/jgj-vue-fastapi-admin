"""
将"计件工资"菜单(id=213)从外部链接改为内部嵌入页面
path: https://chat.z.ai/... -> jijian
component: 空 -> /oa/jijian
角色绑定保持不变
运行: venv/Scripts/python.exe scripts/update_jijian_menu.py
"""
import sys, os, asyncio
from pathlib import Path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
os.chdir(project_root)
from tortoise import Tortoise
from app.models.admin import Menu
from app.settings.config import settings

async def main():
    await Tortoise.init(config=settings.TORTOISE_ORM)
    menu = await Menu.filter(name='计件工资').first()
    if not menu:
        print('✗ 未找到"计件工资"菜单')
        await Tortoise.close_connections()
        return
    old_path, old_comp = menu.path, menu.component
    menu.path = 'jijian'
    menu.component = '/oa/jijian'
    await menu.save()
    print(f'✓ 计件工资菜单(id={menu.id})已更新:')
    print(f'  path: {old_path} -> {menu.path}')
    print(f'  component: {old_comp or "(空)"} -> {menu.component}')
    await Tortoise.close_connections()

asyncio.run(main())
