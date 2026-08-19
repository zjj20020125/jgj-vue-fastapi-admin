"""
重置菜单数据的脚本
用于清除旧的菜单数据并重新初始化
"""
import sys
import os
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
os.chdir(project_root)

import asyncio
from app.models.admin import Menu
from tortoise import Tortoise
from app.settings.config import settings


async def reset_menus():
    """重置所有菜单数据"""
    try:
        # 初始化数据库连接
        await Tortoise.init(config=settings.TORTOISE_ORM)
        
        print("正在删除所有菜单数据...")
        # 删除所有菜单
        deleted_count = await Menu.all().delete()
        print(f"已删除 {deleted_count} 条菜单记录")
        
        print("\n菜单数据已清空，请重启后端服务以重新初始化菜单！")
        
    except Exception as e:
        print(f"\n❌ 错误：{str(e)}")
        raise
    finally:
        await Tortoise.close_connections()


if __name__ == "__main__":
    print("=" * 60)
    print("菜单数据重置工具".center(60))
    print("=" * 60)
    print("\n此工具将清空所有菜单数据，让后端在启动时重新初始化。\n")
    
    choice = input("确定要清空所有菜单数据吗？(y/N): ").strip().lower()
    if choice == 'y':
        asyncio.run(reset_menus())
    else:
        print("\n操作已取消")
