"""
删除旧的外部链接菜单：项目管理首页、NCR管理、客户反馈
"""
import asyncio
import sys
import os
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
os.chdir(project_root)

from tortoise import Tortoise
from app.models.admin import Menu
from app.settings.config import settings


async def delete_old_menus():
    """删除指定的旧菜单"""
    try:
        # 初始化数据库连接
        await Tortoise.init(config=settings.TORTOISE_ORM)
        print("✅ 数据库连接成功")

        # 要删除的菜单名称列表
        menu_names = ['项目管理首页', 'NCR管理', '客户反馈']

        for menu_name in menu_names:
            # 查找菜单
            menu = await Menu.filter(name=menu_name).first()

            if menu:
                # 检查是否有子菜单
                child_count = await Menu.filter(parent_id=menu.id).count()
                if child_count > 0:
                    print(f"⚠️  菜单 '{menu_name}' 有 {child_count} 个子菜单，需要先删除子菜单")
                    # 删除子菜单
                    await Menu.filter(parent_id=menu.id).delete()
                    print(f"✅ 已删除 '{menu_name}' 的所有子菜单")

                # 删除菜单
                await menu.delete()
                print(f"✅ 已删除菜单: {menu_name} (ID: {menu.id})")
            else:
                print(f"ℹ️  菜单 '{menu_name}' 不存在，跳过")

        print("\n✅ 所有旧菜单删除完成！")

    except Exception as e:
        print(f"❌ 删除菜单失败: {str(e)}")
        raise
    finally:
        await Tortoise.close_connections()
        print("✅ 数据库连接已关闭")


if __name__ == "__main__":
    asyncio.run(delete_old_menus())