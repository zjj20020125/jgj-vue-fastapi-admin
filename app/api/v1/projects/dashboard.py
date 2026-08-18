"""
项目总览仪表盘 API
提供项目统计、任务状态、负责人排名等数据
"""
from fastapi import APIRouter
from typing import List, Dict, Any, Optional
from tortoise.functions import Sum, Count, Avg
from pydantic import BaseModel
import logging

from app.models.project_main import ProjectMain
from app.models.projects import Projects
from app.models.project_tasks import ProjectTasks, ProjectTasksSplit
from app.schemas.base import Success

router = APIRouter()

logger = logging.getLogger(__name__)


class TaskUpdateRequest(BaseModel):
    """任务更新请求模型"""
    task_id: int
    task_name: Optional[str] = None
    task_owner: Optional[str] = None
    task_status: Optional[str] = None
    progress: Optional[float] = None
    planned_start_date: Optional[str] = None
    planned_end_date: Optional[str] = None
    actual_start_date: Optional[str] = None
    actual_end_date: Optional[str] = None


@router.get("/stats", summary="获取项目统计概览")
async def get_dashboard_stats():
    """获取项目统计概览数据"""
    try:
        # 获取项目总数
        total_projects = await ProjectMain.all().count()
        
        # 获取任务总数和完成数
        total_tasks = await ProjectTasks.all().count()
        completed_tasks = await ProjectTasks.filter(task_status__in=['完成', '已完成']).count()
        
        # 计算完成率
        completion_rate = round((completed_tasks / total_tasks) * 100, 2) if total_tasks > 0 else 0
        
        data = {
            "total_projects": int(total_projects),
            "total_tasks": int(total_tasks),
            "completed_tasks": int(completed_tasks),
            "completion_rate": completion_rate,
            "not_started_projects": 0,
            "ongoing_projects": int(total_projects),
            "completed_projects": 0
        }
        return Success(data=data)
    except Exception as e:
        logger.error(f"获取仪表盘统计失败: {e}")
        return Success(data={"total_projects": 0, "total_tasks": 0, "completed_tasks": 0, "completion_rate": 0, "not_started_projects": 0, "ongoing_projects": 0, "completed_projects": 0})


@router.get("/task-status", summary="获取任务状态分布")
async def get_task_status_distribution():
    """获取任务状态分布数据（汇总相同状态）"""
    # 定义状态映射，将相似状态汇总
    status_mapping = {
        '完成': ['完成', '已完成', '按时完成', '100%', '全部完成'],
        '进行中': ['进行中', '执行中', '处理中', '开发中', '实施中', '进行', '执行'],
        '延期': ['延期', '延期完成', '逾期', '超期'],
        '异常': ['异常', '异常处理中', '异常状态', '问题'],
        '未开始': ['未开始', '待开始', '待启动'],
        '暂停': ['暂停', '暂停中', '暂停状态'],
        '已取消': ['已取消', '取消', '作废'],
    }
    
    try:
        # 获取所有任务状态
        status_counts = await ProjectTasks.annotate(
            count=Count('task_status')
        ).group_by('task_status').order_by('-count').all()
        
        # 创建汇总结果字典
        summary_result = {}
        for item in status_counts:
            if item.task_status:
                status_name = item.task_status.strip()
                found = False
                # 查找匹配的汇总类别
                for category, status_list in status_mapping.items():
                    if any(status in status_name for status in status_list):
                        if category not in summary_result:
                            summary_result[category] = 0
                        summary_result[category] += int(item.count)
                        found = True
                        break
                # 如果没有匹配的类别，使用原状态名
                if not found:
                    if status_name not in summary_result:
                        summary_result[status_name] = 0
                    summary_result[status_name] += int(item.count)
        
        # 转换为列表并按数量排序
        result = [{"status": k, "count": v} for k, v in sorted(summary_result.items(), key=lambda x: -x[1])]
        
        return Success(data=result)
    except Exception as e:
        logger.error(f"获取任务状态分布失败: {e}")
        return Success(data=[])


@router.get("/task-owners", summary="获取任务负责人排名")
async def get_task_owner_rank(limit: int = 10):
    """获取任务负责人排名（按负责任务数排序）"""
    try:
        owner_stats = await ProjectTasks.filter(
            task_owner__isnull=False
        ).annotate(
            task_count=Count('task_id')
        ).group_by('task_owner').order_by('-task_count').limit(limit).all()
        
        result = []
        for item in owner_stats:
            if item.task_owner and item.task_owner.strip():
                result.append({
                    "owner_name": item.task_owner.strip(),
                    "task_count": int(item.task_count)
                })
        
        return Success(data=result)
    except Exception as e:
        logger.error(f"获取任务负责人排名失败: {e}")
        return Success(data=[])


