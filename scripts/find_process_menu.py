"""查找工艺管理/工艺变更菜单"""
import pymysql

conn = pymysql.connect(
    host='localhost', port=3306, user='root',
    password='zjj520111314', database='fastapi_admin', charset='utf8mb4'
)
cur = conn.cursor()

# 查看所有以 sys_menu 开头的表
cur.execute("SHOW TABLES LIKE 'sys_menu%'")
print("=== sys_menu 相关表 ===")
for r in cur.fetchall():
    print(r[0])

# 找菜单表
cur.execute("SHOW TABLES LIKE '%menu%'")
print("\n=== 所有 menu 表 ===")
for r in cur.fetchall():
    print(r[0])

# 取菜单表名
cur.execute("SHOW TABLES LIKE '%menu%'")
tables = [r[0] for r in cur.fetchall()]
menu_table = None
for t in tables:
    if 'menu' in t.lower():
        menu_table = t
        break
print(f"\n使用菜单表: {menu_table}")

# 查看列
if menu_table:
    cur.execute(f"SHOW COLUMNS FROM {menu_table}")
    print("\n=== 列结构 ===")
    cols = [r[0] for r in cur.fetchall()]
    print(", ".join(cols))

    # 查所有含"工艺"或"变更"的菜单
    cur.execute(
        f"SELECT * FROM {menu_table} WHERE menu_name LIKE '%工艺%' OR menu_name LIKE '%变更%' ORDER BY parent_id, sort"
    )
    print("\n=== 工艺/变更 相关菜单 ===")
    rows = cur.fetchall()
    col_idx = {c: i for i, c in enumerate(cols)}
    key_cols = ['menu_id', 'parent_id', 'menu_name', 'path', 'component', 'menu_type', 'visible', 'sort']
    print(" | ".join(key_cols))
    for r in rows:
        print(" | ".join(str(r[col_idx.get(c)]) if col_idx.get(c) is not None else '' for c in key_cols))

conn.close()
