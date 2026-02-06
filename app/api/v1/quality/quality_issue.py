from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from app.schemas.quality_issue import (
    QualityIssueCreate, QualityIssueUpdate, QualityIssue, QualityIssueListResponse, QualityIssueWithHistory, QualityIssueHistoryItem
)
from app.controllers import quality_issue as quality_issue_controller
from app.core.dependency import DependAuth
from app.models.admin import User

router = APIRouter()


@router.post("/", response_model=QualityIssue, dependencies=[DependAuth])
async def create_quality_issue(
    quality_issue: QualityIssueCreate
):
    """
    创建质量问题记录
    """
    try:
        from app.core.ctx import CTX_USER_ID
        user_id = CTX_USER_ID.get()
        # 这里需要获取用户信息，可以使用User模型查询
        current_user = await User.get(id=user_id)
        return await quality_issue_controller.create_quality_issue(quality_issue, current_user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{quality_issue_id}", response_model=QualityIssueWithHistory, dependencies=[DependAuth])
async def get_quality_issue(
    quality_issue_id: int
):
    """
    获取质量问题详情（包含历史记录）
    """
    quality_issue_with_history = await quality_issue_controller.get_quality_issue_with_history(quality_issue_id)
    if not quality_issue_with_history:
        raise HTTPException(status_code=404, detail="质量问题未找到")
    return quality_issue_with_history


@router.put("/{quality_issue_id}", response_model=QualityIssue, dependencies=[DependAuth])
async def update_quality_issue(
    quality_issue_id: int,
    quality_issue_update: QualityIssueUpdate
):
    """
    更新质量问题记录
    """
    try:
        from app.core.ctx import CTX_USER_ID
        user_id = CTX_USER_ID.get()
        current_user = await User.get(id=user_id)
        updated_quality_issue = await quality_issue_controller.update_quality_issue(
            quality_issue_id, quality_issue_update, current_user
        )
        if not updated_quality_issue:
            raise HTTPException(status_code=404, detail="质量问题未找到")
        return updated_quality_issue
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{quality_issue_id}", dependencies=[DependAuth])
async def delete_quality_issue(
    quality_issue_id: int
):
    """
    删除质量问题记录
    """
    deleted = await quality_issue_controller.delete_quality_issue(quality_issue_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="质量问题未找到")
    return {"message": "质量问题删除成功"}


@router.get("/", response_model=QualityIssueListResponse, dependencies=[DependAuth])
async def list_quality_issues(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    is_active: Optional[bool] = Query(None),
    project_name: Optional[str] = Query(None),
    car_number: Optional[str] = Query(None),
    process_step: Optional[str] = Query(None)
):
    """
    获取质量问题列表
    """
    total, quality_issues = await quality_issue_controller.get_quality_issues(
        page=(skip // limit) + 1, 
        page_size=limit, 
        is_active=is_active, 
        project_name=project_name, 
        car_number=car_number, 
        process_step=process_step
    )
    return QualityIssueListResponse(
        data=quality_issues,
        total=total,
        page=(skip // limit) + 1,
        page_size=limit
    )


@router.patch("/{quality_issue_id}/activate", response_model=QualityIssue, dependencies=[DependAuth])
async def activate_quality_issue(
    quality_issue_id: int
):
    """
    激活/停用质量问题记录
    """
    updated_quality_issue = await quality_issue_controller.toggle_quality_issue_status(
        quality_issue_id
    )
    if not updated_quality_issue:
        raise HTTPException(status_code=404, detail="质量问题未找到")
    return updated_quality_issue


@router.get("/{quality_issue_id}/history", response_model=List[QualityIssueHistoryItem], dependencies=[DependAuth])
async def get_quality_issue_history(
    quality_issue_id: int
):
    """
    获取质量问题的历史记录
    """
    history_items = await quality_issue_controller.get_quality_issue_history(quality_issue_id)
    return history_items