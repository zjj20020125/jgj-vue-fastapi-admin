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

cursor.execute("SELECT id, parent_id, name, menu_type, `order`, path, component, is_hidden FROM menu ORDER BY parent_id, `order`")
menus = cursor.fetchall()

children_map = {}
for m in menus:
    pid = m['parent_id']
    if pid not in children_map:
        children_map[pid] = []
    children_map[pid].append(m)

print("=== 完整菜单树 ===")
top_menus = children_map.get(0, [])
for m in top_menus:
    hidden = ' [hidden]' if m['is_hidden'] else ''
    print(f"L1: ID={m['id']} name={m['name']} type={m['menu_type']} order={m['order']} path={m['path']} component={m['component']}{hidden}")
    subs = children_map.get(m['id'], [])
    for s in subs:
        hidden = ' [hidden]' if s['is_hidden'] else ''
        print(f"  L2: ID={s['id']} name={s['name']} type={s['menu_type']} order={s['order']} path={s['path']} component={s['component']}{hidden}")
        subsubs = children_map.get(s['id'], [])
        for ss in subsubs:
            hidden = ' [hidden]' if ss['is_hidden'] else ''
            print(f"    L3: ID={ss['id']} name={ss['name']} type={ss['menu_type']} order={ss['order']} path={ss['path']} component={ss['component']}{hidden}")

cursor.close()
conn.close()
