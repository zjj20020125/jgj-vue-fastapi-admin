from tortoise import fields, models


class TimestampMixin:
    create_time = fields.DatetimeField(auto_now_add=True, index=True)
    update_time = fields.DatetimeField(auto_now=True, index=True)


class SysWorkCenter(models.Model, TimestampMixin):
    work_center_id = fields.IntField(pk=True, generated=True, description='工作中心ID')
    work_center_code = fields.CharField(max_length=50, description='工作中心编码')
    work_center_name = fields.CharField(max_length=100, description='工作中心名称')
    dept_name = fields.CharField(max_length=100, null=True, description='所属部门')
    is_valid = fields.BooleanField(default=True, description='是否有效')

    class Meta:
        table = 'sys_work_center'
        table_description = '工作中心表'

    def __str__(self):
        return f"SysWorkCenter(id={self.work_center_id}, name={self.work_center_name})"


class SysSupplier(models.Model, TimestampMixin):
    supplier_id = fields.IntField(pk=True, generated=True, description='供应商ID')
    supplier_code = fields.CharField(max_length=50, description='供应商编码')
    supplier_name = fields.CharField(max_length=200, description='供应商名称')
    contact_person = fields.CharField(max_length=50, null=True, description='联系人')
    is_valid = fields.BooleanField(default=True, description='是否有效')

    class Meta:
        table = 'sys_supplier'
        table_description = '供应商表'

    def __str__(self):
        return f"SysSupplier(id={self.supplier_id}, name={self.supplier_name})"


class SysMaterial(models.Model, TimestampMixin):
    material_id = fields.IntField(pk=True, generated=True, description='物料ID')
    material_code = fields.CharField(max_length=50, description='物料编码')
    material_name = fields.CharField(max_length=200, description='物料名称')
    spec = fields.CharField(max_length=200, null=True, description='规格型号')
    unit = fields.CharField(max_length=20, null=True, description='单位')
    is_valid = fields.BooleanField(default=True, description='是否有效')

    class Meta:
        table = 'sys_material'
        table_description = '物料表'

    def __str__(self):
        return f"SysMaterial(id={self.material_id}, code={self.material_code})"


class ProductionOrderMain(models.Model, TimestampMixin):
    order_id = fields.IntField(pk=True, generated=True, description='订单ID')
    order_no = fields.CharField(max_length=500, description='单据编号/生产订单号', index=True)
    project_no = fields.CharField(max_length=200, null=True, description='项目号')
    project_name = fields.CharField(max_length=500, null=True, description='项目名称')
    product_code = fields.CharField(max_length=200, null=True, description='产品编码')
    product_name = fields.CharField(max_length=500, null=True, description='产品名称')
    car_no = fields.CharField(max_length=500, null=True, description='车号')
    order_qty = fields.IntField(null=True, description='订单数量')
    work_center_id = fields.IntField(null=True, description='工作中心ID')
    work_center_name = fields.CharField(max_length=200, null=True, description='工作中心名称')
    order_status = fields.CharField(max_length=100, null=True, description='单据状态')
    actual_start_date = fields.DateField(null=True, description='实际开工日期')

    class Meta:
        table = 'production_order_main'
        table_description = '生产订单主表'

    def __str__(self):
        return f"ProductionOrderMain(id={self.order_id}, order_no={self.order_no})"


