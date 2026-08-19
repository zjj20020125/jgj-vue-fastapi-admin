import pandas as pd
import pymysql
from pymysql import MySQLError
from datetime import datetime
import re
import os
import sys

# ===================== 1. 配置项（请修改为你的实际信息）=====================
# 数据库连接配置
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'zjj520111314',
    'database': 'fastapi_admin',
    'charset': 'utf8mb4'
}

# 默认Excel文件路径（可通过命令行参数覆盖）
EXCEL_FILE_PATH = "D:\\desktop\\车间双流一致的计划.xls"

# 异常类型映射（Sheet名称对应异常项点）
EXCEPTION_TYPE_MAP = {
    '表1、齐套化领料': '齐套化领料异常',
    '表2、已开工超7天未完全领料': '已开工超7天未完全领料',
    '表3、华晟超生产周期未回异常明细': '华晟超生产周期未回异常',
    '表4、生产订单关闭及时性': '生产订单关闭及时性',
    '表5、超1个月委外未回': '超1个月委外未回',
    '表6、采购收货单超2天未入库': '采购收货单超2天未入库',
    '表7、入库单审核及时性': '入库单审核及时性',
    '表8、生产缺料清单': '生产缺料清单',
    '表9、前工序完工后工序未开工': '前工序已完工后工序未及时开工',
    '表10、后工序完工前工序未完工': '后工序已完工前工序还未完工'
}
# =============================================================================

# ===================== 2. 工具函数 =====================
def db_connect():
    """创建数据库连接"""
    try:
        conn = pymysql.connect(**DB_CONFIG)
        print("✅ 数据库连接成功")
        return conn
    except MySQLError as e:
        print(f"❌ 数据库连接失败: {e}")
        return None

def close_conn(conn, cursor=None):
    """关闭数据库连接"""
    if cursor:
        cursor.close()
    if conn:
        conn.close()
    print("✅ 数据库连接已关闭")

def standardize_date(date_str):
    """标准化日期格式为YYYY-MM-DD"""
    if pd.isna(date_str) or str(date_str).strip() == '':
        return None
    date_str = str(date_str).strip()
    try:
        return pd.to_datetime(date_str).strftime('%Y-%m-%d')
    except:
        return None

def safe_int(value):
    """安全转换为整数"""
    if pd.isna(value) or value is None or str(value).strip() == '':
        return None
    try:
        return int(value)
    except:
        return None

def safe_str(value):
    """安全转换为字符串"""
    if pd.isna(value) or value is None:
        return ''
    return str(value).strip()

