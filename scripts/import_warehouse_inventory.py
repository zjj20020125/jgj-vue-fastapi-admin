"""
A类物料库存数据导入脚本
将Excel数据导入到warehouse_inventory表
"""
import asyncio
import pandas as pd
from tortoise import Tortoise
from app.models.production import WarehouseInventory
from app.settings.config import settings as settings_module

FILE_PATH = r'D:\desktop\数字管理舱\双流一致\刘年花给-车间双流一致的计划（A类物料库存显示）.xls'


async def import_data():
    config = settings_module.TORTOISE_ORM.copy()
    # 确保models配置包含app.models
    config['apps'] = {
        'models': {
            'models': ['app.models', 'aerich.models'],
            'default_connection': 'mysql',
        }
    }
    await Tortoise.init(config=config)

    # 手动创建表（避免generate_schemas的外键问题）
    import pymysql
    conn = pymysql.connect(
        host='localhost', port=3306, user='root',
        password='zjj520111314', database='fastapi_admin', charset='utf8mb4'
    )
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS warehouse_inventory (
            id INT AUTO_INCREMENT PRIMARY KEY,
            material_category VARCHAR(100) NULL,
            material_code VARCHAR(100) NULL,
            material_name VARCHAR(200) NULL,
            material_short VARCHAR(200) NULL,
            spec_model VARCHAR(200) NULL,
            unit VARCHAR(50) NULL,
            quantity DOUBLE DEFAULT 0,
            warehouse VARCHAR(200) NULL,
            inventory_org VARCHAR(200) NULL,
            project VARCHAR(200) NULL,
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
            update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_material_category (material_category),
            INDEX idx_material_code (material_code),
            INDEX idx_warehouse (warehouse),
            INDEX idx_inventory_org (inventory_org),
            INDEX idx_project (project),
            INDEX idx_create_time (create_time),
            INDEX idx_update_time (update_time)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='A类物料库存表'
    """)
    conn.commit()
    cursor.close()
    conn.close()
    print("表已创建/确认")

    # 清空旧数据
    await WarehouseInventory.all().delete()
    print("已清空旧数据")

    df = pd.read_excel(FILE_PATH, sheet_name='A类物料库存')
    df = df.dropna(subset=['物料编码'])
    print(f"读取到 {len(df)} 行数据")

    records = []
    for _, row in df.iterrows():
        records.append(WarehouseInventory(
            material_category=str(row.get('物料分类', '')).strip() if pd.notna(row.get('物料分类')) else None,
            material_code=str(row.get('物料编码', '')).strip() if pd.notna(row.get('物料编码')) else None,
            material_name=str(row.get('物料名称', '')).strip() if pd.notna(row.get('物料名称')) else None,
            material_short=str(row.get('物料简称', '')).strip() if pd.notna(row.get('物料简称')) else None,
            spec_model=str(row.get('规格型号', '')).strip() if pd.notna(row.get('规格型号')) else None,
            unit=str(row.get('基本计量单位', '')).strip() if pd.notna(row.get('基本计量单位')) else None,
            quantity=float(row.get('库存数量', 0)) if pd.notna(row.get('库存数量')) else 0,
            warehouse=str(row.get('仓库', '')).strip() if pd.notna(row.get('仓库')) else None,
            inventory_org=str(row.get('库存组织', '')).strip() if pd.notna(row.get('库存组织')) else None,
            project=str(row.get('项目', '')).strip() if pd.notna(row.get('项目')) else None,
        ))

    # 批量插入
    await WarehouseInventory.bulk_create(records, batch_size=100)
    print(f"成功导入 {len(records)} 条记录")

    # 验证
    total = await WarehouseInventory.all().count()
    zero_qty = await WarehouseInventory.filter(quantity=0).count()
    print(f"数据库总数: {total}")
    print(f"零库存数量: {zero_qty}")
    print(f"有库存数量: {total - zero_qty}")

    await Tortoise.close_connections()


if __name__ == '__main__':
    asyncio.run(import_data())
