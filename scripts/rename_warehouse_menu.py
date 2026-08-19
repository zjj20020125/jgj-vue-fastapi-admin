import pymysql

conn = pymysql.connect(
    host='localhost', port=3306, user='root', password='zjj520111314', database='fastapi_admin', charset='utf8mb4')
cursor = conn.cursor()

cursor.execute("UPDATE menu SET name='A类物料仓储' WHERE id=211")
print(f"菜单名称更新，影响行数: {cursor.rowcount}")

# 同步更新页面标题
conn.commit()

cursor.close()
conn.close()
print("完成!")
