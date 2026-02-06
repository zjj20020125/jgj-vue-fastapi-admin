import pandas as pd
import pymysql
from pymysql import OperationalError
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')  # 忽略Excel读取的警告信息

# -------------------------- 1. 配置参数（需根据实际环境修改） --------------------------
CONFIG = {
    # Excel文件路径（若文件不在同目录，需写绝对路径，如"D:/项目计划.xls"）
    "excel_path": "D:/desktop/ruoyi-python/vue-fastapi-admin/imports/projects/excel_files/北京纵横碳化硅项目牵引变流器机械总成项目计划(1)-阳绪文.xls",  # 更新为实际文件路径
    # 数据库连接信息
    "db": {
        "host": "127.0.0.1",    # 数据库地址（如远程服务器填IP）
        "port": 3306,           # 端口号（默认3306）
        "user": "root",         # 数据库用户名
        "password": "zjj520111314",   # 数据库密码 - 根据项目信息更新
        "db_name": "fastapi_admin",  # 目标数据库名 - 根据项目信息更新
        "charset": "utf8mb4"
    },
    # 表格定位参数（关键：定位"第一类"及项目号列）
    "excel定位": {
        "第一类标识": "第一类",  # 表格中"第一类"的具体文字（可根据实际调整）
        "项目号列偏移": 1       # 项目号在"第一类最后项目号"的右侧1列（符合需求）
    }
}

