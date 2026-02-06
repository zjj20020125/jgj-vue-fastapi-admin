import sqlite3

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

print("=== 数据库表结构 ===")
cursor.execute("PRAGMA table_info(project)")
print("Project表字段:")
for row in cursor.fetchall():
    print(row)

print("\n=== 项目数据 ===")
cursor.execute("SELECT id, project_name, customer_name, exception_type, created_at FROM project")
for row in cursor.fetchall():
    print(f"ID: {row[0]}, 项目名称: {row[1]}, 客户: {row[2]}, 状态: {row[3]}, 创建时间: {row[4]}")

conn.close()