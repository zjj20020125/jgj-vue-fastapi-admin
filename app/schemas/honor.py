from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime


class SysDepartmentBase(BaseModel):
    dept_name: str = Field(..., description='部门/班组全称')
    parent_dept_id: Optional[int] = Field(None, description='上级部门ID')
    dept_type: Optional[str] = Field(None, description='部门类型')
    sort_order: Optional[int] = Field(0, description='排序序号')


class SysDepartmentCreate(SysDepartmentBase):
    pass


class SysDepartmentUpdate(SysDepartmentBase):
    is_valid: Optional[bool] = Field(True, description='是否有效')


class SysDepartment(SysDepartmentBase):
    id: int = Field(..., description='部门ID')
    is_valid: bool = Field(True, description='是否有效')
    create_time: datetime = Field(..., description='创建时间')
    update_time: datetime = Field(..., description='更新时间')

    class Config:
        from_attributes = True


class SysEmployeeBase(BaseModel):
    job_number: str = Field(..., description='工号')
    emp_name: str = Field(..., description='员工姓名')
    gender: Optional[str] = Field(None, description='性别')
    dept_id: Optional[int] = Field(None, description='所属部门ID')
    dept_name: Optional[str] = Field(None, description='所属部门全称')


class SysEmployeeCreate(SysEmployeeBase):
    pass


class SysEmployeeUpdate(SysEmployeeBase):
    is_valid: Optional[bool] = Field(True, description='是否有效')


class SysEmployee(SysEmployeeBase):
    id: int = Field(..., description='员工ID')
    is_valid: bool = Field(True, description='是否有效')
    create_time: datetime = Field(..., description='创建时间')
    update_time: datetime = Field(..., description='更新时间')

    class Config:
        from_attributes = True


class DictHonorLevelBase(BaseModel):
    level_name: str = Field(..., description='荣誉等级名称')
    level_code: str = Field(..., description='荣誉等级编码')
    sort_order: Optional[int] = Field(0, description='排序序号')


class DictHonorLevelCreate(DictHonorLevelBase):
    pass


class DictHonorLevelUpdate(DictHonorLevelBase):
    is_valid: Optional[bool] = Field(True, description='是否有效')


class DictHonorLevel(DictHonorLevelBase):
    id: int = Field(..., description='等级ID')
    is_valid: bool = Field(True, description='是否有效')
    create_time: datetime = Field(..., description='创建时间')
    update_time: datetime = Field(..., description='更新时间')

    class Config:
        from_attributes = True


class HonorInfoBase(BaseModel):
    honor_name: str = Field(..., description='荣誉名称')
    level_id: int = Field(..., description='荣誉等级ID')
    award_unit: Optional[str] = Field(None, description='荣誉颁发单位')
    honor_desc: Optional[str] = Field(None, description='荣誉描述')


class HonorInfoCreate(HonorInfoBase):
    pass


class HonorInfoUpdate(HonorInfoBase):
    is_valid: Optional[bool] = Field(True, description='是否有效')


class HonorInfo(HonorInfoBase):
    id: int = Field(..., description='荣誉ID')
    is_valid: bool = Field(True, description='是否有效')
    create_time: datetime = Field(..., description='创建时间')
    update_time: datetime = Field(..., description='更新时间')

    class Config:
        from_attributes = True


class HonorPersonalDetailBase(BaseModel):
    job_number: str = Field(..., description='员工工号')
    honor_id: int = Field(..., description='荣誉ID')
    award_time: date = Field(..., description='表彰时间')
    belong_unit: Optional[str] = Field(None, description='所属单位')
    remark: Optional[str] = Field(None, description='备注')
    source_sheet: Optional[str] = Field(None, description='数据来源工作表')


class HonorPersonalDetailCreate(HonorPersonalDetailBase):
    pass


class HonorPersonalDetailUpdate(HonorPersonalDetailBase):
    is_valid: Optional[bool] = Field(True, description='是否有效')


class HonorPersonalDetail(HonorPersonalDetailBase):
    id: int = Field(..., description='明细ID')
    is_valid: bool = Field(True, description='是否有效')
    create_time: datetime = Field(..., description='创建时间')
    update_time: datetime = Field(..., description='更新时间')

    class Config:
        from_attributes = True


class HonorCollectiveDetailBase(BaseModel):
    collective_name: str = Field(..., description='先进集体名称')
    honor_id: int = Field(..., description='荣誉ID')
    award_time: date = Field(..., description='表彰时间')
    belong_unit: Optional[str] = Field(None, description='所属单位')
    responsible_person: Optional[str] = Field(None, description='先进集体负责人')
    dept_id: Optional[int] = Field(None, description='所属部门ID')
    remark: Optional[str] = Field(None, description='备注')
    source_sheet: Optional[str] = Field(None, description='数据来源工作表')


class HonorCollectiveDetailCreate(HonorCollectiveDetailBase):
    pass


class HonorCollectiveDetailUpdate(HonorCollectiveDetailBase):
    is_valid: Optional[bool] = Field(True, description='是否有效')


class HonorCollectiveDetail(HonorCollectiveDetailBase):
    id: int = Field(..., description='明细ID')
    is_valid: bool = Field(True, description='是否有效')
    create_time: datetime = Field(..., description='创建时间')
    update_time: datetime = Field(..., description='更新时间')

    class Config:
        from_attributes = True


class HonorOverviewStats(BaseModel):
    total_personal_honors: int = Field(0, description='个人荣誉总数')
    total_collective_honors: int = Field(0, description='集体荣誉总数')
    total_employees: int = Field(0, description='员工总数')
    total_departments: int = Field(0, description='部门总数')
    national_count: int = Field(0, description='国家级荣誉数')
    provincial_count: int = Field(0, description='省级荣誉数')
    city_count: int = Field(0, description='市级荣誉数')
    group_count: int = Field(0, description='集团公司级荣誉数')
    internal_count: int = Field(0, description='内部级荣誉数')


class HonorYearStats(BaseModel):
    year: int = Field(..., description='年份')
    personal_count: int = Field(0, description='个人荣誉数')
    collective_count: int = Field(0, description='集体荣誉数')


class HonorDeptStats(BaseModel):
    dept_name: str = Field(..., description='部门名称')
    personal_count: int = Field(0, description='个人荣誉数')
    collective_count: int = Field(0, description='集体荣誉数')


class HonorRankingItem(BaseModel):
    rank: int = Field(..., description='排名')
    name: str = Field(..., description='姓名/集体名称')
    honor_count: int = Field(..., description='荣誉数量')
    type: str = Field(..., description='类型：personal/collective')


class ListResponse(BaseModel):
    data: List = Field(..., description='数据列表')
    total: int = Field(..., description='总数')
    page: int = Field(..., description='页码')
    page_size: int = Field(..., description='每页大小')