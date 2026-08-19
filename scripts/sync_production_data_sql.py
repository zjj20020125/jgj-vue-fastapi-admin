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

print("=== 清空 production_section_detail 表 ===")
cursor.execute('TRUNCATE TABLE production_section_detail')
conn.commit()
print("✅ 已清空")

EXCEPTION_TYPE_MAP = {
    '齐套化领料异常': '齐套化领料异常',
    '已开工超7天未完全领料': '已开工超7天未完全领料',
    '华晟超生产周期未回异常': '华晟超生产周期未回异常',
    '生产订单关闭及时性': '生产订单关闭及时性',
    '超1个月委外未回': '超1个月委外未回',
    '采购收货单超2天未入库': '采购收货单超2天未入库',
    '入库单审核及时性': '入库单审核及时性',
    '生产缺料清单': '生产缺料清单',
    '前工序已完工后工序未及时开工': '前工序已完工后工序未及时开工',
    '后工序已完工前工序还未完工': '后工序已完工前工序还未完工'
}

total_inserted = 0

for exception_type, section_type in EXCEPTION_TYPE_MAP.items():
    print(f"\n处理: {exception_type}")
    
    cursor.execute("""
        SELECT 
            order_no, project_no, project_name, 
            material_code, material_name,
            work_center_name, supplier_name,
            exception_desc, exception_qty, exception_days
        FROM production_exception_detail 
        WHERE exception_type = %s
    """, (exception_type,))
    
    rows = cursor.fetchall()
    print(f"  查询到: {len(rows)} 条")
    
    if len(rows) == 0:
        continue
    
    insert_sql = """
        INSERT INTO production_section_detail (section_type, order_no, data)
        VALUES (%s, %s, JSON_OBJECT(
            '单据编号', %s, '项目号', %s, '项目名称', %s,
            '物料编码', %s, '物料名称', %s,
            '工作中心名称', %s, '供应商名称', %s,
            '异常描述', %s, '异常数量', %s, '异常天数', %s
        ))
    """
    
    values = []
    for row in rows:
        values.append((
            section_type,
            row[0],  # order_no
            row[0],  # 单据编号
            row[1],  # 项目号
            row[2],  # 项目名称
            row[3],  # 物料编码
            row[4],  # 物料名称
            row[5],  # 工作中心名称
            row[6],  # 供应商名称
            row[7],  # 异常描述
            str(row[8]) if row[8] else '',  # 异常数量
            str(row[9]) if row[9] else ''   # 异常天数
        ))
    
    cursor.executemany(insert_sql, values)
    conn.commit()
    print(f"  ✅ 插入成功")
    total_inserted += len(rows)

print(f"\n=== 同步完成 ===")
print(f"总共插入: {total_inserted} 条")

print("\n=== 数据统计 ===")
cursor.execute('SELECT section_type, COUNT(*) as cnt FROM production_section_detail GROUP BY section_type')
result = cursor.fetchall()
for row in result:
    print(f"  {row[0]}: {row[1]} 条")

conn.close()