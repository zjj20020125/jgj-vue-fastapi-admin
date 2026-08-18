from tortoise import fields
from app.models.base import BaseModel


class AssetCategoryDict(BaseModel):
    category_code = fields.CharField(max_length=20, unique=True, description='分类编码（如：680-台式机, 681-打印机）')
    category_name = fields.CharField(max_length=50, description='分类名称')
    created_at = fields.DatetimeField(auto_now_add=True, description='创建时间')
    is_valid = fields.BooleanField(default=True, description='是否有效')

    class Meta:
        table = 'asset_category_dict'
        table_description = '资产分类字典表'

    def __str__(self):
        return f"AssetCategoryDict(id={self.id}, code={self.category_code}, name={self.category_name})"


class FixedAsset(BaseModel):
    asset_code = fields.CharField(max_length=20, unique=True, description='资产编码（业务唯一键，如：680-0085）')
    asset_name = fields.CharField(max_length=50, description='资产名称（如：台式机、打印机）')
    asset_model = fields.CharField(max_length=100, null=True, description='规格型号（如：DELL 3020）')
    asset_qty = fields.IntField(default=1, description='资产数量')
    dept_name = fields.CharField(max_length=50, description='使用部门')
    user_name = fields.CharField(max_length=50, null=True, description='使用人')
    location = fields.CharField(max_length=50, description='存放地点')
    entry_date = fields.DateField(description='实物入账日期')
    original_value = fields.DecimalField(max_digits=12, decimal_places=2, default=0.00, description='资产原值（元）')
    accum_depreciation = fields.DecimalField(max_digits=12, decimal_places=2, default=0.00, description='累计折旧（元）')
    net_value = fields.DecimalField(max_digits=12, decimal_places=2, default=0.00, description='净值（元）')
    is_over_age = fields.BooleanField(default=False, description='是否逾龄：0-否，1-是')
    asset_status = fields.CharField(max_length=20, default='在用', description='使用状态：在用/闲置/待报废')
    created_at = fields.DatetimeField(auto_now_add=True, description='记录创建时间')
    updated_at = fields.DatetimeField(auto_now=True, description='记录更新时间')
    data_source = fields.CharField(max_length=50, default='结构件事业部计算机明细', description='数据来源标识')
    is_valid = fields.BooleanField(default=True, description='是否有效')

    class Meta:
        table = 'fixed_asset'
        table_description = '固定资产明细表（结构件事业部计算机资产）'

    def __str__(self):
        return f"FixedAsset(id={self.id}, code={self.asset_code}, name={self.asset_name})"
