from typing import Tuple, Optional
from app.models.quality_issue import QualityIssue, QualityIssueHistory
from app.schemas.quality_issue import QualityIssueCreate, QualityIssueUpdate
import json


class QualityIssueController:
    async def create_quality_issue(self, quality_issue: QualityIssueCreate, current_user=None):
        """创建质量问题记录"""
        # 检查并处理缺陷照片字段，确保它是一个字符串
        if quality_issue.defect_photos is None:
            quality_issue.defect_photos = '[]'
        elif not isinstance(quality_issue.defect_photos, str):
            # 如果前端发送了对象而不是字符串，将其转换为JSON字符串
            import json
            quality_issue.defect_photos = json.dumps(quality_issue.defect_photos)
        
        return await QualityIssue.create(**quality_issue.dict())

    async def get_quality_issue(self, quality_issue_id: int):
        """获取质量问题详情"""
        return await QualityIssue.get_or_none(id=quality_issue_id)

    async def get_quality_issue_with_history(self, quality_issue_id: int):
        """获取质量问题详情（包含历史记录）"""
        quality_issue = await QualityIssue.get_or_none(id=quality_issue_id).prefetch_related('histories')
        return quality_issue

    async def update_quality_issue(self, quality_issue_id: int, quality_issue_update: QualityIssueUpdate, current_user=None):
        """更新质量问题记录，并记录变更历史"""
        db_quality_issue = await self.get_quality_issue(quality_issue_id)
        if db_quality_issue:
            # 处理缺陷照片字段
            update_data = quality_issue_update.dict(exclude_unset=True)
            if 'defect_photos' in update_data and update_data['defect_photos'] is not None:
                if not isinstance(update_data['defect_photos'], str):
                    update_data['defect_photos'] = json.dumps(update_data['defect_photos'])
            
            # 记录变更历史
            for field, new_value in update_data.items():
                old_value = getattr(db_quality_issue, field)
                
                # 对于复杂对象（如JSON字符串），转换为字符串比较
                if isinstance(old_value, (dict, list)):
                    old_value_str = json.dumps(old_value, ensure_ascii=False)
                else:
                    old_value_str = str(old_value) if old_value is not None else None
                    
                if isinstance(new_value, (dict, list)):
                    new_value_str = json.dumps(new_value, ensure_ascii=False)
                else:
                    new_value_str = str(new_value) if new_value is not None else None
                
                # 如果值发生变化，则记录历史
                if old_value_str != new_value_str:
                    await QualityIssueHistory.create(
                        quality_issue_id=quality_issue_id,
                        field_name=field,
                        old_value=old_value_str,
                        new_value=new_value_str,
                        changed_by=getattr(current_user, 'username', 'system') if current_user else 'system'
                    )
            
            # 更新实际数据
            for field, value in update_data.items():
                setattr(db_quality_issue, field, value)
            await db_quality_issue.save()
        return db_quality_issue

    async def delete_quality_issue(self, quality_issue_id: int):
        """删除质量问题记录"""
        db_quality_issue = await self.get_quality_issue(quality_issue_id)
        if db_quality_issue:
            await db_quality_issue.delete()
            return True
        return False

    async def get_quality_issues(
        self, 
        page: int = 1, 
        page_size: int = 10, 
        is_active: Optional[bool] = None,
        project_name: Optional[str] = None,
        car_number: Optional[str] = None,
        process_step: Optional[str] = None
    ) -> Tuple[int, list]:
        """获取质量问题列表"""
        search = {}
        
        # 应用过滤条件
        if is_active is not None:
            search['is_active'] = is_active
        if project_name:
            search['project_name__icontains'] = project_name
        if car_number:
            search['car_number__icontains'] = car_number
        if process_step:
            search['process_step__icontains'] = process_step
        
        total = await QualityIssue.filter(**search).count()
        quality_issues = await QualityIssue.filter(**search).offset((page - 1) * page_size).limit(page_size).order_by('-created_at')
        return total, quality_issues

    async def toggle_quality_issue_status(self, quality_issue_id: int):
        """切换质量问题状态"""
        db_quality_issue = await self.get_quality_issue(quality_issue_id)
        if db_quality_issue:
            db_quality_issue.is_active = not db_quality_issue.is_active
            await db_quality_issue.save()
        return db_quality_issue

    async def get_quality_issue_history(self, quality_issue_id: int):
        """获取质量问题的历史记录"""
        return await QualityIssueHistory.filter(quality_issue_id=quality_issue_id).order_by('-changed_at')


# 创建控制器实例
quality_issue = QualityIssueController()