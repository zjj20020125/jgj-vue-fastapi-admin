"""
数据导入脚本V2：将 jgj-project 数据库中的项目管理相关数据导入到当前项目

支持导入的数据表：
1. projects 表 -> project_main 表
2. project_details 表 -> project 表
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


def import_projects_to_project_main(source_conn, target_conn):
    """将 projects 表数据导入到 project_main 表"""
    print("\n" + "=" * 60)
    print("1. 将 projects 表导入到 project_main 表")
    print("=" * 60)

    try:
        with source_conn.cursor() as src_cursor:
            # 查询源数据
            src_cursor.execute("SELECT * FROM projects")
            columns = [desc[0] for desc in src_cursor.description]
            rows = src_cursor.fetchall()
            print(f"从 projects 表读取到 {len(rows)} 条数据")

            if not rows:
                print("ℹ️  没有需要导入的数据")
                return 0

        with target_conn.cursor() as tgt_cursor:
            # 目标表字段映射
            # projects: project_id, project_serial_number, project_name, project_manager, 
            #           planned_start_date, planned_end_date, actual_start_date, actual_end_date, project_status
            # project_main: id, created_at, updated_at, project_name, project_manager, 
            #               estimated_start_date, estimated_completion_date, project_number
            
            insert_sql = """INSERT INTO project_main 
                           (project_name, project_manager, estimated_start_date, 
                            estimated_completion_date, project_number)
                           VALUES (%s, %s, %s, %s, %s)"""

            imported_count = 0
            skipped_count = 0

            for row in rows:
                try:
                    row_dict = dict(zip(columns, row))
                    
                    # 映射字段
                    project_name = row_dict.get('project_name', '')
                    project_manager = row_dict.get('project_manager', '')
                    planned_start_date = row_dict.get('planned_start_date')
                    planned_end_date = row_dict.get('planned_end_date')
                    project_number = row_dict.get('project_serial_number', '') or f"PRJ-{row_dict['project_id']}"

                    # 确保必填字段不为空
                    if not project_name:
                        print(f"⏭️  跳过：项目名称为空")
                        skipped_count += 1
                        continue
                    if not project_manager:
                        project_manager = '未知'
                    if not project_number:
                        project_number = f"PRJ-{row_dict['project_id']}"

                    values = [
                        project_name,
                        project_manager,
                        planned_start_date,
                        planned_end_date,
                        project_number
                    ]

                    tgt_cursor.execute(insert_sql, values)
                    imported_count += 1

                except pymysql.IntegrityError as e:
                    if 'Duplicate entry' in str(e):
                        skipped_count += 1
                        # print(f"⏭️  跳过重复数据: {row_dict.get('project_name')}")
                    else:
                        print(f"❌ 插入数据失败: {str(e)}")
                except Exception as e:
                    print(f"❌ 处理数据失败: {str(e)}")

            target_conn.commit()
            print(f"\n✅ 成功导入 {imported_count} 条项目主表数据")
            if skipped_count > 0:
                print(f"⏭️  跳过 {skipped_count} 条数据（重复或无效）")

            return imported_count

    except Exception as e:
        print(f"❌ 导入项目主表失败: {str(e)}")
        target_conn.rollback()
        return 0


def import_project_details_to_project(source_conn, target_conn):
    """将 project_details 表数据导入到 project 表"""
    print("\n" + "=" * 60)
    print("2. 将 project_details 表导入到 project 表")
    print("=" * 60)

    try:
        with source_conn.cursor() as src_cursor:
            # 查询源数据
            src_cursor.execute("SELECT * FROM project_details")
            columns = [desc[0] for desc in src_cursor.description]
            rows = src_cursor.fetchall()
            print(f"从 project_details 表读取到 {len(rows)} 条数据")

            if not rows:
                print("ℹ️  没有需要导入的数据")
                return 0

        with target_conn.cursor() as tgt_cursor:
            # 目标表字段映射
            # project_details: detail_id, project_serial_number, project_name, project_manager, task_info
            # project: id, created_at, updated_at, project_name, product_name, order_status, 
            #          milestone_nodes, planned_start_date, planned_end_date, actual_completion_date,
            #          project_leader, exception_type, impact_duration, response_measures, user_id, dept_id
            
            insert_sql = """INSERT INTO project 
                           (project_name, product_name, order_status, milestone_nodes, 
                            project_leader)
                           VALUES (%s, %s, %s, %s, %s)"""

            imported_count = 0
            skipped_count = 0

            for row in rows:
                try:
                    row_dict = dict(zip(columns, row))
                    
                    # 映射字段
                    project_name = row_dict.get('project_name', '')
                    project_manager = row_dict.get('project_manager', '')
                    task_info = row_dict.get('task_info')

                    # 确保必填字段不为空
                    if not project_name:
                        print(f"⏭️  跳过：项目名称为空")
                        skipped_count += 1
                        continue

                    # product_name 在源表中不存在，使用项目名称作为产品名称
                    product_name = project_name  # 或使用默认值

                    values = [
                        project_name,
                        product_name,  # 使用项目名称作为产品名称
                        '正常',  # order_status 默认值
                        task_info,  # 作为 milestone_nodes
                        project_manager  # project_leader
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
                print(f"⏭️  跳过 {skipped_count} 条数据（重复或无效）")

            return imported_count

    except Exception as e:
        print(f"❌ 导入项目信息表失败: {str(e)}")
        target_conn.rollback()
        return 0


def main():
    """主函数"""
    print("=" * 60)
    print("项目管理数据导入脚本 V2")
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
        # 导入数据
        total_imported = 0
        
        # 1. 导入项目主表
        total_imported += import_projects_to_project_main(source_conn, target_conn)
        
        # 2. 导入项目信息表
        total_imported += import_project_details_to_project(source_conn, target_conn)

        print("\n" + "=" * 60)
        print(f"🎉 数据导入完成！共导入 {total_imported} 条数据")
        print("=" * 60)

    finally:
        source_conn.close()
        target_conn.close()
        print("\n✅ 数据库连接已关闭")


if __name__ == "__main__":
    main()