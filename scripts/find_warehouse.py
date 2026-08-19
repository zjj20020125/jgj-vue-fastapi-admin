import pymysql

conn = pymysql.connect(
    host='localhost', port=3306, user='root', password='zjj520111314', database='fastapi_admin', charset='utf8mb4')
cursor = conn.cursor(pymysql.cursors.DictCursor)

cursor.execute("SELECT id, name, parent_id FROM menu WHERE name LIKE '%仓储%' OR name LIKE '%预警%'")
for r in cursor.fetchall():
    print(f"ID={r['id']} name={r['name']} parent_id={r['parent_id']}")

cursor.close()
conn.close()
