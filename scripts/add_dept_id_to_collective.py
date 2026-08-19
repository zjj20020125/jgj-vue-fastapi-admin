"""
为 honor_collective_detail 表添加 dept_id 字段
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


def main():
    conn = pymysql.connect(**DB_CONFIG)
    try:
        with conn.cursor() as cursor:
            cursor.execute("ALTER TABLE honor_collective_detail ADD COLUMN dept_id int DEFAULT NULL COMMENT '所属部门ID，关联sys_department表' AFTER responsible_person")
            cursor.execute("ALTER TABLE honor_collective_detail ADD INDEX idx_dept_id (dept_id)")
            conn.commit()
            print("✅ 成功为 honor_collective_detail 表添加 dept_id 字段和索引")
    except Exception as e:
        print(f"❌ 添加字段失败: {str(e)}")
        conn.rollback()
    finally:
        conn.close()


if __name__ == "__main__":
    main()