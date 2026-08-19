"""
重置办公文档工具菜单
删除旧的"辅助工具"菜单，保留新的"办公文档处理工具"菜单
"""
import asyncio
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from tortoise import Tortoise
from app.models.admin import Menu
from app.settings.config import settings


async def reset_tools_menu():
    """重置工具菜单"""
    # 初始化数据库连接
    await Tortoise.init(config=settings.TORTOISE_ORM)
    
    print("开始重置工具菜单...")
    
    # 查找并删除旧的"辅助工具"菜单
    old_tools_menu = await Menu.filter(name="辅助工具").first()
    if old_tools_menu:
        print(f"找到旧的'辅助工具'菜单 (ID: {old_tools_menu.id})")
        # 删除其所有子菜单
        await Menu.filter(parent_id=old_tools_menu.id).delete()
        print("已删除旧菜单的所有子菜单")
        # 删除主菜单
        await old_tools_menu.delete()
        print("已删除旧的'辅助工具'主菜单")
    else:
        print("未找到旧的'辅助工具'菜单")
    
    # 查找新的"办公文档处理工具"菜单
    new_tools_menu = await Menu.filter(name="办公文档处理工具").first()
    if new_tools_menu:
        print(f"\n找到新的'办公文档处理工具'菜单 (ID: {new_tools_menu.id})")
        # 查看其子菜单
        children = await Menu.filter(parent_id=new_tools_menu.id).order_by("order")
        print(f"子菜单数量: {len(children)}")
        for child in children:
            print(f"  - {child.name} (path: {child.path}, component: {child.component})")
    else:
        print("\n未找到新的'办公文档处理工具'菜单")
        print("请重启后端服务以初始化新菜单")
    
    print("\n重置完成！请重启后端服务并刷新浏览器。")


if __name__ == "__main__":
    asyncio.run(reset_tools_menu())