class ProductionExceptionDetail(models.Model, TimestampMixin):
    exception_id = fields.IntField(pk=True, generated=True, description='异常记录ID')
    exception_type = fields.CharField(max_length=50, description='异常类型', index=True)
    exception_level = fields.CharField(max_length=20, default='一般', description='异常等级：一般/重要/紧急')
    order_id = fields.IntField(null=True, description='关联生产订单ID')
    order_no = fields.CharField(max_length=500, description='单据编号', index=True)
    project_no = fields.CharField(max_length=200, null=True, description='项目号')
    project_name = fields.CharField(max_length=500, null=True, description='项目名称')
    material_id = fields.IntField(null=True, description='关联物料ID')
    material_code = fields.CharField(max_length=200, null=True, description='物料编码')
    material_name = fields.CharField(max_length=500, null=True, description='物料名称')
    work_center_id = fields.IntField(null=True, description='关联工作中心ID')
    work_center_name = fields.CharField(max_length=200, null=True, description='工作中心名称')
    supplier_id = fields.IntField(null=True, description='关联供应商ID')
    supplier_name = fields.CharField(max_length=500, null=True, description='供应商名称')
    exception_desc = fields.TextField(null=True, description='异常描述')
    exception_qty = fields.IntField(null=True, description='异常数量/项数')
    exception_days = fields.IntField(null=True, description='异常天数/超期天数')
    confirm_date = fields.DateField(null=True, description='异常确认日期')
    handle_status = fields.CharField(max_length=20, default='未处理', description='处理状态：未处理/处理中/已闭环')
    handle_result = fields.TextField(null=True, description='处理结果')
    source_sheet = fields.CharField(max_length=200, description='数据来源Sheet')

    class Meta:
        table = 'production_exception_detail'
        table_description = '生产异常统一明细表'

    def __str__(self):
        return f"ProductionExceptionDetail(id={self.exception_id}, type={self.exception_type})"


