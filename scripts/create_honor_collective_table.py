"""
创建集体荣誉明细表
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

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS `honor_collective_detail` (
    `detail_id` int NOT NULL AUTO_INCREMENT COMMENT '明细唯一ID',
    `collective_name` varchar(100) NOT NULL COMMENT '先进集体名称',
    `honor_id` int NOT NULL COMMENT '荣誉ID，关联honor_info表',
    `award_time` date NOT NULL COMMENT '表彰时间（标准化为日期格式）',
    `award_year` int GENERATED ALWAYS AS (YEAR(`award_time`)) STORED COMMENT '表彰年份（自动生成，便于按年统计）',
    `award_month` int GENERATED ALWAYS AS (MONTH(`award_time`)) STORED COMMENT '表彰月份（自动生成，便于按月统计）',
    `belong_unit` varchar(100) DEFAULT NULL COMMENT '所属单位',
    `responsible_person` varchar(50) DEFAULT NULL COMMENT '先进集体负责人',
    `remark` varchar(500) DEFAULT NULL COMMENT '备注',
    `source_sheet` varchar(100) DEFAULT NULL COMMENT '数据来源工作表（用于追溯原始数据）',
    `is_valid` tinyint DEFAULT 1 COMMENT '是否有效：1-有效 0-无效',
    `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (`detail_id`),
    UNIQUE KEY `uk_collective_honor_time` (`collective_name`, `honor_id`, `award_time`),
    KEY `idx_collective_name` (`collective_name`),
    KEY `idx_honor_id` (`honor_id`),
    KEY `idx_award_year` (`award_year`),
    KEY `idx_belong_unit` (`belong_unit`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='集体荣誉明细表';
"""


def connect_db():
    try:
        conn = pymysql.connect(**DB_CONFIG)
        print(f"✅ 成功连接数据库: {DB_CONFIG['database']}")
        return conn
    except Exception as e:
        print(f"❌ 连接数据库失败: {str(e)}")
        return None


def main():
    print("=" * 70)
    print("创建集体荣誉明细表")
    print("=" * 70)

    conn = connect_db()
    if not conn:
        return

    try:
        with conn.cursor() as cursor:
            cursor.execute(CREATE_TABLE_SQL)
            conn.commit()
            print("✅ 创建表 `honor_collective_detail` 成功")

            cursor.execute("SELECT COUNT(*) as count FROM `honor_collective_detail`")
            count = cursor.fetchone()[0]
            print(f"📊 表 `honor_collective_detail` 数据量: {count} 条")

    except Exception as e:
        print(f"❌ 创建表失败: {str(e)}")
        conn.rollback()
    finally:
        conn.close()
        print("\n✅ 数据库连接已关闭")


if __name__ == "__main__":
    main()