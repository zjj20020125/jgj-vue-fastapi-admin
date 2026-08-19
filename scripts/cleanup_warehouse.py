import pymysql

conn = pymysql.connect(
    host='localhost', port=3306, user='root', password='zjj520111314', database='fastapi_admin', charset='utf8mb4')
cursor = conn.cursor()

# 删除所有名为"仓储预警"的菜单（保留A类物料仓储预警）
cursor.execute("DELETE FROM menu WHERE name='仓储预警'")
print(f"删除仓储预警菜单，影响行数: {cursor.rowcount}")

# 删除role_menu关联（如果存在）
cursor.execute("DELETE FROM role_menu WHERE menu_id NOT IN (SELECT id FROM menu)")
print(f"清理孤儿关联，影响行数: {cursor.rowcount}")

conn.commit()

# 验证
cursor.execute("SELECT id, name FROM menu WHERE name LIKE '%仓储%'")
print("\n=== 剩余仓储相关菜单 ===")
for r in cursor.fetchall():
    print(r)

cursor.close()
conn.close()
