import asyncio
import aiomysql
from app.settings.config import settings

async def verify_migration():
    print("=== 验证数据迁移结果 ===\n")
    
    try:
        # 连接MySQL
        mysql_creds = settings.TORTOISE_ORM['connections']['mysql']['credentials']
        conn = await aiomysql.connect(
            host=mysql_creds['host'],
            port=mysql_creds['port'],
            user=mysql_creds['user'],
            password=mysql_creds['password'],
            db=mysql_creds['database']
        )
        cursor = await conn.cursor()
        
        # 验证projects表数据
        await cursor.execute("""
            SELECT project_id, project_serial_number, project_name, project_manager, project_status 
            FROM projects
        """)
        results = await cursor.fetchall()
        
        print("MySQL projects表数据验证:")
        print(f"总共 {len(results)} 条记录")
        for result in results:
            print(f"  ID:{result[0]}, 编号:{result[1]}, 名称:{result[2]}, 负责人:{result[3]}, 状态:{result[4]}")
        
        # 验证其他项目表状态
        print("\n其他项目表状态:")
        for table in ['project', 'project_main', 'project_tasks']:
            await cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = await cursor.fetchone()
            print(f"  {table}表: {count[0]} 条记录")
        
        conn.close()
        print("\n✅ 验证完成！")
        
    except Exception as e:
        print(f"❌ 验证过程中出现错误: {str(e)}")

if __name__ == "__main__":
    asyncio.run(verify_migration())