SECTION_COLUMNS = {
    '齐套化领料异常': [
        {'key': '单据编号', 'title': '单据编号', 'width': 160},
        {'key': '项目号', 'title': '项目号', 'width': 130},
        {'key': '项目名称', 'title': '项目名称', 'width': 180},
        {'key': '产品编码', 'title': '产品编码', 'width': 130},
        {'key': '产品名称', 'title': '产品名称', 'width': 160},
        {'key': '订单数量', 'title': '订单数量', 'width': 90},
        {'key': '物料编码', 'title': '物料编码', 'width': 130},
        {'key': '物料名称', 'title': '物料名称', 'width': 160},
        {'key': '标准用量', 'title': '标准用量', 'width': 90},
        {'key': '需求数量', 'title': '需求数量', 'width': 90},
        {'key': '入库数量', 'title': '入库数量', 'width': 90},
        {'key': '领料仓库', 'title': '领料仓库', 'width': 120},
        {'key': '实际发料数量', 'title': '实际发料数量', 'width': 110},
        {'key': '退料数量', 'title': '退料数量', 'width': 90},
        {'key': '流程', 'title': '流程', 'width': 120},
        {'key': '工作中心名称', 'title': '工作中心名称', 'width': 140},
        {'key': '车号', 'title': '车号', 'width': 140},
        {'key': '单位用量', 'title': '单位用量', 'width': 90},
    ],
    '已开工超7天未完全领料': [
        {'key': '单据编号', 'title': '单据编号', 'width': 160},
        {'key': '单据状态', 'title': '单据状态', 'width': 90},
        {'key': '项目号', 'title': '项目号', 'width': 130},
        {'key': '项目名称', 'title': '项目名称', 'width': 180},
        {'key': '跟踪号', 'title': '跟踪号', 'width': 130},
        {'key': '产品编码', 'title': '产品编码', 'width': 130},
        {'key': '产品名称', 'title': '产品名称', 'width': 160},
        {'key': '订单数量', 'title': '订单数量', 'width': 90},
        {'key': '物料编码', 'title': '物料编码', 'width': 130},
        {'key': '物料名称', 'title': '物料名称', 'width': 160},
        {'key': '标准用量', 'title': '标准用量', 'width': 90},
        {'key': '需求数量', 'title': '需求数量', 'width': 90},
        {'key': '需求日期', 'title': '需求日期', 'width': 120},
        {'key': '实际发料数量', 'title': '实际发料数量', 'width': 110},
        {'key': '退料数量', 'title': '退料数量', 'width': 90},
        {'key': '单位用量', 'title': '单位用量', 'width': 90},
        {'key': '领送料方式', 'title': '领送料方式', 'width': 110},
        {'key': '工作中心编码', 'title': '工作中心编码', 'width': 130},
        {'key': '工作中心名称', 'title': '工作中心名称', 'width': 140},
        {'key': '车号', 'title': '车号', 'width': 140},
        {'key': '所属产品编码', 'title': '所属产品编码', 'width': 130},
        {'key': '所属产品名称', 'title': '所属产品名称', 'width': 160},
    ],
    '华晟超生产周期未回异常': [
        {'key': '序号', 'title': '序号', 'width': 70},
        {'key': '单据编号', 'title': '单据编号', 'width': 160},
        {'key': '项目名称', 'title': '项目名称', 'width': 180},
        {'key': '物料编码', 'title': '物料编码', 'width': 130},
        {'key': '物料名称', 'title': '物料名称', 'width': 160},
        {'key': '车号', 'title': '车号', 'width': 140},
        {'key': '工序', 'title': '工序', 'width': 140},
        {'key': '标准周期(天)', 'title': '标准周期(天)', 'width': 100},
        {'key': '审核日期', 'title': '审核日期', 'width': 140},
        {'key': '已用天数', 'title': '已用天数', 'width': 90},
        {'key': '超期天数', 'title': '超期天数', 'width': 90},
    ],
    '生产订单关闭及时性': [
        {'key': '入库时间', 'title': '入库时间', 'width': 140},
        {'key': '主制部门', 'title': '主制部门', 'width': 120},
        {'key': '单据编号', 'title': '单据编号', 'width': 160},
        {'key': '事务类型', 'title': '事务类型', 'width': 100},
        {'key': '单据状态', 'title': '单据状态', 'width': 90},
        {'key': '项目号', 'title': '项目号', 'width': 130},
        {'key': '项目名称', 'title': '项目名称', 'width': 180},
        {'key': '产品编码', 'title': '产品编码', 'width': 130},
        {'key': '产品名称', 'title': '产品名称', 'width': 160},
        {'key': '工序名称', 'title': '工序名称', 'width': 100},
        {'key': '工作中心', 'title': '工作中心', 'width': 120},
        {'key': '入库数量', 'title': '入库数量', 'width': 90},
        {'key': '工序编码', 'title': '工序编码', 'width': 120},
        {'key': '工序状态', 'title': '工序状态', 'width': 90},
        {'key': '累计派工数量', 'title': '累计派工数量', 'width': 110},
        {'key': '老编码', 'title': '老编码', 'width': 100},
        {'key': '车号', 'title': '车号', 'width': 140},
        {'key': '所属产品编码', 'title': '所属产品编码', 'width': 130},
        {'key': '所属产品名称', 'title': '所属产品名称', 'width': 160},
    ],
    '超1个月委外未回': [
        {'key': '制单日期', 'title': '制单日期', 'width': 140},
        {'key': '单据编号', 'title': '单据编号', 'width': 160},
        {'key': '单据状态', 'title': '单据状态', 'width': 90},
        {'key': '确认状态', 'title': '确认状态', 'width': 90},
        {'key': '委外工序', 'title': '委外工序', 'width': 120},
        {'key': '委外出厂数量', 'title': '委外出厂数量', 'width': 110},
        {'key': '累计回厂数量', 'title': '累计回厂数量', 'width': 110},
        {'key': '制单人名称', 'title': '制单人名称', 'width': 100},
        {'key': '供应商', 'title': '供应商', 'width': 160},
        {'key': '项目号', 'title': '项目号', 'width': 130},
        {'key': '项目名称', 'title': '项目名称', 'width': 180},
        {'key': '车号', 'title': '车号', 'width': 140},
        {'key': '物料编码', 'title': '物料编码', 'width': 130},
        {'key': '物料名称', 'title': '物料名称', 'width': 160},
        {'key': '工程图号', 'title': '工程图号', 'width': 130},
        {'key': '审核日期', 'title': '审核日期', 'width': 140},
        {'key': '状态', 'title': '状态', 'width': 90},
        {'key': '生产订单号', 'title': '生产订单号', 'width': 160},
        {'key': '库存组织', 'title': '库存组织', 'width': 120},
        {'key': '所属产品', 'title': '所属产品', 'width': 130},
        {'key': '所属产品名称', 'title': '所属产品名称', 'width': 160},
    ],
    '采购收货单超2天未入库': [
        {'key': '单据编号', 'title': '单据编号', 'width': 160},
        {'key': '单据状态', 'title': '单据状态', 'width': 90},
        {'key': '业务日期', 'title': '业务日期', 'width': 120},
        {'key': '库存组织', 'title': '库存组织', 'width': 120},
        {'key': '供应商', 'title': '供应商', 'width': 160},
        {'key': '物料编码', 'title': '物料编码', 'width': 130},
        {'key': '物料名称', 'title': '物料名称', 'width': 160},
        {'key': '图号', 'title': '图号', 'width': 120},
        {'key': '数量', 'title': '数量', 'width': 90},
        {'key': '仓库', 'title': '仓库', 'width': 120},
        {'key': '项目号', 'title': '项目号', 'width': 130},
        {'key': '项目名称', 'title': '项目名称', 'width': 180},
        {'key': '车号', 'title': '车号', 'width': 140},
        {'key': '采购员', 'title': '采购员', 'width': 100},
        {'key': '门户发货数量', 'title': '门户发货数量', 'width': 110},
        {'key': '门户发货单号', 'title': '门户发货单号', 'width': 140},
    ],
    '入库单审核及时性': [
        {'key': '项目号', 'title': '项目号', 'width': 130},
        {'key': '摘要', 'title': '摘要', 'width': 160},
        {'key': '车号', 'title': '车号', 'width': 140},
        {'key': '制单日期', 'title': '制单日期', 'width': 140},
        {'key': '制单人', 'title': '制单人', 'width': 100},
        {'key': '单据编号', 'title': '单据编号', 'width': 160},
        {'key': '单据状态', 'title': '单据状态', 'width': 90},
        {'key': '事务类型', 'title': '事务类型', 'width': 100},
        {'key': '库存组织', 'title': '库存组织', 'width': 120},
        {'key': '物料编码', 'title': '物料编码', 'width': 130},
        {'key': '物料名称', 'title': '物料名称', 'width': 160},
        {'key': '计量单位', 'title': '计量单位', 'width': 90},
        {'key': '数量', 'title': '数量', 'width': 90},
        {'key': '来源单据编号', 'title': '来源单据编号', 'width': 160},
        {'key': '仓库', 'title': '仓库', 'width': 120},
        {'key': '项目号名称', 'title': '项目号名称', 'width': 160},
    ],
    '生产缺料清单': [
        {'key': '车号', 'title': '车号', 'width': 140},
        {'key': '实际开工日期', 'title': '实际开工日期', 'width': 120},
        {'key': '单据编号', 'title': '单据编号', 'width': 160},
        {'key': '单据状态', 'title': '单据状态', 'width': 90},
        {'key': '项目号', 'title': '项目号', 'width': 130},
        {'key': '项目名称', 'title': '项目名称', 'width': 180},
        {'key': '产品编码', 'title': '产品编码', 'width': 130},
        {'key': '产品名称', 'title': '产品名称', 'width': 160},
        {'key': '订单数量', 'title': '订单数量', 'width': 90},
        {'key': '行号', 'title': '行号', 'width': 70},
        {'key': '物料编码', 'title': '物料编码', 'width': 130},
        {'key': '物料名称', 'title': '物料名称', 'width': 160},
        {'key': '工程图号', 'title': '工程图号', 'width': 130},
        {'key': '工序号', 'title': '工序号', 'width': 70},
        {'key': '标准用量', 'title': '标准用量', 'width': 90},
        {'key': '需求数量', 'title': '需求数量', 'width': 90},
        {'key': '供货库存组织', 'title': '供货库存组织', 'width': 120},
        {'key': '领料仓库', 'title': '领料仓库', 'width': 120},
        {'key': '实际发料数量', 'title': '实际发料数量', 'width': 110},
        {'key': '退料数量', 'title': '退料数量', 'width': 90},
        {'key': '领送料方式', 'title': '领送料方式', 'width': 110},
        {'key': '未调入数量', 'title': '未调入数量', 'width': 100},
        {'key': '工作中心名称', 'title': '工作中心名称', 'width': 140},
        {'key': '所属产品编码', 'title': '所属产品编码', 'width': 130},
        {'key': '所属产品名称', 'title': '所属产品名称', 'width': 160},
        {'key': '所属产品图号', 'title': '所属产品图号', 'width': 130},
        {'key': '子项工程图号', 'title': '子项工程图号', 'width': 130},
        {'key': '已领成套数', 'title': '已领成套数', 'width': 100},
        {'key': '单位用量', 'title': '单位用量', 'width': 90},
        {'key': '综合匹配供应商', 'title': '综合匹配供应商', 'width': 140},
    ],
    '前工序已完工后工序未及时开工': [
        {'key': '生产订单号', 'title': '生产订单号', 'width': 160},
        {'key': '工序状态（审核）', 'title': '工序状态（审核）', 'width': 120},
        {'key': '工序名称', 'title': '工序名称', 'width': 100},
        {'key': '工作中心', 'title': '工作中心', 'width': 120},
        {'key': '前工序名称', 'title': '前工序名称', 'width': 100},
        {'key': '前工序工作中心', 'title': '前工序工作中心', 'width': 130},
        {'key': '前工序完工时间', 'title': '前工序完工时间', 'width': 140},
        {'key': '未开工原因核查', 'title': '未开工原因核查', 'width': 160},
    ],
    '后工序已完工前工序还未完工': [
        {'key': '生产订单号', 'title': '生产订单号', 'width': 160},
        {'key': '工序状态（完工）', 'title': '工序状态（完工）', 'width': 120},
        {'key': '工序名称', 'title': '工序名称', 'width': 100},
        {'key': '工作中心', 'title': '工作中心', 'width': 120},
        {'key': '前工序名称', 'title': '前工序名称', 'width': 100},
        {'key': '前工序工作中心', 'title': '前工序工作中心', 'width': 130},
        {'key': '后工序完工时间', 'title': '后工序完工时间', 'width': 140},
        {'key': '未完工原因核查', 'title': '未完工原因核查', 'width': 160},
    ],
}