@router.get("/project-category-stats", summary="获取项目分类统计")
async def get_project_category_stats():
    """获取项目分类统计数据"""
    try:
        # 获取项目总数（ProjectMain没有project_status字段，使用默认状态）
        total_projects = await ProjectMain.all().count()
        
        # 返回默认的项目状态分布（假设所有项目都在进行中）
        result = [
            {"status": "进行中", "count": int(total_projects)},
            {"status": "未开始", "count": 0},
            {"status": "已完成", "count": 0}
        ]
        
        return Success(data=result)
    except Exception as e:
        logger.error(f"获取项目分类统计失败: {e}")
        return Success(data=[{"status": "进行中", "count": 0}, {"status": "未开始", "count": 0}, {"status": "已完成", "count": 0}])


@router.get("/manager-load", summary="获取项目经理负载统计")
async def get_manager_load_stats():
    """获取项目经理负载统计数据 - 统计project_main表中每个项目经理负责的项目数量"""
    try:
        # 简化查询，先获取所有项目
        all_projects = await ProjectMain.all().values('project_manager')
        
        # 手动统计每个项目经理的项目数量
        manager_count = {}
        for project in all_projects:
            manager = project.get('project_manager', '').strip()
            if manager:
                manager_count[manager] = manager_count.get(manager, 0) + 1
        
        # 转换为排序后的列表
        result = sorted(
            [{"manager_name": k, "project_count": v} for k, v in manager_count.items()],
            key=lambda x: -x["project_count"]
        )[:10]
        
        logger.info(f"项目经理负载统计结果: {result}")
        return Success(data=result)
    except Exception as e:
        logger.error(f"获取项目经理负载失败: {e}")
        return Success(data=[])


@router.get("/customer-distribution", summary="获取任务负责人任务量统计")
async def get_customer_distribution():
    """获取任务负责人负责的任务数量统计（TOP5）- 使用 project_tasks_split 表"""
    try:
        # 使用 ProjectTasksSplit 表统计任务负责人的任务数
        all_tasks = await ProjectTasksSplit.all().values('task_owner')
        
        # 手动统计每个任务负责人的任务数量
        owner_count = {}
        for task in all_tasks:
            owner = task.get('task_owner', '').strip()
            if owner:
                owner_count[owner] = owner_count.get(owner, 0) + 1
        
        # 转换为排序后的列表（取前5名）
        result = sorted(
            [{"customer_name": k, "project_count": v} for k, v in owner_count.items()],
            key=lambda x: -x["project_count"]
        )[:5]
        
        return Success(data=result)
    except Exception as e:
        logger.error(f"获取任务负责人任务量统计失败: {e}")
        return Success(data=[])


@router.get("/abnormal-task-owner-stats", summary="获取异常任务负责人统计")
async def get_abnormal_task_owner_stats():
    """获取异常任务负责人统计数据"""
    try:
        # 统计异常任务的负责人分布
        abnormal_status = ['异常', '异常处理中', '延期', '逾期', '超期']
        owner_stats = await ProjectTasks.filter(
            task_status__in=abnormal_status
        ).annotate(
            abnormal_count=Count('task_id')
        ).group_by('task_owner').order_by('-abnormal_count').all()
        
        result = []
        for item in owner_stats:
            if item.task_owner and item.task_owner.strip():
                result.append({
                    "owner_name": item.task_owner.strip(),
                    "abnormal_count": int(item.abnormal_count)
                })
        
        return Success(data=result[:10])
    except Exception as e:
        logger.error(f"获取异常任务负责人统计失败: {e}")
        return Success(data=[])


@router.get("/risk-tasks", summary="获取风险任务列表")
async def get_risk_tasks(limit: int = 20):
    """获取风险任务列表（延期或异常的任务）"""
    try:
        # 查询延期或异常状态的任务
        risk_status = ['延期', '延期完成', '逾期', '超期', '异常', '异常处理中']
        risk_tasks = await ProjectTasks.filter(
            task_status__in=risk_status
        ).order_by('planned_end_date').limit(limit).all()
        
        result = []
        for task in risk_tasks:
            result.append({
                "id": task.task_id,
                "project_name": task.project_name,
                "task_name": task.task_name,
                "task_status": task.task_status,
                "task_owner": task.task_owner,
                "progress": float(task.progress) if task.progress else 0.0,
                "planned_end_date": task.planned_end_date.strftime('%Y-%m-%d') if task.planned_end_date else None,
                "actual_end_date": task.actual_end_date.strftime('%Y-%m-%d') if task.actual_end_date else None
            })
        
        return Success(data=result)
    except Exception as e:
        logger.error(f"获取风险任务失败: {e}")
        return Success(data=[])