# ===================== 3. 基础维度表导入 =====================
def import_base_dimensions(conn, cursor):
    """导入基础维度表：工作中心、供应商、物料"""
    print("\n📊 开始导入基础维度表...")
    
    if not os.path.exists(EXCEL_FILE_PATH):
        print(f"❌ Excel文件不存在: {EXCEL_FILE_PATH}")
        return
    
    excel_file = pd.ExcelFile(EXCEL_FILE_PATH)
    available_sheets = excel_file.sheet_names
    print(f"📋 Excel文件包含Sheet: {available_sheets}")
    
    # 1. 导入工作中心
    work_center_list = []
    for sheet_name in EXCEPTION_TYPE_MAP.keys():
        if sheet_name not in available_sheets:
            continue
        df = pd.read_excel(EXCEL_FILE_PATH, sheet_name=sheet_name)
        df = df.dropna(how='all')
        if '工作中心名称' in df.columns:
            for name in df['工作中心名称'].dropna().unique():
                name = safe_str(name)
                if name:
                    work_center_list.append((name, name))
        if '工作中心编码' in df.columns and '工作中心名称' in df.columns:
            for _, row in df.dropna(subset=['工作中心编码', '工作中心名称']).iterrows():
                code = safe_str(row['工作中心编码'])
                name = safe_str(row['工作中心名称'])
                if code and name:
                    work_center_list.append((code, name))
    work_center_df = pd.DataFrame(work_center_list, columns=['code', 'name']).drop_duplicates(subset=['code'])
    work_center_list = work_center_df.values.tolist()
    if work_center_list:
        insert_sql = """
            INSERT INTO sys_work_center (work_center_code, work_center_name)
            VALUES (%s, %s)
            ON DUPLICATE KEY UPDATE work_center_name = VALUES(work_center_name)
        """
        try:
            cursor.executemany(insert_sql, work_center_list)
            conn.commit()
            print(f"✅ 工作中心表导入完成: {cursor.rowcount} 条")
        except MySQLError as e:
            print(f"❌ 工作中心表导入失败: {e}")
            conn.rollback()
    
    # 2. 导入物料
    material_list = []
    for sheet_name in EXCEPTION_TYPE_MAP.keys():
        if sheet_name not in available_sheets:
            continue
        df = pd.read_excel(EXCEL_FILE_PATH, sheet_name=sheet_name)
        df = df.dropna(how='all')
        if '物料编码' in df.columns and '物料名称' in df.columns:
            for _, row in df.dropna(subset=['物料编码', '物料名称']).iterrows():
                code = safe_str(row['物料编码'])
                name = safe_str(row['物料名称'])
                spec = safe_str(row.get('规格型号', ''))
                unit = safe_str(row.get('单位', ''))
                if code and name:
                    material_list.append((code, name, spec, unit))
    material_df = pd.DataFrame(material_list, columns=['code', 'name', 'spec', 'unit']).drop_duplicates(subset=['code'])
    material_list = material_df.values.tolist()
    if material_list:
        insert_sql = """
            INSERT INTO sys_material (material_code, material_name, spec, unit)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE material_name = VALUES(material_name), spec = VALUES(spec), unit = VALUES(unit)
        """
        try:
            cursor.executemany(insert_sql, material_list)
            conn.commit()
            print(f"✅ 物料表导入完成: {cursor.rowcount} 条")
        except MySQLError as e:
            print(f"❌ 物料表导入失败: {e}")
            conn.rollback()
    
    # 3. 导入供应商
    supplier_list = []
    for sheet_name in EXCEPTION_TYPE_MAP.keys():
        if sheet_name not in available_sheets:
            continue
        df = pd.read_excel(EXCEL_FILE_PATH, sheet_name=sheet_name)
        df = df.dropna(how='all')
        if '供应商编码' in df.columns and '供应商名称' in df.columns:
            for _, row in df.dropna(subset=['供应商编码', '供应商名称']).iterrows():
                code = safe_str(row['供应商编码'])
                name = safe_str(row['供应商名称'])
                contact = safe_str(row.get('联系人', ''))
                if code and name:
                    supplier_list.append((code, name, contact))
        elif '供应商名称' in df.columns:
            for name in df['供应商名称'].dropna().unique():
                name = safe_str(name)
                if name:
                    supplier_list.append((name, name, ''))
    supplier_df = pd.DataFrame(supplier_list, columns=['code', 'name', 'contact']).drop_duplicates(subset=['code'])
    supplier_list = supplier_df.values.tolist()
    if supplier_list:
        insert_sql = """
            INSERT INTO sys_supplier (supplier_code, supplier_name, contact_person)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE supplier_name = VALUES(supplier_name), contact_person = VALUES(contact_person)
        """
        try:
            cursor.executemany(insert_sql, supplier_list)
            conn.commit()
            print(f"✅ 供应商表导入完成: {cursor.rowcount} 条")
        except MySQLError as e:
            print(f"❌ 供应商表导入失败: {e}")
            conn.rollback()
    
    # 4. 导入生产订单主表
    order_list = []
    for sheet_name in EXCEPTION_TYPE_MAP.keys():
        if sheet_name not in available_sheets:
            continue
        df = pd.read_excel(EXCEL_FILE_PATH, sheet_name=sheet_name)
        df = df.dropna(how='all')
        required_cols = ['单据编号', '项目号']
        if not all(col in df.columns for col in required_cols):
            continue
        for _, row in df.dropna(subset=['单据编号', '项目号']).iterrows():
            order_no = safe_str(row['单据编号'])
            project_no = safe_str(row['项目号'])
            if not order_no or not project_no:
                continue
            order = (
                order_no,
                project_no,
                safe_str(row.get('项目名称', '')),
                safe_str(row.get('产品编码', '')),
                safe_str(row.get('产品名称', '')),
                safe_str(row.get('车号', '')),
                safe_int(row.get('订单数量')),
                safe_str(row.get('工作中心名称', '')),
                safe_str(row.get('单据状态', '')),
                standardize_date(row.get('实际开工日期'))
            )
            order_list.append(order)
    order_df = pd.DataFrame(order_list, columns=['order_no', 'project_no', 'project_name', 'product_code', 'product_name', 'car_no', 'order_qty', 'work_center_name', 'order_status', 'actual_start_date'])
    order_df = order_df.drop_duplicates(subset=['order_no'])
    order_list = order_df.fillna(None).values.tolist()
    order_list = [[None if pd.isna(x) else x for x in row] for row in order_list]
    if order_list:
        insert_sql = """
            INSERT INTO production_order_main
            (order_no, project_no, project_name, product_code, product_name, car_no, order_qty, work_center_name, order_status, actual_start_date)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE project_name = VALUES(project_name), order_status = VALUES(order_status)
        """
        try:
            cursor.executemany(insert_sql, order_list)
            conn.commit()
            print(f"✅ 生产订单主表导入完成: {cursor.rowcount} 条")
        except MySQLError as e:
            print(f"❌ 生产订单主表导入失败: {e}")
            conn.rollback()

