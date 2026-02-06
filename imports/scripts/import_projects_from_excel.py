#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
从Excel文件批量导入项目信息到数据库
"""
import os
import sys
import pandas as pd
from pathlib import Path
from datetime import datetime
import asyncio

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from tortoise import Tortoise
from app.settings.config import settings
from app.models.project import Project  # 假设项目模型在project.py中


async def init_db():
    """初始化数据库连接"""
    await Tortoise.init(config=settings.TORTOISE_ORM)


def validate_file(file_path):
    """验证Excel或CSV文件格式和必需字段"""
    try:
        file_ext = file_path.suffix.lower()
        
        if file_ext in ['.xlsx', '.xls']:
            df = pd.read_excel(file_path)
        elif file_ext == '.csv':
            df = pd.read_csv(file_path, encoding='utf-8')
        else:
            raise ValueError(f"不支持的文件格式: {file_ext}")
        
        required_columns = [
            'project_name',      # 项目名称
            'product_name',      # 产品名称
            'customer_name',     # 客户名称
            'project_leader',    # 项目负责人
            'planned_start_date', # 计划开始时间
            'planned_end_date',   # 计划结束时间
            'status'             # 项目状态 (映射到exception_type)
        ]
        
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            print(f"警告: 缺少必要列: {missing_columns}")
        
        return df
    except Exception as e:
        print(f"验证文件失败 {file_path}: {str(e)}")
        return None


async def import_single_file(file_path):
    """导入单个Excel或CSV文件到数据库"""
    print(f"开始处理文件: {file_path}")
    
    df = validate_file(file_path)
    if df is None:
        return False
    
    imported_count = 0
    failed_records = []
    
    for index, row in df.iterrows():
        try:
            # 检查项目是否已存在（根据项目名称判断）
            existing_project = await Project.get_or_none(project_name=row['project_name'])
            
            if existing_project:
                print(f"项目已存在，跳过: {row['project_name']}")
                continue
            
            # 创建新的项目记录，映射CSV字段到数据库字段
            project = await Project.create(
                project_name=row['project_name'],
                product_name=row.get('product_name', ''),
                customer_name=row.get('customer_name', ''),
                project_leader=row.get('project_leader', ''),
                planned_start_date=row.get('planned_start_date'),
                planned_end_date=row.get('planned_end_date'),
                exception_type=row.get('status', ''),  # 映射status到exception_type
                order_status=row.get('order_status', ''),
                actual_completion_date=row.get('actual_completion_date'),
                impact_duration=row.get('impact_duration', ''),
                response_measures=row.get('response_measures', ''),
                product_image=row.get('product_image'),
                milestone_nodes=row.get('milestone_nodes'),  # 如果是JSON格式
                description=row.get('description', ''),
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            
            imported_count += 1
            print(f"成功导入项目: {row['project_name']}")
            
        except Exception as e:
            error_msg = f"行 {index + 2} 导入失败: {str(e)}"
            print(error_msg)
            failed_records.append((index + 2, str(e)))
    
    print(f"文件 {file_path} 处理完成，成功导入 {imported_count} 条记录")
    if failed_records:
        print(f"失败记录: {failed_records}")
    
    return True


async def import_all_excels_from_folder(folder_path):
    """从指定文件夹导入所有Excel文件"""
    folder = Path(folder_path)
    
    if not folder.exists():
        print(f"文件夹不存在: {folder_path}")
        return
    
    # 支持Excel和CSV文件
    excel_files = list(folder.glob("*.xlsx")) + list(folder.glob("*.xls")) + list(folder.glob("*.csv"))
    
    if not excel_files:
        print(f"文件夹中没有找到Excel或CSV文件: {folder_path}")
        return
    
    print(f"找到 {len(excel_files)} 个Excel或CSV文件")
    
    success_count = 0
    for excel_file in excel_files:
        try:
            result = await import_single_file(excel_file)
            if result:
                success_count += 1
        except Exception as e:
            print(f"处理文件 {excel_file} 时发生错误: {str(e)}")
    
    print(f"\n导入完成! 成功处理 {success_count}/{len(excel_files)} 个文件")


def main():
    # 设置默认的Excel文件夹路径
    excel_folder = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 
        'imports', 'projects', 'excel_files'
    )
    
    print("开始批量导入项目信息...")
    print(f"从文件夹读取Excel文件: {excel_folder}")
    
    # 确保导入目录存在
    os.makedirs(excel_folder, exist_ok=True)
    
    # 运行异步函数
    async def run_import():
        await init_db()
        await import_all_excels_from_folder(excel_folder)
        await Tortoise.close_connections()
    
    asyncio.run(run_import())


if __name__ == "__main__":
    main()