@router.get("/project-list", summary="获取项目列表")
async def get_project_list(page: int = 1, size: int = 10):
    """获取项目列表（分页）"""
    try:
        offset = (page - 1) * size
        
        # 获取项目列表
        projects = await ProjectMain.offset(offset).limit(size).order_by('-created_at').all()
        
        total = await ProjectMain.all().count()
        
        result = []
        for project in projects:
            # 获取项目任务统计
            task_count = await ProjectTasks.filter(project_name=project.project_name).count()
            completed_tasks = await ProjectTasks.filter(
                project_name=project.project_name,
                task_status__in=['完成', '已完成']
            ).count()
            
            completion_rate = round((completed_tasks / task_count) * 100, 2) if task_count > 0 else 0
            
            result.append({
                "id": project.id,
                "project_number": project.project_number,
                "project_name": project.project_name,
                "project_manager": project.project_manager,
                "task_count": int(task_count),
                "completion_rate": completion_rate,
                "project_status": "进行中",  # ProjectMain没有project_status字段，使用默认状态
                "estimated_completion_date": project.estimated_completion_date.strftime('%Y-%m-%d') if project.estimated_completion_date else None
            })
        
        return Success(data={"items": result, "total": int(total)})
    except Exception as e:
        logger.error(f"获取项目列表失败: {e}")
        return Success(data={"items": [], "total": 0})


@router.get("/project-tasks", summary="获取项目子任务")
async def get_project_tasks(project_name: str):
    """根据项目名称获取项目子任务列表"""
    try:
        tasks = await ProjectTasks.filter(project_name=project_name).order_by('task_id').all()
        
        result = []
        for task in tasks:
            result.append({
                "task_id": task.task_id,
                "project_name": task.project_name,
                "wbs_code": task.wbs_code,
                "task_name": task.task_name,
                "task_owner": task.task_owner,
                "task_type": task.task_type,
                "task_status": task.task_status,
                "planned_start_date": task.planned_start_date.strftime('%Y-%m-%d') if task.planned_start_date else None,
                "planned_end_date": task.planned_end_date.strftime('%Y-%m-%d') if task.planned_end_date else None,
                "actual_start_date": task.actual_start_date.strftime('%Y-%m-%d') if task.actual_start_date else None,
                "actual_end_date": task.actual_end_date.strftime('%Y-%m-%d') if task.actual_end_date else None,
                "progress": float(task.progress) if task.progress else 0.0,
                "remarks": task.remarks
            })
        
        return Success(data=result)
    except Exception as e:
        logger.error(f"获取项目子任务失败: {e}")
        return Success(data=[])


@router.put("/project-task", summary="更新任务信息")
async def update_project_task(request: TaskUpdateRequest):
    """更新指定任务的信息"""
    try:
        task = await ProjectTasks.filter(task_id=request.task_id).first()
        
        if not task:
            return Success(code=404, msg="任务不存在")
        
        # 更新字段
        if request.task_name is not None:
            task.task_name = request.task_name
        if request.task_owner is not None:
            task.task_owner = request.task_owner
        if request.task_status is not None:
            task.task_status = request.task_status
        if request.progress is not None:
            task.progress = request.progress
        if request.planned_start_date is not None:
            from datetime import datetime
            task.planned_start_date = datetime.strptime(request.planned_start_date, '%Y-%m-%d').date()
        if request.planned_end_date is not None:
            from datetime import datetime
            task.planned_end_date = datetime.strptime(request.planned_end_date, '%Y-%m-%d').date()
        if request.actual_start_date is not None:
            from datetime import datetime
            task.actual_start_date = datetime.strptime(request.actual_start_date, '%Y-%m-%d').date()
        if request.actual_end_date is not None:
            from datetime import datetime
            task.actual_end_date = datetime.strptime(request.actual_end_date, '%Y-%m-%d').date()
        
        # 更新时间
        from datetime import datetime
        task.updated_at = datetime.now()
        
        await task.save()
        
        return Success(msg="更新成功")
    except Exception as e:
        logger.error(f"更新任务失败: {e}")
        return Success(code=500, msg="更新失败")


