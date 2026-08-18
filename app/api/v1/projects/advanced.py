"""
高级项目管理功能
包含：图表数据、导入导出、批量操作等高级功能
基础 CRUD 和统计功能请在 projects.py 中查找
"""

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from typing import List, Dict, Any, Optional
from datetime import datetime, date
from tortoise.expressions import Q
from tortoise.exceptions import DoesNotExist
import io

from app.models.admin import User
from app.models.projects import Projects
from app.core.dependency import DependAuth
from app.services.file_import import FileImportService

router = APIRouter()

@router.get("/chart/stats", dependencies=[DependAuth])
async def get_chart_statistics():
    """
    获取图表统计数据
    返回：项目来源柱状图数据、项目经理负载横向图数据
    """
    try:
        all_projects = await Projects.all()
        
        # 按产品类别统计（项目来源）
        source_stats = {}
        for project in all_projects:
            # 假设有 product_category 字段，如果没有则使用 project_status
            source = getattr(project, 'product_category', None) or project.project_status or "其他"
            if source not in source_stats:
                source_stats[source] = 0
            source_stats[source] += 1
        
        source_bar_data = [
            {"name": source, "value": count}
            for source, count in sorted(source_stats.items(), key=lambda x: x[1], reverse=True)
        ]
        
        # 按项目经理统计（负载情况）
        manager_stats = {}
        for project in all_projects:
            manager = project.project_manager or "未分配"
            if manager not in manager_stats:
                manager_stats[manager] = 0
            manager_stats[manager] += 1
        
        # 取前 10 名
        top_managers = sorted(manager_stats.items(), key=lambda x: x[1], reverse=True)[:10]
        load_bar_data = [
            {"name": manager, "value": count}
            for manager, count in top_managers
        ]
        
        return {
            "code": 200,
            "msg": "获取图表统计成功",
            "data": {
                "source_bar": source_bar_data,
                "load_bar": load_bar_data
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取图表统计失败：{str(e)}")


@router.get("/task/gantt", dependencies=[DependAuth])
async def get_task_gantt_data(
    project_name: Optional[str] = Query(None, description="项目名称")
):
    """
    获取任务甘特图数据
    返回：任务列表，包含任务名称、项目名称、计划开始时间、计划结束时间
    
    注意：当传入 project_name 时，只返回该项目的任务数据；
    不传参数时，返回所有项目的任务数据。
    """
    try:
        filters = {}
        if project_name:
            # 使用精确匹配，而不是模糊匹配
            filters["project_name"] = project_name
        
        query = Projects.filter(**filters)
        projects = await query.order_by("planned_start_date")  # 按计划开始时间排序更合理
        
        print(f"[DEBUG] 甘特图查询条件：{project_name}")
        print(f"[DEBUG] 查询到的项目数：{len(projects)}")
        
        # 转换为甘特图需要的格式
        gantt_data = []
        for project in projects:
            task_item = {
                "task_name": f"{project.project_name} - {project.project_serial_number or ''}",
                "project_name": project.project_name,
                "planned_start_date": project.planned_start_date.isoformat() if project.planned_start_date else None,
                "planned_end_date": project.planned_end_date.isoformat() if project.planned_end_date else None,
            }
            print(f"[DEBUG] 任务：{task_item['task_name']}")
            gantt_data.append(task_item)
        
        # 如果没有数据，返回一些模拟数据用于测试
        if not gantt_data:
            print("[WARNING] 没有真实数据，返回模拟数据")
            today = date.today()
            from datetime import timedelta
            gantt_data = [
                {
                    "task_name": "结构件 A 项目 - PJ001",
                    "project_name": "结构件 A 项目",
                    "planned_start_date": (today - timedelta(days=10)).isoformat(),
                    "planned_end_date": (today + timedelta(days=20)).isoformat(),
                },
                {
                    "task_name": "结构件 B 项目 - PJ002",
                    "project_name": "结构件 B 项目",
                    "planned_start_date": (today - timedelta(days=5)).isoformat(),
                    "planned_end_date": (today + timedelta(days=25)).isoformat(),
                },
                {
                    "task_name": "结构件 C 项目 - PJ003",
                    "project_name": "结构件 C 项目",
                    "planned_start_date": today.isoformat(),
                    "planned_end_date": (today + timedelta(days=30)).isoformat(),
                }
            ]
        
        return {
            "code": 200,
            "msg": "获取甘特图数据成功",
            "data": gantt_data
        }
    except Exception as e:
        print(f"[ERROR] 获取甘特图数据失败：{str(e)}")
        raise HTTPException(status_code=500, detail=f"获取甘特图数据失败：{str(e)}")


@router.get("/tasks/by-status/{status}", dependencies=[DependAuth])
async def get_project_tasks_by_status(status: str):
    """
    根据项目状态获取项目任务数据
    返回：指定状态的所有项目数据
    """
    try:
        all_projects = await Projects.all()
        
        # 筛选指定状态的项目
        filtered_projects = []
        for project in all_projects:
            project_status = (project.project_status or "").strip().lower()
            status_lower = status.strip().lower()
            
            # 模糊匹配状态
            if status_lower in project_status or project_status in status_lower:
                filtered_projects.append({
                    "project_id": project.project_id,
                    "project_name": project.project_name,
                    "project_manager": project.project_manager,
                    "project_status": project.project_status,
                    "planned_start_date": project.planned_start_date.isoformat() if project.planned_start_date else None,
                    "planned_end_date": project.planned_end_date.isoformat() if project.planned_end_date else None,
                })
        
        return {
            "code": 200,
            "msg": f"获取{status}项目数据成功",
            "data": filtered_projects
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取项目任务数据失败：{str(e)}")


@router.post("/export", dependencies=[DependAuth])
async def export_projects(
    project_ids: Optional[List[int]] = Query(None, description="项目 ID 列表，为空时导出所有项目")
):
    """
    导出项目数据为 Excel 文件
    """
    try:
        from openpyxl import Workbook
        
        # 查询项目数据
        if project_ids:
            projects = await Projects.filter(project_id__in=project_ids)
        else:
            projects = await Projects.all()
        
        # 创建 Excel 工作簿
        wb = Workbook()
        ws = wb.active
        ws.title = "项目数据"
        
        # 设置表头
        headers = ["项目序号", "项目名称", "项目经理", "计划开始日期", "计划结束日期", 
                  "实际结束日期", "项目状态", "创建时间", "更新时间"]
        ws.append(headers)
        
        # 添加数据行
        for project in projects:
            row = [
                project.project_serial_number or "",
                project.project_name or "",
                project.project_manager or "",
                project.planned_start_date.isoformat() if project.planned_start_date else "",
                project.planned_end_date.isoformat() if project.planned_end_date else "",
                project.actual_end_date.isoformat() if project.actual_end_date else "",
                project.project_status or "",
                project.created_at.isoformat() if hasattr(project, 'created_at') and project.created_at else "",
                project.updated_at.isoformat() if hasattr(project, 'updated_at') and project.updated_at else ""
            ]
            ws.append(row)
        
        # 保存到字节流
        output = io.BytesIO()
        wb.save(output)
        output.seek(0)
        
        # 返回 Excel 文件
        from fastapi.responses import StreamingResponse
        
        filename = f"项目数据_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导出项目数据失败：{str(e)}")


@router.post("/import", dependencies=[DependAuth])
async def import_projects(
    file: UploadFile = File(..., description="Excel 文件"),
    overwrite: bool = Query(False, description="是否覆盖现有数据")
):
    """
    从 Excel 文件导入项目数据
    """
    try:
        # 读取上传的文件
        contents = await file.read()
        
        # 使用文件导入服务处理
        import_service = FileImportService()
        result = await import_service.import_projects_from_excel(contents, overwrite=overwrite)
        
        return {
            "code": 200,
            "msg": "导入项目数据成功",
            "data": result
        }
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导入项目数据失败：{str(e)}")


@router.post("/batch-delete", dependencies=[DependAuth])
async def batch_delete_projects(
    project_ids: List[int] = Query(..., description="项目 ID 列表")
):
    """
    批量删除项目
    """
    try:
        deleted_count = 0
        deleted_tasks_total = 0
        
        for project_id in project_ids:
            try:
                project = await Projects.get(project_id=project_id)
                # TODO: 同时删除相关任务数据
                # deleted_tasks = await Task.filter(project_id=project_id).delete()
                # deleted_tasks_total += deleted_tasks
                
                await project.delete()
                deleted_count += 1
            except DoesNotExist:
                continue
        
        return {
            "code": 200,
            "msg": f"成功删除 {deleted_count} 个项目",
            "data": {
                "deleted_projects": deleted_count,
                "deleted_tasks_total": deleted_tasks_total
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"批量删除项目失败：{str(e)}")


@router.get("/category/stats", dependencies=[DependAuth])
async def get_project_category_stats():
    """
    获取项目分类统计数据
    返回：各项目分类的项目数量
    """
    try:
        all_projects = await Projects.all()
        
        # 按项目分类统计
        category_stats = {
            "total_projects": len(all_projects),
            "not_started_projects": 0,
            "ongoing_projects": 0,
            "completed_projects": 0
        }
        
        today = date.today()
        
        for project in all_projects:
            if project.project_status:
                status = project.project_status.strip().lower()
                if status in ['未开始', 'not started', '未启动']:
                    category_stats["not_started_projects"] += 1
                elif status in ['进行中', 'in progress', '执行中', '进行']:
                    category_stats["ongoing_projects"] += 1
                elif status in ['已结项', 'completed', '完成', '已完工']:
                    category_stats["completed_projects"] += 1
                else:
                    # 根据日期判断
                    if project.planned_start_date and project.planned_start_date > today:
                        category_stats["not_started_projects"] += 1
                    elif project.actual_end_date:
                        category_stats["completed_projects"] += 1
                    else:
                        category_stats["ongoing_projects"] += 1
            else:
                # 默认根据日期判断
                if project.planned_start_date and project.planned_start_date > today:
                    category_stats["not_started_projects"] += 1
                elif project.actual_end_date:
                    category_stats["completed_projects"] += 1
                else:
                    category_stats["ongoing_projects"] += 1
        
        return {
            "code": 200,
            "msg": "获取项目分类统计成功",
            "data": category_stats
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取项目分类统计失败：{str(e)}")


@router.get("/manager/load/stats", dependencies=[DependAuth])
async def get_project_manager_load_stats():
    """
    获取项目经理负载统计（从 project_tasks 表查询）
    返回：各项目经理负责的项目数量，用于图表展示
    """
    try:
        # 使用 execute_query 直接查询 MySQL 数据库
        from app.db_config import execute_query
        
        # 查询 project_tasks 表，按项目经理分组统计
        sql = """
        SELECT 
            project_manager,
            project_name,
            COUNT(*) as project_count
        FROM project_tasks 
        WHERE project_manager IS NOT NULL AND project_manager != ''
        GROUP BY project_manager, project_name
        ORDER BY project_count DESC
        LIMIT 20
        """
        
        result = execute_query(sql, fetch_all=True)
        
        if not result:
            return {
                "code": 200,
                "msg": "获取项目经理负载统计成功",
                "data": []
            }
        
        # 转换为前端需要的格式
        chart_data = [
            {
                "name": row["project_manager"],
                "value": int(row["project_count"]),
                "projects": [row["project_name"]]
            }
            for row in result
        ]
        
        return {
            "code": 200,
            "msg": "获取项目经理负载统计成功",
            "data": chart_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取项目经理负载统计失败：{str(e)}")
