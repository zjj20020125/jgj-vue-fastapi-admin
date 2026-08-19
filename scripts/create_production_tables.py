"""
创建生产异常管理相关表结构
包含：工作中心、供应商、物料、生产订单主表、生产异常统一明细表
"""
import pymysql

DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'zjj520111314',
    'database': 'fastapi_admin',
    'charset': 'utf8mb4'
}

CREATE_TABLES = {
    'sys_work_center': """
        CREATE TABLE IF NOT EXISTS `sys_work_center` (
            `work_center_id` int NOT NULL AUTO_INCREMENT COMMENT '工作中心唯一ID',
            `work_center_code` varchar(50) NOT NULL COMMENT '工作中心编码',
            `work_center_name` varchar(100) NOT NULL COMMENT '工作中心名称',
            `dept_name` varchar(100) DEFAULT NULL COMMENT '所属部门',
            `is_valid` tinyint DEFAULT 1 COMMENT '是否有效',
            `create_time` datetime DEFAULT CURRENT_TIMESTAMP,
            `update_time` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            PRIMARY KEY (`work_center_id`),
            UNIQUE KEY `uk_work_center_code` (`work_center_code`),
            UNIQUE KEY `uk_work_center_name` (`work_center_name`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='工作中心基础信息表';
    """,
    'sys_supplier': """
        CREATE TABLE IF NOT EXISTS `sys_supplier` (
            `supplier_id` int NOT NULL AUTO_INCREMENT COMMENT '供应商唯一ID',
            `supplier_code` varchar(50) NOT NULL COMMENT '供应商编码',
            `supplier_name` varchar(100) NOT NULL COMMENT '供应商名称',
            `contact_person` varchar(50) DEFAULT NULL COMMENT '联系人',
            `is_valid` tinyint DEFAULT 1 COMMENT '是否有效',
            `create_time` datetime DEFAULT CURRENT_TIMESTAMP,
            `update_time` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            PRIMARY KEY (`supplier_id`),
            UNIQUE KEY `uk_supplier_code` (`supplier_code`),
            UNIQUE KEY `uk_supplier_name` (`supplier_name`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='供应商基础信息表';
    """,
    'sys_material': """
        CREATE TABLE IF NOT EXISTS `sys_material` (
            `material_id` int NOT NULL AUTO_INCREMENT COMMENT '物料唯一ID',
            `material_code` varchar(50) NOT NULL COMMENT '物料编码',
            `material_name` varchar(100) NOT NULL COMMENT '物料名称',
            `spec` varchar(100) DEFAULT NULL COMMENT '规格型号',
            `unit` varchar(20) DEFAULT NULL COMMENT '单位',
            `is_valid` tinyint DEFAULT 1 COMMENT '是否有效',
            `create_time` datetime DEFAULT CURRENT_TIMESTAMP,
            `update_time` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            PRIMARY KEY (`material_id`),
            UNIQUE KEY `uk_material_code` (`material_code`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='物料基础信息表';
    """,
    'production_order_main': """
        CREATE TABLE IF NOT EXISTS `production_order_main` (
            `order_id` int NOT NULL AUTO_INCREMENT COMMENT '订单唯一ID',
            `order_no` varchar(50) NOT NULL COMMENT '单据编号/生产订单号',
            `project_no` varchar(50) NOT NULL COMMENT '项目号',
            `project_name` varchar(100) DEFAULT NULL COMMENT '项目名称',
            `product_code` varchar(50) DEFAULT NULL COMMENT '产品编码',
            `product_name` varchar(100) DEFAULT NULL COMMENT '产品名称',
            `car_no` varchar(50) DEFAULT NULL COMMENT '车号',
            `order_qty` int DEFAULT NULL COMMENT '订单数量',
            `work_center_id` int DEFAULT NULL COMMENT '工作中心ID',
            `work_center_name` varchar(100) DEFAULT NULL COMMENT '工作中心名称',
            `order_status` varchar(20) DEFAULT NULL COMMENT '单据状态',
            `actual_start_date` date DEFAULT NULL COMMENT '实际开工日期',
            `create_time` datetime DEFAULT CURRENT_TIMESTAMP,
            `update_time` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            PRIMARY KEY (`order_id`),
            UNIQUE KEY `uk_order_no` (`order_no`),
            KEY `idx_project_no` (`project_no`),
            KEY `idx_work_center_id` (`work_center_id`),
            KEY `idx_actual_start_date` (`actual_start_date`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='生产订单主表';
    """,
    'production_exception_detail': """
        CREATE TABLE IF NOT EXISTS `production_exception_detail` (
            `exception_id` int NOT NULL AUTO_INCREMENT COMMENT '异常记录唯一ID',
            `exception_type` varchar(50) NOT NULL COMMENT '异常类型（对应10项异常项点）',
            `exception_level` varchar(20) DEFAULT '一般' COMMENT '异常等级：一般/重要/紧急',
            `order_id` int DEFAULT NULL COMMENT '关联生产订单ID',
            `order_no` varchar(50) NOT NULL COMMENT '单据编号',
            `project_no` varchar(50) NOT NULL COMMENT '项目号',
            `project_name` varchar(100) DEFAULT NULL COMMENT '项目名称',
            `material_id` int DEFAULT NULL COMMENT '关联物料ID',
            `material_code` varchar(50) DEFAULT NULL COMMENT '物料编码',
            `material_name` varchar(100) DEFAULT NULL COMMENT '物料名称',
            `work_center_id` int DEFAULT NULL COMMENT '关联工作中心ID',
            `work_center_name` varchar(100) DEFAULT NULL COMMENT '工作中心名称',
            `supplier_id` int DEFAULT NULL COMMENT '关联供应商ID',
            `supplier_name` varchar(100) DEFAULT NULL COMMENT '供应商名称',
            `exception_desc` varchar(500) DEFAULT NULL COMMENT '异常描述',
            `exception_qty` int DEFAULT NULL COMMENT '异常数量/项数',
            `exception_days` int DEFAULT NULL COMMENT '异常天数/超期天数',
            `confirm_date` date DEFAULT NULL COMMENT '异常确认日期',
            `handle_status` varchar(20) DEFAULT '未处理' COMMENT '处理状态：未处理/处理中/已闭环',
            `handle_result` varchar(500) DEFAULT NULL COMMENT '处理结果',
            `source_sheet` varchar(50) NOT NULL COMMENT '数据来源Sheet',
            `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '数据生成时间',
            `update_time` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            PRIMARY KEY (`exception_id`),
            KEY `idx_exception_type` (`exception_type`),
            KEY `idx_order_no` (`order_no`),
            KEY `idx_project_no` (`project_no`),
            KEY `idx_work_center_id` (`work_center_id`),
            KEY `idx_supplier_id` (`supplier_id`),
            KEY `idx_create_time` (`create_time`),
            KEY `idx_handle_status` (`handle_status`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='生产异常统一明细表';
    """,
    'production_section_detail': """
        CREATE TABLE IF NOT EXISTS `production_section_detail` (
            `detail_id` int NOT NULL AUTO_INCREMENT COMMENT '版块明细ID',
            `section_type` varchar(50) NOT NULL COMMENT '版块类型',
            `order_no` varchar(100) DEFAULT NULL COMMENT '单据编号',
            `data` json DEFAULT NULL COMMENT '原始数据JSON',
            `create_time` datetime DEFAULT CURRENT_TIMESTAMP,
            `update_time` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            PRIMARY KEY (`detail_id`),
            KEY `idx_section_type` (`section_type`),
            KEY `idx_order_no` (`order_no`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='生产异常版块详细数据表';
    """
}

