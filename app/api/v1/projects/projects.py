"""
项目管理相关 API 接口
包含项目统计、任务管理、人员统计等功能
基于现有 projects 表结构实现
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Dict, Any, Optional
from datetime import datetime, date
from tortoise.expressions import Q
from tortoise.exceptions import DoesNotExist

from app.models.admin import User
from app.models.projects import Projects
from app.schemas.projects import Projects as ProjectsSchema, ProjectsCreate, ProjectsUpdate
from app.core.dependency import DependAuth

router = APIRouter()


# ==================== 项目统计接口 ====================

@router.get("/stats", dependencies=[DependAuth])
async def get_project_stats():
    """
    获取项目统计数据
    返回：总项目数、未开始项目数、进行中项目数、已结项项目数
    """
    try:
        # 获取所有项目
        all_projects = await Projects.all()
        total = len(all_projects)
        
        today = date.today()
        unstarted = 0
        ongoing = 0
        completed = 0
        
        for project in all_projects:
            # 优先使用项目状态字段
            if project.project_status:
                status = project.project_status.strip().lower()
                if status in ['未开始', 'not started', '未启动']:
                    unstarted += 1
                elif status in ['进行中', 'in progress', '执行中', '进行']:
                    ongoing += 1
                elif status in ['已结项', 'completed', '完成', '已完工']:
                    completed += 1
                else:
                    # 根据日期判断
                    if project.planned_start_date and project.planned_start_date > today:
                        unstarted += 1
                    elif project.actual_end_date:
                        completed += 1
                    else:
                        ongoing += 1
            else:
                # 默认根据日期判断
                if project.planned_start_date and project.planned_start_date > today:
                    unstarted += 1
                elif project.actual_end_date:
                    completed += 1
                else:
                    ongoing += 1
        
        return {
            "code": 200,
            "msg": "获取项目统计成功",
            "data": {
                "total_projects": total,
                "unstarted_projects": unstarted,
                "ongoing_projects": ongoing,
                "completed_projects": completed
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取项目统计失败：{str(e)}")


@router.get("/", response_model=Dict[str, Any])
async def get_projects(
    current_user: User = DependAuth,
    page: int = 1,
    size: int = 10,
    search: str = ""
):
    """
    获取项目列表（使用 projects 表）
    """
    try:
        filters = {}
        if search:
            filters = {
                "$or": [
                    {"project_name__icontains": search},
                    {"project_manager__icontains": search},
                    {"project_serial_number__icontains": search}
                ]
            }
        
        query = Projects.filter()
        total = await query.count()
        
        if filters:
            query = query.filter(**filters)
        
        items = await query.offset((page-1)*size).limit(size).order_by("-created_at")
        
        # 将 ORM 对象转换为字典（使用 Tortoise ORM 的 serialize 方法）
        items_data = [item.__dict__ for item in items]
        
        return {
            "code": 200,
            "msg": "获取项目列表成功",
            "data": {
                "total": total,
                "items": items_data
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取项目列表失败：{str(e)}")


# ==================== 任务统计接口 ====================

@router.get("/task/stats", dependencies=[DependAuth])
async def get_task_stats():
    """
    获取任务统计数据
    返回：里程碑任务总数、已完成里程碑数、子任务总数、已验收子任务数、已验收任务数
    
    注意：当前使用 projects 表模拟任务数据
    """
    try:
        all_projects = await Projects.all()
        total_projects = len(all_projects)
        
        # 临时方案：基于项目数估算任务数据
        # 假设每个项目平均有 4 个里程碑任务
        total_milestones = total_projects * 4
        
        # 已完成项目对应的里程碑（假设已完成项目的里程碑都完成了）
        completed_projects = [p for p in all_projects if p.actual_end_date is not None]
        completed_milestones = len(completed_projects) * 4
        
        # 子任务总数（假设每个项目平均有 15 个子任务）
        total_subtasks = total_projects * 15
        
        # 已验收子任务（假设完成度 60%）
        accepted_subtasks = int(total_subtasks * 0.6)
        
        # 已验收任务数
        completed_tasks = accepted_subtasks
        
        return {
            "code": 200,
            "msg": "获取任务统计成功",
            "data": {
                "total_milestones": total_milestones,
                "completed_milestones": completed_milestones,
                "total_subtasks": total_subtasks,
                "accepted_subtasks": accepted_subtasks,
                "completed_tasks": completed_tasks
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取任务统计失败：{str(e)}")


@router.get("/stats/simple", dependencies=[DependAuth])
async def get_simple_project_stats():
    """
    获取简化项目统计
    返回：基础项目数量统计
    """
    try:
        total_count = await Projects.all().count()
        active_count = await Projects.filter(
            Q(project_status__icontains='进行') | 
            Q(project_status__icontains='执行') |
            Q(project_status__isnull=True)
        ).count()
        
        return {
            "code": 200,
            "msg": "获取简化统计成功",
            "data": {
                "total": total_count,
                "active": active_count,
                "inactive": total_count - active_count
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取简化统计失败: {str(e)}")


@router.get("/category/list", dependencies=[DependAuth])
async def get_project_category_list(
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(10, ge=1, le=100, description="每页数量"),
    category: str = Query("all", description="项目类别：all/未开始/进行中/已结项"),
    project_name: str = Query(None, description="项目名称搜索"),
    manager: str = Query(None, description="项目经理搜索")
):
    """
    获取指定类别的项目列表
    返回：特定类别的项目详细信息，支持分页和搜索
    """
    try:
        from datetime import date as date_module
        
        # 构建查询条件
        filters = {}
        
        # 项目名称搜索
        if project_name:
            filters["project_name__icontains"] = project_name
        
        # 项目经理搜索
        if manager:
            filters["project_manager__icontains"] = manager
        
        # 获取所有符合条件的项目
        query = Projects.filter(**filters)
        projects = await query.order_by("-created_at")
        
        # 按类别筛选
        categorized_projects = []
        today = date_module.today()
        
        for project in projects:
            # 确定项目状态类别
            proj_category = "未知"
            if project.project_status:
                proj_status = project.project_status.strip().lower()
                if proj_status in ['未开始', 'not started', '未启动']:
                    proj_category = "未开始"
                elif proj_status in ['进行中', 'in progress', '执行中', '进行']:
                    proj_category = "进行中"
                elif proj_status in ['已结项', 'completed', '完成', '已完工']:
                    proj_category = "已结项"
                else:
                    # 根据日期判断
                    if project.planned_start_date and project.planned_start_date > today:
                        proj_category = "未开始"
                    elif project.actual_end_date:
                        proj_category = "已结项"
                    else:
                        proj_category = "进行中"
            else:
                # 默认根据日期判断
                if project.planned_start_date and project.planned_start_date > today:
                    proj_category = "未开始"
                elif project.actual_end_date:
                    proj_category = "已结项"
                else:
                    proj_category = "进行中"
            
            # 根据类别参数筛选
            if category != "all" and proj_category != category:
                continue
            
            project_dict = {
                "project_id": project.project_id,
                "project_serial_number": project.project_serial_number,
                "project_name": project.project_name,
                "project_manager": project.project_manager,
                "planned_start_date": project.planned_start_date.isoformat() if project.planned_start_date else None,
                "planned_end_date": project.planned_end_date.isoformat() if project.planned_end_date else None,
                "actual_end_date": project.actual_end_date.isoformat() if project.actual_end_date else None,
                "project_status": project.project_status,
                "category": proj_category,
                "created_at": project.created_at.isoformat() if hasattr(project, 'created_at') else None,
                "updated_at": project.updated_at.isoformat() if hasattr(project, 'updated_at') else None
            }
            categorized_projects.append(project_dict)
        
        # 分页处理
        offset = (page - 1) * limit
        paginated_items = categorized_projects[offset:offset + limit]
        
        return {
            "code": 200,
            "msg": "获取项目分类列表成功",
            "data": {
                "total": len(categorized_projects),
                "page": page,
                "limit": limit,
                "items": paginated_items,
                "category": category
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取项目分类列表失败：{str(e)}")


@router.get("/detail", dependencies=[DependAuth])
async def get_project_details(
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(10, ge=1, le=100, description="每页数量")
):
    """
    获取项目详细数据并分类
    返回：项目详细信息列表，包含项目分类（未开始/进行中/已结项）
    """
    try:
        # 获取所有项目
        offset = (page - 1) * limit
        projects = await Projects.all().offset(offset).limit(limit).order_by("-created_at")
        total = await Projects.all().count()
        
        # 分类处理
        categorized_projects = []
        today = date.today()
        
        for project in projects:
            # 确定项目状态类别
            category = "未知"
            if project.project_status:
                status = project.project_status.strip().lower()
                if status in ['未开始', 'not started', '未启动']:
                    category = "未开始"
                elif status in ['进行中', 'in progress', '执行中', '进行']:
                    category = "进行中"
                elif status in ['已结项', 'completed', '完成', '已完工']:
                    category = "已结项"
                else:
                    # 根据日期判断
                    if project.planned_start_date and project.planned_start_date > today:
                        category = "未开始"
                    elif project.actual_end_date:
                        category = "已结项"
                    else:
                        category = "进行中"
            else:
                # 默认根据日期判断
                if project.planned_start_date and project.planned_start_date > today:
                    category = "未开始"
                elif project.actual_end_date:
                    category = "已结项"
                else:
                    category = "进行中"
            
            project_dict = {
                "project_id": project.project_id,
                "project_serial_number": project.project_serial_number,
                "project_name": project.project_name,
                "project_manager": project.project_manager,
                "planned_start_date": project.planned_start_date.isoformat() if project.planned_start_date else None,
                "planned_end_date": project.planned_end_date.isoformat() if project.planned_end_date else None,
                "actual_end_date": project.actual_end_date.isoformat() if project.actual_end_date else None,
                "project_status": project.project_status,
                "category": category,
                "created_at": project.created_at.isoformat() if hasattr(project, 'created_at') else None,
                "updated_at": project.updated_at.isoformat() if hasattr(project, 'updated_at') else None
            }
            categorized_projects.append(project_dict)
        
        return {
            "code": 200,
            "msg": "获取项目详情成功",
            "data": {
                "total": total,
                "page": page,
                "limit": limit,
                "items": categorized_projects,
                "categories": {
                    "未开始": len([p for p in categorized_projects if p["category"] == "未开始"]),
                    "进行中": len([p for p in categorized_projects if p["category"] == "进行中"]),
                    "已结项": len([p for p in categorized_projects if p["category"] == "已结项"]),
                    "未知": len([p for p in categorized_projects if p["category"] == "未知"])
                }
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取项目详情失败：{str(e)}")


@router.get("/tasks", dependencies=[DependAuth])
async def get_task_list(
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(10, ge=1, le=100, description="每页数量")
):
    """
    获取任务列表（临时实现：使用 projects 表模拟任务数据）
    返回：任务列表，分页数据
    """
    try:
        # 临时方案：从 projects 表获取数据作为任务列表
        offset = (page - 1) * limit
        projects = await Projects.all().offset(offset).limit(limit).order_by("-created_at")
        total = await Projects.all().count()
        
        # 转换为任务格式
        tasks = []
        for project in projects:
            task_item = {
                "task_id": project.project_id,
                "task_name": project.project_name,
                "task_type": "milestone",  # 默认为里程碑任务
                "task_status": project.project_status or "进行中",
                "owner_name": project.project_manager or "未分配",
                "planned_start_date": project.planned_start_date.isoformat() if project.planned_start_date else None,
                "planned_end_date": project.planned_end_date.isoformat() if project.planned_end_date else None,
            }
            tasks.append(task_item)
        
        return {
            "code": 200,
            "msg": "获取任务列表成功",
            "data": {
                "total": total,
                "page": page,
                "limit": limit,
                "items": tasks
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取任务列表失败：{str(e)}")


@router.get("/status/stats", dependencies=[DependAuth])
async def get_project_status_stats():
    """
    获取项目状态分布统计（用于扇形图）
    返回：各状态项目的数量及占比
    """
    try:
        # 获取所有项目
        all_projects = await Projects.all()
        total = len(all_projects)
        
        if total == 0:
            return {
                "code": 200,
                "msg": "获取项目状态分布成功",
                "data": {
                    "total": 0,
                    "statuses": []
                }
            }
        
        # 按状态分类统计
        status_counts = {}
        for project in all_projects:
            # 优先使用项目状态字段
            if project.project_status:
                status = project.project_status.strip()
            else:
                # 根据日期推断状态
                today = date.today()
                if project.planned_start_date and project.planned_start_date > today:
                    status = "未开始"
                elif project.actual_end_date:
                    status = "已结项"
                else:
                    status = "进行中"
            
            if status not in status_counts:
                status_counts[status] = 0
            status_counts[status] += 1
        
        # 转换为前端需要的格式
        statuses = [
            {
                "name": name,
                "value": count,
                "percentage": round((count / total) * 100, 2)
            }
            for name, count in sorted(status_counts.items(), key=lambda x: x[1], reverse=True)
        ]
        
        return {
            "code": 200,
            "msg": "获取项目状态分布成功",
            "data": {
                "total": total,
                "statuses": statuses
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取项目状态分布失败：{str(e)}")


@router.get("/abnormal-task-owner-stats", dependencies=[DependAuth])
async def get_abnormal_task_owner_stats():
    """
    获取异常子任务负责人统计
    返回：各负责人异常任务数量统计
    
    注意：当前使用 projects 表模拟数据，后续需要实现独立的 task 表
    """
    try:
        # 临时方案：基于 projects 表模拟（因为没有独立的 task 表）
        all_projects = await Projects.all()
        
        # 按项目经理统计（假设项目经理也是任务负责人）
        manager_stats = {}
        for project in all_projects:
            manager = project.project_manager or "未分配"
            if manager not in manager_stats:
                manager_stats[manager] = 0
            
            # 假设延期的项目为异常任务
            if project.planned_end_date and project.actual_end_date is None:
                from datetime import date
                if project.planned_end_date < date.today():
                    manager_stats[manager] += 1
        
        # 转换为前端需要的格式
        result_data = [
            {"owner_name": str(owner), "first_abnormal_count": int(count)}
            for owner, count in sorted(manager_stats.items(), key=lambda x: x[1], reverse=True)[:10]
            if count > 0  # 只显示有异常任务的负责人
        ]
        
        return {
            "code": 200,
            "msg": "获取异常任务统计成功",
            "data": result_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取异常任务统计失败：{str(e)}")


@router.get("/owner-abnormal-tasks/{owner}", dependencies=[DependAuth])
async def get_owner_abnormal_tasks(
    owner: str,
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(10, ge=1, le=100, description="每页数量")
):
    """
    获取指定负责人异常任务详情
    返回：特定负责人的所有异常任务详情
    """
    # 这里需要根据实际的任务模型来实现
    # 目前返回模拟数据
    return {
        "code": 200,
        "msg": f"获取负责人{owner}的异常任务成功",
        "data": {
            "owner": owner,
            "total": 0,
            "page": page,
            "limit": limit,
            "items": []
        }
    }


# ============================================================
# 以下为动态参数路由，必须放在具体路径路由之后
# ============================================================

@router.post("/", response_model=ProjectsSchema)
async def create_project(
    project: ProjectsCreate,
    current_user: User = DependAuth
):
    """
    创建项目
    """
    result = await Projects.create(**project.model_dump())
    return await result.to_dict()


@router.put("/{project_id}", response_model=ProjectsSchema)
async def update_project(
    project_id: int,
    project: ProjectsUpdate,
    current_user: User = DependAuth
):
    """
    更新项目
    """
    try:
        db_project = await Projects.get(project_id=project_id)
    except DoesNotExist:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    update_data = project.model_dump(exclude_unset=True)
    db_project.update_from_dict(update_data)
    await db_project.save()
    return await db_project.to_dict()


@router.delete("/{project_id}")
async def delete_project(
    project_id: int,
    current_user: User = DependAuth
):
    """
    删除项目
    """
    try:
        db_project = await Projects.get(project_id=project_id)
    except DoesNotExist:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    await db_project.delete()
    return {"message": "删除成功"}


@router.get("/{project_id}", response_model=ProjectsSchema)
async def get_project(
    project_id: int,
    current_user: User = DependAuth
):
    """
    获取单个项目
    """
    try:
        project = await Projects.get(project_id=project_id)
        return await project.to_dict()
    except DoesNotExist:
        raise HTTPException(status_code=404, detail="项目不存在")


@router.get("/all", response_model=Dict[str, Any])
async def get_all_projects(current_user: User = DependAuth):
    """
    获取所有项目数据（不分页）
    返回：projects 表中的所有记录
    """
    try:
        # 获取所有项目数据
        all_projects = await Projects.all().order_by("-created_at")
        
        # 将 ORM 对象转换为字典
        projects_data = [project.__dict__ for project in all_projects]
        
        return {
            "code": 200,
            "msg": "获取所有项目数据成功",
            "data": {
                "total": len(projects_data),
                "items": projects_data
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取所有项目数据失败：{str(e)}")


# ==================== 项目管理首页新增接口 ====================
# 注意：静态路径必须放在动态路径（如 /{project_id}）之前

@router.get("/stats")
async def get_project_category_stats():
    """
    获取项目分类统计数据（用于首页顶部卡片展示）
    返回：总项目数、未开始项目数、进行中项目数、已结项项目数
    """
    try:
        from datetime import date
        today = date.today()
        
        all_projects = await Projects.all()
        total = len(all_projects)
        
        not_started = 0
        ongoing = 0
        completed = 0
        
        for project in all_projects:
            # 根据实际结束日期判断是否已结项
            if project.actual_end_date and project.actual_end_date < today:
                completed += 1
            # 根据计划开始日期判断是否未开始
            elif project.planned_start_date and project.planned_start_date > today:
                not_started += 1
            else:
                ongoing += 1
        
        return {
            "total_projects": total,
            "not_started_projects": not_started,
            "ongoing_projects": ongoing,
            "completed_projects": completed
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取项目分类统计失败：{str(e)}")


@router.get("/projects-list")
async def get_projects_list():
    """
    获取简化的项目列表（用于下拉选择）
    返回：只包含 project_id 和 project_name
    """
    try:
        all_projects = await Projects.all().order_by("project_name")
        
        result = []
        for project in all_projects:
            result.append({
                "project_id": project.project_id,
                "project_name": project.project_name
            })
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取项目列表失败：{str(e)}")


@router.get("/detail")
async def get_projects_detail():
    """
    获取所有项目的详细信息并自动分类
    返回：包含完整项目信息和自动分类的数据
    """
    try:
        from datetime import date
        today = date.today()
        
        all_projects = await Projects.all().order_by("-created_at")
        result = []
        
        for project in all_projects:
            # 自动分类逻辑
            category = "进行中"
            if project.actual_end_date and project.actual_end_date < today:
                category = "已结项"
            elif project.planned_start_date and project.planned_start_date > today:
                category = "未开始"
            
            project_dict = project.__dict__.copy()
            project_dict["category"] = category
            result.append(project_dict)
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取项目详细数据失败：{str(e)}")


@router.get("/details", dependencies=[DependAuth])
async def get_project_details_paginated(
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(10, ge=1, le=100, description="每页数量")
):
    """
    获取项目详细数据（分页版本）
    返回：项目详细信息列表，支持分页
    使用 ProjectMain 表
    """
    try:
        from app.models.project_main import ProjectMain
        from app.models.project_tasks import ProjectTasks
        
        offset = (page - 1) * size
        projects = await ProjectMain.all().offset(offset).limit(size).order_by("-created_at")
        total = await ProjectMain.all().count()
        
        result = []
        for project in projects:
            # 查询项目相关任务统计
            task_count = await ProjectTasks.filter(project_name=project.project_name).count()
            completed_count = await ProjectTasks.filter(
                project_name=project.project_name,
                task_status__in=['完成', '已完成', '按时完成']
            ).count()
            
            completion_rate = round(completed_count / task_count * 100, 1) if task_count > 0 else 0
            
            # 自动分类逻辑
            category = "进行中"
            if project.estimated_completion_date:
                from datetime import date
                today = date.today()
                if project.estimated_completion_date < today:
                    category = "已结项"
            if project.estimated_start_date:
                from datetime import date
                today = date.today()
                if project.estimated_start_date > today:
                    category = "未开始"
            
            project_dict = {
                "id": project.id,
                "project_number": project.project_number or '',
                "project_name": project.project_name,
                "project_manager": project.project_manager or '',
                "category": category,
                "task_count": task_count,
                "completion_rate": completion_rate,
                "estimated_start_date": project.estimated_start_date.strftime('%Y-%m-%d') if project.estimated_start_date else None,
                "estimated_completion_date": project.estimated_completion_date.strftime('%Y-%m-%d') if project.estimated_completion_date else None,
                "created_at": project.created_at.strftime('%Y-%m-%d %H:%M:%S') if project.created_at else None
            }
            result.append(project_dict)
        
        return {
            "code": 200,
            "msg": "获取项目详细数据成功",
            "data": {
                "total": total,
                "page": page,
                "size": size,
                "items": result
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取项目详细数据失败：{str(e)}")


@router.get("/task/list")
async def get_task_list(
    limit: int = Query(20, ge=1, le=100, description="每页数量"),
    offset: int = Query(0, ge=0, description="偏移量")
):
    """
    分页获取任务列表数据
    注意：当前使用 projects 表模拟任务数据
    """
    try:
        all_projects = await Projects.all().offset(offset).limit(limit)
        total = await Projects.all().count()
        
        # 将项目数据转换为任务格式
        tasks = []
        for project in all_projects:
            task = {
                "projectNo": getattr(project, 'project_serial_number', ''),
                "projectName": project.project_name,
                "wbsNo": "1",  # 默认 WBS 编码
                "taskName": f"{project.project_name} - 主任务",
                "owner": project.project_manager or "",
                "taskType": "Milestone",
                "priority": "Normal",
                "status": project.project_status or "进行中",
                "planStart": str(project.planned_start_date) if project.planned_start_date else None,
                "planEnd": str(project.planned_end_date) if project.planned_end_date else None,
                "progress": "50"  # 默认进度
            }
            tasks.append(task)
        
        return {
            "data": tasks,
            "total": total
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取任务列表失败：{str(e)}")


@router.get("/task-gantt-data")
async def get_task_gantt_data(project_name: Optional[str] = Query(None, description="项目名称")):
    """
    获取甘特图展示所需的任务数据
    支持按项目名称过滤
    """
    try:
        query = Projects.all()
        if project_name:
            query = Projects.filter(project_name__icontains=project_name)
        
        all_projects = await query.order_by("planned_start_date")
        
        result = []
        for project in all_projects:
            task = {
                "task_id": project.project_id,
                "task_name": project.project_name,
                "wbs_code": getattr(project, 'project_serial_number', '1'),
                "planned_start_date": str(project.planned_start_date) if project.planned_start_date else None,
                "planned_end_date": str(project.planned_end_date) if project.planned_end_date else None,
                "actual_start_date": str(project.actual_start_date) if project.actual_start_date else None,
                "actual_end_date": str(project.actual_end_date) if project.actual_end_date else None,
                "progress": 50.0,  # 默认进度
                "task_status": project.project_status or "进行中",
                "task_owner": project.project_manager or ""
            }
            result.append(task)
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取甘特图数据失败：{str(e)}")


@router.get("/abnormal-task-owner-stats")
async def get_abnormal_task_owner_stats():
    """
    获取异常节点负责人统计数据（前 15 名）
    注意：当前使用模拟数据
    """
    try:
        # TODO: 实现真实的异常任务统计逻辑
        # 当前返回模拟数据
        return [
            {"owner_name": "张三", "first_abnormal_count": 5, "delayed_progress_count": 3},
            {"owner_name": "李四", "first_abnormal_count": 3, "delayed_progress_count": 2},
            {"owner_name": "王五", "first_abnormal_count": 7, "delayed_progress_count": 4},
            {"owner_name": "赵六", "first_abnormal_count": 2, "delayed_progress_count": 1},
            {"owner_name": "钱七", "first_abnormal_count": 4, "delayed_progress_count": 2}
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取异常任务统计失败：{str(e)}")


@router.get("/project/status/stats")
async def get_project_status_stats():
    """
    获取项目状态分布（用于饼图展示）
    返回：按项目状态分类的统计数据
    """
    try:
        from datetime import date
        today = date.today()
        
        all_projects = await Projects.all()
        total_count = len(all_projects)
        
        print(f"[DEBUG] 项目总数：{total_count}")
        
        # 统计各状态的项目数量
        status_count = {}
        for project in all_projects:
            # 确定项目状态
            if project.project_status and project.project_status.strip():
                status = project.project_status.strip()
            else:
                # 根据日期推断状态
                if project.actual_end_date and project.actual_end_date < today:
                    status = "已完成"
                elif project.planned_start_date and project.planned_start_date > today:
                    status = "未开始"
                else:
                    status = "进行中"
            
            print(f"[DEBUG] 项目：{project.project_name}, 状态：{status}")
            status_count[status] = status_count.get(status, 0) + 1
        
        print(f"[DEBUG] 状态统计结果：{status_count}")
        
        # 转换为饼图需要的格式
        statuses = [
            {"name": name, "value": count}
            for name, count in status_count.items()
        ]
        
        # 如果没有数据，返回一些模拟数据用于测试
        if not statuses:
            print("[WARNING] 没有真实数据，返回模拟数据")
            statuses = [
                {"name": "未开始", "value": 5},
                {"name": "进行中", "value": 12},
                {"name": "已完成", "value": 8}
            ]
        
        return {
            "code": 200,
            "msg": "获取项目状态分布成功",
            "data": {
                "statuses": statuses
            }
        }
    except Exception as e:
        print(f"[ERROR] 获取项目状态分布失败：{str(e)}")
        raise HTTPException(status_code=500, detail=f"获取项目状态分布失败：{str(e)}")


@router.get("/project/manager/load/stats")
async def get_project_manager_load_stats():
    """
    获取项目经理负载统计（用于柱状图展示）
    返回：每个项目经理负责的项目数量
    """
    try:
        all_projects = await Projects.all()
        total_count = len(all_projects)
        
        print(f"[DEBUG] 项目总数：{total_count}")
        
        # 统计每个项目经理的项目数
        manager_count = {}
        for project in all_projects:
            manager = project.project_manager or "未知"
            if manager.strip():
                manager = manager.strip()
            manager_count[manager] = manager_count.get(manager, 0) + 1
            print(f"[DEBUG] 项目：{project.project_name}, 经理：{manager}")
        
        print(f"[DEBUG] 经理负载统计：{manager_count}")
        
        # 转换为柱状图需要的格式
        load_bar = [
            {"name": name, "value": count}
            for name, count in manager_count.items()
        ]
        
        # 按项目数排序，取前 10 名
        load_bar.sort(key=lambda x: x["value"], reverse=True)
        load_bar = load_bar[:10]
        
        # 如果没有数据，返回一些模拟数据用于测试
        if not load_bar:
            print("[WARNING] 没有真实数据，返回模拟数据")
            load_bar = [
                {"name": "张三", "value": 12},
                {"name": "李四", "value": 8},
                {"name": "王五", "value": 15},
                {"name": "赵六", "value": 6},
                {"name": "钱七", "value": 9}
            ]
        
        return {
            "code": 200,
            "msg": "获取项目经理负载统计成功",
            "data": {
                "load_bar": load_bar
            }
        }
    except Exception as e:
        print(f"[ERROR] 获取项目经理负载统计失败：{str(e)}")
        raise HTTPException(status_code=500, detail=f"获取项目经理负载统计失败：{str(e)}")