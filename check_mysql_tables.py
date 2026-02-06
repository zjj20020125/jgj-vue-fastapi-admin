import asyncio
import aiomysql
from app.settings.config import settings

async def check_mysql_projects_table():
    print("=== MySQL Projects表详细检查 ===\n")
    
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
        
        # 检查所有项目相关表
        project_tables = ['project', 'project_main', 'project_tasks', 'projects']
        
        for table_name in project_tables:
            print(f"--- {table_name} 表 ---")
            try:
                # 检查表是否存在
                await cursor.execute(f"SHOW TABLES LIKE '{table_name}'")
                exists = await cursor.fetchone()
                
                if exists:
                    print(f"✅ 表存在")
                    
                    # 查看表结构
                    await cursor.execute(f"DESCRIBE {table_name}")
                    columns = await cursor.fetchall()
                    print("字段结构:")
                    for col in columns:
                        print(f"  {col[0]} {col[1]} {'NULL' if col[2] == 'YES' else 'NOT NULL'} {col[5] if col[5] else ''}")
                    
                    # 查看数据条数
                    await cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                    count = await cursor.fetchone()
                    print(f"数据条数: {count[0]}")
                    
                    # 查看样本数据（如果有数据）
                    if count[0] > 0:
                        await cursor.execute(f"SELECT * FROM {table_name} LIMIT 2")
                        samples = await cursor.fetchall()
                        print("样本数据:")
                        column_names = [col[0] for col in columns]
                        for i, sample in enumerate(samples):
                            print(f"  记录{i+1}:")
                            for j, value in enumerate(sample):
                                if j < len(column_names):
                                    print(f"    {column_names[j]}: {value}")
                else:
                    print("❌ 表不存在")
                    
            except Exception as e:
                print(f"检查表 {table_name} 时出错: {str(e)}")
            
            print()
        
        conn.close()
        
    except Exception as e:
        print(f"MySQL连接失败: {str(e)}")

if __name__ == "__main__":
    asyncio.run(check_mysql_projects_table())