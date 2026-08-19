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

# ========== 第1步：创建4个新的顶级菜单 ==========
new_menus = [
    # (name, path, icon, order, component, redirect)
    ('工艺技术', '/process-tech', 'material-symbols:precision-manufacturing', 2, 'Layout', '/process-tech'),
    ('财务管理', '/finance', 'material-symbols:account-balance', 5, 'Layout', '/finance'),
    ('市场营销', '/marketing', 'material-symbols:campaign', 6, 'Layout', '/marketing'),
    ('生产制造', '/production', 'material-symbols:factory', 7, 'Layout', '/production'),
]

new_ids = {}
for name, path, icon, order, component, redirect in new_menus:
    cursor.execute(
        "INSERT INTO menu (name, menu_type, icon, path, `order`, parent_id, is_hidden, component, keepalive, redirect) "
        "VALUES (%s, 'catalog', %s, %s, %s, 0, 0, %s, 1, %s)",
        (name, icon, path, order, component, redirect)
    )
    new_ids[name] = cursor.lastrowid
    print(f"创建顶级菜单: {name} (ID={new_ids[name]}, order={order})")

# 获取已存在的顶级菜单ID
cursor.execute("SELECT id, name FROM menu WHERE parent_id=0 AND name IN ('系统管理','质量管理','经营管理')")
existing = {row[1]: row[0] for row in cursor.fetchall()}
print(f"已存在菜单: {existing}")

tech_id = new_ids['工艺技术']
finance_id = new_ids['财务管理']
marketing_id = new_ids['市场营销']
production_id = new_ids['生产制造']
quality_id = existing.get('质量管理')
business_id = existing.get('经营管理')

# ========== 第2步：移动菜单到工艺技术 ==========
# 变更管理(184) → 工艺技术
cursor.execute("UPDATE menu SET parent_id=%s, `order`=1 WHERE id=184", (tech_id,))
print("移动: 变更管理 → 工艺技术")

# 基础数据管理(174) → 工艺技术
cursor.execute("UPDATE menu SET parent_id=%s, `order`=2 WHERE id=174", (tech_id,))
print("移动: 基础数据管理 → 工艺技术")

# 新制项目(202) → 工艺技术
cursor.execute("UPDATE menu SET parent_id=%s, `order`=3 WHERE id=202", (tech_id,))
print("移动: 新制项目 → 工艺技术")

# ========== 第3步：移动菜单到经营管理 ==========
# 荣誉管理(208) → 经营管理
cursor.execute("UPDATE menu SET parent_id=%s, `order`=10 WHERE id=208", (business_id,))
print("移动: 荣誉管理 → 经营管理")

# 办公设备(195) → 经营管理 (从设备管理下移出)
cursor.execute("UPDATE menu SET parent_id=%s, `order`=11 WHERE id=195", (business_id,))
print("移动: 办公设备 → 经营管理")

# ========== 第4步：移动菜单到生产制造 ==========
# 生产动态(186) → 生产制造
cursor.execute("UPDATE menu SET parent_id=%s, `order`=1 WHERE id=186", (production_id,))
print("移动: 生产动态 → 生产制造")

# 双流一致(180) → 生产制造
cursor.execute("UPDATE menu SET parent_id=%s, `order`=2 WHERE id=180", (production_id,))
print("移动: 双流一致 → 生产制造")

# 设备管理(194) → 生产制造 (办公设备已移走，只剩生产设备)
cursor.execute("UPDATE menu SET parent_id=%s, `order`=3 WHERE id=194", (production_id,))
print("移动: 设备管理 → 生产制造")

# ========== 第5步：移动菜单到市场营销 ==========
# 报价管理(182) → 市场营销
cursor.execute("UPDATE menu SET parent_id=%s, `order`=1 WHERE id=182", (marketing_id,))
print("移动: 报价管理 → 市场营销")

# ========== 第6步：处理NCR总览和重复项 ==========
# NCR总览(191) 顶级重复 - 隐藏 (质量管理下已有ID=153)
cursor.execute("UPDATE menu SET is_hidden=1 WHERE id=191")
print("隐藏: 顶级NCR总览(191) - 质量管理下已存在")

# 项目总览(190) 顶级重复 - 隐藏 (新制项目下已有ID=203)
cursor.execute("UPDATE menu SET is_hidden=1 WHERE id=190")
print("隐藏: 顶级项目总览(190) - 新制项目下已存在")

# ========== 第7步：调整顶级菜单排序 ==========
# 1=系统管理(137), 2=工艺技术(新), 3=质量管理(152), 4=经营管理(157),
# 5=财务管理(新), 6=市场营销(新), 7=生产制造(新)
cursor.execute("UPDATE menu SET `order`=1 WHERE id=137")  # 系统管理
cursor.execute("UPDATE menu SET `order`=3 WHERE id=152")  # 质量管理
cursor.execute("UPDATE menu SET `order`=4 WHERE id=157")  # 经营管理

conn.commit()

# ========== 验证结果 ==========
cursor.close()
cursor2 = conn.cursor(pymysql.cursors.DictCursor)
cursor2.execute("SELECT id, parent_id, name, menu_type, `order`, path, is_hidden FROM menu WHERE parent_id=0 ORDER BY `order`")
top_menus = cursor2.fetchall()
print("\n=== 重组后顶级菜单 ===")
for m in top_menus:
    hidden = ' [hidden]' if m['is_hidden'] else ''
    print(f"  ID={m['id']} name={m['name']} order={m['order']} path={m['path']}{hidden}")
    # 打印子菜单
    cursor2.execute("SELECT id, name, `order`, path, is_hidden FROM menu WHERE parent_id=%s ORDER BY `order`", (m['id'],))
    subs = cursor2.fetchall()
    for s in subs:
        hidden = ' [hidden]' if s['is_hidden'] else ''
        print(f"    ID={s['id']} name={s['name']} order={s['order']} path={s['path']}{hidden}")

cursor2.close()
conn.close()
print("\n菜单重组完成!")
