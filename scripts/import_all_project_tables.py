"""
完整数据导入脚本：将 jgj-project 数据库中所有项目管理相关的表导入到当前项目

导入的表：
1. projects -> project_main
2. project_details -> project_details (新建)
3. project_tasks -> project_tasks (新建)
4. project_tasks_split -> project_tasks_split (新建)
5. project_health_daily_stats -> project_health_daily_stats (新建)
"""
import pymysql
import os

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

# 需要导入的表列表
TABLES_TO_IMPORT = [
    'projects',
    'project_details',
    'project_tasks',
    'project_tasks_split',
    'project_health_daily_stats'
]


def connect_db(config):
    """连接数据库"""
    try:
        conn = pymysql.connect(**config)
        print(f"✅ 成功连接数据库: {config['database']}")
        return conn
    except Exception as e:
        print(f"❌ 连接数据库失败: {str(e)}")
        return None


def get_table_structure(conn, table_name):
    """获取表结构"""
    try:
        with conn.cursor() as cursor:
            cursor.execute(f"DESCRIBE {table_name}")
            columns = []
            for row in cursor.fetchall():
                columns.append({
                    'name': row[0],
                    'type': row[1],
                    'null': row[2],
                    'key': row[3],
                    'default': row[4],
                    'extra': row[5]
                })
            return columns
    except Exception as e:
        print(f"❌ 获取表结构失败: {str(e)}")
        return []


def create_table_if_not_exists(target_conn, table_name, source_columns):
    """如果表不存在则创建"""
    try:
        with target_conn.cursor() as cursor:
            # 检查表是否存在
            cursor.execute(f"SHOW TABLES LIKE '{table_name}'")
            if cursor.fetchone():
                print(f"ℹ️  表 {table_name} 已存在，跳过创建")
                return True

            # 创建表
            create_columns = []
            primary_keys = []
            
            for col in source_columns:
                col_def = f"`{col['name']}` {col['type']}"
                
                # 处理 NOT NULL
                if col['null'] == 'NO':
                    col_def += ' NOT NULL'
                
                # 处理默认值（跳过 DEFAULT_GENERATED 这种特殊标记）
                if col['default'] and col['default'] != 'DEFAULT_GENERATED':
                    # 处理字符串默认值
                    if isinstance(col['default'], str) and not col['default'].upper() in ('CURRENT_TIMESTAMP', 'NULL'):
                        col_def += f" DEFAULT '{col['default']}'"
                    else:
                        col_def += f" DEFAULT {col['default']}"
                
                # 处理额外信息（跳过 DEFAULT_GENERATED）
                if col['extra']:
                    extra_parts = col['extra'].split()
                    filtered_parts = [p for p in extra_parts if p != 'DEFAULT_GENERATED']
                    if filtered_parts:
                        col_def += ' ' + ' '.join(filtered_parts)
                
                # 记录主键
                if col['key'] == 'PRI':
                    primary_keys.append(col['name'])
                
                create_columns.append(col_def)
            
            # 添加主键约束
            if primary_keys:
                create_columns.append(f"PRIMARY KEY ({', '.join([f'`{pk}`' for pk in primary_keys])})")

            create_sql = f"CREATE TABLE `{table_name}` ({', '.join(create_columns)}) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"
            cursor.execute(create_sql)
            print(f"✅ 创建表 {table_name} 成功")
            return True

    except Exception as e:
        print(f"❌ 创建表 {table_name} 失败: {str(e)}")
        return False


