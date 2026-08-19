import asyncio
import sys
sys.path.insert(0, '.')
from tortoise import Tortoise
from app.settings.config import settings
from app.models.honor import (
    SysDepartment, SysEmployee, DictHonorLevel,
    HonorInfo, HonorPersonalDetail, HonorCollectiveDetail
)

async def analyze_data():
    await Tortoise.init(config=settings.TORTOISE_ORM)
    
    print('=== 数据库数据统计 ===')
    print(f'DictHonorLevel: {await DictHonorLevel.all().count()}')
    print(f'SysDepartment: {await SysDepartment.all().count()}')
    print(f'SysEmployee: {await SysEmployee.all().count()}')
    print(f'HonorInfo: {await HonorInfo.all().count()}')
    print(f'HonorPersonalDetail: {await HonorPersonalDetail.all().count()}')
    print(f'HonorCollectiveDetail: {await HonorCollectiveDetail.all().count()}')
    
    print('\n=== 荣誉等级分布 ===')
    levels = await DictHonorLevel.all().order_by('sort_order')
    for level in levels:
        personal_count = await HonorPersonalDetail.filter(honor_id__in=
            await HonorInfo.filter(level_id=level.id).values_list('id', flat=True)).count()
        collective_count = await HonorCollectiveDetail.filter(honor_id__in=
            await HonorInfo.filter(level_id=level.id).values_list('id', flat=True)).count()
        print(f'  {level.level_name}({level.level_code}): 个人{personal_count} + 集体{collective_count} = {personal_count+collective_count}')
    
    print('\n=== 年份分布 ===')
    personal_details = await HonorPersonalDetail.all()
    year_counts = {}
    for d in personal_details:
        year = str(d.award_time)[:4]
        year_counts[year] = year_counts.get(year, 0) + 1
    for year in sorted(year_counts.keys()):
        print(f'  {year}: {year_counts[year]} 条')
    
    print('\n=== 部门排名(前10) ===')
    depts = await SysDepartment.all()
    dept_stats = []
    for dept in depts:
        count = await HonorPersonalDetail.filter(job_number__in=
            await SysEmployee.filter(dept_name=dept.dept_name).values_list('job_number', flat=True)).count()
        if count > 0:
            dept_stats.append((dept.dept_name, count))
    dept_stats.sort(key=lambda x: x[1], reverse=True)
    for name, count in dept_stats[:10]:
        print(f'  {name}: {count} 条')
    
    print('\n=== 员工荣誉排名(前10) ===')
    emp_counts = {}
    for d in personal_details:
        emp_counts[d.job_number] = emp_counts.get(d.job_number, 0) + 1
    sorted_emps = sorted(emp_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    for job_number, count in sorted_emps:
        emp = await SysEmployee.get_or_none(job_number=job_number)
        print(f'  {emp.emp_name if emp else job_number}: {count} 条')
    
    print('\n=== 荣誉名称统计(前10) ===')
    honor_counts = {}
    for d in personal_details:
        honor_counts[d.honor_id] = honor_counts.get(d.honor_id, 0) + 1
    sorted_honors = sorted(honor_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    for honor_id, count in sorted_honors:
        honor = await HonorInfo.get_or_none(id=honor_id)
        if honor:
            level = await DictHonorLevel.get_or_none(id=honor.level_id)
            print(f'  {honor.honor_name}({level.level_name if level else ""}): {count} 条')
    
    print('\n=== 数据字段分析 ===')
    print('\nHonorPersonalDetail字段: job_number, honor_id, award_time, belong_unit, remark, source_sheet')
    sample = await HonorPersonalDetail.first()
    if sample:
        honor = await HonorInfo.get_or_none(id=sample.honor_id)
        level = await DictHonorLevel.get_or_none(id=honor.level_id) if honor else None
        emp = await SysEmployee.get_or_none(job_number=sample.job_number)
        print(f'示例数据:')
        print(f'  job_number: {sample.job_number}')
        print(f'  emp_name: {emp.emp_name if emp else ""}')
        print(f'  honor_name: {honor.honor_name if honor else ""}')
        print(f'  level_name: {level.level_name if level else ""}')
        print(f'  award_time: {sample.award_time}')
        print(f'  belong_unit: {sample.belong_unit}')
        print(f'  remark: {sample.remark}')
    
    await Tortoise.close_connections()

if __name__ == '__main__':
    asyncio.run(analyze_data())