@router.get("/abnormal-tasks", summary="获取异常任务列表")
async def get_abnormal_tasks():
    """获取所有异常状态的任务"""
    try:
        # 定义异常状态
        abnormal_status = ['异常', '异常处理中', '延期', '延期完成', '逾期', '超期']
        
        tasks = await ProjectTasks.filter(task_status__in=abnormal_status).order_by('-updated_at').all()
        
        result = []
        for task in tasks:
            result.append({
                "task_id": task.task_id,
                "project_name": task.project_name,
                "wbs_code": task.wbs_code,
                "task_name": task.task_name,
                "task_owner": task.task_owner,
                "task_type": task.task_type,
                "task_status": task.task_status,
                "planned_start_date": task.planned_start_date.strftime('%Y-%m-%d') if task.planned_start_date else None,
                "planned_end_date": task.planned_end_date.strftime('%Y-%m-%d') if task.planned_end_date else None,
                "actual_start_date": task.actual_start_date.strftime('%Y-%m-%d') if task.actual_start_date else None,
                "actual_end_date": task.actual_end_date.strftime('%Y-%m-%d') if task.actual_end_date else None,
                "progress": float(task.progress) if task.progress else 0.0,
                "remarks": task.remarks
            })
        
        return Success(data=result)
    except Exception as e:
        logger.error(f"获取异常任务失败: {e}")
        return Success(data=[])


@router.get("/workbench", summary="获取工作台数据")
async def get_workbench_data(user_name: str):
    """
    获取工作台数据：
    - 如果用户是项目经理，返回其负责的进行中的项目
    - 返回用户需要完成的子任务（从 project_tasks_split 表）
    """
    try:
        result = {
            "is_project_manager": False,
            "projects": [],
            "tasks": []
        }
        
        # 1. 查询用户是否是项目经理（在 project_main 表中有负责的项目）
        managed_projects = await ProjectMain.filter(project_manager=user_name).all()
        
        if managed_projects:
            result["is_project_manager"] = True
            
            # 获取项目经理负责的进行中的项目
            for project in managed_projects:
                # 计算项目进度
                task_count = await ProjectTasks.filter(project_name=project.project_name).count()
                completed_tasks = await ProjectTasks.filter(
                    project_name=project.project_name,
                    task_status__in=['完成', '已完成']
                ).count()
                completion_rate = round((completed_tasks / task_count) * 100, 2) if task_count > 0 else 0
                
                result["projects"].append({
                    "id": project.id,
                    "project_number": project.project_number,
                    "project_name": project.project_name,
                    "project_manager": project.project_manager,
                    "estimated_start_date": project.estimated_start_date.strftime('%Y-%m-%d') if project.estimated_start_date else None,
                    "estimated_completion_date": project.estimated_completion_date.strftime('%Y-%m-%d') if project.estimated_completion_date else None,
                    "task_count": int(task_count),
                    "completion_rate": completion_rate,
                    "project_status": "进行中"
                })
        
        # 2. 查询用户需要完成的子任务（从 project_tasks_split 表）
        # 查找任务状态不为"完成"或"已完成"的任务
        incomplete_status = ['未开始', '进行中', '执行中', '处理中', '开发中', '实施中', '异常', '异常处理中', '延期', '逾期']
        
        user_tasks = await ProjectTasksSplit.filter(
            task_owner=user_name,
            task_status__in=incomplete_status
        ).order_by('planned_end_date').all()
        
        for task in user_tasks:
            result["tasks"].append({
                "split_id": task.split_id,
                "project_name": task.project_name,
                "task_name": task.task_name,
                "wbs_code": task.wbs_code,
                "task_owner": task.task_owner,
                "task_status": task.task_status,
                "planned_start_date": task.planned_start_date.strftime('%Y-%m-%d') if task.planned_start_date else None,
                "planned_end_date": task.planned_end_date.strftime('%Y-%m-%d') if task.planned_end_date else None,
                "actual_start_date": task.actual_start_date.strftime('%Y-%m-%d') if task.actual_start_date else None,
                "actual_end_date": task.actual_end_date.strftime('%Y-%m-%d') if task.actual_end_date else None,
                "progress": float(task.progress) if task.progress else 0.0
            })
        
        logger.info(f"获取工作台数据成功，用户: {user_name}, 项目数: {len(result['projects'])}, 任务数: {len(result['tasks'])}")
        return Success(data=result)
    except Exception as e:
        logger.error(f"获取工作台数据失败: {e}")
        return Success(data={"is_project_manager": False, "projects": [], "tasks": []})
