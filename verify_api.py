import asyncio
import sys
sys.path.insert(0, '.')

from app.settings.config import settings
from tortoise import Tortoise
from app.models.production import ProductionExceptionDetail, ProductionOrderMain
from app.controllers.production import production_controller

async def main():
    await Tortoise.init(settings=settings.TORTOISE_ORM)
    await Tortoise.generate_schemas()
    
    print("测试 get_overview_stats:")
    overview = await production_controller.get_overview_stats()
    print(f"  返回类型: {type(overview)}")
    print(f"  返回值: {overview}")
    
    print("\n测试 get_exception_list:")
    total, details = await production_controller.get_exception_list(1, 5)
    print(f"  总数: {total}")
    print(f"  详情数量: {len(details)}")
    if details:
        print(f"  第一条数据: {details[0]}")
        print(f"  第一条数据类型: {type(details[0])}")
    
    await Tortoise.close_connections()

asyncio.run(main())
