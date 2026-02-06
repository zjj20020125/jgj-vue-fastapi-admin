from tortoise import fields
from .base import BaseModel, TimestampMixin


class ProjectMain(BaseModel, TimestampMixin):
    """
    项目主表
    """
    project_name = fields.CharField(max_length=200, description="项目名称", index=True)
    project_manager = fields.CharField(max_length=100, description="项目经理", index=True)
    estimated_start_date = fields.DatetimeField(null=True, description="预计开始时间")
    estimated_completion_date = fields.DatetimeField(null=True, description="预计完成时间")
    project_number = fields.CharField(max_length=50, unique=True, description="项目序号", index=True)

    class Meta:
        table = "project_main"
        table_description = "项目主表"

    def __str__(self):
        return self.project_name