"""
BOM 相关数据模型
"""
from tortoise import fields, models


class BomFlowRule(models.Model):
    """物料分类→设计BOM工艺流程对照表"""
    id = fields.BigIntField(pk=True, description="主键")
    cat1 = fields.CharField(max_length=200, description="物料分类1（支持斜杠分隔多值）")
    cat2 = fields.CharField(max_length=200, description="物料分类2")
    cat3 = fields.CharField(max_length=200, description="物料分类3")
    flow = fields.CharField(max_length=100, description="输出设计BOM流程")
    create_time = fields.DatetimeField(null=True, description="创建时间")
    update_time = fields.DatetimeField(null=True, description="更新时间")

    class Meta:
        table = "bom_flow_rule"
        ordering = ["id"]


class MaterialMaster(models.Model):
    """物料主数据（ERP 物料表，只读使用，仅声明 BOM 转换所需字段）"""
    material_id = fields.BigIntField(pk=True, generated=True, description="物料ID")
    material_code = fields.CharField(max_length=64, unique=True, description="编码")
    material_name = fields.CharField(max_length=200, description="名称")
    spec_model = fields.CharField(max_length=200, null=True, description="规格型号")
    drawing_material_name = fields.CharField(max_length=200, null=True, description="图纸材料名称（匹配键）")
    base_unit = fields.CharField(max_length=20, null=True, description="基本计量单位")
    material_grade = fields.CharField(max_length=100, null=True, description="材料牌号")
    material_basic_category = fields.CharField(max_length=50, null=True, description="物料基本分类")
    approval_doc = fields.CharField(max_length=100, null=True, description="批准文号（标准）")

    class Meta:
        table = "material_master"


class MaterialGroupDict(models.Model):
    """物料组编码字典表（自制件/虚拟件系列编码）"""
    id = fields.BigIntField(pk=True, generated=True, description="记录唯一ID")
    material_type = fields.CharField(max_length=20, description="物料类型：自制件/虚拟件", index=True)
    group_name = fields.CharField(max_length=50, description="系列名称，如城轨系列/机车")
    group_code = fields.IntField(description="物料组编码，如2100/9100")

    class Meta:
        table = "material_group_dict"
        table_description = "物料组编码字典表（自制件/虚拟件系列编码）"
        # 同一物料类型下：编码唯一、系列名称唯一
        unique_together = (
            ("material_type", "group_code"),
            ("material_type", "group_name"),
        )