TEST_DATA = {
    'sys_work_center': [
        ('WC001', '总装车间', '装配事业部', 1),
        ('WC002', '涂装车间', '装配事业部', 1),
        ('WC003', '冲压车间', '零部件事业部', 1),
        ('WC004', '焊接车间', '零部件事业部', 1),
        ('WC005', '检验班组', '质量部', 1),
    ],
    'sys_supplier': [
        ('SUP001', '上海精密机械有限公司', '张三', 1),
        ('SUP002', '苏州新材料科技有限公司', '李四', 1),
        ('SUP003', '无锡电子元件厂', '王五', 1),
        ('SUP004', '常州模具制造有限公司', '赵六', 1),
        ('SUP005', '南京金属材料有限公司', '孙七', 1),
    ],
    'sys_material': [
        ('MAT001', '钢板', 'Q235 2mm', '张', 1),
        ('MAT002', '螺栓', 'M10x50', '个', 1),
        ('MAT003', '密封圈', 'O型 20mm', '个', 1),
        ('MAT004', '电线电缆', 'RVV 3x1.5', '米', 1),
        ('MAT005', '轴承', '6205', '个', 1),
    ],
    'production_order_main': [
        ('PO2024001', 'PRJ2024001', '项目A', 'P001', '产品A', '车辆001', 10, 1, '总装车间', '进行中', '2024-01-15'),
        ('PO2024002', 'PRJ2024001', '项目A', 'P002', '产品B', '车辆002', 5, 2, '涂装车间', '进行中', '2024-01-20'),
        ('PO2024003', 'PRJ2024002', '项目B', 'P001', '产品A', '车辆003', 8, 1, '总装车间', '已完成', '2024-02-01'),
        ('PO2024004', 'PRJ2024003', '项目C', 'P003', '产品C', '车辆004', 15, 3, '冲压车间', '进行中', '2024-02-10'),
        ('PO2024005', 'PRJ2024004', '项目D', 'P004', '产品D', '车辆005', 12, 4, '焊接车间', '待开工', None),
    ],
    'production_exception_detail': [
        ('来料不良', '重要', 1, 'PO2024001', 'PRJ2024001', '项目A', 1, 'MAT001', '钢板', 1, '总装车间', 1, '上海精密机械有限公司', '钢板表面有划痕', 5, 3, '2024-01-18', '处理中', '已联系供应商更换', '来料检验记录'),
        ('设备故障', '紧急', 1, 'PO2024001', 'PRJ2024001', '项目A', None, None, None, 1, '总装车间', None, None, '装配线电机故障', None, 2, '2024-01-20', '已闭环', '已修复电机，恢复生产', '设备维修记录'),
        ('工艺问题', '一般', 3, 'PO2024003', 'PRJ2024002', '项目B', 2, 'MAT002', '螺栓', 3, '冲压车间', None, None, '螺栓紧固工艺参数需要调整', 10, None, '2024-02-05', '已闭环', '已优化工艺参数', '工艺改进记录'),
        ('交付延迟', '重要', 4, 'PO2024004', 'PRJ2024003', '项目C', None, None, None, 2, '涂装车间', 2, '苏州新材料科技有限公司', '涂料供应商交付延迟', None, 5, '2024-02-12', '处理中', '已协调备用供应商', '采购延迟记录'),
        ('质量缺陷', '一般', 5, 'PO2024005', 'PRJ2024004', '项目D', 5, 'MAT005', '轴承', 4, '焊接车间', None, None, '轴承安装精度不达标', 3, None, '2024-02-15', '未处理', None, '质检记录'),
    ],
}


