from tortoise import fields
from app.models.base import BaseModel, TimestampMixin
from datetime import datetime


class JgjNcrCopy(BaseModel, TimestampMixin):
    """
    JGJ NCR副本表 - 不合格品报告管理
    """
    # 基本信息
    ncr_number = fields.CharField(max_length=50, description="NCR编号", unique=True)
    project_name = fields.CharField(max_length=200, description="项目名称")
    product_name = fields.CharField(max_length=200, description="产品名称")
    supplier_name = fields.CharField(max_length=200, description="供应商名称", null=True)
    
    # 问题描述
    defect_type = fields.CharField(max_length=100, description="缺陷类型")
    defect_description = fields.TextField(description="缺陷描述")
    defect_location = fields.CharField(max_length=200, description="缺陷位置", null=True)
    defect_photos = fields.TextField(description="缺陷照片（JSON格式存储）", null=True)
    
    # 时间信息
    discovery_date = fields.DateField(description="发现问题日期")
    inspection_date = fields.DateField(description="检验日期", null=True)
    
    # 责任信息
    inspector = fields.CharField(max_length=50, description="检验员")
    responsible_department = fields.CharField(max_length=100, description="责任部门")
    responsible_person = fields.CharField(max_length=50, description="责任人", null=True)
    
    # 处理状态
    status = fields.CharField(max_length=50, description="状态", default="待处理")  # 待处理、处理中、已完成、关闭
    priority = fields.CharField(max_length=20, description="优先级", default="中")  # 高、中、低
    
    # 处理措施
    corrective_action = fields.TextField(description="纠正措施", null=True)
    preventive_action = fields.TextField(description="预防措施", null=True)
    action_deadline = fields.DateField(description="措施截止日期", null=True)
    
    # 验证信息
    verification_result = fields.CharField(max_length=50, description="验证结果", null=True)  # 合格、不合格、待验证
    verified_by = fields.CharField(max_length=50, description="验证人", null=True)
    verification_date = fields.DateField(description="验证日期", null=True)
    
    # 成本影响
    cost_impact = fields.DecimalField(max_digits=15, decimal_places=2, description="成本影响", null=True)
    rework_hours = fields.DecimalField(max_digits=10, decimal_places=2, description="返工工时", null=True)
    
    # 关闭信息
    closure_date = fields.DateField(description="关闭日期", null=True)
    closed_by = fields.CharField(max_length=50, description="关闭人", null=True)
    closure_remarks = fields.TextField(description="关闭备注", null=True)
    
    # 系统字段
    is_active = fields.BooleanField(default=True, description="是否激活")
    source_system = fields.CharField(max_length=50, description="来源系统", default="JGJ系统")

    class Meta:
        table = "jgjncr_copy"
        table_description = "JGJ不合格品报告副本表"
        app = "models"

    def __str__(self):
        return f"JgjNcrCopy(id={self.id}, ncr_number={self.ncr_number}, status={self.status})"


# class JgjNcrHistory(BaseModel, TimestampMixin):
#     """
#     JGJ NCR历史记录表
#     """
#     ncr_id = fields.IntField(description="NCR ID")
#     field_name = fields.CharField(max_length=50, description="字段名")
#     old_value = fields.TextField(null=True, description="旧值")
#     new_value = fields.TextField(null=True, description="新值")
#     changed_by = fields.CharField(max_length=50, null=True, description="修改人")
#     changed_at = fields.DatetimeField(auto_now_add=True, description="修改时间")
#     change_reason = fields.TextField(description="变更原因", null=True)
#
#     class Meta:
#         table = "jgjncr_history"
#         table_description = "JGJ NCR历史记录表"
#
#     def __str__(self):
#         return f"JgjNcrHistory(id={self.id}, ncr_id={self.ncr_id})"