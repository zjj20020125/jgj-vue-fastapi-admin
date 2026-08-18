from tortoise import fields
from app.models.base import BaseModel


class TimestampMixin:
    create_time = fields.DatetimeField(auto_now_add=True, index=True)
    update_time = fields.DatetimeField(auto_now=True, index=True)


class OfficeEquipment(BaseModel, TimestampMixin):
    equipment_code = fields.CharField(max_length=50, description='设备编码', unique=True)
    equipment_name = fields.CharField(max_length=100, description='设备名称')
    model = fields.CharField(max_length=200, null=True, description='型号规格')
    brand = fields.CharField(max_length=50, null=True, description='品牌')
    purchase_date = fields.DateField(null=True, description='购入日期')
    purchase_price = fields.DecimalField(max_digits=12, decimal_places=2, null=True, description='购入价格')
    location = fields.CharField(max_length=100, null=True, description='存放位置')
    status = fields.CharField(max_length=20, default='normal', description='设备状态：normal/repair/scrapped')
    keeper = fields.CharField(max_length=50, null=True, description='保管人')
    keeper_job_number = fields.CharField(max_length=20, null=True, description='保管人工号')
    dept_id = fields.IntField(null=True, description='所属部门ID')
    dept_name = fields.CharField(max_length=100, null=True, description='所属部门')
    supplier = fields.CharField(max_length=100, null=True, description='供应商')
    warranty_end_date = fields.DateField(null=True, description='保修截止日期')
    asset_number = fields.CharField(max_length=50, null=True, description='资产编号')
    remark = fields.CharField(max_length=500, null=True, description='备注')
    is_valid = fields.BooleanField(default=True, description='是否有效')

    class Meta:
        table = 'office_equipment'
        table_description = '办公设备主表'

    def __str__(self):
        return f"OfficeEquipment(id={self.id}, name={self.equipment_name})"


class EquipmentRepair(BaseModel, TimestampMixin):
    equipment_id = fields.IntField(null=True, description='设备ID')
    equipment_code = fields.CharField(max_length=50, null=True, description='设备编码')
    equipment_name = fields.CharField(max_length=100, null=True, description='设备名称')
    applicant = fields.CharField(max_length=50, description='申请人')
    applicant_job_number = fields.CharField(max_length=20, null=True, description='申请人工号')
    apply_date = fields.DateField(null=True, description='申请日期')
    problem_description = fields.CharField(max_length=500, description='故障描述')
    status = fields.CharField(max_length=20, default='pending', description='维修状态：pending/processing/completed/cancelled')
    repair_company = fields.CharField(max_length=100, null=True, description='维修单位')
    repair_cost = fields.DecimalField(max_digits=10, decimal_places=2, null=True, description='维修费用')
    repair_date = fields.DateField(null=True, description='维修日期')
    completion_date = fields.DateField(null=True, description='完成日期')
    repair_result = fields.CharField(max_length=500, null=True, description='维修结果')
    remark = fields.CharField(max_length=500, null=True, description='备注')
    is_valid = fields.BooleanField(default=True, description='是否有效')

    class Meta:
        table = 'equipment_repair'
        table_description = '设备维修记录表'

    def __str__(self):
        return f"EquipmentRepair(id={self.id}, equipment={self.equipment_name})"


class EquipmentApply(BaseModel, TimestampMixin):
    apply_type = fields.CharField(max_length=20, description='申请类型：new/replacement/transfer')
    equipment_name = fields.CharField(max_length=100, description='设备名称')
    model = fields.CharField(max_length=200, null=True, description='型号规格')
    brand = fields.CharField(max_length=50, null=True, description='品牌')
    quantity = fields.IntField(default=1, description='数量')
    applicant = fields.CharField(max_length=50, description='申请人')
    applicant_job_number = fields.CharField(max_length=20, null=True, description='申请人工号')
    dept_id = fields.IntField(null=True, description='所属部门ID')
    dept_name = fields.CharField(max_length=100, null=True, description='所属部门')
    apply_date = fields.DateField(null=True, description='申请日期')
    reason = fields.CharField(max_length=500, description='申请理由')
    status = fields.CharField(max_length=20, default='pending', description='申请状态：pending/approved/rejected/purchased/issued/cancelled')
    approver = fields.CharField(max_length=50, null=True, description='审批人')
    approve_date = fields.DateField(null=True, description='审批日期')
    approve_comment = fields.CharField(max_length=500, null=True, description='审批意见')
    purchase_date = fields.DateField(null=True, description='采购日期')
    purchase_price = fields.DecimalField(max_digits=12, decimal_places=2, null=True, description='采购价格')
    supplier = fields.CharField(max_length=100, null=True, description='供应商')
    issue_date = fields.DateField(null=True, description='发放日期')
    equipment_id = fields.IntField(null=True, description='关联设备ID')
    remark = fields.CharField(max_length=500, null=True, description='备注')
    is_valid = fields.BooleanField(default=True, description='是否有效')

    class Meta:
        table = 'equipment_apply'
        table_description = '设备申请记录表'

    def __str__(self):
        return f"EquipmentApply(id={self.id}, type={self.apply_type}, name={self.equipment_name})"
