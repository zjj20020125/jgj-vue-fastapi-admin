import asyncio
import sqlite3
import aiomysql
from app.settings.config import settings
from datetime import datetime

async def migrate_data_to_mysql_projects():
    print("=== 开始数据迁移 ===\n")
    
    try:
        # 1. 连接两个数据库
        print("1. 建立数据库连接...")
        
        # MySQL连接
        mysql_creds = settings.TORTOISE_ORM['connections']['mysql']['credentials']
        mysql_conn = await aiomysql.connect(
            host=mysql_creds['host'],
            port=mysql_creds['port'],
            user=mysql_creds['user'],
            password=mysql_creds['password'],
            db=mysql_creds['database']
        )
        mysql_cursor = await mysql_conn.cursor()
        
        # SQLite连接
        sqlite_conn = sqlite3.connect('database.db')
        sqlite_cursor = sqlite_conn.cursor()
        
        print("✅ 数据库连接建立成功\n")
        
        # 2. 检查目标表结构
        print("2. 检查MySQL projects表结构...")
        await mysql_cursor.execute("DESCRIBE projects")
        mysql_columns = await mysql_cursor.fetchall()
        print("MySQL projects表字段:")
        for col in mysql_columns:
            print(f"  {col[0]} {col[1]}")
        
        # 3. 从SQLite读取数据
        print("\n3. 从SQLite读取项目数据...")
        sqlite_cursor.execute("""
            SELECT 
                project_name,
                product_name,
                customer_name,
                project_leader,
                exception_type,
                planned_start_date,
                planned_end_date,
                order_status
            FROM project
        """)
        
        sqlite_data = sqlite_cursor.fetchall()
        print(f"✅ 从SQLite读取到 {len(sqlite_data)} 条项目数据")
        
        # 4. 转换数据格式以适应MySQL projects表
        print("\n4. 转换数据格式...")
        converted_data = []
        
        for row in sqlite_data:
            # 根据MySQL projects表结构转换数据
            project_data = {
                'project_serial_number': f"PROJ-{datetime.now().strftime('%Y%m%d')}-{len(converted_data)+1:03d}",
                'project_name': row[0],  # project_name
                'project_manager': row[3] if row[3] else '未指定',  # project_leader
                'planned_start_date': row[5].split()[0] if row[5] else None,  # 日期格式转换
                'planned_end_date': row[6].split()[0] if row[6] else None,
                'actual_end_date': None,
                'project_status': row[4] if row[4] else '进行中'  # exception_type
            }
            converted_data.append(project_data)
            
            print(f"  转换: {row[0]} -> {project_data['project_name']}")
        
        # 5. 清空目标表并插入数据
        print(f"\n5. 迁移数据到MySQL projects表...")
        
        # 先清空现有数据（谨慎操作）
        await mysql_cursor.execute("DELETE FROM projects")
        print("✅ 已清空MySQL projects表")
        
        # 批量插入数据
        insert_sql = """
            INSERT INTO projects (
                project_serial_number,
                project_name,
                project_manager,
                planned_start_date,
                planned_end_date,
                actual_end_date,
                project_status,
                created_at,
                updated_at
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
        """
        
        for data in converted_data:
            await mysql_cursor.execute(insert_sql, (
                data['project_serial_number'],
                data['project_name'],
                data['project_manager'],
                data['planned_start_date'],
                data['planned_end_date'],
                data['actual_end_date'],
                data['project_status']
            ))
        
        await mysql_conn.commit()
        print(f"✅ 成功迁移 {len(converted_data)} 条数据到MySQL projects表")
        
        # 6. 验证迁移结果
        print("\n6. 验证迁移结果...")
        await mysql_cursor.execute("SELECT COUNT(*) FROM projects")
        count = await mysql_cursor.fetchone()
        print(f"MySQL projects表现在有 {count[0]} 条数据")
        
        await mysql_cursor.execute("""
            SELECT project_serial_number, project_name, project_manager, project_status 
            FROM projects LIMIT 3
        """)
        samples = await mysql_cursor.fetchall()
        print("迁移后的样本数据:")
        for sample in samples:
            print(f"  - {sample[0]}: {sample[1]} (负责人: {sample[2]}, 状态: {sample[3]})")
        
        # 7. 关闭连接
        sqlite_conn.close()
        mysql_conn.close()
        print("\n✅ 数据迁移完成！")
        
    except Exception as e:
        print(f"❌ 数据迁移过程中出现错误: {str(e)}")
        raise

if __name__ == "__main__":
    asyncio.run(migrate_data_to_mysql_projects())