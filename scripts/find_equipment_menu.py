import pymysql

conn = pymysql.connect(
    host='localhost', port=3306, user='root', password='zjj520111314', database='fastapi_admin', charset='utf8mb4')
cursor = conn.cursor(pymysql.cursors.DictCursor)

# 查找设备管理菜单
cursor.execute("SELECT id, name, parent_id, path FROM menu WHERE name LIKE '%设备%'")
for r in cursor.fetchall():
    print(f"ID={r['id']} name={r['name']} parent_id={r['parent_id']} path={r['path']}")

print("\n=== 设备管理子菜单 ===")
cursor.execute("SELECT id, name, parent_id, path, component FROM menu WHERE name='设备管理'")
for r in cursor.fetchall():
    print(f"父菜单: ID={r['id']} name={r['name']} parent_id={r['parent_id']} path={r['path']}")
    cursor.execute("SELECT id, name, path, component FROM menu WHERE parent_id=%s ORDER BY `order`", (r['id'],))
    for c in cursor.fetchall():
        print(f"  子菜单: ID={c['id']} name={c['name']} path={c['path']} component={c['component']}")

cursor.close()
conn.close()
