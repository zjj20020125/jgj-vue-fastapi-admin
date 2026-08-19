import sys
import os
from pathlib import Path
import asyncio

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
os.chdir(project_root)

from tortoise import Tortoise
from app.models.honor import (
    SysDepartment, SysEmployee, DictHonorLevel,
    HonorInfo, HonorPersonalDetail, HonorCollectiveDetail
)
from app.settings.config import settings


async def init_test_data():
    await Tortoise.init(config=settings.TORTOISE_ORM)
    
    try:
        print("正在初始化荣誉管理测试数据...")
        
        await DictHonorLevel.all().delete()
        await SysDepartment.all().delete()
        await SysEmployee.all().delete()
        await HonorInfo.all().delete()
        await HonorPersonalDetail.all().delete()
        await HonorCollectiveDetail.all().delete()
        
        levels = await asyncio.gather(
            DictHonorLevel.create(level_name='国家级', level_code='NATIONAL', sort_order=1),
            DictHonorLevel.create(level_name='省级', level_code='PROVINCIAL', sort_order=2),
            DictHonorLevel.create(level_name='市级', level_code='CITY', sort_order=3),
            DictHonorLevel.create(level_name='集团公司级', level_code='GROUP', sort_order=4),
            DictHonorLevel.create(level_name='内部级', level_code='INTERNAL', sort_order=5),
        )
        print("✓ 创建荣誉等级字典")
        
        depts = await asyncio.gather(
            SysDepartment.create(dept_name='第一事业部', parent_dept_id=0, dept_type='事业部', sort_order=1),
            SysDepartment.create(dept_name='第二事业部', parent_dept_id=0, dept_type='事业部', sort_order=2),
            SysDepartment.create(dept_name='技术研发部', parent_dept_id=1, dept_type='部门', sort_order=1),
            SysDepartment.create(dept_name='生产制造部', parent_dept_id=1, dept_type='部门', sort_order=2),
            SysDepartment.create(dept_name='质量管控部', parent_dept_id=2, dept_type='部门', sort_order=1),
            SysDepartment.create(dept_name='市场销售部', parent_dept_id=2, dept_type='部门', sort_order=2),
        )
        print("✓ 创建部门数据")
        
        employees = await asyncio.gather(
            SysEmployee.create(job_number='EMP001', emp_name='张三', gender='男', dept_id=depts[2].id, dept_name='技术研发部'),
            SysEmployee.create(job_number='EMP002', emp_name='李四', gender='男', dept_id=depts[2].id, dept_name='技术研发部'),
            SysEmployee.create(job_number='EMP003', emp_name='王五', gender='女', dept_id=depts[3].id, dept_name='生产制造部'),
            SysEmployee.create(job_number='EMP004', emp_name='赵六', gender='男', dept_id=depts[3].id, dept_name='生产制造部'),
            SysEmployee.create(job_number='EMP005', emp_name='孙七', gender='女', dept_id=depts[4].id, dept_name='质量管控部'),
            SysEmployee.create(job_number='EMP006', emp_name='周八', gender='男', dept_id=depts[5].id, dept_name='市场销售部'),
            SysEmployee.create(job_number='EMP007', emp_name='吴九', gender='男', dept_id=depts[2].id, dept_name='技术研发部'),
            SysEmployee.create(job_number='EMP008', emp_name='郑十', gender='女', dept_id=depts[4].id, dept_name='质量管控部'),
        )
        print("✓ 创建员工数据")
        
        honors = await asyncio.gather(
            HonorInfo.create(honor_name='全国劳动模范', level_id=levels[0].id, award_unit='中华全国总工会', honor_desc='国家级最高荣誉'),
            HonorInfo.create(honor_name='省五一劳动奖章', level_id=levels[1].id, award_unit='省总工会', honor_desc='省级荣誉'),
            HonorInfo.create(honor_name='市优秀共产党员', level_id=levels[2].id, award_unit='市委组织部', honor_desc='市级荣誉'),
            HonorInfo.create(honor_name='集团优秀员工', level_id=levels[3].id, award_unit='集团公司', honor_desc='集团公司级荣誉'),
            HonorInfo.create(honor_name='部门先进个人', level_id=levels[4].id, award_unit='事业部', honor_desc='内部荣誉'),
            HonorInfo.create(honor_name='全国优秀班组', level_id=levels[0].id, award_unit='中华全国总工会', honor_desc='国家级集体荣誉'),
            HonorInfo.create(honor_name='省文明单位', level_id=levels[1].id, award_unit='省文明办', honor_desc='省级集体荣誉'),
        )
        print("✓ 创建荣誉信息")
        
        personal_details = await asyncio.gather(
            HonorPersonalDetail.create(job_number='EMP001', honor_id=honors[0].id, award_time='2024-05-01', belong_unit='第一事业部'),
            HonorPersonalDetail.create(job_number='EMP001', honor_id=honors[3].id, award_time='2023-12-01', belong_unit='第一事业部'),
            HonorPersonalDetail.create(job_number='EMP002', honor_id=honors[1].id, award_time='2024-03-15', belong_unit='第一事业部'),
            HonorPersonalDetail.create(job_number='EMP002', honor_id=honors[4].id, award_time='2023-06-01', belong_unit='第一事业部'),
            HonorPersonalDetail.create(job_number='EMP003', honor_id=honors[3].id, award_time='2024-01-15', belong_unit='第一事业部'),
            HonorPersonalDetail.create(job_number='EMP004', honor_id=honors[2].id, award_time='2023-09-01', belong_unit='第一事业部'),
            HonorPersonalDetail.create(job_number='EMP005', honor_id=honors[4].id, award_time='2024-04-01', belong_unit='第二事业部'),
            HonorPersonalDetail.create(job_number='EMP006', honor_id=honors[3].id, award_time='2023-11-01', belong_unit='第二事业部'),
            HonorPersonalDetail.create(job_number='EMP007', honor_id=honors[1].id, award_time='2024-02-01', belong_unit='第一事业部'),
            HonorPersonalDetail.create(job_number='EMP008', honor_id=honors[4].id, award_time='2023-08-01', belong_unit='第二事业部'),
            HonorPersonalDetail.create(job_number='EMP001', honor_id=honors[4].id, award_time='2022-12-01', belong_unit='第一事业部'),
            HonorPersonalDetail.create(job_number='EMP003', honor_id=honors[4].id, award_time='2024-03-01', belong_unit='第一事业部'),
        )
        print("✓ 创建个人荣誉明细")
        
        collective_details = await asyncio.gather(
            HonorCollectiveDetail.create(collective_name='技术研发部研发组', honor_id=honors[5].id, award_time='2024-06-01', belong_unit='技术研发部', responsible_person='张三', dept_id=depts[2].id),
            HonorCollectiveDetail.create(collective_name='生产制造部一班', honor_id=honors[6].id, award_time='2023-10-01', belong_unit='生产制造部', responsible_person='赵六', dept_id=depts[3].id),
            HonorCollectiveDetail.create(collective_name='质量管控部QC组', honor_id=honors[3].id, award_time='2024-01-15', belong_unit='质量管控部', responsible_person='孙七', dept_id=depts[4].id),
            HonorCollectiveDetail.create(collective_name='市场销售部华东区', honor_id=honors[3].id, award_time='2023-07-01', belong_unit='市场销售部', responsible_person='周八', dept_id=depts[5].id),
            HonorCollectiveDetail.create(collective_name='技术研发部测试组', honor_id=honors[4].id, award_time='2024-04-01', belong_unit='技术研发部', responsible_person='李四', dept_id=depts[2].id),
        )
        print("✓ 创建集体荣誉明细")
        
        print("\n🎉 荣誉管理测试数据初始化完成！")
        print(f"  - 荣誉等级: {len(levels)} 条")
        print(f"  - 部门: {len(depts)} 条")
        print(f"  - 员工: {len(employees)} 条")
        print(f"  - 荣誉信息: {len(honors)} 条")
        print(f"  - 个人荣誉明细: {len(personal_details)} 条")
        print(f"  - 集体荣誉明细: {len(collective_details)} 条")
        
    finally:
        await Tortoise.close_connections()


if __name__ == "__main__":
    asyncio.run(init_test_data())