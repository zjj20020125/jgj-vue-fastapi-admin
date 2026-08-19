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
    'sys_department': """
        CREATE TABLE sys_department (
            id INT AUTO_INCREMENT PRIMARY KEY COMMENT '部门/班组唯一ID',
            dept_name VARCHAR(100) NOT NULL UNIQUE COMMENT '部门/班组全称',
            parent_dept_id INT NULL COMMENT '上级部门ID',
            dept_type VARCHAR(20) NULL COMMENT '部门类型：事业部/部门/车间/班组',
            sort_order INT DEFAULT 0 COMMENT '排序序号',
            is_valid TINYINT(4) DEFAULT 1 COMMENT '是否有效',
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
            INDEX idx_dept_name (dept_name),
            INDEX idx_parent_dept (parent_dept_id),
            INDEX idx_is_valid (is_valid)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='部门/班组基础信息表';
    """,
    'sys_employee': """
        CREATE TABLE sys_employee (
            id INT AUTO_INCREMENT PRIMARY KEY COMMENT '员工自增ID',
            job_number VARCHAR(20) NOT NULL UNIQUE COMMENT '工号',
            emp_name VARCHAR(50) NOT NULL COMMENT '员工姓名',
            gender VARCHAR(10) NULL COMMENT '性别',
            dept_id INT NULL COMMENT '所属部门ID',
            dept_name VARCHAR(100) NULL COMMENT '所属部门全称',
            is_valid TINYINT(4) DEFAULT 1 COMMENT '是否有效',
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
            INDEX idx_job_number (job_number),
            INDEX idx_dept_id (dept_id),
            INDEX idx_is_valid (is_valid)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='员工基础信息表';
    """,
    'dict_honor_level': """
        CREATE TABLE dict_honor_level (
            id INT AUTO_INCREMENT PRIMARY KEY COMMENT '荣誉等级ID',
            level_name VARCHAR(50) NOT NULL UNIQUE COMMENT '荣誉等级名称',
            level_code VARCHAR(20) NOT NULL UNIQUE COMMENT '荣誉等级编码',
            sort_order INT DEFAULT 0 COMMENT '排序序号',
            is_valid TINYINT(4) DEFAULT 1 COMMENT '是否有效',
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
            INDEX idx_level_name (level_name),
            INDEX idx_level_code (level_code),
            INDEX idx_is_valid (is_valid)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='荣誉等级字典表';
    """,
    'honor_info': """
        CREATE TABLE honor_info (
            id INT AUTO_INCREMENT PRIMARY KEY COMMENT '荣誉唯一ID',
            honor_name VARCHAR(200) NOT NULL COMMENT '荣誉名称',
            level_id INT NOT NULL COMMENT '荣誉等级ID',
            award_unit VARCHAR(100) NULL COMMENT '荣誉颁发单位',
            honor_desc VARCHAR(500) NULL COMMENT '荣誉描述',
            is_valid TINYINT(4) DEFAULT 1 COMMENT '是否有效',
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
            INDEX idx_honor_name (honor_name),
            INDEX idx_level_id (level_id),
            INDEX idx_is_valid (is_valid)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='荣誉基础信息主表';
    """,
    'honor_personal_detail': """
        CREATE TABLE honor_personal_detail (
            id INT AUTO_INCREMENT PRIMARY KEY COMMENT '明细唯一ID',
            job_number VARCHAR(20) NOT NULL COMMENT '员工工号',
            honor_id INT NOT NULL COMMENT '荣誉ID',
            award_time DATE NOT NULL COMMENT '表彰时间',
            belong_unit VARCHAR(100) NULL COMMENT '所属单位',
            remark VARCHAR(500) NULL COMMENT '备注',
            source_sheet VARCHAR(100) NULL COMMENT '数据来源工作表',
            is_valid TINYINT(4) DEFAULT 1 COMMENT '是否有效',
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
            INDEX idx_job_number (job_number),
            INDEX idx_honor_id (honor_id),
            INDEX idx_award_time (award_time),
            INDEX idx_is_valid (is_valid)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='个人荣誉明细表';
    """,
    'honor_collective_detail': """
        CREATE TABLE honor_collective_detail (
            id INT AUTO_INCREMENT PRIMARY KEY COMMENT '明细唯一ID',
            collective_name VARCHAR(100) NOT NULL COMMENT '先进集体名称',
            honor_id INT NOT NULL COMMENT '荣誉ID',
            award_time DATE NOT NULL COMMENT '表彰时间',
            belong_unit VARCHAR(100) NULL COMMENT '所属单位',
            responsible_person VARCHAR(50) NULL COMMENT '先进集体负责人',
            dept_id INT NULL COMMENT '所属部门ID',
            remark VARCHAR(500) NULL COMMENT '备注',
            source_sheet VARCHAR(100) NULL COMMENT '数据来源工作表',
            is_valid TINYINT(4) DEFAULT 1 COMMENT '是否有效',
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
            INDEX idx_collective_name (collective_name),
            INDEX idx_honor_id (honor_id),
            INDEX idx_award_time (award_time),
            INDEX idx_dept_id (dept_id),
            INDEX idx_is_valid (is_valid)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='集体荣誉明细表';
    """
}

