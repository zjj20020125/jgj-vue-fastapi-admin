import asyncio
import aiomysql

DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'zjj520111314',
    'db': 'fastapi_admin',
    'charset': 'utf8mb4',
}

TABLES_TO_CLEAR = [
    'production_exception_detail',
    'production_section_detail',
    'production_order_main',
    'sys_material',
    'sys_supplier',
    'sys_work_center',
]

TABLE_NAMES = {
    'production_exception_detail': '生产异常统一明细表',
    'production_section_detail': '生产异常版块详细数据表',
    'production_order_main': '生产订单主表',
    'sys_material': '物料基础信息表',
    'sys_supplier': '供应商基础信息表',
    'sys_work_center': '工作中心基础信息表',
}


async def clear_data():
    conn = None
    try:
        conn = await aiomysql.connect(**DB_CONFIG)
        cursor = await conn.cursor()
        
        print("开始清空双流一致管理相关数据表...")
        print("-" * 50)
        
        for table in TABLES_TO_CLEAR:
            try:
                await cursor.execute(f"SELECT COUNT(*) as cnt FROM {table}")
                result = await cursor.fetchone()
                original_count = result[0] if result else 0
                
                await cursor.execute(f"DELETE FROM {table}")
                
                await cursor.execute(f"SELECT COUNT(*) as cnt FROM {table}")
                result = await cursor.fetchone()
                new_count = result[0] if result else 0
                
                await cursor.execute(f"ALTER TABLE {table} AUTO_INCREMENT = 1")
                
                print(f"✓ {TABLE_NAMES[table]:<16} [{table}]")
                print(f"  删除记录: {original_count} 条")
                print(f"  当前记录: {new_count} 条")
                print()
                
            except Exception as e:
                print(f"✗ 清空 {TABLE_NAMES[table]} [{table}] 失败: {str(e)}")
        
        print("-" * 50)
        print("数据清空完成！")
        
    except Exception as e:
        print(f"连接数据库失败: {str(e)}")
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    asyncio.run(clear_data())