def connect_db():
    try:
        conn = pymysql.connect(**DB_CONFIG)
        print(f"✅ 成功连接数据库: {DB_CONFIG['database']}")
        return conn
    except Exception as e:
        print(f"❌ 连接数据库失败: {str(e)}")
        return None


def create_tables(conn):
    print("\n--- 创建表结构 ---")
    for table_name, sql in CREATE_TABLES.items():
        try:
            with conn.cursor() as cursor:
                cursor.execute(sql)
                conn.commit()
                print(f"✅ 创建表 `{table_name}` 成功")
        except Exception as e:
            print(f"❌ 创建表 `{table_name}` 失败: {str(e)}")
            conn.rollback()


def insert_test_data(conn):
    print("\n--- 插入测试数据 ---")
    insert_sqls = {
        'sys_work_center': """
            INSERT INTO `sys_work_center` (`work_center_code`, `work_center_name`, `dept_name`, `is_valid`)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE `work_center_name` = VALUES(`work_center_name`), `dept_name` = VALUES(`dept_name`);
        """,
        'sys_supplier': """
            INSERT INTO `sys_supplier` (`supplier_code`, `supplier_name`, `contact_person`, `is_valid`)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE `supplier_name` = VALUES(`supplier_name`), `contact_person` = VALUES(`contact_person`);
        """,
        'sys_material': """
            INSERT INTO `sys_material` (`material_code`, `material_name`, `spec`, `unit`, `is_valid`)
            VALUES (%s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE `material_name` = VALUES(`material_name`), `spec` = VALUES(`spec`), `unit` = VALUES(`unit`);
        """,
        'production_order_main': """
            INSERT INTO `production_order_main` (`order_no`, `project_no`, `project_name`, `product_code`, `product_name`, `car_no`, `order_qty`, `work_center_id`, `work_center_name`, `order_status`, `actual_start_date`)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE `project_name` = VALUES(`project_name`), `order_status` = VALUES(`order_status`);
        """,
        'production_exception_detail': """
            INSERT INTO `production_exception_detail` (`exception_type`, `exception_level`, `order_id`, `order_no`, `project_no`, `project_name`, `material_id`, `material_code`, `material_name`, `work_center_id`, `work_center_name`, `supplier_id`, `supplier_name`, `exception_desc`, `exception_qty`, `exception_days`, `confirm_date`, `handle_status`, `handle_result`, `source_sheet`)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
        """,
    }

    for table_name, data in TEST_DATA.items():
        try:
            with conn.cursor() as cursor:
                cursor.executemany(insert_sqls[table_name], data)
                conn.commit()
                print(f"✅ 插入 `{table_name}` 测试数据成功，共 {len(data)} 条")
        except Exception as e:
            print(f"❌ 插入 `{table_name}` 测试数据失败: {str(e)}")
            conn.rollback()


def show_table_stats(conn):
    print("\n--- 表数据统计 ---")
    for table_name in CREATE_TABLES.keys():
        try:
            with conn.cursor() as cursor:
                cursor.execute(f"SELECT COUNT(*) as count FROM `{table_name}`")
                count = cursor.fetchone()[0]
                print(f"📊 表 `{table_name}` 数据量: {count} 条")
        except Exception as e:
            print(f"❌ 查询 `{table_name}` 数据量失败: {str(e)}")


def main():
    print("=" * 70)
    print("创建生产异常管理相关表结构")
    print("=" * 70)

    conn = connect_db()
    if not conn:
        return

    try:
        create_tables(conn)
        insert_test_data(conn)
        show_table_stats(conn)
    except Exception as e:
        print(f"\n❌ 执行过程发生错误: {str(e)}")
        conn.rollback()
    finally:
        conn.close()
        print("\n✅ 数据库连接已关闭")


if __name__ == "__main__":
    main()