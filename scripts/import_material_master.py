"""
物料主数据导入脚本
将 ERP 导出的物料 Excel (D:\\desktop\\bom表处理\\物料20260909142706.xlsx)
导入到 fastapi_admin 数据库的 material_master 表
"""
import math
from datetime import datetime

import pandas as pd
import pymysql

FILE_PATH = r'D:\desktop\bom表处理\物料20260909142706.xlsx'

# Excel 列名 -> 表字段名 映射
COLUMN_MAP = {
    '编码': 'material_code',
    '名称': 'material_name',
    '规格型号': 'spec_model',
    '图纸材料名称': 'drawing_material_name',
    '别名': 'alias_name',
    '外文名称': 'foreign_name',
    '助记码': 'mnemonic_code',
    '品牌': 'brand',
    '基本计量单位': 'base_unit',
    '单价精度': 'price_precision',
    '批准文号': 'approval_doc',
    '工程图号': 'drawing_no',
    '版本号': 'version_no',
    '条形码': 'barcode',
    '物料状态': 'material_status',
    '管理单元': 'manage_unit',
    '创建人': 'create_by',
    '创建时间': 'create_time',
    '修改人': 'update_by',
    '修改时间': 'update_time',
    '禁用组织': 'disable_org',
    '版本': 'doc_version',
    '长度单位': 'length_unit',
    '长度': 'length',
    '宽度': 'width',
    '高度': 'height',
    '重量单位': 'weight_unit',
    '毛重': 'gross_weight',
    '净重': 'net_weight',
    '体积单位': 'volume_unit',
    '体积': 'volume',
    '外协件': 'is_outsource',
    '启用本物料设置的辅助属性': 'enable_aux_attr',
    '设备属性': 'device_attr',
    '材料牌号': 'material_grade',
    '物料基本分类': 'material_basic_category',
    '老编码': 'old_code',
    '备注': 'remark',
    '设计使用': 'design_use',
    '切割线长': 'cut_line_length',
    '打孔数': 'pierce_count',
    '面积': 'part_area',
    '设计更改单号': 'design_change_no',
    '下料重量': 'blank_weight',
    '规格型号(设计)': 'spec_model_design',
    '打砂/抛丸面积': 'sandblast_area',
    '底漆面积': 'primer_area',
    '面漆面积': 'finish_area',
    '底漆厚度(μm)': 'primer_thickness',
    '中涂厚度(μm)': 'midcoat_thickness',
    '面漆厚度(μm)': 'finish_thickness',
    '油漆工艺等级': 'paint_grade',
    '生产周期': 'production_cycle',
    '质量等级': 'quality_level',
    '优选库': 'preferred_warehouse',
    '允许手工领料': 'allow_manual_issue',
}

# 需要 是/否 -> 1/0 转换的列
BOOL_COLS = {'is_outsource', 'enable_aux_attr', 'design_use', 'preferred_warehouse', 'allow_manual_issue'}


def clean_value(val, field):
    """将 pandas 值转换为可入库的 Python 值"""
    if val is None:
        return None
    if isinstance(val, float) and math.isnan(val):
        return None
    if isinstance(val, pd.Timestamp):
        return val.strftime('%Y-%m-%d %H:%M:%S')
    if isinstance(val, datetime):
        return val.strftime('%Y-%m-%d %H:%M:%S')
    # 是/否 -> 1/0
    if field in BOOL_COLS:
        if isinstance(val, str):
            return 1 if val.strip() in ('是', '1') else 0
        return int(val) if not math.isnan(float(val)) else None
    # 编码/名称等字符串列
    if isinstance(val, (int, float)):
        if field in ('material_code', 'old_code', 'mnemonic_code', 'barcode', 'approval_doc', 'drawing_no',
                     'design_change_no', 'alias_name', 'foreign_name', 'brand', 'version_no', 'doc_version'):
            # 数值型字符串列（如编码 1101003145）转字符串
            if isinstance(val, float) and val == int(val):
                return str(int(val))
            return str(val)
        # 纯数值列直接返回（MySQL 会自动处理 int/float）
        return val
    return str(val).strip() if isinstance(val, str) else val


def main():
    print('正在读取 Excel...')
    df = pd.read_excel(FILE_PATH)
    print(f'读取到 {len(df)} 行数据')

    # 构建字段列表
    fields = list(COLUMN_MAP.values())
    placeholders = ','.join(['%s'] * len(fields))
    sql = f"INSERT INTO material_master ({','.join(fields)}) VALUES ({placeholders})"

    conn = pymysql.connect(
        host='localhost', port=3306, user='root',
        password='zjj520111314', database='fastapi_admin', charset='utf8mb4'
    )

    try:
        cursor = conn.cursor()
        # 清空旧数据（重新导入）
        cursor.execute('TRUNCATE TABLE material_master')
        conn.commit()
        print('已清空 material_master 旧数据')

        batch_size = 500
        total = 0
        batch = []

        for idx, row in df.iterrows():
            record = tuple(clean_value(row.get(excel_col), field)
                           for excel_col, field in COLUMN_MAP.items())
            batch.append(record)
            if len(batch) >= batch_size:
                cursor.executemany(sql, batch)
                conn.commit()
                total += len(batch)
                print(f'已导入 {total} 条...')
                batch.clear()

        if batch:
            cursor.executemany(sql, batch)
            conn.commit()
            total += len(batch)

        print(f'导入完成，共 {total} 条')

        # 验证
        cursor.execute('SELECT COUNT(*) FROM material_master')
        print(f'数据库 material_master 总行数: {cursor.fetchone()[0]}')
        cursor.close()
    finally:
        conn.close()


if __name__ == '__main__':
    main()
