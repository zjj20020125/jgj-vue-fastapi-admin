import pymysql

conn = pymysql.connect(
    host='localhost',
    port=3306,
    user='root',
    password='zjj520111314',
    database='fastapi_admin',
    charset='utf8mb4'
)
cursor = conn.cursor(pymysql.cursors.DictCursor)

# 获取所有菜单
cursor.execute("SELECT id, parent_id, name, menu_type, `order`, path, component, is_hidden FROM menu ORDER BY parent_id, `order`")
menus = cursor.fetchall()

# 构建树形结构
menu_map = {m['id']: m for m in menus}
children_map = {}
for m in menus:
    pid = m['parent_id']
    if pid not in children_map:
        children_map[pid] = []
    children_map[pid].append(m)

# 打印顶级菜单
print("=== 顶级菜单 ===")
top_menus = children_map.get(0, [])
for m in top_menus:
    hidden = ' [hidden]' if m['is_hidden'] else ''
    print(f"  ID={m['id']} name={m['name']} type={m['menu_type']} order={m['order']} path={m['path']}{hidden}")
    # 打印二级菜单
    subs = children_map.get(m['id'], [])
    for s in subs:
        hidden = ' [hidden]' if s['is_hidden'] else ''
        print(f"    ID={s['id']} name={s['name']} type={s['menu_type']} order={s['order']} path={s['path']}{hidden}")
        # 打印三级菜单
        subsubs = children_map.get(s['id'], [])
        for ss in subsubs:
            hidden = ' [hidden]' if ss['is_hidden'] else ''
            print(f"      ID={ss['id']} name={ss['name']} type={ss['menu_type']} order={ss['order']} path={ss['path']}{hidden}")

cursor.close()
conn.close()
