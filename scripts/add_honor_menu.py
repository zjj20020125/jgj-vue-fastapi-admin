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


async def add_honor_menu():
    await Tortoise.init(config=settings.TORTOISE_ORM)
    
    try:
        oa_menu = await Menu.filter(name="经营管理").first()
        if not oa_menu:
            print("✗ 未找到经营管理菜单，正在创建...")
            oa_menu = await Menu.create(
                name="经营管理",
                menu_type="menu",
                icon="carbon:ibm-watson-workspace",
                path="/oa",
                order=25,
                parent_id=0,
                component="layout/index.vue",
                redirect="/oa/index"
            )
            print("✓ 创建经营管理菜单成功")
        
        existing_honor = await Menu.filter(name="荣誉管理").first()
        if existing_honor:
            print("✓ 荣誉管理菜单已存在，更新信息...")
            existing_honor.parent_id = oa_menu.id
            existing_honor.path = "/honor"
            existing_honor.component = "views/honor/index.vue"
            existing_honor.redirect = "/honor/index"
            existing_honor.icon = "material-symbols:trophy"
            existing_honor.order = 8
            await existing_honor.save()
        else:
            print("✓ 创建荣誉管理菜单...")
            await Menu.create(
                name="荣誉管理",
                menu_type="menu",
                icon="material-symbols:trophy",
                path="/honor",
                order=8,
                parent_id=oa_menu.id,
                component="views/honor/index.vue",
                redirect="/honor/index"
            )
        
        print("\n荣誉管理菜单配置完成！请刷新浏览器查看。")
        
    finally:
        await Tortoise.close_connections()


if __name__ == "__main__":
    asyncio.run(add_honor_menu())