def import_table_data(source_conn, target_conn, table_name):
    """导入单个表的数据"""
    print(f"\n📥 正在导入 {table_name} 表...")

    try:
        # 获取源表数据
        with source_conn.cursor() as src_cursor:
            src_cursor.execute(f"SELECT * FROM {table_name}")
            columns = [desc[0] for desc in src_cursor.description]
            rows = src_cursor.fetchall()
            print(f"   读取到 {len(rows)} 条数据")

            if not rows:
                print(f"   ℹ️  没有需要导入的数据")
                return 0

        # 导入到目标表
        with target_conn.cursor() as tgt_cursor:
            placeholders = ', '.join(['%s'] * len(columns))
            insert_sql = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders})"

            imported_count = 0
            skipped_count = 0

            for row in rows:
                try:
                    tgt_cursor.execute(insert_sql, row)
                    imported_count += 1
                except pymysql.IntegrityError as e:
                    if 'Duplicate entry' in str(e):
                        skipped_count += 1
                    else:
                        print(f"   ❌ 插入数据失败: {str(e)}")
                except Exception as e:
                    print(f"   ❌ 处理数据失败: {str(e)}")

            target_conn.commit()
            print(f"   ✅ 成功导入 {imported_count} 条数据")
            if skipped_count > 0:
                print(f"   ⏭️  跳过 {skipped_count} 条重复数据")

            return imported_count

    except Exception as e:
        print(f"❌ 导入表 {table_name} 失败: {str(e)}")
        target_conn.rollback()
        return 0


def import_projects_to_project_main(source_conn, target_conn):
    """将 projects 表数据导入到 project_main 表（特殊处理）"""
    print("\n📥 正在将 projects 表导入到 project_main 表...")

    try:
        with source_conn.cursor() as src_cursor:
            src_cursor.execute("SELECT * FROM projects")
            columns = [desc[0] for desc in src_cursor.description]
            rows = src_cursor.fetchall()
            print(f"   读取到 {len(rows)} 条数据")

            if not rows:
                print(f"   ℹ️  没有需要导入的数据")
                return 0

        with target_conn.cursor() as tgt_cursor:
            insert_sql = """INSERT INTO project_main 
                           (project_name, project_manager, estimated_start_date, 
                            estimated_completion_date, project_number)
                           VALUES (%s, %s, %s, %s, %s)"""

            imported_count = 0
            skipped_count = 0

            for row in rows:
                try:
                    row_dict = dict(zip(columns, row))
                    
                    project_name = row_dict.get('project_name', '')
                    project_manager = row_dict.get('project_manager', '未知')
                    planned_start_date = row_dict.get('planned_start_date')
                    planned_end_date = row_dict.get('planned_end_date')
                    project_number = row_dict.get('project_serial_number', '') or f"PRJ-{row_dict['project_id']}"

                    if not project_name:
                        skipped_count += 1
                        continue
                    if not project_number:
                        project_number = f"PRJ-{row_dict['project_id']}"

                    values = [project_name, project_manager, planned_start_date, planned_end_date, project_number]
                    tgt_cursor.execute(insert_sql, values)
                    imported_count += 1

                except pymysql.IntegrityError as e:
                    if 'Duplicate entry' in str(e):
                        skipped_count += 1
                    else:
                        print(f"   ❌ 插入数据失败: {str(e)}")
                except Exception as e:
                    print(f"   ❌ 处理数据失败: {str(e)}")

            target_conn.commit()
            print(f"   ✅ 成功导入 {imported_count} 条数据")
            if skipped_count > 0:
                print(f"   ⏭️  跳过 {skipped_count} 条数据")

            return imported_count

    except Exception as e:
        print(f"❌ 导入失败: {str(e)}")
        target_conn.rollback()
        return 0


def main():
    """主函数"""
    print("=" * 70)
    print("完整项目管理数据导入脚本")
    print("=" * 70)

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
        total_imported = 0

        # 1. 特殊处理：projects -> project_main
        total_imported += import_projects_to_project_main(source_conn, target_conn)

        # 2. 导入其他项目相关表（直接复制）
        for table_name in TABLES_TO_IMPORT[1:]:  # 跳过 projects，已处理
            # 获取源表结构
            source_columns = get_table_structure(source_conn, table_name)
            if not source_columns:
                print(f"⚠️  无法获取 {table_name} 表结构，跳过")
                continue

            # 创建目标表（如果不存在）
            if not create_table_if_not_exists(target_conn, table_name, source_columns):
                continue

            # 导入数据
            total_imported += import_table_data(source_conn, target_conn, table_name)

        print("\n" + "=" * 70)
        print(f"🎉 数据导入完成！共导入 {total_imported} 条数据")
        print("=" * 70)

    finally:
        source_conn.close()
        target_conn.close()
        print("\n✅ 数据库连接已关闭")


if __name__ == "__main__":
    main()