import pymysql

conn = pymysql.connect(
    host='localhost', port=3306, user='root', password='zjj520111314', database='fastapi_admin', charset='utf8mb4')
cursor = conn.cursor()

# 删除所有重复的仓储预警(保留ID=211的A类物料仓储预警)
cursor.execute("DELETE FROM menu WHERE id != 211 AND name = '仓储预警'")
print(f"删除重复菜单，影响行数: {cursor.rowcount}")

conn.commit()
cursor.close()
conn.close()
print("完成!")
