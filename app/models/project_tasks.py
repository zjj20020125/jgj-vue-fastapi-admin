"""
项目任务相关模型
"""
from tortoise import fields, models
from .base import TimestampMixin


class ProjectTasks(models.Model):
    """
    项目任务表
    """
    task_id = fields.IntField(pk=True, description="任务ID")
    project_id = fields.IntField(description="项目ID")
    project_serial_number = fields.CharField(max_length=50, null=True, description="项目编号")
    project_name = fields.CharField(max_length=255, description="项目名称")
    project_manager = fields.CharField(max_length=100, null=True, description="项目经理")
    task_name = fields.CharField(max_length=255, description="任务名称")
    planned_start_date = fields.DateField(null=True, description="计划开始日期")
    planned_end_date = fields.DateField(null=True, description="计划结束日期")
    actual_start_date = fields.DateField(null=True, description="实际开始日期")
    actual_end_date = fields.DateField(null=True, description="实际结束日期")
    progress = fields.DecimalField(max_digits=5, decimal_places=2, null=True, description="进度")
    task_owner = fields.CharField(max_length=100, null=True, description="任务负责人")
    task_status = fields.CharField(max_length=50, null=True, description="任务状态")
    created_at = fields.DatetimeField(null=True, description="创建时间")
    updated_at = fields.DatetimeField(null=True, description="更新时间")

    class Meta:
        table = "project_tasks"
        table_description = "项目任务表"

    def __str__(self):
        return self.task_name


class ProjectTasksSplit(models.Model):
    """
    项目任务分拆表
    """
    split_id = fields.IntField(pk=True, description="拆分任务ID")
    original_task_id = fields.IntField(description="原始任务ID")
    project_id = fields.IntField(null=True, description="项目ID")
    project_name = fields.CharField(max_length=255, null=True, description="项目名称")
    project_manager = fields.CharField(max_length=100, null=True, description="项目经理")
    task_name = fields.CharField(max_length=255, null=True, description="任务名称")
    wbs_code = fields.CharField(max_length=100, null=True, description="WBS编码")
    planned_start_date = fields.DateField(null=True, description="计划开始日期")
    planned_end_date = fields.DateField(null=True, description="计划结束日期")
    actual_start_date = fields.DateField(null=True, description="实际开始日期")
    actual_end_date = fields.DateField(null=True, description="实际结束日期")
    progress = fields.DecimalField(max_digits=5, decimal_places=2, null=True, description="进度")
    task_owner = fields.CharField(max_length=100, description="任务负责人")
    task_status = fields.CharField(max_length=50, null=True, description="任务状态")
    created_at = fields.DatetimeField(null=True, description="创建时间")
    updated_at = fields.DatetimeField(null=True, description="更新时间")

    class Meta:
        table = "project_tasks_split"
        table_description = "项目任务分拆表"

    def __str__(self):
        return self.task_name