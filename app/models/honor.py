from tortoise import fields
from app.models.base import BaseModel


class TimestampMixin:
    create_time = fields.DatetimeField(auto_now_add=True, index=True)
    update_time = fields.DatetimeField(auto_now=True, index=True)


class SysDepartment(BaseModel, TimestampMixin):
    dept_name = fields.CharField(max_length=100, description='部门/班组全称', unique=True)
    parent_dept_id = fields.IntField(null=True, description='上级部门ID')
    dept_type = fields.CharField(max_length=20, null=True, description='部门类型：事业部/部门/车间/班组')
    sort_order = fields.IntField(default=0, description='排序序号')
    is_valid = fields.BooleanField(default=True, description='是否有效')

    class Meta:
        table = 'sys_department'
        table_description = '部门/班组基础信息表'

    def __str__(self):
        return f"SysDepartment(id={self.id}, name={self.dept_name})"


class SysEmployee(BaseModel, TimestampMixin):
    job_number = fields.CharField(max_length=20, description='工号', unique=True)
    emp_name = fields.CharField(max_length=50, description='员工姓名')
    gender = fields.CharField(max_length=10, null=True, description='性别')
    dept_id = fields.IntField(null=True, description='所属部门ID')
    dept_name = fields.CharField(max_length=100, null=True, description='所属部门全称')
    is_valid = fields.BooleanField(default=True, description='是否有效')

    class Meta:
        table = 'sys_employee'
        table_description = '员工基础信息表'

    def __str__(self):
        return f"SysEmployee(id={self.id}, job_number={self.job_number})"


class DictHonorLevel(BaseModel, TimestampMixin):
    level_name = fields.CharField(max_length=50, description='荣誉等级名称', unique=True)
    level_code = fields.CharField(max_length=20, description='荣誉等级编码', unique=True)
    sort_order = fields.IntField(default=0, description='排序序号')
    is_valid = fields.BooleanField(default=True, description='是否有效')

    class Meta:
        table = 'dict_honor_level'
        table_description = '荣誉等级字典表'

    def __str__(self):
        return f"DictHonorLevel(id={self.id}, name={self.level_name})"


class HonorInfo(BaseModel, TimestampMixin):
    honor_name = fields.CharField(max_length=200, description='荣誉名称')
    level_id = fields.IntField(description='荣誉等级ID')
    award_unit = fields.CharField(max_length=100, null=True, description='荣誉颁发单位')
    honor_desc = fields.CharField(max_length=500, null=True, description='荣誉描述')
    is_valid = fields.BooleanField(default=True, description='是否有效')

    class Meta:
        table = 'honor_info'
        table_description = '荣誉基础信息主表'

    def __str__(self):
        return f"HonorInfo(id={self.id}, name={self.honor_name})"


class HonorPersonalDetail(BaseModel, TimestampMixin):
    job_number = fields.CharField(max_length=20, description='员工工号')
    honor_id = fields.IntField(description='荣誉ID')
    award_time = fields.DateField(description='表彰时间')
    belong_unit = fields.CharField(max_length=100, null=True, description='所属单位')
    remark = fields.CharField(max_length=500, null=True, description='备注')
    source_sheet = fields.CharField(max_length=100, null=True, description='数据来源工作表')
    is_valid = fields.BooleanField(default=True, description='是否有效')

    class Meta:
        table = 'honor_personal_detail'
        table_description = '个人荣誉明细表'

    def __str__(self):
        return f"HonorPersonalDetail(id={self.id})"


class HonorCollectiveDetail(BaseModel, TimestampMixin):
    collective_name = fields.CharField(max_length=100, description='先进集体名称')
    honor_id = fields.IntField(description='荣誉ID')
    award_time = fields.DateField(description='表彰时间')
    belong_unit = fields.CharField(max_length=100, null=True, description='所属单位')
    responsible_person = fields.CharField(max_length=50, null=True, description='先进集体负责人')
    dept_id = fields.IntField(null=True, description='所属部门ID')
    remark = fields.CharField(max_length=500, null=True, description='备注')
    source_sheet = fields.CharField(max_length=100, null=True, description='数据来源工作表')
    is_valid = fields.BooleanField(default=True, description='是否有效')

    class Meta:
        table = 'honor_collective_detail'
        table_description = '集体荣誉明细表'

    def __str__(self):
        return f"HonorCollectiveDetail(id={self.id})"