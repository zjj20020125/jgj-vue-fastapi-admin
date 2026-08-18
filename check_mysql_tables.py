import pymysql

conn = pymysql.connect(
    host='localhost',
    port=3306,
    user='root',
    password='zjj520111314',
    database='fastapi_admin',
    charset='utf8mb4'
)

cursor = conn.cursor()

cursor.execute("SHOW TABLES LIKE '%production%'")
tables = cursor.fetchall()
print("生产相关的表:")
for table in tables:
    print(f"  - {table[0]}")

cursor.execute("SHOW TABLES LIKE '%sys_work%'")
tables = cursor.fetchall()
print("\n工作中心相关的表:")
for table in tables:
    print(f"  - {table[0]}")

cursor.execute("SHOW TABLES LIKE '%sys_supplier%'")
tables = cursor.fetchall()
print("\n供应商相关的表:")
for table in tables:
    print(f"  - {table[0]}")

cursor.execute("SHOW TABLES LIKE '%sys_material%'")
tables = cursor.fetchall()
print("\n物料相关的表:")
for table in tables:
    print(f"  - {table[0]}")

print("\n=== production_exception_detail 数据条数 ===")
try:
    cursor.execute("SELECT COUNT(*) FROM production_exception_detail")
    count = cursor.fetchone()
    print(f"  总条数: {count[0]}")
    
    cursor.execute("SELECT * FROM production_exception_detail LIMIT 3")
    rows = cursor.fetchall()
    print("\n  前3条数据:")
    for row in rows:
        print(f"    {row}")
except Exception as e:
    print(f"  错误: {e}")

conn.close()
