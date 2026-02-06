import pandas as pd
from datetime import datetime
from typing import Dict, List, Tuple
from pathlib import Path

from app.models.projects import Projects
from app.log import logger

class FileImportService:
    """文件导入服务类"""
    
    @staticmethod
    async def import_excel_file(file_path: str) -> Tuple[bool, str, int, List[str]]:
        """
        导入Excel文件到projects表
        返回: (是否成功, 消息, 成功导入数量, 错误记录列表)
        """
        try:
            # 读取Excel文件
            df = pd.read_excel(file_path)
            
            # 验证必需字段
            required_columns = ['project_name']
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                return False, f"缺少必需字段: {', '.join(missing_columns)}", 0, []
            
            success_count = 0
            failed_records = []
            
            # 处理每一行数据
            for index, row in df.iterrows():
                try:
                    # 检查项目是否已存在
                    existing_project = await Projects.filter(
                        project_name=row['project_name']
                    ).first()
                    
                    if existing_project:
                        failed_records.append(f"行 {index + 2}: 项目 '{row['project_name']}' 已存在")
                        continue
                    
                    # 创建项目记录
                    project_data = {
                        'project_name': row['project_name'],
                        'project_serial_number': row.get('project_serial_number', f"IMP-{datetime.now().strftime('%Y%m%d')}-{index:03d}"),
                        'project_manager': row.get('project_manager'),
                        'planned_start_date': pd.to_datetime(row.get('planned_start_date')) if pd.notna(row.get('planned_start_date')) else None,
                        'planned_end_date': pd.to_datetime(row.get('planned_end_date')) if pd.notna(row.get('planned_end_date')) else None,
                        'project_status': row.get('project_status', '进行中')
                    }
                    
                    await Projects.create(**project_data)
                    success_count += 1
                    
                except Exception as e:
                    failed_records.append(f"行 {index + 2}: {str(e)}")
            
            if success_count > 0:
                message = f"成功导入 {success_count} 条记录"
                if failed_records:
                    message += f"，{len(failed_records)} 条记录导入失败"
                return True, message, success_count, failed_records
            else:
                return False, "没有记录被成功导入", 0, failed_records
                
        except Exception as e:
            logger.error(f"导入Excel文件失败: {str(e)}")
            return False, f"导入失败: {str(e)}", 0, []

    @staticmethod
    async def import_csv_file(file_path: str) -> Tuple[bool, str, int, List[str]]:
        """
        导入CSV文件到projects表
        """
        try:
            # 读取CSV文件
            df = pd.read_csv(file_path, encoding='utf-8')
            
            # 验证必需字段
            required_columns = ['project_name']
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                return False, f"缺少必需字段: {', '.join(missing_columns)}", 0, []
            
            success_count = 0
            failed_records = []
            
            # 处理每一行数据
            for index, row in df.iterrows():
                try:
                    # 检查项目是否已存在
                    existing_project = await Projects.filter(
                        project_name=row['project_name']
                    ).first()
                    
                    if existing_project:
                        failed_records.append(f"行 {index + 2}: 项目 '{row['project_name']}' 已存在")
                        continue
                    
                    # 创建项目记录
                    project_data = {
                        'project_name': row['project_name'],
                        'project_serial_number': row.get('project_serial_number', f"IMP-{datetime.now().strftime('%Y%m%d')}-{index:03d}"),
                        'project_manager': row.get('project_manager'),
                        'planned_start_date': pd.to_datetime(row.get('planned_start_date')) if pd.notna(row.get('planned_start_date')) else None,
                        'planned_end_date': pd.to_datetime(row.get('planned_end_date')) if pd.notna(row.get('planned_end_date')) else None,
                        'project_status': row.get('project_status', '进行中')
                    }
                    
                    await Projects.create(**project_data)
                    success_count += 1
                    
                except Exception as e:
                    failed_records.append(f"行 {index + 2}: {str(e)}")
            
            if success_count > 0:
                message = f"成功导入 {success_count} 条记录"
                if failed_records:
                    message += f"，{len(failed_records)} 条记录导入失败"
                return True, message, success_count, failed_records
            else:
                return False, "没有记录被成功导入", 0, failed_records
                
        except Exception as e:
            logger.error(f"导入CSV文件失败: {str(e)}")
            return False, f"导入失败: {str(e)}", 0, []

    @staticmethod
    def validate_import_file(file_path: str) -> Tuple[bool, str, List[str]]:
        """
        验证导入文件格式
        """
        try:
            file_ext = Path(file_path).suffix.lower()
            
            if file_ext == '.xlsx' or file_ext == '.xls':
                df = pd.read_excel(file_path)
            elif file_ext == '.csv':
                df = pd.read_csv(file_path, encoding='utf-8')
            else:
                return False, f"不支持的文件格式: {file_ext}", []
            
            # 检查必需字段
            required_columns = ['project_name']
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            # 检查可选字段
            optional_columns = ['project_serial_number', 'project_manager', 'planned_start_date', 'planned_end_date', 'project_status']
            available_columns = [col for col in optional_columns if col in df.columns]
            
            info_messages = []
            info_messages.append(f"检测到 {len(df)} 行数据")
            info_messages.append(f"必需字段: {', '.join(required_columns)}")
            if available_columns:
                info_messages.append(f"可用字段: {', '.join(available_columns)}")
            if missing_columns:
                info_messages.append(f"缺失字段: {', '.join(missing_columns)}")
            
            return True, "文件格式验证通过", info_messages
            
        except Exception as e:
            return False, f"文件验证失败: {str(e)}", []