import pymysql

conn = pymysql.connect(
    host='localhost', port=3306, user='root', password='zjj520111314', database='fastapi_admin', charset='utf8mb4')
cursor = conn.cursor(pymysql.cursors.DictCursor)

# 查找所有仓储相关菜单
print("=== 所有仓储相关菜单 ===")
cursor.execute("SELECT id, name, parent_id, path, component, is_hidden FROM menu WHERE name LIKE '%仓储%' OR name LIKE '%预警%' OR path LIKE '%warehouse%'")
for r in cursor.fetchall():
    hidden = ' [hidden]' if r['is_hidden'] else ''
    print(f"ID={r['id']} name={r['name']} parent_id={r['parent_id']} path={r['path']} component={r['component']}{hidden}")

# 查看生产动态下所有子菜单
print("\n=== 生产动态(186)子菜单 ===")
cursor.execute("SELECT id, name, path, component, is_hidden FROM menu WHERE parent_id=186 ORDER BY `order`")
for r in cursor.fetchall():
    hidden = ' [hidden]' if r['is_hidden'] else ''
    print(f"ID={r['id']} name={r['name']} path={r['path']} component={r['component']}{hidden}")

# 查看所有顶级菜单
print("\n=== 所有顶级菜单 ===")
cursor.execute("SELECT id, name, path FROM menu WHERE parent_id=0 ORDER BY `order`")
for r in cursor.fetchall():
    print(f"ID={r['id']} name={r['name']} path={r['path']}")

cursor.close()
conn.close()
