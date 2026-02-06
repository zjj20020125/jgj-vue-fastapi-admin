from tortoise import fields
from app.models.base import BaseModel, TimestampMixin
from datetime import datetime


class QualityIssue(BaseModel, TimestampMixin):
    """
    质量问题表
    """
    sequence_number = fields.CharField(max_length=50, description="序号", unique=True)
    project_name = fields.CharField(max_length=200, description="项目名称")
    car_number = fields.CharField(max_length=100, description="车号")
    process_step = fields.CharField(max_length=100, description="工序")
    defect_count = fields.IntField(description="缺陷个数")
    defect_photos = fields.TextField(description="缺陷照片（JSON格式存储）", null=True)
    rework_personnel = fields.CharField(max_length=50, description="返工人员")
    retest_personnel = fields.CharField(max_length=50, description="复探人员")
    retest_result = fields.TextField(description="复探结果", null=True)
    is_active = fields.BooleanField(default=True, description="是否激活")

    class Meta:
        table = "quality_issue"
        table_description = "质量问题表"

    def __str__(self):
        return f"QualityIssue(id={self.id}, sequence_number={self.sequence_number})"


class QualityIssueHistory(BaseModel, TimestampMixin):
    """
    质量问题历史记录表
    """
    quality_issue_id = fields.IntField(description="质量问题ID")
    field_name = fields.CharField(max_length=50, description="字段名")
    old_value = fields.TextField(null=True, description="旧值")
    new_value = fields.TextField(null=True, description="新值")
    changed_by = fields.CharField(max_length=50, null=True, description="修改人")
    changed_at = fields.DatetimeField(auto_now_add=True, description="修改时间")

    class Meta:
        table = "quality_issue_history"
        table_description = "质量问题历史记录表"

    def __str__(self):
        return f"QualityIssueHistory(id={self.id}, quality_issue_id={self.quality_issue_id})"