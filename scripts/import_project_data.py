"""
数据导入脚本：将 jgj-project 数据库中的项目管理相关数据导入到当前项目

支持导入的数据表：
1. 项目主表数据 -> project_main 表
2. 项目信息表数据 -> project 表
"""
import pymysql
import os
from datetime import datetime

# 源数据库配置 (jgj-project)
SOURCE_DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'zjj520111314',
    'database': 'jgj-project',
    'charset': 'utf8mb4'
}

# 目标数据库配置 (当前项目)
TARGET_DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'zjj520111314',
    'database': 'fastapi_admin',
    'charset': 'utf8mb4'
}


def connect_db(config):
    """连接数据库"""
    try:
        conn = pymysql.connect(**config)
        print(f"✅ 成功连接数据库: {config['database']}")
        return conn
    except Exception as e:
        print(f"❌ 连接数据库失败: {str(e)}")
        return None


def get_source_tables(conn):
    """获取源数据库中的所有表"""
    try:
        with conn.cursor() as cursor:
            cursor.execute("SHOW TABLES")
            tables = [row[0] for row in cursor.fetchall()]
            print(f"📋 源数据库 {conn.db.decode()} 中的表: {tables}")
            return tables
    except Exception as e:
        print(f"❌ 获取表列表失败: {str(e)}")
        return []


def import_project_main(source_conn, target_conn):
    """导入项目主表数据"""
    print("\n" + "=" * 60)
    print("开始导入项目主表数据")
    print("=" * 60)

    try:
        with source_conn.cursor() as src_cursor:
            # 查询源数据库中的项目相关表
            src_cursor.execute("SHOW TABLES LIKE '%project%'")
            project_tables = [row[0] for row in src_cursor.fetchall()]
            print(f"找到项目相关表: {project_tables}")

            # 如果有 project_main 表，直接导入
            if 'project_main' in project_tables:
                src_cursor.execute("SELECT * FROM project_main")
                columns = [desc[0] for desc in src_cursor.description]
                rows = src_cursor.fetchall()
                print(f"从 project_main 表读取到 {len(rows)} 条数据")
            else:
                # 尝试从其他可能的项目表导入
                # 查找包含项目名称、项目经理等字段的表
                for table in project_tables:
                    src_cursor.execute(f"DESCRIBE {table}")
                    fields = [row[0] for row in src_cursor.fetchall()]
                    if 'project_name' in fields:
                        print(f"从 {table} 表读取数据...")
                        src_cursor.execute(f"SELECT * FROM {table}")
                        columns = [desc[0] for desc in src_cursor.description]
                        rows = src_cursor.fetchall()
                        break
                else:
                    print("⚠️  未找到包含项目数据的表")
                    return 0

            if not rows:
                print("ℹ️  没有需要导入的数据")
                return 0

            # 导入到目标数据库
            with target_conn.cursor() as tgt_cursor:
                # 构建插入语句
                insert_cols = [col for col in columns if col != 'id']
                placeholders = ', '.join(['%s'] * len(insert_cols))
                insert_sql = f"INSERT INTO project_main ({', '.join(insert_cols)}) VALUES ({placeholders})"

                imported_count = 0
                skipped_count = 0

                for row in rows:
                    try:
                        # 转换为字典
                        row_dict = dict(zip(columns, row))
                        
                        # 构建插入值
                        values = []
                        for col in insert_cols:
                            value = row_dict.get(col)
                            # 处理日期时间格式
                            if isinstance(value, datetime):
                                value = value.strftime('%Y-%m-%d %H:%M:%S')
                            values.append(value)

                        tgt_cursor.execute(insert_sql, values)
                        imported_count += 1
                    except pymysql.IntegrityError as e:
                        if 'Duplicate entry' in str(e):
                            skipped_count += 1
                            # print(f"跳过重复数据: {row_dict.get('project_name', row_dict.get('id'))}")
                        else:
                            print(f"❌ 插入数据失败: {str(e)}")
                    except Exception as e:
                        print(f"❌ 处理数据失败: {str(e)}")

                target_conn.commit()
                print(f"\n✅ 成功导入 {imported_count} 条项目主表数据")
                if skipped_count > 0:
                    print(f"⏭️  跳过重复数据 {skipped_count} 条")

                return imported_count

    except Exception as e:
        print(f"❌ 导入项目主表失败: {str(e)}")
        target_conn.rollback()
        return 0


