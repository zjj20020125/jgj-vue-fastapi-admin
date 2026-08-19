"""配置多技能管理和工时核定为外链菜单
- 多技能管理 → oa/multi-skill.html
- 工时核定 → oa/gangou-piecework.html
运行方式：python scripts/config_external_menus.py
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


async def update_external_menu(parent, name, html_path, icon, order):
    """更新或创建外链菜单（点击在新标签页打开 HTML 看板）"""
    target_path = f'{BASE_URL}/oa/{html_path}'
    
    # 先查找是否存在同名子菜单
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
        return menu
    else:
        print(f'✗ 未找到"{name}"菜单，请确认该菜单已在系统中创建')
        return None


async def config_external_menus():
    await Tortoise.init(config=settings.TORTOISE_ORM)

    try:
        # 1. 查找"经营管理"父级菜单
        oa_menu = await Menu.filter(name='经营管理').first()
        if not oa_menu:
            print('✗ 未找到"经营管理"父级菜单，请先在系统中创建该菜单。')
            return
        
        print(f'✓ 找到"经营管理"菜单，id={oa_menu.id}')

        # 2. 更新"多技能管理"菜单
        multi_skill = await update_external_menu(
            oa_menu, 
            '多技能管理', 
            'multi-skill.html', 
            'material-symbols:analytics', 
            order=None  # 保留原有 order
        )

        # 3. 更新"工时核定"菜单
        piecework = await update_external_menu(
            oa_menu, 
            '工时核定', 
            'gangou-piecework.html', 
            'material-symbols:schedule', 
            order=None  # 保留原有 order
        )

        if not multi_skill or not piecework:
            print('\n⚠️ 部分菜单更新失败，请检查数据库中是否有对应的菜单记录')
            return

        # 4. 分配给所有角色（幂等：已分配的跳过）
        targets = [multi_skill, piecework]
        roles = await Role.all()
        assigned = 0
        for role in roles:
            for m in targets:
                already = await role.menus.filter(id=m.id).exists()
                if not already:
                    await role.menus.add(m)
                    assigned += 1
        
        print(f'\n✓ 角色分配完成（共 {len(roles)} 个角色，新增分配 {assigned} 条）')

        print('\n✅ 配置完成！')
        print('='*60)
        print(f'📌 多技能管理 → {BASE_URL}/oa/multi-skill.html')
        print(f'📌 工时核定 → {BASE_URL}/oa/gangou-piecework.html')
        print('='*60)
        print('\n请注意：')
        print('1. 请确保前端开发服务器已启动（pnpm run dev）')
        print('2. 退出重新登录（或刷新浏览器）后点击菜单，将在新标签页打开 HTML 看板')
        print('3. 如果页面无法访问，请检查 BASE_URL 配置是否正确')
        print('='*60)

    finally:
        await Tortoise.close_connections()


if __name__ == '__main__':
    asyncio.run(config_external_menus())