# -------------------------- 2. Excel数据提取函数 --------------------------
def extract_excel_data(excel_path):
    """
    提取Excel中项目主信息（含定位项目号）和子任务数据
    返回：project_info（项目主信息字典）、subtasks（子任务列表）
    """
    # 读取Excel（支持.xls/.xlsx，header=None表示不自动识别表头）
    df = pd.read_excel(excel_path, header=None, engine="xlrd")  # .xls用xlrd，.xlsx用openpyxl
    df = df.fillna("")  # 空值填充为空白字符串，避免None值问题

    project_info = {
        "project_name": "",    # 项目名称
        "project_manager": "",  # 项目负责人
        "project_number": "",      # 目标：定位到的项目号
        "remark": "从Excel导入"
    }
    subtasks = []  # 存储子任务数据

    # -------------------------- 2.1 定位项目号（核心逻辑） --------------------------
    first_class_row_idx = None  # "第一类"所在行索引
    first_class_last_col_idx = None  # "第一类"行最后一个有值的列索引

    # 1. 找到"第一类"所在的行
    for row_idx in range(len(df)):
        row_data = df.iloc[row_idx].tolist()
        if CONFIG["excel定位"]["第一类标识"] in str(row_data):
            first_class_row_idx = row_idx
            print(f"已找到'第一类'，位于第{row_idx+1}行")
            break
    else:
        raise ValueError(f"Excel中未找到标识为'{CONFIG['excel定位']['第一类标识']}'的行，请检查定位参数")

    # 2. 找到"第一类"行最后一个有值的列（即"最后面的项目号"所在列）
    first_class_row = df.iloc[first_class_row_idx].tolist()
    for col_idx in reversed(range(len(first_class_row))):  # 倒序查找最后一个非空值
        if str(first_class_row[col_idx]).strip() != "":
            first_class_last_col_idx = col_idx
            print(f"第一类最后一个项目号位于第{col_idx+1}列，值为：{first_class_row[col_idx]}")
            break
    else:
        raise ValueError("'第一类'所在行无有效数据，无法定位项目号")

    # 3. 项目号在"最后面项目号"的右侧N列（N=项目号列偏移）
    project_number_col_idx = first_class_last_col_idx + CONFIG["excel定位"]["项目号列偏移"]
    if project_number_col_idx >= len(first_class_row):
        raise ValueError(f"项目号列（第{project_number_col_idx+1}列）超出表格范围，请调整'项目号列偏移'参数")

    project_info["project_number"] = str(first_class_row[project_number_col_idx]).strip()
    if not project_info["project_number"]:
        raise ValueError(f"定位到的项目号列为空（第{project_number_col_idx+1}列），请检查Excel数据")
    print(f"成功提取项目号：{project_info['project_number']}")

    # -------------------------- 2.2 提取项目名称和负责人（基于表格常见位置） --------------------------
    # （根据您的Excel结构调整：通常项目名称在表格前几行，此处以第1行、第2列为例，可按需修改行/列索引）
    project_info["project_name"] = str(df.iloc[0, 1]).strip()  # 第1行第2列（示例，可调整）
    project_info["project_manager"] = str(df.iloc[1, 1]).strip()  # 第2行第2列（示例，可调整）

    # 校验核心主信息
    required_main_fields = ["project_name", "project_manager", "project_number"]
    for field in required_main_fields:
        if not project_info[field]:
            raise ValueError(f"项目{field}为空，请检查Excel中{field}的位置（当前行/列索引是否正确）")
    print(f"项目主信息：{project_info}")

    # -------------------------- 2.3 提取子任务数据（基于表格结构，示例逻辑） --------------------------
    # （根据您的Excel子任务区域调整：此处假设子任务从第10行开始，列对应关系如下）
    subtask_start_row = 10  # 子任务开始行（示例，需根据实际表格调整）
    subtask_column_map = {
        "task_no": 0,      # 任务编号（第1列）
        "task_name": 1,    # 任务名称（第2列）
        "start_date": 2,   # 开始时间（第3列）
        "end_date": 3,     # 结束时间（第4列）
        "task_leader": 4,  # 任务负责人（第5列）
        "task_progress": 5 # 任务进度（第6列）
    }

    for row_idx in range(subtask_start_row, len(df)):
        row_data = df.iloc[row_idx].tolist()
        # 终止条件：当任务编号为空时，视为子任务区域结束（可调整）
        if str(row_data[subtask_column_map["task_no"]]).strip() == "":
            break

        # 清洗日期格式（转为YYYY-MM-DD，适配数据库DATE类型）
        def clean_date(date_str):
            if not str(date_str).strip() or date_str == "nan":
                return None
            try:
                return pd.to_datetime(date_str).strftime("%Y-%m-%d")
            except:
                return None

        # 组装子任务数据
        subtask = {
            "task_no": str(row_data[subtask_column_map["task_no"]]).strip(),
            "task_name": str(row_data[subtask_column_map["task_name"]]).strip(),
            "start_date": clean_date(row_data[subtask_column_map["start_date"]]),
            "end_date": clean_date(row_data[subtask_column_map["end_date"]]),
            "task_leader": str(row_data[subtask_column_map["task_leader"]]).strip(),
            "task_progress": str(row_data[subtask_column_map["task_progress"]]).strip(),
            "task_level": len(str(row_data[subtask_column_map["task_no"]]).split("."))  # 按任务编号分隔符判断层级
        }
        subtasks.append(subtask)

    print(f"成功提取子任务数量：{len(subtasks)}个")
    if not subtasks:
        print("警告：未提取到子任务数据，请检查子任务开始行和列映射是否正确")

    return project_info, subtasks

# -------------------------- 3. 数据库操作函数 --------------------------
def get_db_connection():
    """创建并返回数据库连接"""
    try:
        conn = pymysql.connect(
            host=CONFIG["db"]["host"],
            port=CONFIG["db"]["port"],
            user=CONFIG["db"]["user"],
            password=CONFIG["db"]["password"],
            db=CONFIG["db"]["db_name"],
            charset=CONFIG["db"]["charset"],
            autocommit=True  # 自动提交事务（避免手动commit）
        )
        return conn
    except OperationalError as e:
        raise ConnectionError(f"数据库连接失败：{str(e)}，请检查数据库配置参数")

