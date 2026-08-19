import pymysql

conn = pymysql.connect(
    host='localhost', port=3306, user='root', password='zjj520111314', database='fastapi_admin', charset='utf8mb4')
cursor = conn.cursor(pymysql.cursors.DictCursor)

# 1. 重命名 工艺技术 -> 工艺管理
cursor.execute("UPDATE menu SET name='工艺管理' WHERE id=214")
print("工艺技术 -> 工艺管理")

# 2. 隐藏基础数据管理(174)
cursor.execute("UPDATE menu SET is_hidden=1 WHERE id=174")
print("隐藏: 基础数据管理")

# 3. 重命名 市场营销 -> 营销管理
cursor.execute("UPDATE menu SET name='营销管理' WHERE id=216")
print("市场营销 -> 营销管理")

# 4. 重命名 生产制造 -> 制造管理
cursor.execute("UPDATE menu SET name='制造管理' WHERE id=217")
print("生产制造 -> 制造管理")

# 5. 移动双流一致(180)到财务管理(215)下
cursor.execute("UPDATE menu SET parent_id=215, `order`=1 WHERE id=180")
print("双流一致 -> 财务管理")

# 6. 隐藏经营管理下的OA数据看板(158)和流程查询(159)
cursor.execute("UPDATE menu SET is_hidden=1 WHERE id=158")
print("隐藏: OA数据看板")
cursor.execute("UPDATE menu SET is_hidden=1 WHERE id=159")
print("隐藏: 流程查询")

# 7. 隐藏错误页 - 查找名称含"错误"或404的菜单
cursor.execute("SELECT id, name, parent_id FROM menu WHERE name LIKE '%错误%' OR name LIKE '%404%' OR name LIKE '%not%' OR name LIKE '%NotFound%'")
error_menus = cursor.fetchall()
for m in error_menus:
    print(f"找到错误页: ID={m['id']} name={m['name']} parent_id={m['parent_id']}")
    cursor.execute("UPDATE menu SET is_hidden=1 WHERE id=%s", (m['id'],))

# 如果没在数据库找到，检查前端路由
if not error_menus:
    print("数据库中未找到错误页菜单，可能是前端静态路由")

conn.commit()

# 验证结果
cursor.execute("""
    SELECT m1.id, m1.name, m1.is_hidden, m1.`order`,
           m2.name as parent_name
    FROM menu m1 LEFT JOIN menu m2 ON m1.parent_id = m2.id
    WHERE m1.parent_id IN (0, 214, 215, 216, 217, 157)
    ORDER BY m1.parent_id, m1.`order`
""")
print("\n=== 验证结果 ===")
for r in cursor.fetchall():
    hidden = ' [hidden]' if r['is_hidden'] else ''
    parent = r['parent_name'] or '顶级'
    print(f"  {parent} > ID={r['id']} name={r['name']} order={r['order']}{hidden}")

cursor.close()
conn.close()
print("\n完成!")
