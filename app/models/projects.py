from tortoise import fields, models
from .base import TimestampMixin

class Projects(models.Model, TimestampMixin):
    """
    项目信息表（统一使用此表）
    """
    project_id = fields.BigIntField(pk=True, index=True)
    project_serial_number = fields.CharField(max_length=50, null=True, description="项目编号")
    project_name = fields.CharField(max_length=255, description="项目名称", index=True)
    project_manager = fields.CharField(max_length=100, null=True, description="项目负责人")
    planned_start_date = fields.DateField(null=True, description="计划开始日期")
    planned_end_date = fields.DateField(null=True, description="计划结束日期")
    actual_end_date = fields.DatetimeField(null=True, description="实际完成时间")
    project_status = fields.CharField(max_length=255, null=True, description="项目状态")

    class Meta:
        table = "projects"
        table_description = "项目信息主表"

    def __str__(self):
        return self.project_name