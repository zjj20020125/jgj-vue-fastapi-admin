from tortoise import fields
from app.models.base import BaseModel


class QuotationProduct(BaseModel):
    name = fields.CharField(max_length=200, description='产品名称')
    customer_name = fields.CharField(max_length=200, null=True, description='客户名称')
    drawing_no = fields.CharField(max_length=100, null=True, description='客户图号')
    product_category = fields.CharField(max_length=200, null=True, description='产品归类')
    material = fields.CharField(max_length=200, null=True, description='材质')
    quantity = fields.IntField(default=1, description='客户需求数量')
    net_weight = fields.DecimalField(max_digits=12, decimal_places=2, null=True, description='净重(kg)')
    packaging_plan = fields.CharField(max_length=200, null=True, description='包装方案')
    has_moq = fields.CharField(max_length=500, null=True, description='是否有起订量')
    remark = fields.TextField(null=True, description='备注')

    finance_backlog_price = fields.DecimalField(max_digits=12, decimal_places=2, null=True, description='积压物料单价')
    finance_outsourced = fields.DecimalField(max_digits=12, decimal_places=2, null=True, description='外购件')
    finance_profile = fields.DecimalField(max_digits=12, decimal_places=2, null=True, description='型材')
    finance_plate = fields.DecimalField(max_digits=12, decimal_places=2, null=True, description='板材')
    finance_material_total = fields.DecimalField(max_digits=12, decimal_places=2, null=True, description='单件材料')
    finance_processing = fields.DecimalField(max_digits=12, decimal_places=2, null=True, description='单件加工费')
    finance_surface = fields.DecimalField(max_digits=12, decimal_places=2, null=True, description='表处费')
    finance_direct_cost = fields.DecimalField(max_digits=12, decimal_places=2, null=True, description='直接成本')
    finance_manufacturing = fields.DecimalField(max_digits=12, decimal_places=2, null=True, description='制造管理成本')
    finance_packaging = fields.DecimalField(max_digits=12, decimal_places=2, null=True, description='包装')
    finance_transport = fields.DecimalField(max_digits=12, decimal_places=2, null=True, description='运输')
    finance_unit_cost = fields.DecimalField(max_digits=12, decimal_places=2, null=True, description='单件成本')
    finance_one_time_fee = fields.DecimalField(max_digits=12, decimal_places=2, null=True, description='一次性费用')
    finance_market_ratio = fields.DecimalField(max_digits=12, decimal_places=4, null=True, description='财务营销占比率')

    marketing_direct_cost = fields.DecimalField(max_digits=12, decimal_places=2, null=True, description='营销直接成本')
    marketing_manufacturing = fields.DecimalField(max_digits=12, decimal_places=2, null=True, description='营销制造管理成本')
    marketing_packaging = fields.DecimalField(max_digits=12, decimal_places=2, null=True, description='营销包装')
    marketing_transport = fields.DecimalField(max_digits=12, decimal_places=2, null=True, description='营销运输')
    marketing_unit_cost = fields.DecimalField(max_digits=12, decimal_places=2, null=True, description='营销单件成本')

    created_at = fields.DatetimeField(auto_now_add=True, description='创建时间')
    updated_at = fields.DatetimeField(auto_now=True, description='更新时间')
    is_valid = fields.BooleanField(default=True, description='是否有效')

    class Meta:
        table = 'quotation_product'
        table_description = '产品报价表'

    def __str__(self):
        return f"QuotationProduct(id={self.id}, name={self.name})"
