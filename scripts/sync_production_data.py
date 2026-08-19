import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
from tortoise import Tortoise, run_async

from app.settings.config import settings
from app.models.production import (
    ProductionSectionDetail as ProductionSectionDetailModel,
    ProductionExceptionDetail as ProductionExceptionDetailModel
)

EXCEPTION_TYPE_MAP = {
    '齐套化领料异常': '齐套化领料异常',
    '已开工超7天未完全领料': '已开工超7天未完全领料',
    '华晟超生产周期未回异常': '华晟超生产周期未回异常',
    '生产订单关闭及时性': '生产订单关闭及时性',
    '超1个月委外未回': '超1个月委外未回',
    '采购收货单超2天未入库': '采购收货单超2天未入库',
    '入库单审核及时性': '入库单审核及时性',
    '生产缺料清单': '生产缺料清单',
    '前工序已完工后工序未及时开工': '前工序已完工后工序未及时开工',
    '后工序已完工前工序还未完工': '后工序已完工前工序还未完工'
}

async def init_db():
    await Tortoise.init(config=settings.TORTOISE_ORM)
    print("✅ 数据库初始化成功")

async def sync_data():
    print("\n--- 开始同步数据 ---")
    
    for exception_type, section_type in EXCEPTION_TYPE_MAP.items():
        print(f"\n处理: {exception_type} -> {section_type}")
        
        existing_count = await ProductionSectionDetailModel.filter(section_type=section_type).count()
        print(f"  当前已存在: {existing_count} 条")
        
        exceptions = await ProductionExceptionDetailModel.filter(exception_type=exception_type).all()
        print(f"  需要同步: {len(exceptions)} 条")
        
        if existing_count >= len(exceptions):
            print("  ✅ 无需同步")
            continue
        
        created_count = 0
        for exception in exceptions:
            data = {
                '单据编号': exception.order_no or '',
                '项目号': exception.project_no or '',
                '项目名称': exception.project_name or '',
                '物料编码': exception.material_code or '',
                '物料名称': exception.material_name or '',
                '工作中心名称': exception.work_center_name or '',
                '供应商名称': exception.supplier_name or '',
                '异常描述': exception.exception_desc or '',
                '异常数量': str(exception.exception_qty) if exception.exception_qty else '',
                '异常天数': str(exception.exception_days) if exception.exception_days else '',
            }
            
            await ProductionSectionDetailModel.create(
                section_type=section_type,
                order_no=exception.order_no,
                data=data
            )
            created_count += 1
        
        print(f"  ✅ 同步完成，新增 {created_count} 条")

async def show_stats():
    print("\n--- 同步后数据统计 ---")
    total = await ProductionSectionDetailModel.all().count()
    print(f"总数据量: {total}")
    
    sections = await ProductionSectionDetailModel.all().distinct().values('section_type')
    for section in sections:
        count = await ProductionSectionDetailModel.filter(section_type=section['section_type']).count()
        print(f"  {section['section_type']}: {count} 条")

async def main():
    await init_db()
    await sync_data()
    await show_stats()
    await Tortoise.close_connections()
    print("\n✅ 数据库连接已关闭")

if __name__ == "__main__":
    run_async(main())