# ===================== 4. 异常明细表导入 =====================
def import_exception_detail(conn, cursor):
    """导入生产异常统一明细表"""
    print("\n📋 开始导入生产异常明细表...")
    
    if not os.path.exists(EXCEL_FILE_PATH):
        print(f"❌ Excel文件不存在: {EXCEL_FILE_PATH}")
        return
    
    excel_file = pd.ExcelFile(EXCEL_FILE_PATH)
    available_sheets = excel_file.sheet_names
    
    # 获取基础表映射
    cursor.execute("SELECT work_center_name, work_center_id FROM sys_work_center")
    work_center_map = {row[0]: row[1] for row in cursor.fetchall()}
    
    cursor.execute("SELECT material_code, material_id FROM sys_material")
    material_map = {row[0]: row[1] for row in cursor.fetchall()}
    
    cursor.execute("SELECT order_no, order_id FROM production_order_main")
    order_map = {row[0]: row[1] for row in cursor.fetchall()}
    
    cursor.execute("SELECT supplier_name, supplier_id FROM sys_supplier")
    supplier_map = {row[0]: row[1] for row in cursor.fetchall()}
    
    # 遍历每个异常Sheet导入
    total_imported = 0
    for sheet_name, exception_type in EXCEPTION_TYPE_MAP.items():
        if sheet_name not in available_sheets:
            print(f"⚠️ Sheet '{sheet_name}' 不存在，跳过")
            continue
        
        print(f"\n正在导入：{exception_type}")
        df = pd.read_excel(EXCEL_FILE_PATH, sheet_name=sheet_name)
        df = df.dropna(how='all')
        
        if len(df) == 0:
            print(f"⚠️ Sheet '{sheet_name}' 数据为空，跳过")
            continue
        
        print(f"📈 读取到 {len(df)} 条数据")
        
        exception_data = []
        for idx, row in df.iterrows():
            order_no = safe_str(row.get('单据编号', ''))
            project_no = safe_str(row.get('项目号', ''))
            
            if not order_no or not project_no:
                continue
            
            order_id = order_map.get(order_no)
            work_center_name = safe_str(row.get('工作中心名称', ''))
            work_center_id = work_center_map.get(work_center_name)
            material_code = safe_str(row.get('物料编码', ''))
            material_id = material_map.get(material_code)
            supplier_name = safe_str(row.get('供应商名称', ''))
            supplier_id = supplier_map.get(supplier_name)
            
            record = (
                exception_type,
                safe_str(row.get('异常等级', '一般')),
                order_id,
                order_no,
                project_no,
                safe_str(row.get('项目名称', '')),
                material_id,
                material_code,
                safe_str(row.get('物料名称', '')),
                work_center_id,
                work_center_name,
                supplier_id,
                supplier_name,
                safe_str(row.get('异常描述', '')),
                safe_int(row.get('异常数量')),
                safe_int(row.get('异常天数')),
                standardize_date(row.get('确认日期')),
                safe_str(row.get('处理状态', '未处理')),
                safe_str(row.get('处理结果', '')),
                sheet_name
            )
            exception_data.append(record)
        
        if exception_data:
            insert_sql = """
                INSERT INTO production_exception_detail
                (exception_type, exception_level, order_id, order_no, project_no, project_name,
                 material_id, material_code, material_name, work_center_id, work_center_name,
                 supplier_id, supplier_name, exception_desc, exception_qty, exception_days,
                 confirm_date, handle_status, handle_result, source_sheet)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            try:
                cursor.executemany(insert_sql, exception_data)
                conn.commit()
                count = cursor.rowcount
                total_imported += count
                print(f"✅ 导入成功: {count} 条")
            except MySQLError as e:
                print(f"❌ 导入失败: {e}")
                conn.rollback()
        else:
            print(f"⚠️ 无有效数据可导入")
    
    print(f"\n📊 异常明细表导入完成，总计: {total_imported} 条")

# ===================== 5. 主函数 =====================
def main():
    global EXCEL_FILE_PATH
    
    if len(sys.argv) > 1:
        EXCEL_FILE_PATH = sys.argv[1]
        print(f"📁 使用命令行指定的Excel文件: {EXCEL_FILE_PATH}")
    
    print("=" * 70)
    print("生产异常数据导入工具")
    print("=" * 70)
    print(f"📁 Excel文件路径: {EXCEL_FILE_PATH}")
    print("=" * 70)
    
    if not os.path.exists(EXCEL_FILE_PATH):
        print(f"❌ Excel文件不存在: {EXCEL_FILE_PATH}")
        print("请将文件放置在正确路径，或通过命令行指定：")
        print("  python scripts/import_production_data.py \"你的文件路径\"")
        return
    
    conn = db_connect()
    if not conn:
        return
    
    cursor = None
    try:
        cursor = conn.cursor()
        
        # 导入基础维度表
        import_base_dimensions(conn, cursor)
        
        # 导入异常明细表
        import_exception_detail(conn, cursor)
        
        # 显示导入后的数据统计
        print("\n" + "=" * 70)
        print("导入完成后数据统计")
        print("=" * 70)
        tables = ['sys_work_center', 'sys_supplier', 'sys_material', 'production_order_main', 'production_exception_detail']
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"📊 {table}: {count} 条")
        
    except Exception as e:
        print(f"\n❌ 执行过程发生错误: {e}")
        import traceback
        traceback.print_exc()
        conn.rollback()
    finally:
        close_conn(conn, cursor)

if __name__ == "__main__":
    main()