def insert_project_data(project_info, subtasks):
    """插入项目主信息和子任务到数据库"""
    conn = None
    cursor = None
    try:
        # 1. 连接数据库
        conn = get_db_connection()
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        print("数据库连接成功，开始插入数据...")

        # 2. 插入项目主信息（project_main表）
        main_sql = """
            INSERT INTO project_main (project_name, project_manager, project_number, created_at, updated_at)
            VALUES (%s, %s, %s, NOW(), NOW())
            ON DUPLICATE KEY UPDATE  -- 项目号唯一，重复时更新其他字段
                project_name=%s, project_manager=%s, updated_at=NOW()
        """
        main_params = (
            project_info["project_name"], project_info["project_manager"], project_info["project_number"],
            project_info["project_name"], project_info["project_manager"]
        )
        cursor.execute(main_sql, main_params)

        # 获取项目ID（若为新增则取lastrowid，若为更新则查询）
        if cursor.rowcount == 1:
            project_id = cursor.lastrowid
            if project_id is None:  # 如果是更新操作，获取项目ID
                cursor.execute("SELECT id FROM project_main WHERE project_number=%s", (project_info["project_number"],))
                project_id = cursor.fetchone()["id"]
            print(f"项目信息已处理，project_id：{project_id}")
        else:
            cursor.execute("SELECT id FROM project_main WHERE project_number=%s", (project_info["project_number"],))
            project_id = cursor.fetchone()["id"]
            print(f"项目已存在，更新主信息，project_id：{project_id}")

        # 3. 插入子任务到project_tasks表（如果有子任务数据）
        if subtasks:
            # 先删除该项目的旧任务（避免重复数据）
            cursor.execute("DELETE FROM project_tasks WHERE project_id=%s", (project_id,))
            print(f"已删除项目{project_id}的旧任务数量：{cursor.rowcount}个")

            # 批量插入新任务
            task_sql = """
                INSERT INTO project_tasks (
                    project_id, project_serial_number, project_name, project_manager, 
                    task_name, wbs_code, planned_start_date, planned_end_date, 
                    progress, task_owner, task_status, created_at, updated_at
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
            """
            task_params = []
            for subtask in subtasks:
                task_param = (
                    project_id,                           # project_id
                    project_info["project_number"],       # project_serial_number
                    project_info["project_name"],         # project_name
                    project_info["project_manager"],      # project_manager
                    subtask["task_name"],                 # task_name
                    subtask["task_no"],                   # wbs_code (使用任务编号作为WBS代码)
                    subtask["start_date"],                # planned_start_date
                    subtask["end_date"],                  # planned_end_date
                    float(subtask["task_progress"]) if subtask["task_progress"].replace('.', '', 1).isdigit() else 0.0,  # progress
                    subtask["task_leader"],               # task_owner
                    "进行中" if float(subtask["task_progress"]) < 100 else "已完成",  # task_status
                )
                task_params.append(task_param)

            # 批量执行（效率更高）
            cursor.executemany(task_sql, task_params)
            print(f"成功插入新任务数量：{cursor.rowcount}个")
        else:
            print("无子任务数据可插入")

        # 4. 数据验证（查询插入结果）
        cursor.execute("SELECT * FROM project_main WHERE id=%s", (project_id,))
        inserted_main = cursor.fetchone()
        cursor.execute("SELECT COUNT(*) AS task_count FROM project_tasks WHERE project_id=%s", (project_id,))
        inserted_task_count = cursor.fetchone()["task_count"]

        print("\n=== 数据插入结果验证 ===")
        print(f"项目主信息：项目名={inserted_main['project_name']}，负责人={inserted_main['project_manager']}，项目号={inserted_main['project_number']}")
        print(f"任务总数：{inserted_task_count}个")
        print("数据导入完成！")

    except Exception as e:
        # 若报错，回滚事务（避免部分数据插入）
        if conn:
            conn.rollback()
        raise RuntimeError(f"数据插入失败：{str(e)}")
    finally:
        # 关闭游标和连接（避免资源泄漏）
        if cursor:
            cursor.close()
        if conn:
            conn.close()
        print("数据库连接已关闭")

# -------------------------- 4. 脚本主执行逻辑 --------------------------
if __name__ == "__main__":
    try:
        # 步骤1：提取Excel数据（含项目号定位）
        print("="*50)
        print("步骤1：开始提取Excel数据（定位项目号）")
        project_info, subtasks = extract_excel_data(CONFIG["excel_path"])

        # 步骤2：插入数据库
        print("\n" + "="*50)
        print("步骤2：开始插入数据到数据库")
        insert_project_data(project_info, subtasks)

        print("\n" + "="*50)
        print("脚本执行完成，所有操作成功！")

    except (ValueError, ConnectionError, RuntimeError) as e:
        print(f"\n脚本执行失败：{str(e)}")
    except Exception as e:
        print(f"\n未知错误：{str(e)}，请检查Excel格式或数据库配置")