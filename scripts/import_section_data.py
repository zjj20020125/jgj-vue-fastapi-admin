import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
import pandas as pd
from datetime import datetime

from app.settings.config import settings
from tortoise import Tortoise, run_async
from app.models.production import (
    ProductionSectionDetail as ProductionSectionDetailModel,
    SysWorkCenter as SysWorkCenterModel,
    SysSupplier as SysSupplierModel,
    SysMaterial as SysMaterialModel,
    ProductionOrderMain as ProductionOrderMainModel,
    ProductionExceptionDetail as ProductionExceptionDetailModel
)

EXCEPTION_TYPE_MAP = {
    '表1、齐套化领料': '齐套化领料异常',
    '表2、已开工超7天未完全领料': '已开工超7天未完全领料',
    '表3、华晟超生产周期未回异常明细': '华晟超生产周期未回异常',
    '表4、生产订单关闭及时性': '生产订单关闭及时性',
    '表5、超1个月委外未回': '超1个月委外未回',
    '表6、采购收货单超2天未入库': '采购收货单超2天未入库',
    '表7、入库单审核及时性': '入库单审核及时性',
    '表8、生产缺料清单': '生产缺料清单',
    '表9、前工序完工后工序未开工': '前工序已完工后工序未及时开工',
    '表10、后工序完工前工序未完工': '后工序已完工前工序还未完工'
}

async def init_db():
    await Tortoise.init(config=settings.TORTOISE_ORM)
    print("✅ 数据库初始化成功")

async def import_section_data(file_path):
    print(f"\n--- 开始导入数据: {file_path} ---")
    
    try:
        df = pd.ExcelFile(file_path, engine='openpyxl')
        available_sheets = df.sheet_names
        print(f"可用Sheet: {available_sheets}")
        
        total_count = 0
        
        for sheet_name, exception_type in EXCEPTION_TYPE_MAP.items():
            if sheet_name not in available_sheets:
                print(f"⚠️ Sheet '{sheet_name}' 不存在，跳过")
                continue
            
            df_sheet = pd.read_excel(file_path, sheet_name=sheet_name, engine='openpyxl')
            df_sheet = df_sheet.dropna(how='all')
            
            print(f"\n处理Sheet: {sheet_name} -> 版块类型: {exception_type}, 行数: {len(df_sheet)}")
            
            for _, row in df_sheet.iterrows():
                order_no = str(row.get('单据编号', '')).strip() if '单据编号' in df_sheet.columns else str(row.get('订单号', '')).strip()
                
                raw_data = {}
                for col in df_sheet.columns:
                    val = row[col]
                    if pd.notna(val):
                        col_name = str(col)
                        if isinstance(val, datetime):
                            raw_data[col_name] = val.strftime('%Y-%m-%d %H:%M:%S')
                        elif hasattr(val, 'item'):
                            raw_data[col_name] = val.item()
                        else:
                            raw_data[col_name] = str(val)
                
                if raw_data:
                    await ProductionSectionDetailModel.create(
                        section_type=exception_type,
                        order_no=order_no if order_no and order_no != 'nan' else None,
                        data=raw_data
                    )
                    total_count += 1
        
        print(f"\n✅ 导入完成，共 {total_count} 条数据")
        
    except Exception as e:
        print(f"❌ 导入失败: {str(e)}")
        import traceback
        traceback.print_exc()

async def show_stats():
    print("\n--- 数据统计 ---")
    total = await ProductionSectionDetailModel.all().count()
    print(f"总数据量: {total}")
    
    sections = await ProductionSectionDetailModel.all().values('section_type').distinct()
    for section in sections:
        count = await ProductionSectionDetailModel.filter(section_type=section['section_type']).count()
        print(f"  {section['section_type']}: {count} 条")

async def main():
    await init_db()
    
    file_path = 'uploads/车间双流一致的计划_已补全测试数据.xlsx'
    
    await import_section_data(file_path)
    await show_stats()
    
    await Tortoise.close_connections()
    print("\n✅ 数据库连接已关闭")

if __name__ == "__main__":
    run_async(main())