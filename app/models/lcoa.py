"""
LCOA系统数据模型
"""
from tortoise import fields, models


class Lcoa(models.Model):
    """LCOA 流程数据表"""
    id = fields.IntField(pk=True, index=True)
    extracted_date = fields.CharField(max_length=20, null=True, description="提取日期")
    process_node_id = fields.CharField(max_length=100, null=True, description="流程节点 ID")
    process_id = fields.CharField(max_length=100, null=True, description="流程 ID")
    process_title = fields.CharField(max_length=200, null=True, description="流程标题")
    process_name = fields.CharField(max_length=200, null=True, description="流程名称")
    process_type = fields.CharField(max_length=100, null=True, description="流程类型")
    branch = fields.CharField(max_length=100, null=True, description="所属分部")
    department = fields.CharField(max_length=100, null=True, description="所属部门")
    node_operator = fields.CharField(max_length=100, null=True, description="节点操作者")
    node_operation_type = fields.CharField(max_length=100, null=True, description="节点操作类型")
    node_name = fields.CharField(max_length=100, null=True, description="节点名称")
    first_receive_time = fields.CharField(max_length=50, null=True, description="最初接收时间")
    last_process_time = fields.CharField(max_length=50, null=True, description="最后处理时间")
    total_duration = fields.CharField(max_length=50, null=True, description="总计耗时")
    total_timeout = fields.CharField(max_length=50, null=True, description="总计超时")
    
    class Meta:
        table = "lcoa"
        ordering = ["-id"]


class SysNodeal(models.Model):
    """未处理流程数据表"""
    id = fields.IntField(pk=True, index=True)
    extracted_date = fields.CharField(max_length=20, null=True, description="提取日期")
    process_node_id = fields.CharField(max_length=100, null=True, description="流程节点 ID")
    process_id = fields.CharField(max_length=100, null=True, description="流程 ID")
    process_title = fields.CharField(max_length=200, null=True, description="流程标题")
    process_name = fields.CharField(max_length=200, null=True, description="流程名称")
    process_type = fields.CharField(max_length=100, null=True, description="流程类型")
    branch = fields.CharField(max_length=100, null=True, description="所属分部")
    department = fields.CharField(max_length=100, null=True, description="所属部门")
    node_operator = fields.CharField(max_length=100, null=True, description="节点操作者")
    node_operation_type = fields.CharField(max_length=100, null=True, description="节点操作类型")
    node_name = fields.CharField(max_length=100, null=True, description="节点名称")
    first_receive_time = fields.CharField(max_length=50, null=True, description="最初接收时间")
    last_process_time = fields.CharField(max_length=50, null=True, description="最后处理时间")
    total_duration = fields.CharField(max_length=50, null=True, description="总计耗时")
    total_timeout = fields.CharField(max_length=50, null=True, description="总计超时")
    
    class Meta:
        table = "sys_nodeal"
        ordering = ["-id"]


class SysClub(models.Model):
    """部门人员分布统计表"""
    id = fields.IntField(pk=True, index=True)
    extracted_date = fields.CharField(max_length=20, null=True, description="提取日期")
    department = fields.CharField(max_length=100, null=True, description="部门名称")
    personnel_count = fields.CharField(max_length=50, null=True, description="人员数量")
    timeout_count = fields.CharField(max_length=50, null=True, description="超时记录总数")
    
    class Meta:
        table = "sys_club"
        ordering = ["-id"]


class SysXiangxi(models.Model):
    """详细信息统计表"""
    id = fields.IntField(pk=True, index=True)
    extracted_date = fields.CharField(max_length=20, null=True, description="提取日期")
    node_operator = fields.CharField(max_length=100, null=True, description="节点操作者（姓名）")
    department = fields.CharField(max_length=100, null=True, description="所属部门")
    node_operation_type = fields.CharField(max_length=100, null=True, description="流程状态")
    quantity = fields.CharField(max_length=50, null=True, description="数量")
    
    class Meta:
        table = "sys_xiangxi"
        ordering = ["-id"]
