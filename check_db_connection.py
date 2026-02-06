from tortoise import Tortoise
import asyncio

async def check_db():
    # 检查配置中的默认连接
    from app.settings.config import settings
    print("配置中的默认连接:", settings.TORTOISE_ORM['apps']['models']['default_connection'])
    
    # 初始化数据库连接
    await Tortoise.init(config=settings.TORTOISE_ORM)
    
    # 获取实际连接
    connections = list(Tortoise._connections.keys())
    print("可用连接别名:", connections)
    if connections:
        conn = Tortoise.get_connection(connections[0])
        print("实际使用的连接:", type(conn).__name__)
        print("连接详情:", conn)
    
    # 检查project表是否存在
    try:
        from app.models.project import Project
        count = await Project.all().count()
        print(f"Project表数据条数: {count}")
        
        # 显示前几条记录
        projects = await Project.all().limit(3)
        for proj in projects:
            print(f"- {proj.project_name} ({proj.customer_name})")
            
    except Exception as e:
        print("查询Project表出错:", e)
        # 尝试直接查询数据库
        try:
            import sqlite3
            conn = sqlite3.connect('database.db')
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM project')
            count = cursor.fetchone()[0]
            print(f"SQLite中Project表数据条数: {count}")
            cursor.execute('SELECT project_name, customer_name FROM project LIMIT 3')
            rows = cursor.fetchall()
            for row in rows:
                print(f"- {row[0]} ({row[1]})")
            conn.close()
        except Exception as e2:
            print("SQLite查询也出错:", e2)
    
    await Tortoise.close_connections()

if __name__ == "__main__":
    asyncio.run(check_db())