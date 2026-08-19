"""
通用数据库表导入脚本

功能：
1. 从源数据库复制表结构和数据到目标数据库
2. 支持指定单个或多个表进行导入
3. 支持自动创建目标表（如果不存在）
4. 自动处理重复数据（跳过或更新）
5. 支持批量导入模式，提高导入效率
6. 提供详细的日志输出和导入统计

使用方式：
python scripts/import_db_table.py --source-db source_db_name --target-db target_db_name --tables table1 table2 table3
python scripts/import_db_table.py --config config.json
"""
import pymysql
import argparse
import json
import os
import time
from datetime import datetime


class DatabaseImporter:
    def __init__(self, source_config, target_config):
        self.source_config = source_config
        self.target_config = target_config
        self.source_conn = None
        self.target_conn = None

    def connect_db(self, config):
        """连接数据库"""
        try:
            conn = pymysql.connect(
                host=config['host'],
                port=config['port'],
                user=config['user'],
                password=config['password'],
                database=config['database'],
                charset=config.get('charset', 'utf8mb4'),
                cursorclass=pymysql.cursors.DictCursor
            )
            print(f"✅ 成功连接数据库: {config['database']}")
            return conn
        except Exception as e:
            print(f"❌ 连接数据库 {config['database']} 失败: {str(e)}")
            return None

    def connect(self):
        """连接源数据库和目标数据库"""
        self.source_conn = self.connect_db(self.source_config)
        self.target_conn = self.connect_db(self.target_config)
        return self.source_conn is not None and self.target_conn is not None

    def disconnect(self):
        """断开数据库连接"""
        if self.source_conn:
            self.source_conn.close()
            print("✅ 源数据库连接已关闭")
        if self.target_conn:
            self.target_conn.close()
            print("✅ 目标数据库连接已关闭")

    def get_table_structure(self, conn, table_name):
        """获取表结构信息"""
        try:
            with conn.cursor() as cursor:
                cursor.execute(f"DESCRIBE `{table_name}`")
                columns = []
                for row in cursor.fetchall():
                    columns.append({
                        'name': row['Field'],
                        'type': row['Type'],
                        'null': row['Null'],
                        'key': row['Key'],
                        'default': row['Default'],
                        'extra': row['Extra']
                    })
                return columns
        except Exception as e:
            print(f"❌ 获取表 {table_name} 结构失败: {str(e)}")
            return []

    def get_all_tables(self, conn):
        """获取数据库中所有表"""
        try:
            with conn.cursor() as cursor:
                cursor.execute("SHOW TABLES")
                tables = [list(row.values())[0] for row in cursor.fetchall()]
                return tables
        except Exception as e:
            print(f"❌ 获取表列表失败: {str(e)}")
            return []

    def create_table_if_not_exists(self, table_name, source_columns):
        """如果目标表不存在则创建"""
        try:
            with self.target_conn.cursor() as cursor:
                cursor.execute(f"SHOW TABLES LIKE '{table_name}'")
                if cursor.fetchone():
                    print(f"ℹ️  目标表 `{table_name}` 已存在，跳过创建")
                    return True

                create_columns = []
                primary_keys = []
                auto_increment_col = None

                for col in source_columns:
                    col_def = f"`{col['name']}` {col['type']}"

                    if col['null'] == 'NO':
                        col_def += ' NOT NULL'

                    if col['default'] is not None:
                        if col['default'] == 'CURRENT_TIMESTAMP':
                            col_def += ' DEFAULT CURRENT_TIMESTAMP'
                        elif isinstance(col['default'], str):
                            if col['default'].upper() == 'NULL':
                                col_def += ' DEFAULT NULL'
                            else:
                                col_def += f" DEFAULT '{col['default']}'"
                        else:
                            col_def += f" DEFAULT {col['default']}"

                    if col['extra']:
                        extra_parts = col['extra'].split()
                        filtered_parts = [p for p in extra_parts if p != 'DEFAULT_GENERATED']
                        if filtered_parts:
                            col_def += ' ' + ' '.join(filtered_parts)
                        if 'auto_increment' in col['extra'].lower():
                            auto_increment_col = col['name']

                    if col['key'] == 'PRI':
                        primary_keys.append(col['name'])

                    create_columns.append(col_def)

                if primary_keys:
                    pk_str = ', '.join([f'`{pk}`' for pk in primary_keys])
                    create_columns.append(f"PRIMARY KEY ({pk_str})")

                create_sql = f"CREATE TABLE `{table_name}` ({', '.join(create_columns)}) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci"
                cursor.execute(create_sql)
                print(f"✅ 成功创建目标表 `{table_name}`")
                return True

        except Exception as e:
            print(f"❌ 创建目标表 `{table_name}` 失败: {str(e)}")
            return False

    def get_table_row_count(self, conn, table_name):
        """获取表的行数"""
        try:
            with conn.cursor() as cursor:
                cursor.execute(f"SELECT COUNT(*) as count FROM `{table_name}`")
                result = cursor.fetchone()
                return result['count'] if result else 0
        except Exception as e:
            print(f"❌ 获取表 `{table_name}` 行数失败: {str(e)}")
            return 0

    def import_table_data(self, table_name, batch_size=1000, skip_duplicates=True, update_on_duplicate=False):
        """导入单个表的数据"""
        print(f"\n{'='*60}")
        print(f"📥 正在导入表: `{table_name}`")
        print(f"{'='*60}")

        start_time = time.time()
        source_count = self.get_table_row_count(self.source_conn, table_name)
        print(f"📊 源表数据量: {source_count} 条")

        if source_count == 0:
            print("ℹ️  源表没有数据，跳过")
            return {'imported': 0, 'skipped': 0, 'updated': 0, 'errors': 0}

        source_columns = self.get_table_structure(self.source_conn, table_name)
        if not source_columns:
            print(f"❌ 无法获取源表 `{table_name}` 结构")
            return {'imported': 0, 'skipped': 0, 'updated': 0, 'errors': 0}

        if not self.create_table_if_not_exists(table_name, source_columns):
            return {'imported': 0, 'skipped': 0, 'updated': 0, 'errors': 0}

        column_names = [col['name'] for col in source_columns]
        primary_keys = [col['name'] for col in source_columns if col['key'] == 'PRI']

        try:
            with self.source_conn.cursor() as src_cursor:
                src_cursor.execute(f"SELECT * FROM `{table_name}`")

                imported_count = 0
                skipped_count = 0
                updated_count = 0
                errors_count = 0
                batch_count = 0

                while True:
                    rows = src_cursor.fetchmany(batch_size)
                    if not rows:
                        break

                    batch_count += 1
                    current_batch_imported = 0

                    with self.target_conn.cursor() as tgt_cursor:
                        placeholders = ', '.join(['%s'] * len(column_names))
                        col_str = ', '.join([f'`{col}`' for col in column_names])

                        if update_on_duplicate and primary_keys:
                            update_set = ', '.join([f'`{col}` = VALUES(`{col}`)' for col in column_names if col not in primary_keys])
                            insert_sql = f"INSERT INTO `{table_name}` ({col_str}) VALUES ({placeholders}) ON DUPLICATE KEY UPDATE {update_set}"
                        else:
                            insert_sql = f"INSERT INTO `{table_name}` ({col_str}) VALUES ({placeholders})"

                        for row in rows:
                            try:
                                values = tuple(row[col] for col in column_names)
                                tgt_cursor.execute(insert_sql, values)

                                if update_on_duplicate and tgt_cursor.rowcount == 2:
                                    updated_count += 1
                                else:
                                    current_batch_imported += 1

                            except pymysql.IntegrityError as e:
                                if 'Duplicate entry' in str(e):
                                    if skip_duplicates:
                                        skipped_count += 1
                                    else:
                                        errors_count += 1
                                        print(f"   ❌ 重复数据错误: {str(e)[:100]}")
                                else:
                                    errors_count += 1
                                    print(f"   ❌ 完整性错误: {str(e)[:100]}")
                            except Exception as e:
                                errors_count += 1
                                print(f"   ❌ 数据处理错误: {str(e)[:100]}")

                        self.target_conn.commit()
                        imported_count += current_batch_imported

                    progress = min(100, int((imported_count + skipped_count + updated_count) / source_count * 100))
                    print(f"   批次 {batch_count}: 导入 {current_batch_imported} 条, 进度 [{progress}%]")

            elapsed_time = time.time() - start_time
            print(f"\n{'='*60}")
            print(f"📊 表 `{table_name}` 导入完成")
            print(f"   导入: {imported_count} 条")
            print(f"   更新: {updated_count} 条")
            print(f"   跳过: {skipped_count} 条")
            print(f"   错误: {errors_count} 条")
            print(f"   耗时: {elapsed_time:.2f} 秒")

            return {
                'imported': imported_count,
                'updated': updated_count,
                'skipped': skipped_count,
                'errors': errors_count
            }

        except Exception as e:
            print(f"❌ 导入表 `{table_name}` 失败: {str(e)}")
            self.target_conn.rollback()
            return {'imported': 0, 'skipped': 0, 'updated': 0, 'errors': 1}

    def import_tables(self, table_names=None, batch_size=1000, skip_duplicates=True, update_on_duplicate=False):
        """导入多个表的数据"""
        if table_names is None:
            table_names = self.get_all_tables(self.source_conn)
            print(f"\n📋 源数据库中的表: {table_names}")

        total_stats = {
            'tables': 0,
            'imported': 0,
            'updated': 0,
            'skipped': 0,
            'errors': 0
        }

        for table_name in table_names:
            print(f"\n{'#'*80}")
            print(f"处理表: {table_name}")
            print(f"{'#'*80}")

            stats = self.import_table_data(
                table_name,
                batch_size=batch_size,
                skip_duplicates=skip_duplicates,
                update_on_duplicate=update_on_duplicate
            )

            total_stats['tables'] += 1
            total_stats['imported'] += stats['imported']
            total_stats['updated'] += stats['updated']
            total_stats['skipped'] += stats['skipped']
            total_stats['errors'] += stats['errors']

        return total_stats


