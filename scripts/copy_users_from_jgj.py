import pymysql
import traceback

def copy_users_data():
    # 源数据库配置 (jgj-project)
    source_config = {
        'host': 'localhost',
        'port': 3306,
        'user': 'root',
        'password': 'zjj520111314',
        'database': 'jgj-project',
        'charset': 'utf8mb4'
    }
    
    # 目标数据库配置 (fastapi_admin)
    target_config = {
        'host': 'localhost',
        'port': 3306,
        'user': 'root',
        'password': 'zjj520111314',
        'database': 'fastapi_admin',
        'charset': 'utf8mb4'
    }
    
    source_conn = None
    target_conn = None
    
    try:
        # 连接源数据库
        source_conn = pymysql.connect(**source_config)
        source_cursor = source_conn.cursor(pymysql.cursors.DictCursor)
        
        # 连接目标数据库
        target_conn = pymysql.connect(**target_config)
        target_cursor = target_conn.cursor()
        
        # 获取源表的 CREATE TABLE 语句
        source_cursor.execute("SHOW CREATE TABLE users")
        create_table_result = source_cursor.fetchone()
        create_table_sql = create_table_result['Create Table']
        
        print(f"源表 CREATE TABLE 语句:\n{create_table_sql}")
        
        # 删除目标表（如果存在），然后创建新表
        target_cursor.execute("DROP TABLE IF EXISTS users")
        target_cursor.execute(create_table_sql)
        print("目标表 users 已创建")
        
        # 获取源表结构
        source_cursor.execute("DESCRIBE users")
        source_columns = source_cursor.fetchall()
        source_column_names = [col['Field'] for col in source_columns]
        
        print(f"源表 users 的字段: {source_column_names}")
        
        # 从源表查询所有数据
        source_cursor.execute(f"SELECT {', '.join(source_column_names)} FROM users")
        source_data = source_cursor.fetchall()
        
        print(f"从源表读取到 {len(source_data)} 条记录")
        
        if not source_data:
            print("源表没有数据")
            return
        
        # 构建插入SQL
        placeholders = ', '.join(['%s'] * len(source_column_names))
        insert_sql = f"INSERT INTO users ({', '.join(source_column_names)}) VALUES ({placeholders})"
        
        # 准备要插入的数据
        insert_data = []
        for row in source_data:
            row_data = [row[col] for col in source_column_names]
            insert_data.append(row_data)
        
        # 执行批量插入
        target_cursor.executemany(insert_sql, insert_data)
        target_conn.commit()
        
        print(f"成功插入 {len(insert_data)} 条记录到目标表")
        
    except Exception as e:
        print(f"发生错误: {str(e)}")
        traceback.print_exc()
        if target_conn:
            target_conn.rollback()
    finally:
        if source_conn:
            source_conn.close()
        if target_conn:
            target_conn.close()

if __name__ == '__main__':
    copy_users_data()
