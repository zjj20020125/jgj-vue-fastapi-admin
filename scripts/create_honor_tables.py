"""
创建荣誉管理相关的五个表

表结构：
1. sys_department - 部门/班组基础信息表
2. sys_employee - 员工基础信息表
3. dict_honor_level - 荣誉等级字典表
4. honor_info - 荣誉基础信息主表
5. honor_personal_detail - 个人荣誉明细表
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

CREATE_TABLES_SQL = [
    """
    CREATE TABLE IF NOT EXISTS `sys_department` (
        `dept_id` int NOT NULL AUTO_INCREMENT COMMENT '部门/班组唯一ID',
        `dept_name` varchar(100) NOT NULL COMMENT '部门/班组全称（与原始数据一致）',
        `parent_dept_id` int DEFAULT NULL COMMENT '上级部门ID，用于层级管理',
        `dept_type` varchar(20) DEFAULT NULL COMMENT '部门类型：事业部/部门/车间/班组',
        `sort_order` int DEFAULT 0 COMMENT '排序序号',
        `is_valid` tinyint DEFAULT 1 COMMENT '是否有效：1-有效 0-无效',
        `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
        `update_time` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
        PRIMARY KEY (`dept_id`),
        UNIQUE KEY `uk_dept_name` (`dept_name`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='部门/班组基础信息表';
    """,
    """
    CREATE TABLE IF NOT EXISTS `sys_employee` (
        `emp_id` int NOT NULL AUTO_INCREMENT COMMENT '员工自增ID',
        `job_number` varchar(20) NOT NULL COMMENT '工号（原始数据工号，唯一主键）',
        `emp_name` varchar(50) NOT NULL COMMENT '员工姓名',
        `gender` varchar(10) DEFAULT NULL COMMENT '性别：男/女',
        `dept_id` int DEFAULT NULL COMMENT '所属班组/部门ID，关联sys_department表',
        `dept_name` varchar(100) DEFAULT NULL COMMENT '所属班组/部门全称（冗余存储，便于查询）',
        `is_valid` tinyint DEFAULT 1 COMMENT '是否有效：1-有效 0-无效',
        `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
        `update_time` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
        PRIMARY KEY (`emp_id`),
        UNIQUE KEY `uk_job_number` (`job_number`),
        KEY `idx_dept_id` (`dept_id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='员工基础信息表';
    """,
    """
    CREATE TABLE IF NOT EXISTS `dict_honor_level` (
        `level_id` int NOT NULL AUTO_INCREMENT COMMENT '荣誉等级ID',
        `level_name` varchar(50) NOT NULL COMMENT '荣誉等级名称',
        `level_code` varchar(20) NOT NULL COMMENT '荣誉等级编码：NATIONAL-国家级 PROVINCIAL-省级 CITY-市级 GROUP-集团公司级 INTERNAL-内部级',
        `sort_order` int DEFAULT 0 COMMENT '排序序号（等级从高到低）',
        `is_valid` tinyint DEFAULT 1 COMMENT '是否有效：1-有效 0-无效',
        `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
        `update_time` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
        PRIMARY KEY (`level_id`),
        UNIQUE KEY `uk_level_code` (`level_code`),
        UNIQUE KEY `uk_level_name` (`level_name`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='荣誉等级字典表';
    """,
    """
    CREATE TABLE IF NOT EXISTS `honor_info` (
        `honor_id` int NOT NULL AUTO_INCREMENT COMMENT '荣誉唯一ID',
        `honor_name` varchar(200) NOT NULL COMMENT '荣誉名称（原始数据所获荣誉）',
        `level_id` int NOT NULL COMMENT '荣誉等级ID，关联dict_honor_level表',
        `award_unit` varchar(100) DEFAULT NULL COMMENT '荣誉颁发单位',
        `honor_desc` varchar(500) DEFAULT NULL COMMENT '荣誉描述',
        `is_valid` tinyint DEFAULT 1 COMMENT '是否有效：1-有效 0-无效',
        `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
        `update_time` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
        PRIMARY KEY (`honor_id`),
        UNIQUE KEY `uk_honor_name_level` (`honor_name`, `level_id`),
        KEY `idx_level_id` (`level_id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='荣誉基础信息主表';
    """,
    """
    CREATE TABLE IF NOT EXISTS `honor_personal_detail` (
        `detail_id` int NOT NULL AUTO_INCREMENT COMMENT '明细唯一ID',
        `job_number` varchar(20) NOT NULL COMMENT '员工工号，关联sys_employee表',
        `honor_id` int NOT NULL COMMENT '荣誉ID，关联honor_info表',
        `award_time` date NOT NULL COMMENT '表彰时间（标准化为日期格式）',
        `award_year` int GENERATED ALWAYS AS (YEAR(`award_time`)) STORED COMMENT '表彰年份（自动生成，便于按年统计）',
        `award_month` int GENERATED ALWAYS AS (MONTH(`award_time`)) STORED COMMENT '表彰月份（自动生成，便于按月统计）',
        `belong_unit` varchar(100) DEFAULT NULL COMMENT '所属单位（原始数据所属单位）',
        `remark` varchar(500) DEFAULT NULL COMMENT '备注',
        `source_sheet` varchar(100) DEFAULT NULL COMMENT '数据来源工作表（用于追溯原始数据）',
        `is_valid` tinyint DEFAULT 1 COMMENT '是否有效：1-有效 0-无效',
        `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
        `update_time` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
        PRIMARY KEY (`detail_id`),
        UNIQUE KEY `uk_job_honor_time` (`job_number`, `honor_id`, `award_time`),
        KEY `idx_job_number` (`job_number`),
        KEY `idx_honor_id` (`honor_id`),
        KEY `idx_award_year` (`award_year`),
        KEY `idx_belong_unit` (`belong_unit`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='个人荣誉明细表';
    """
]

INIT_HONOR_LEVEL_SQL = """
INSERT IGNORE INTO `dict_honor_level` (`level_name`, `level_code`, `sort_order`) VALUES
('国家级', 'NATIONAL', 1),
('省级', 'PROVINCIAL', 2),
('市级', 'CITY', 3),
('集团公司级', 'GROUP', 4),
('内部级', 'INTERNAL', 5);
"""


def connect_db():
    """连接数据库"""
    try:
        conn = pymysql.connect(**DB_CONFIG)
        print(f"✅ 成功连接数据库: {DB_CONFIG['database']}")
        return conn
    except Exception as e:
        print(f"❌ 连接数据库失败: {str(e)}")
        return None


def execute_sql(conn, sql, description):
    """执行SQL语句"""
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql)
            conn.commit()
            print(f"✅ {description}")
            return True
    except Exception as e:
        print(f"❌ {description}失败: {str(e)}")
        conn.rollback()
        return False


def main():
    """主函数"""
    print("=" * 70)
    print("创建荣誉管理相关数据表")
    print("=" * 70)

    conn = connect_db()
    if not conn:
        return

    try:
        table_names = ['sys_department', 'sys_employee', 'dict_honor_level', 'honor_info', 'honor_personal_detail']

        for i, sql in enumerate(CREATE_TABLES_SQL):
            execute_sql(conn, sql, f"创建表 `{table_names[i]}`")

        print("\n" + "=" * 70)
        print("初始化荣誉等级数据")
        print("=" * 70)
        execute_sql(conn, INIT_HONOR_LEVEL_SQL, "初始化荣誉等级字典数据")

        print("\n" + "=" * 70)
        print("🎉 所有表创建完成！")
        print("=" * 70)

        with conn.cursor() as cursor:
            cursor.execute("SHOW TABLES LIKE '%honor%'")
            honor_tables = [row[0] for row in cursor.fetchall()]
            cursor.execute("SHOW TABLES LIKE '%sys_%'")
            sys_tables = [row[0] for row in cursor.fetchall()]

            print("\n📋 已创建的表：")
            for table in sys_tables + honor_tables:
                cursor.execute(f"SELECT COUNT(*) as count FROM `{table}`")
                count = cursor.fetchone()[0]
                print(f"   - `{table}` ({count} 条数据)")

    finally:
        conn.close()
        print("\n✅ 数据库连接已关闭")


if __name__ == "__main__":
    main()