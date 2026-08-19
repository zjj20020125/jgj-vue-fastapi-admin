import pymysql

conn = pymysql.connect(
    host='localhost', port=3306, user='root', password='zjj520111314', database='fastapi_admin', charset='utf8mb4')
cursor = conn.cursor(pymysql.cursors.DictCursor)

# 设备管理ID=194，新增AGV管理子菜单
cursor.execute("SELECT id FROM menu WHERE name='AGV管理' AND parent_id=194")
exists = cursor.fetchone()
if exists:
    print(f"AGV管理菜单已存在 ID={exists['id']}")
else:
    cursor.execute("""
        INSERT INTO menu (menu_type, name, path, `order`, parent_id, icon, is_hidden, component, keepalive, redirect)
        VALUES ('M', 'AGV管理', 'agv', 2, 194, 'material-symbols:precision-manufacturing', 0, '/equipment_management/agv', 0, NULL)
    """)
    new_id = cursor.lastrowid
    print(f"创建AGV管理菜单 ID={new_id}")
    
    # 给管理员和普通用户添加权限
    cursor.execute("SELECT id FROM role WHERE name IN ('管理员', '普通用户')")
    for r in cursor.fetchall():
        cursor.execute("INSERT IGNORE INTO role_menu (role_id, menu_id) VALUES (%s, %s)", (r['id'], new_id))
    print("已分配角色权限")

conn.commit()

# 验证
cursor.execute("SELECT id, name, path, component FROM menu WHERE parent_id=194 ORDER BY `order`")
print("\n=== 设备管理子菜单 ===")
for r in cursor.fetchall():
    print(f"ID={r['id']} name={r['name']} path={r['path']} component={r['component']}")

cursor.close()
conn.close()