def load_config_from_file(config_file):
    """从文件加载配置"""
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
        return config.get('source'), config.get('target')
    except Exception as e:
        print(f"❌ 加载配置文件失败: {str(e)}")
        return None, None


def generate_config_template():
    """生成配置文件模板"""
    template = {
        "source": {
            "host": "localhost",
            "port": 3306,
            "user": "root",
            "password": "your_password",
            "database": "source_database",
            "charset": "utf8mb4"
        },
        "target": {
            "host": "localhost",
            "port": 3306,
            "user": "root",
            "password": "your_password",
            "database": "target_database",
            "charset": "utf8mb4"
        },
        "tables": ["table1", "table2", "table3"],
        "batch_size": 1000,
        "skip_duplicates": True,
        "update_on_duplicate": False
    }
    return template


def main():
    parser = argparse.ArgumentParser(description='通用数据库表导入脚本')
    parser.add_argument('--source-db', help='源数据库名称')
    parser.add_argument('--target-db', help='目标数据库名称')
    parser.add_argument('--tables', nargs='+', help='要导入的表列表（可选，不指定则导入所有表）')
    parser.add_argument('--batch-size', type=int, default=1000, help='批量导入大小')
    parser.add_argument('--skip-duplicates', action='store_true', default=True, help='跳过重复数据')
    parser.add_argument('--update-on-duplicate', action='store_true', default=False, help='重复时更新数据')
    parser.add_argument('--config', help='配置文件路径（JSON格式）')
    parser.add_argument('--generate-config', action='store_true', help='生成配置文件模板')

    args = parser.parse_args()

    if args.generate_config:
        template = generate_config_template()
        config_file = 'import_config_template.json'
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(template, f, indent=4, ensure_ascii=False)
        print(f"✅ 配置文件模板已生成: {config_file}")
        return

    default_config = {
        'host': 'localhost',
        'port': 3306,
        'user': 'root',
        'password': 'zjj520111314',
        'charset': 'utf8mb4'
    }

    if args.config:
        source_config, target_config = load_config_from_file(args.config)
        if not source_config or not target_config:
            return
    else:
        if not args.source_db or not args.target_db:
            print("❌ 请指定源数据库和目标数据库，或使用 --config 指定配置文件")
            parser.print_help()
            return

        source_config = default_config.copy()
        source_config['database'] = args.source_db

        target_config = default_config.copy()
        target_config['database'] = args.target_db

    print(f"{'='*80}")
    print("通用数据库表导入脚本")
    print(f"{'='*80}")
    print(f"📅 执行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🔄 源数据库: {source_config['host']}:{source_config['port']}/{source_config['database']}")
    print(f"🎯 目标数据库: {target_config['host']}:{target_config['port']}/{target_config['database']}")
    print(f"📦 批量大小: {args.batch_size}")
    print(f"⏭️  跳过重复: {'是' if args.skip_duplicates else '否'}")
    print(f"🔄 重复更新: {'是' if args.update_on_duplicate else '否'}")

    importer = DatabaseImporter(source_config, target_config)

    if not importer.connect():
        print("❌ 无法连接数据库，退出")
        return

    try:
        stats = importer.import_tables(
            table_names=args.tables,
            batch_size=args.batch_size,
            skip_duplicates=args.skip_duplicates,
            update_on_duplicate=args.update_on_duplicate
        )

        print(f"\n{'='*80}")
        print("🎉 数据导入完成！")
        print(f"{'='*80}")
        print(f"📊 统计信息:")
        print(f"   处理表数: {stats['tables']}")
        print(f"   导入数据: {stats['imported']} 条")
        print(f"   更新数据: {stats['updated']} 条")
        print(f"   跳过数据: {stats['skipped']} 条")
        print(f"   错误数据: {stats['errors']} 条")

    finally:
        importer.disconnect()


if __name__ == "__main__":
    main()