def import_project_info(source_conn, target_conn):
    """导入项目信息表数据"""
    print("\n" + "=" * 60)
    print("开始导入项目信息表数据")
    print("=" * 60)

    try:
        with source_conn.cursor() as src_cursor:
            # 查询源数据库中的项目相关表
            src_cursor.execute("SHOW TABLES LIKE '%project%'")
            project_tables = [row[0] for row in src_cursor.fetchall()]

            # 查找包含详细项目信息的表
            target_fields = [
                'project_name', 'product_name', 'customer_name', 
                'planned_start_date', 'planned_end_date', 'project_leader'
            ]

            found_table = None
            for table in project_tables:
                if table == 'project_main':
                    continue  # 已经处理过
                src_cursor.execute(f"DESCRIBE {table}")
                fields = [row[0] for row in src_cursor.fetchall()]
                # 检查是否包含至少3个目标字段
                match_count = sum(1 for f in target_fields if f in fields)
                if match_count >= 3:
                    found_table = table
                    break

            if not found_table:
                print("⚠️  未找到包含项目详细信息的表")
                return 0

            print(f"从 {found_table} 表读取数据...")
            src_cursor.execute(f"SELECT * FROM {found_table}")
            columns = [desc[0] for desc in src_cursor.description]
            rows = src_cursor.fetchall()
            print(f"读取到 {len(rows)} 条数据")

            if not rows:
                print("ℹ️  没有需要导入的数据")
                return 0

            # 导入到目标数据库的 project 表
            with target_conn.cursor() as tgt_cursor:
                # 目标表字段（根据实际表结构）
                target_cols = [
                    'project_name', 'product_name', 'order_status', 
                    'milestone_nodes', 'planned_start_date', 'planned_end_date', 
                    'actual_completion_date', 'project_leader',
                    'exception_type', 'impact_duration', 'response_measures',
                    'user_id', 'dept_id'
                ]

                insert_sql = f"""INSERT INTO project ({', '.join(target_cols)}) 
                               VALUES ({', '.join(['%s'] * len(target_cols))})"""

                imported_count = 0
                skipped_count = 0

                for row in rows:
                    try:
                        row_dict = dict(zip(columns, row))
                        
                        # 构建插入值，映射源字段到目标字段
                        values = [
                            row_dict.get('project_name'),
                            row_dict.get('product_name'),
                            row_dict.get('order_status'),
                            row_dict.get('milestone_nodes'),
                            row_dict.get('planned_start_date'),
                            row_dict.get('planned_end_date'),
                            row_dict.get('actual_completion_date'),
                            row_dict.get('project_leader'),
                            row_dict.get('exception_type'),
                            row_dict.get('impact_duration'),
                            row_dict.get('response_measures'),
                            row_dict.get('user_id'),
                            row_dict.get('dept_id')
                        ]

                        tgt_cursor.execute(insert_sql, values)
                        imported_count += 1
                    except pymysql.IntegrityError as e:
                        if 'Duplicate entry' in str(e):
                            skipped_count += 1
                        else:
                            print(f"❌ 插入数据失败: {str(e)}")
                    except Exception as e:
                        print(f"❌ 处理数据失败: {str(e)}")

                target_conn.commit()
                print(f"\n✅ 成功导入 {imported_count} 条项目信息数据")
                if skipped_count > 0:
                    print(f"⏭️  跳过重复数据 {skipped_count} 条")

                return imported_count

    except Exception as e:
        print(f"❌ 导入项目信息表失败: {str(e)}")
        target_conn.rollback()
        return 0


def main():
    """主函数"""
    print("=" * 60)
    print("项目管理数据导入脚本")
    print("=" * 60)

    # 连接源数据库
    source_conn = connect_db(SOURCE_DB_CONFIG)
    if not source_conn:
        print("❌ 无法连接源数据库")
        return

    # 连接目标数据库
    target_conn = connect_db(TARGET_DB_CONFIG)
    if not target_conn:
        print("❌ 无法连接目标数据库")
        source_conn.close()
        return

    try:
        # 显示源数据库表信息
        get_source_tables(source_conn)

        # 导入数据
        total_imported = 0
        
        # 1. 导入项目主表
        total_imported += import_project_main(source_conn, target_conn)
        
        # 2. 导入项目信息表
        total_imported += import_project_info(source_conn, target_conn)

        print("\n" + "=" * 60)
        print(f"🎉 数据导入完成！共导入 {total_imported} 条数据")
        print("=" * 60)

    finally:
        source_conn.close()
        target_conn.close()
        print("\n✅ 数据库连接已关闭")


if __name__ == "__main__":
    main()