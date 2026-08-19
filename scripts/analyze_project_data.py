"""
分析项目管理数据，找出可用于项目总览页面的内容
"""
import pymysql

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'zjj520111314',
    'database': 'fastapi_admin',
    'charset': 'utf8mb4'
}


def connect_db():
    """连接数据库"""
    try:
        conn = pymysql.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        print(f"❌ 连接数据库失败: {str(e)}")
        return None


def analyze_project_main(conn):
    """分析项目主表数据"""
    print("=" * 70)
    print("📊 项目主表 (project_main) 数据分析")
    print("=" * 70)

    try:
        with conn.cursor() as cursor:
            # 1. 项目总数
            cursor.execute("SELECT COUNT(*) FROM project_main")
            total = cursor.fetchone()[0]
            print(f"📈 项目总数: {total}")

            # 2. 项目状态分布
            print("\n📋 项目状态分布:")
            cursor.execute("SELECT project_status, COUNT(*) as count FROM project_main GROUP BY project_status")
            status_dist = cursor.fetchall()
            for status, count in status_dist:
                print(f"   - {status}: {count} 个 ({round(count/total*100, 1)}%)")

            # 3. 项目经理分布（取前10）
            print("\n👤 项目经理分布 (前10):")
            cursor.execute("SELECT project_manager, COUNT(*) as count FROM project_main GROUP BY project_manager ORDER BY count DESC LIMIT 10")
            managers = cursor.fetchall()
            for manager, count in managers:
                print(f"   - {manager}: {count} 个项目")

            # 4. 项目时间范围
            print("\n📅 项目时间范围:")
            cursor.execute("SELECT MIN(estimated_start_date), MAX(estimated_completion_date) FROM project_main")
            min_date, max_date = cursor.fetchone()
            print(f"   - 最早开始: {min_date}")
            print(f"   - 最晚完成: {max_date}")

    except Exception as e:
        print(f"❌ 分析失败: {str(e)}")


def analyze_project_tasks(conn):
    """分析项目任务表数据"""
    print("\n" + "=" * 70)
    print("📊 项目任务表 (project_tasks) 数据分析")
    print("=" * 70)

    try:
        with conn.cursor() as cursor:
            # 1. 任务总数
            cursor.execute("SELECT COUNT(*) FROM project_tasks")
            total = cursor.fetchone()[0]
            print(f"📈 任务总数: {total}")

            # 2. 任务状态分布
            print("\n📋 任务状态分布:")
            cursor.execute("SELECT task_status, COUNT(*) as count FROM project_tasks GROUP BY task_status")
            status_dist = cursor.fetchall()
            for status, count in status_dist:
                print(f"   - {status}: {count} 个 ({round(count/total*100, 1)}%)")

            # 3. 任务进度分布
            print("\n📊 任务进度分布:")
            cursor.execute("""
                SELECT 
                    CASE 
                        WHEN progress = 0 THEN '未开始'
                        WHEN progress > 0 AND progress < 100 THEN '进行中'
                        WHEN progress = 100 THEN '已完成'
                        ELSE '未知'
                    END as progress_category,
                    COUNT(*) as count
                FROM project_tasks
                GROUP BY progress_category
            """)
            progress_dist = cursor.fetchall()
            for category, count in progress_dist:
                print(f"   - {category}: {count} 个 ({round(count/total*100, 1)}%)")

            # 4. 任务负责人分布（取前10）
            print("\n👤 任务负责人分布 (前10):")
            cursor.execute("SELECT task_owner, COUNT(*) as count FROM project_tasks GROUP BY task_owner ORDER BY count DESC LIMIT 10")
            owners = cursor.fetchall()
            for owner, count in owners:
                print(f"   - {owner}: {count} 个任务")

            # 5. 平均进度
            cursor.execute("SELECT AVG(progress) FROM project_tasks WHERE progress IS NOT NULL")
            avg_progress = cursor.fetchone()[0]
            print(f"\n📉 平均任务进度: {round(avg_progress, 1)}%")

    except Exception as e:
        print(f"❌ 分析失败: {str(e)}")


