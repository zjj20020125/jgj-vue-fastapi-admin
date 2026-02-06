import asyncio
import sqlite3
from tortoise import Tortoise
from app.settings.config import settings

async def check_database_config():
    print("=== 数据库配置检查 ===\n")
    
    # 1. 检查配置文件
    print("1. 配置文件检查:")
    print(f"   默认连接: {settings.TORTOISE_ORM['apps']['models']['default_connection']}")
    print(f"   可用连接: {list(settings.TORTOISE_ORM['connections'].keys())}")
    
    mysql_config = settings.TORTOISE_ORM['connections'].get('mysql', {})
    if mysql_config:
        creds = mysql_config.get('credentials', {})
        print(f"   MySQL配置:")
        print(f"     主机: {creds.get('host', 'N/A')}:{creds.get('port', 'N/A')}")
        print(f"     用户: {creds.get('user', 'N/A')}")
        print(f"     数据库: {creds.get('database', 'N/A')}")
        print(f"     密码: {'*' * len(creds.get('password', '')) if creds.get('password') else 'N/A'}")
    
    # 2. 测试MySQL连接
    print("\n2. MySQL连接测试:")
    try:
        import aiomysql
        mysql_creds = settings.TORTOISE_ORM['connections']['mysql']['credentials']
        conn = await aiomysql.connect(
            host=mysql_creds['host'],
            port=mysql_creds['port'],
            user=mysql_creds['user'],
            password=mysql_creds['password'],
            db=mysql_creds['database']
        )
        print("   ✅ MySQL连接成功")
        
        # 检查表结构
        cursor = await conn.cursor()
        await cursor.execute("SHOW TABLES LIKE 'project%'")
        tables = await cursor.fetchall()
        print(f"   项目相关表: {[table[0] for table in tables]}")
        
        if tables:
            await cursor.execute("SELECT COUNT(*) FROM project")
            count = await cursor.fetchone()
            print(f"   Project表数据条数: {count[0] if count else 0}")
        
        conn.close()
    except Exception as e:
        print(f"   ❌ MySQL连接失败: {str(e)}")
    
    # 3. 测试SQLite连接
    print("\n3. SQLite连接测试:")
    try:
        # 直接测试SQLite文件
        sqlite_conn = sqlite3.connect('database.db')
        cursor = sqlite_conn.cursor()
        
        # 检查表结构
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%project%'")
        tables = cursor.fetchall()
        print(f"   项目相关表: {[table[0] for table in tables]}")
        
        if tables:
            cursor.execute("SELECT COUNT(*) FROM project")
            count = cursor.fetchone()[0]
            print(f"   Project表数据条数: {count}")
            
            # 显示样本数据
            cursor.execute("SELECT project_name, customer_name, exception_type FROM project LIMIT 3")
            samples = cursor.fetchall()
            print("   样本数据:")
            for sample in samples:
                print(f"     - {sample[0]} ({sample[1]}) - 状态: {sample[2]}")
        
        sqlite_conn.close()
        print("   ✅ SQLite连接成功")
    except Exception as e:
        print(f"   ❌ SQLite连接失败: {str(e)}")
    
    # 4. Tortoise ORM初始化测试
    print("\n4. Tortoise ORM初始化测试:")
    try:
        await Tortoise.init(config=settings.TORTOISE_ORM)
        print("   ✅ Tortoise ORM初始化成功")
        
        # 检查模型
        from app.models.project import Project
        count = await Project.all().count()
        print(f"   Project模型数据条数: {count}")
        
        await Tortoise.close_connections()
    except Exception as e:
        print(f"   ❌ Tortoise ORM初始化失败: {str(e)}")
    
    print("\n=== 检查完成 ===")

if __name__ == "__main__":
    asyncio.run(check_database_config())