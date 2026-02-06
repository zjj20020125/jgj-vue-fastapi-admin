from tortoise import fields
from .base import BaseModel, TimestampMixin


class Project(BaseModel, TimestampMixin):
    """
    项目信息表
    """
    project_name = fields.CharField(max_length=200, description="项目名称", index=True)
    product_name = fields.CharField(max_length=200, description="产品名称", index=True)
    product_image = fields.CharField(max_length=500, null=True, description="产品示意图")  # 存储图片URL或路径
    customer_name = fields.CharField(max_length=200, description="客户名称", index=True)
    order_status = fields.TextField(null=True, description="订单情况")
    milestone_nodes = fields.JSONField(null=True, description="关键里程碑节点")  # 以JSON格式存储里程碑信息
    # 删除了 responsible_dept 字段，改为 dept_id
    planned_start_date = fields.DatetimeField(null=True, description="计划开始时间")
    planned_end_date = fields.DatetimeField(null=True, description="计划结束时间")
    actual_completion_date = fields.DatetimeField(null=True, description="实际完成时间")
    project_leader = fields.CharField(max_length=100, null=True, description="负责人")
    exception_type = fields.CharField(max_length=100, null=True, description="异常类别")
    impact_duration = fields.CharField(max_length=100, null=True, description="影响周期")
    response_measures = fields.TextField(null=True, description="应对措施")
    
    # 关联用户和部门
    user_id = fields.IntField(null=True, description="负责人ID", index=True)
    dept_id = fields.IntField(null=True, description="部门ID", index=True)

    class Meta:
        table = "project"
        table_description = "项目信息表"

    def __str__(self):
        return self.project_name