def analyze_project_tasks_split(conn):
    """分析项目任务分拆表数据"""
    print("\n" + "=" * 70)
    print("📊 项目任务分拆表 (project_tasks_split) 数据分析")
    print("=" * 70)

    try:
        with conn.cursor() as cursor:
            # 1. 拆分任务总数
            cursor.execute("SELECT COUNT(*) FROM project_tasks_split")
            total = cursor.fetchone()[0]
            print(f"📈 拆分任务总数: {total}")

            # 2. 拆分任务状态分布
            print("\n📋 拆分任务状态分布:")
            cursor.execute("SELECT task_status, COUNT(*) as count FROM project_tasks_split GROUP BY task_status")
            status_dist = cursor.fetchall()
            for status, count in status_dist:
                print(f"   - {status}: {count} 个 ({round(count/total*100, 1)}%)")

            # 3. 原始任务被拆分次数分布
            print("\n🔀 原始任务拆分次数分布:")
            cursor.execute("SELECT original_task_id, COUNT(*) as split_count FROM project_tasks_split GROUP BY original_task_id ORDER BY split_count DESC LIMIT 5")
            splits = cursor.fetchall()
            print(f"   前5个被拆分最多的任务:")
            for task_id, split_count in splits:
                print(f"   - 任务ID {task_id}: 拆分为 {split_count} 个子任务")

    except Exception as e:
        print(f"❌ 分析失败: {str(e)}")


def suggest_dashboard_content():
    """根据数据分析结果，建议项目总览页面内容"""
    print("\n" + "=" * 70)
    print("💡 项目总览页面内容建议")
    print("=" * 70)

    suggestions = [
        {
            "模块": "📊 统计卡片",
            "内容": [
                "项目总数",
                "进行中项目数",
                "已完成项目数",
                "任务总数",
                "任务完成率",
                "平均进度"
            ],
            "数据源": ["project_main", "project_tasks"]
        },
        {
            "模块": "📈 项目状态分布",
            "内容": [
                "饼图：各状态项目占比",
                "柱状图：各状态项目数量"
            ],
            "数据源": ["project_main"]
        },
        {
            "模块": "👤 负责人看板",
            "内容": [
                "项目经理项目数量排名",
                "任务负责人任务数量排名"
            ],
            "数据源": ["project_main", "project_tasks"]
        },
        {
            "模块": "📋 任务概览",
            "内容": [
                "任务状态分布",
                "任务进度分布",
                "近期任务时间线"
            ],
            "数据源": ["project_tasks", "project_tasks_split"]
        },
        {
            "模块": "🔥 项目进度排行榜",
            "内容": [
                "进度最快的项目",
                "进度最慢的项目",
                "延期风险项目预警"
            ],
            "数据源": ["project_tasks", "project_main"]
        },
        {
            "模块": "📅 时间线视图",
            "内容": [
                "项目计划时间线",
                "里程碑节点展示"
            ],
            "数据源": ["project_main"]
        }
    ]

    for item in suggestions:
        print(f"\n{item['模块']}")
        print("-" * 40)
        for content in item['内容']:
            print(f"   • {content}")
        print(f"   数据源: {', '.join(item['数据源'])}")


def main():
    """主函数"""
    print("=" * 70)
    print("项目管理数据分析报告")
    print("=" * 70)

    conn = connect_db()
    if not conn:
        return

    try:
        # 分析各表数据
        analyze_project_main(conn)
        analyze_project_tasks(conn)
        analyze_project_tasks_split(conn)

        # 给出内容建议
        suggest_dashboard_content()

    finally:
        conn.close()
        print("\n✅ 分析完成！")


if __name__ == "__main__":
    main()