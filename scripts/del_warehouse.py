import pymysql

conn = pymysql.connect(
    host='localhost', port=3306, user='root', password='zjj520111314', database='fastapi_admin', charset='utf8mb4')
cursor = conn.cursor()

cursor.execute("DELETE FROM menu WHERE id=219")
print(f"删除仓储预警，影响行数: {cursor.rowcount}")

conn.commit()
cursor.close()
conn.close()
print("完成!")
