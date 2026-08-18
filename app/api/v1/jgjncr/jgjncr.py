from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from datetime import datetime
from app.schemas.jgjncr_copy import (
    JgjNcrCreate, JgjNcrUpdate, JgjNcr, JgjNcrListResponse, 
    JgjNcrWithHistory, JgjNcrHistoryItem, JgjNcrStatistics
)
from app.core.dependency import DependAuth
from app.models.admin import User

router = APIRouter()


@router.post("/", response_model=JgjNcr, dependencies=[DependAuth])
async def create_ncr(
    ncr: JgjNcrCreate
):
    """
    创建NCR记录
    """
    try:
        # 延迟导入控制器
        from app.controllers.jgjncr_copy import jgj_ncr
        from app.core.ctx import CTX_USER_ID
        user_id = CTX_USER_ID.get()
        current_user = await User.get(id=user_id)
        return await jgj_ncr.create_ncr(ncr, current_user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{ncr_id}", response_model=JgjNcrWithHistory, dependencies=[DependAuth])
async def get_ncr(
    ncr_id: int
):
    """
    获取NCR详情（包含历史记录）
    """
    from app.controllers.jgjncr_copy import jgj_ncr
    ncr_with_history = await jgj_ncr.get_ncr_with_history(ncr_id)
    if not ncr_with_history:
        raise HTTPException(status_code=404, detail="NCR记录未找到")
    return ncr_with_history


@router.put("/{ncr_id}", response_model=JgjNcr, dependencies=[DependAuth])
async def update_ncr(
    ncr_id: int,
    ncr_update: JgjNcrUpdate
):
    """
    更新NCR记录
    """
    try:
        from app.controllers.jgjncr_copy import jgj_ncr
        from app.core.ctx import CTX_USER_ID
        user_id = CTX_USER_ID.get()
        current_user = await User.get(id=user_id)
        updated_ncr = await jgj_ncr.update_ncr(ncr_id, ncr_update, current_user)
        if not updated_ncr:
            raise HTTPException(status_code=404, detail="NCR记录未找到")
        return updated_ncr
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{ncr_id}", dependencies=[DependAuth])
async def delete_ncr(
    ncr_id: int
):
    """
    删除NCR记录
    """
    from app.controllers.jgjncr_copy import jgj_ncr
    deleted = await jgj_ncr.delete_ncr(ncr_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="NCR记录未找到")
    return {"message": "NCR记录删除成功"}


@router.get("/", response_model=JgjNcrListResponse, dependencies=[DependAuth])
async def list_ncrs(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    is_active: Optional[bool] = Query(None, description="是否激活"),
    status: Optional[str] = Query(None, description="状态"),
    priority: Optional[str] = Query(None, description="优先级"),
    project_name: Optional[str] = Query(None, description="项目名称"),
    defect_type: Optional[str] = Query(None, description="缺陷类型"),
    inspector: Optional[str] = Query(None, description="检验员")
):
    """
    获取NCR列表
    """
    from app.controllers.jgjncr_copy import jgj_ncr
    total, ncrs = await jgj_ncr.get_ncrs(
        page=page,
        page_size=page_size,
        is_active=is_active,
        status=status,
        priority=priority,
        project_name=project_name,
        defect_type=defect_type,
        inspector=inspector
    )
    return JgjNcrListResponse(
        data=ncrs,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/statistics/overview", response_model=JgjNcrStatistics, dependencies=[DependAuth])
async def get_ncr_statistics():
    """
    获取NCR统计概览
    """
    from app.controllers.jgjncr_copy import jgj_ncr
    statistics = await jgj_ncr.get_ncr_statistics()
    return statistics


@router.get("/statistics/monthly", dependencies=[DependAuth])
async def get_monthly_statistics():
    """
    获取月度统计数据分析
    基于created_at字段统计近一个月的NCR数据，并与上个月对比
    """
    from app.controllers.jgjncr_copy import jgj_ncr
    try:
        monthly_stats = await jgj_ncr.get_monthly_statistics()
        return {
            "code": 200,
            "msg": "获取月度统计成功",
            "data": monthly_stats
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取月度统计失败: {str(e)}")


@router.patch("/{ncr_id}/status", response_model=JgjNcr, dependencies=[DependAuth])
async def update_ncr_status(
    ncr_id: int
):
    """
    更新NCR状态（循环切换）
    """
    from app.controllers.jgjncr_copy import jgj_ncr
    updated_ncr = await jgj_ncr.toggle_ncr_status(ncr_id)
    if not updated_ncr:
        raise HTTPException(status_code=404, detail="NCR记录未找到")
    return updated_ncr


@router.get("/{ncr_id}/history", response_model=List[JgjNcrHistoryItem], dependencies=[DependAuth])
async def get_ncr_history(
    ncr_id: int
):
    """
    获取NCR历史记录
    """
    from app.controllers.jgjncr_copy import jgj_ncr
    history_items = await jgj_ncr.get_ncr_history(ncr_id)
    return history_items


@router.post("/{ncr_id}/close", response_model=JgjNcr, dependencies=[DependAuth])
async def close_ncr(
    ncr_id: int,
    closure_remarks: Optional[str] = None
):
    """
    关闭NCR记录
    """
    try:
        from app.controllers.jgjncr_copy import jgj_ncr
        from app.core.ctx import CTX_USER_ID
        user_id = CTX_USER_ID.get()
        current_user = await User.get(id=user_id)
        
        ncr_update = JgjNcrUpdate(
            status="关闭",
            closure_date=datetime.now().date(),
            closed_by=current_user.username,
            closure_remarks=closure_remarks
        )
        
        updated_ncr = await jgj_ncr.update_ncr(ncr_id, ncr_update, current_user)
        if not updated_ncr:
            raise HTTPException(status_code=404, detail="NCR记录未找到")
        return updated_ncr
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/export/all", dependencies=[DependAuth])
async def export_all_ncr_data():
    """
    导出所有NCR数据
    """
    try:
        # 延迟导入所有需要的模块
        from app.models.jgjncr_copy import JgjNcrCopy
        from app.controllers.jgjncr_copy import jgj_ncr
        
        # 获取所有NCR数据
        all_ncrs = await JgjNcrCopy.filter(is_active=True).order_by('-created_at')
        
        # 转换为字典格式
        export_data = []
        for ncr in all_ncrs:
            export_data.append({
                "NCR编号": ncr.ncr_number,
                "项目名称": ncr.project_name,
                "产品名称": ncr.product_name,
                "供应商名称": ncr.supplier_name or "",
                "缺陷类型": ncr.defect_type,
                "缺陷描述": ncr.defect_description,
                "缺陷位置": ncr.defect_location or "",
                "发现问题日期": ncr.discovery_date.strftime('%Y-%m-%d') if ncr.discovery_date else "",
                "检验日期": ncr.inspection_date.strftime('%Y-%m-%d') if ncr.inspection_date else "",
                "检验员": ncr.inspector,
                "责任部门": ncr.responsible_department,
                "责任人": ncr.responsible_person or "",
                "状态": ncr.status,
                "优先级": ncr.priority,
                "纠正措施": ncr.corrective_action or "",
                "预防措施": ncr.preventive_action or "",
                "措施截止日期": ncr.action_deadline.strftime('%Y-%m-%d') if ncr.action_deadline else "",
                "验证结果": ncr.verification_result or "",
                "验证人": ncr.verified_by or "",
                "验证日期": ncr.verification_date.strftime('%Y-%m-%d') if ncr.verification_date else "",
                "成本影响(元)": float(ncr.cost_impact) if ncr.cost_impact else 0.0,
                "返工工时(小时)": float(ncr.rework_hours) if ncr.rework_hours else 0.0,
                "关闭日期": ncr.closure_date.strftime('%Y-%m-%d') if ncr.closure_date else "",
                "关闭人": ncr.closed_by or "",
                "创建时间": ncr.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                "更新时间": ncr.updated_at.strftime('%Y-%m-%d %H:%M:%S')
            })
        
        return {
            "code": 200,
            "msg": "数据导出成功",
            "data": {
                "total": len(export_data),
                "records": export_data
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"数据导出失败: {str(e)}")


# NCR管理核心统计分析接口
@router.get("/type-distribution", dependencies=[DependAuth])
async def get_ncr_type_distribution():
    """
    获取NCR类型分布统计
    返回：按问题类型分类的NCR数量统计
    """
    try:
        from app.models.jgjncr_copy import JgjNcrCopy
        from collections import defaultdict
        
        # 获取所有活跃的NCR
        ncrs = await JgjNcrCopy.filter(is_active=True)
        
        # 按缺陷类型统计
        type_stats = defaultdict(int)
        for ncr in ncrs:
            type_key = ncr.defect_type or "未分类"
            type_stats[type_key] += 1
        
        # 转换为列表格式并排序
        result = [
            {"type": defect_type, "count": count}
            for defect_type, count in sorted(type_stats.items(), key=lambda x: x[1], reverse=True)
        ]
        
        return {
            "code": 200,
            "msg": "获取NCR类型分布成功",
            "data": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取NCR类型分布失败: {str(e)}")


@router.get("/stage-distribution", dependencies=[DependAuth])
async def get_ncr_stage_distribution():
    """
    获取NCR发生阶段分布统计
    返回：按发生阶段分类的NCR数量统计
    """
    try:
        from app.models.jgjncr_copy import JgjNcrCopy
        from collections import defaultdict
        
        # 获取所有活跃的NCR
        ncrs = await JgjNcrCopy.filter(is_active=True)
        
        # 按发生阶段统计（这里可以根据业务需求调整分类逻辑）
        stage_stats = defaultdict(int)
        for ncr in ncrs:
            # 可以根据缺陷位置或其他字段来判断发生阶段
            stage = "生产阶段"  # 默认值
            if ncr.defect_location:
                location = ncr.defect_location.lower()
                if "原材料" in location or "采购" in location:
                    stage = "采购阶段"
                elif "加工" in location or "制造" in location:
                    stage = "生产阶段"
                elif "装配" in location or "组装" in location:
                    stage = "装配阶段"
                elif "检验" in location or "质检" in location:
                    stage = "检验阶段"
                else:
                    stage = "其他阶段"
            stage_stats[stage] += 1
        
        # 转换为列表格式并排序
        result = [
            {"stage": stage, "count": count}
            for stage, count in sorted(stage_stats.items(), key=lambda x: x[1], reverse=True)
        ]
        
        return {
            "code": 200,
            "msg": "获取NCR阶段分布成功",
            "data": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取NCR阶段分布失败: {str(e)}")


@router.get("/responsibility-analysis", dependencies=[DependAuth])
async def get_responsibility_analysis():
    """
    获取评审阶段责任人员分布统计
    返回：评审阶段各责任人员处理的NCR数量（前5名）
    """
    try:
        from app.models.jgjncr_copy import JgjNcrCopy
        from collections import defaultdict
        
        # 获取所有活跃的NCR
        ncrs = await JgjNcrCopy.filter(is_active=True)
        
        # 按责任人统计
        person_stats = defaultdict(int)
        for ncr in ncrs:
            person = ncr.responsible_person or "未指派"
            person_stats[person] += 1
        
        # 获取前5名
        top_persons = sorted(person_stats.items(), key=lambda x: x[1], reverse=True)[:5]
        
        result = [
            {"person": person, "count": count}
            for person, count in top_persons
        ]
        
        return {
            "code": 200,
            "msg": "获取责任人员分析成功",
            "data": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取责任人员分析失败: {str(e)}")


# NCR数据查询接口
@router.get("/by-stage", dependencies=[DependAuth])
async def get_ncr_by_stage(
    stage: Optional[str] = Query(None, description="阶段"),
    status: Optional[str] = Query(None, description="状态"),
    priority: Optional[str] = Query(None, description="优先级"),
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(10, ge=1, le=100, description="每页数量")
):
    """
    根据阶段获取NCR数据
    参数：stage（阶段）、status（状态）、priority（优先级）、page、limit
    返回：符合条件的NCR列表及总数
    """
    try:
        from app.models.jgjncr_copy import JgjNcrCopy
        from tortoise.expressions import Q
        
        # 构建查询条件
        query = JgjNcrCopy.filter(is_active=True)
        
        if stage:
            # 根据阶段筛选（可以根据业务需求调整）
            if stage == "采购阶段":
                query = query.filter(defect_location__icontains="原材料|采购")
            elif stage == "生产阶段":
                query = query.filter(defect_location__icontains="加工|制造")
            elif stage == "装配阶段":
                query = query.filter(defect_location__icontains="装配|组装")
            elif stage == "检验阶段":
                query = query.filter(defect_location__icontains="检验|质检")
        
        if status:
            query = query.filter(status=status)
        
        if priority:
            query = query.filter(priority=priority)
        
        # 获取总数和分页数据
        total = await query.count()
        offset = (page - 1) * limit
        ncrs = await query.offset(offset).limit(limit).order_by("-created_at")
        
        # 转换为字典格式
        items = []
        for ncr in ncrs:
            items.append({
                "id": ncr.id,
                "ncr_number": ncr.ncr_number,
                "project_name": ncr.project_name,
                "product_name": ncr.product_name,
                "defect_type": ncr.defect_type,
                "defect_location": ncr.defect_location,
                "status": ncr.status,
                "priority": ncr.priority,
                "responsible_person": ncr.responsible_person,
                "discovery_date": ncr.discovery_date.isoformat() if ncr.discovery_date else None,
                "created_at": ncr.created_at.isoformat() if hasattr(ncr, 'created_at') else None
            })
        
        return {
            "code": 200,
            "msg": "获取NCR数据成功",
            "data": {
                "total": total,
                "page": page,
                "limit": limit,
                "items": items
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取NCR数据失败: {str(e)}")


@router.get("/detail/{process_no}", dependencies=[DependAuth])
async def get_ncr_detail(process_no: str):
    """
    获取NCR详情
    参数：process_no（处理编号）
    返回：指定NCR的详细信息
    """
    try:
        from app.models.jgjncr_copy import JgjNcrCopy
        
        # 根据处理编号查找NCR
        ncr = await JgjNcrCopy.get(ncr_number=process_no, is_active=True)
        
        # 转换为详细信息格式
        detail = {
            "id": ncr.id,
            "ncr_number": ncr.ncr_number,
            "project_name": ncr.project_name,
            "product_name": ncr.product_name,
            "supplier_name": ncr.supplier_name,
            "defect_type": ncr.defect_type,
            "defect_description": ncr.defect_description,
            "defect_location": ncr.defect_location,
            "defect_photos": ncr.defect_photos,
            "discovery_date": ncr.discovery_date.isoformat() if ncr.discovery_date else None,
            "inspection_date": ncr.inspection_date.isoformat() if ncr.inspection_date else None,
            "inspector": ncr.inspector,
            "responsible_department": ncr.responsible_department,
            "responsible_person": ncr.responsible_person,
            "status": ncr.status,
            "priority": ncr.priority,
            "corrective_action": ncr.corrective_action,
            "preventive_action": ncr.preventive_action,
            "action_deadline": ncr.action_deadline.isoformat() if ncr.action_deadline else None,
            "verification_result": ncr.verification_result,
            "verified_by": ncr.verified_by,
            "verification_date": ncr.verification_date.isoformat() if ncr.verification_date else None,
            "cost_impact": float(ncr.cost_impact) if ncr.cost_impact else 0.0,
            "rework_hours": float(ncr.rework_hours) if ncr.rework_hours else 0.0,
            "closure_date": ncr.closure_date.isoformat() if ncr.closure_date else None,
            "closed_by": ncr.closed_by,
            "closure_remarks": ncr.closure_remarks,
            "created_at": ncr.created_at.isoformat() if hasattr(ncr, 'created_at') else None,
            "updated_at": ncr.updated_at.isoformat() if hasattr(ncr, 'updated_at') else None
        }
        
        return {
            "code": 200,
            "msg": "获取NCR详情成功",
            "data": detail
        }
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"NCR记录未找到: {str(e)}")


@router.get("/list", dependencies=[DependAuth])
async def get_ncr_list(
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(10, ge=1, le=100, description="每页数量")
):
    """
    获取NCR列表
    参数：page、limit
    返回：NCR列表数据
    """
    try:
        from app.models.jgjncr_copy import JgjNcrCopy
        
        offset = (page - 1) * limit
        ncrs = await JgjNcrCopy.filter(is_active=True).offset(offset).limit(limit).order_by("-created_at")
        total = await JgjNcrCopy.filter(is_active=True).count()
        
        items = []
        for ncr in ncrs:
            items.append({
                "id": ncr.id,
                "ncr_number": ncr.ncr_number,
                "project_name": ncr.project_name,
                "product_name": ncr.product_name,
                "defect_type": ncr.defect_type,
                "status": ncr.status,
                "priority": ncr.priority,
                "responsible_person": ncr.responsible_person,
                "created_at": ncr.created_at.isoformat() if hasattr(ncr, 'created_at') else None
            })
        
        return {
            "code": 200,
            "msg": "获取NCR列表成功",
            "data": {
                "total": total,
                "page": page,
                "limit": limit,
                "items": items
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取NCR列表失败: {str(e)}")