from tortoise import fields, models


class TimestampMixin:
    create_time = fields.DatetimeField(auto_now_add=True, index=True)
    update_time = fields.DatetimeField(auto_now=True, index=True)


class ProcessChangeMain(models.Model, TimestampMixin):
    """工艺变更主表"""
    change_id = fields.BigIntField(pk=True, generated=True, description='主键ID')
    change_no = fields.CharField(max_length=64, null=True, description='工艺更改单编号', index=True)
    process_name = fields.CharField(max_length=255, description='流程名称')
    initiator = fields.CharField(max_length=64, description='发起人', index=True)
    launch_time = fields.DatetimeField(description='发起时间', index=True)
    change_source = fields.CharField(max_length=32, null=True, description='变更来源：客户变更/设计变更/工艺变更', index=True)
    compiler = fields.CharField(max_length=64, null=True, description='编制人员')
    current_node = fields.CharField(max_length=64, null=True, description='当前流程节点')
    process_status = fields.CharField(max_length=32, null=True, description='流程状态：审批中/正常归档', index=True)
    finish_time = fields.DatetimeField(null=True, description='流程结束时间')
    # 表1
    product_name_drawing = fields.CharField(max_length=512, null=True, description='表1-工艺变更产品名称图号')
    change_reason_main = fields.TextField(null=True, description='表1-变更原因')
    change_content_main = fields.TextField(null=True, description='表1-变更内容')
    distribute_dept = fields.CharField(max_length=512, null=True, description='发放部门')
    # 表2
    product_name_drawing2 = fields.CharField(max_length=512, null=True, description='表2-产品名称及图号')
    change_reason_detail = fields.TextField(null=True, description='表2-更改原因')
    # 处理决定
    handle_internal = fields.TextField(null=True, description='内部制品材料处理决定')
    handle_supplier = fields.TextField(null=True, description='供应商端制品材料处理决定')
    handle_customer = fields.TextField(null=True, description='客户处制品材料处理决定')
    handle_transit = fields.TextField(null=True, description='运输途中制品材料处理决定')
    # 处理人员
    process_engineering_user = fields.CharField(max_length=128, null=True, description='工艺处理人员')
    process_document_user = fields.CharField(max_length=128, null=True, description='资料处理人员')
    process_material_user = fields.CharField(max_length=128, null=True, description='原材料处理人员')
    process_semi_user = fields.CharField(max_length=128, null=True, description='半成品处理人员')
    process_finished_user = fields.CharField(max_length=128, null=True, description='成品处理人员')
    process_quality_user = fields.CharField(max_length=128, null=True, description='质量处理人员')
    process_logistics_user = fields.CharField(max_length=128, null=True, description='生产物流处理人员')
    process_aftersale_user = fields.CharField(max_length=128, null=True, description='售后处理人员')
    # 数量车号
    plan_qty_car = fields.CharField(max_length=128, null=True, description='计划数量（车号）')
    outsource_plan_qty_car = fields.CharField(max_length=128, null=True, description='委外计划数量（车号）')
    material_qty_car = fields.CharField(max_length=128, null=True, description='物料数量（车号）')
    stock_qty_car = fields.CharField(max_length=128, null=True, description='库存数量（车号）')
    customer_uninstalled_qty_car = fields.CharField(max_length=128, null=True, description='客户未装车数量（车号）')

    class Meta:
        table = 'process_change_main'
        table_description = '工艺变更主表'

    def __str__(self):
        return f"ProcessChangeMain(id={self.change_id}, no={self.change_no})"


class ProcessChangeItem(models.Model, TimestampMixin):
    """工艺变更物料明细表"""
    item_id = fields.BigIntField(pk=True, generated=True, description='明细主键ID')
    change_id = fields.BigIntField(description='关联主表ID', index=True)
    item_name = fields.CharField(max_length=255, null=True, description='物料/零部件名称', index=True)
    material_spec = fields.CharField(max_length=255, null=True, description='原材料规格型号')
    semi_product_name = fields.CharField(max_length=255, null=True, description='半成品名称')
    finished_product_name = fields.CharField(max_length=255, null=True, description='成品名称')
    modify_file_name = fields.CharField(max_length=255, null=True, description='修改文件名称')
    drawing_replace_status = fields.CharField(max_length=64, null=True, description='外借图纸更换情况')
    material_handle_method = fields.CharField(max_length=255, null=True, description='原材料处理方式')
    semi_handle_method = fields.CharField(max_length=255, null=True, description='半成品处理方式')
    finished_handle_method = fields.CharField(max_length=255, null=True, description='成品处理方式')
    scrap_order_status = fields.CharField(max_length=64, null=True, description='产品报废单处理情况')
    handle_status = fields.CharField(max_length=64, null=True, description='整体处理情况')
    feedback_status = fields.CharField(max_length=64, null=True, description='信息反馈单处理情况')
    material_qty = fields.CharField(max_length=64, null=True, description='原材料数量')
    semi_qty = fields.CharField(max_length=64, null=True, description='半成品数量')
    finished_qty = fields.CharField(max_length=64, null=True, description='成品数量')
    remark = fields.TextField(null=True, description='备注')

    class Meta:
        table = 'process_change_item'
        table_description = '工艺变更物料明细表'

    def __str__(self):
        return f"ProcessChangeItem(id={self.item_id}, name={self.item_name})"
