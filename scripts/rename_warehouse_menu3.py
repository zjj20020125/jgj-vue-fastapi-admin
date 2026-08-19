import pymysql

conn = pymysql.connect(
    host='localhost', port=3306, user='root', password='zjj520111314', database='fastapi_admin', charset='utf8mb4')
cursor = conn.cursor(pymysql.cursors.DictCursor)

# 查找所有含"仓储"或"warehouse"的菜单
cursor.execute("SELECT id, name, parent_id, path, component FROM menu WHERE name LIKE '%仓储%' OR name LIKE '%warehouse%' OR name LIKE '%A类%'")
rows = cursor.fetchall()
for r in rows:
    print(f"ID={r['id']} name={r['name']} parent_id={r['parent_id']} path={r['path']} component={r['component']}")

# 更新所有匹配的菜单
cursor.execute("UPDATE menu SET name='A类物料仓储预警' WHERE name LIKE '%仓储%' OR name LIKE '%A类物料%'")
print(f"\n更新影响行数: {cursor.rowcount}")

conn.commit()
cursor.close()
conn.close()