class ProductionSectionDetail(models.Model, TimestampMixin):
    detail_id = fields.IntField(pk=True, generated=True, description='版块明细ID')
    section_type = fields.CharField(max_length=50, description='版块类型', index=True)
    order_no = fields.CharField(max_length=500, null=True, description='单据编号', index=True)
    data = fields.JSONField(default=dict, description='原始数据JSON')

    class Meta:
        table = 'production_section_detail'
        table_description = '生产异常版块详细数据表'

    def __str__(self):
        return f"ProductionSectionDetail(id={self.detail_id}, section={self.section_type})"


class WarehouseInventory(models.Model, TimestampMixin):
    """A类物料库存表"""
    id = fields.IntField(pk=True, generated=True, description='主键ID')
    material_category = fields.CharField(max_length=100, null=True, description='物料分类', index=True)
    material_code = fields.CharField(max_length=100, null=True, description='物料编码', index=True)
    material_name = fields.CharField(max_length=200, null=True, description='物料名称')
    material_short = fields.CharField(max_length=200, null=True, description='物料简称')
    spec_model = fields.CharField(max_length=200, null=True, description='规格型号')
    unit = fields.CharField(max_length=50, null=True, description='基本计量单位')
    quantity = fields.FloatField(default=0, description='库存数量')
    warehouse = fields.CharField(max_length=200, null=True, description='仓库', index=True)
    inventory_org = fields.CharField(max_length=200, null=True, description='库存组织', index=True)
    project = fields.CharField(max_length=200, null=True, description='项目', index=True)

    class Meta:
        table = 'warehouse_inventory'
        table_description = 'A类物料库存表'

    def __str__(self):
        return f"WarehouseInventory(id={self.id}, material={self.material_name}, qty={self.quantity})"