INSERT_DATA = {
    'sys_department': [
        ('技术部', None, '部门', 1),
        ('人事部', None, '部门', 2),
        ('财务部', None, '部门', 3),
        ('市场部', None, '部门', 4),
        ('研发一组', 1, '班组', 5),
        ('研发二组', 1, '班组', 6),
    ],
    'sys_employee': [
        ('001', '张三', '男', 1, '技术部'),
        ('002', '李四', '女', 1, '技术部'),
        ('003', '王五', '男', 2, '人事部'),
        ('004', '赵六', '女', 3, '财务部'),
        ('005', '钱七', '男', 4, '市场部'),
        ('006', '孙八', '女', 5, '研发一组'),
        ('007', '周九', '男', 5, '研发一组'),
        ('008', '吴十', '女', 6, '研发二组'),
    ],
    'dict_honor_level': [
        ('国家级', 'NATIONAL', 1),
        ('省级', 'PROVINCIAL', 2),
        ('市级', 'CITY', 3),
        ('集团公司级', 'GROUP', 4),
        ('内部级', 'INTERNAL', 5),
    ],
    'honor_info': [
        ('全国劳动模范', 1, '中华人民共和国国务院'),
        ('省级劳动模范', 2, '省人民政府'),
        ('市级优秀员工', 3, '市总工会'),
        ('集团优秀团队', 4, '集团公司'),
        ('公司优秀员工', 5, '本公司'),
        ('创新奖', 5, '本公司'),
        ('技术标兵', 5, '本公司'),
    ],
    'honor_personal_detail': [
        ('001', 1, '2024-05-15', '技术部'),
        ('002', 2, '2024-03-20', '技术部'),
        ('003', 3, '2024-01-10', '人事部'),
        ('004', 5, '2024-06-01', '财务部'),
        ('005', 5, '2024-06-01', '市场部'),
        ('006', 6, '2023-12-15', '研发一组'),
        ('007', 6, '2023-12-15', '研发一组'),
        ('008', 7, '2023-10-01', '研发二组'),
        ('001', 5, '2023-06-01', '技术部'),
        ('002', 7, '2023-08-15', '技术部'),
        ('006', 5, '2022-06-01', '研发一组'),
        ('007', 5, '2022-06-01', '研发一组'),
    ],
    'honor_collective_detail': [
        ('技术部', 4, '2024-09-01', '公司', '张三', 1),
        ('研发一组', 5, '2024-06-01', '技术部', '孙八', 5),
        ('人事部', 3, '2024-03-01', '公司', '王五', 2),
        ('财务部', 5, '2023-06-01', '公司', '赵六', 3),
        ('市场部', 5, '2023-06-01', '公司', '钱七', 4),
    ],
}

def recreate_tables():
    conn = pymysql.connect(**DB_CONFIG)
    try:
        cursor = conn.cursor()
        
        for table_name, create_sql in CREATE_TABLES.items():
            print(f"删除表 {table_name}...")
            cursor.execute(f"DROP TABLE IF EXISTS {table_name}")
            
            print(f"创建表 {table_name}...")
            cursor.execute(create_sql)
            conn.commit()
            print(f"  成功!")
        
        print("\n插入测试数据...")
        for table_name, data in INSERT_DATA.items():
            print(f"  插入 {table_name}...")
            if table_name == 'sys_department':
                cursor.executemany("INSERT INTO sys_department (dept_name, parent_dept_id, dept_type, sort_order) VALUES (%s, %s, %s, %s)", data)
            elif table_name == 'sys_employee':
                cursor.executemany("INSERT INTO sys_employee (job_number, emp_name, gender, dept_id, dept_name) VALUES (%s, %s, %s, %s, %s)", data)
            elif table_name == 'dict_honor_level':
                cursor.executemany("INSERT INTO dict_honor_level (level_name, level_code, sort_order) VALUES (%s, %s, %s)", data)
            elif table_name == 'honor_info':
                cursor.executemany("INSERT INTO honor_info (honor_name, level_id, award_unit) VALUES (%s, %s, %s)", data)
            elif table_name == 'honor_personal_detail':
                cursor.executemany("INSERT INTO honor_personal_detail (job_number, honor_id, award_time, belong_unit) VALUES (%s, %s, %s, %s)", data)
            elif table_name == 'honor_collective_detail':
                cursor.executemany("INSERT INTO honor_collective_detail (collective_name, honor_id, award_time, belong_unit, responsible_person, dept_id) VALUES (%s, %s, %s, %s, %s, %s)", data)
        
        conn.commit()
        print("\n所有表已重新创建并插入测试数据!")
        
    except Exception as e:
        print(f"\n失败: {str(e)}")
        import traceback
        traceback.print_exc()
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    recreate_tables()