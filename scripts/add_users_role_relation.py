import pymysql

# 数据库配置
config = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'zjj520111314',
    'database': 'fastapi_admin',
    'charset': 'utf8mb4'
}

conn = None
try:
    conn = pymysql.connect(**config)
    cursor = conn.cursor()
    
    # 查看 users 表中现有的 role 字段数据分布
    print("=== users 表中现有的 role 字段数据分布 ===")
    cursor.execute("SELECT role, COUNT(*) as count FROM users GROUP BY role")
    role_dist = cursor.fetchall()
    for role, count in role_dist:
        print(f"  role='{role}': {count} 条记录")
    
    # 查询所有角色及其ID
    cursor.execute("SELECT id, name FROM role")
    roles = {role[1]: role[0] for role in cursor.fetchall()}
    print(f"\n=== role 表中的角色映射 ===")
    for name, id in roles.items():
        print(f"  '{name}' -> ID: {id}")
    
    # 创建 users_role 关联表（参考 user_role 的结构）
    print("\n=== 创建 users_role 关联表 ===")
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS users_role (
        users_id INT(11) NOT NULL,
        role_id BIGINT(20) NOT NULL,
        PRIMARY KEY (users_id, role_id),
        INDEX idx_users_id (users_id),
        INDEX idx_role_id (role_id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='users与role的关联表'
    """
    cursor.execute(create_table_sql)
    print("users_role 表创建成功")
    
    # 根据 users 表中的 role 字段值，建立与 role 表的关联
    print("\n=== 建立 users 和 role 的关联 ===")
    cursor.execute("SELECT id, role FROM users WHERE role IS NOT NULL")
    users_data = cursor.fetchall()
    
    inserted_count = 0
    skipped_count = 0
    for user_id, user_role in users_data:
        # 尝试匹配角色名
        if user_role in roles:
            role_id = roles[user_role]
            cursor.execute("INSERT INTO users_role (users_id, role_id) VALUES (%s, %s)", (user_id, role_id))
            inserted_count += 1
        else:
            # 如果匹配不到，默认分配"普通用户"角色
            if '普通用户' in roles:
                role_id = roles['普通用户']
                cursor.execute("INSERT INTO users_role (users_id, role_id) VALUES (%s, %s)", (user_id, role_id))
                inserted_count += 1
                print(f"  用户ID {user_id} 的角色 '{user_role}' 未匹配到，分配为 '普通用户'")
            else:
                skipped_count += 1
                print(f"  用户ID {user_id} 的角色 '{user_role}' 未匹配到，且无默认角色")
    
    conn.commit()
    print(f"\n关联建立完成！成功插入 {inserted_count} 条关联记录，跳过 {skipped_count} 条")
    
    # 验证关联结果
    print("\n=== 验证关联结果 ===")
    cursor.execute("SELECT COUNT(*) FROM users_role")
    total = cursor.fetchone()[0]
    print(f"users_role 表中共有 {total} 条关联记录")
    
except Exception as e:
    print(f"发生错误: {str(e)}")
    if conn:
        conn.rollback()
finally:
    if conn:
        conn.close()
