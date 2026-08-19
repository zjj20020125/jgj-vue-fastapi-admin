"""快速查询经营管理下的子菜单"""
import asyncio
from tortoise import Tortoise
from app.models.admin import Menu
from app.settings.config import settings


async def main():
    await Tortoise.init(config=settings.TORTOISE_ORM)
    try:
        oa_parent = await Menu.filter(name='经营管理').first()
        if not oa_parent:
            print("✗ 未找到经营管理")
            return
        print(f"经营管理 id={oa_parent.id}, path={oa_parent.path}")
        
        children = await Menu.filter(parent_id=oa_parent.id).order_by('order')
        print(f"\n共有 {len(children)} 个子菜单:")
        for c in children:
            path_preview = c.path[:60] if len(c.path) > 60 else c.path
            print(f"  id={c.id:3d}, order={c.order:2d}, name={c.name:10s}, path={path_preview}")
    finally:
        await Tortoise.close_connections()


if __name__ == '__main__':
    asyncio.run(main())
