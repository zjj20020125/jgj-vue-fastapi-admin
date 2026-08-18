from typing import Optional, Tuple, List
from tortoise.expressions import Q
from app.models.honor import (
    SysDepartment, SysEmployee, DictHonorLevel, HonorInfo,
    HonorPersonalDetail, HonorCollectiveDetail
)
from app.schemas.honor import (
    SysDepartmentCreate, SysDepartmentUpdate,
    SysEmployeeCreate, SysEmployeeUpdate,
    DictHonorLevelCreate, DictHonorLevelUpdate,
    HonorInfoCreate, HonorInfoUpdate,
    HonorPersonalDetailCreate, HonorPersonalDetailUpdate,
    HonorCollectiveDetailCreate, HonorCollectiveDetailUpdate,
    HonorOverviewStats, HonorYearStats, HonorDeptStats, HonorRankingItem
)


async def get_departments(page: int = 1, page_size: int = 10, dept_name: Optional[str] = None,
                          dept_type: Optional[str] = None) -> Tuple[int, List[SysDepartment]]:
    query = SysDepartment.filter(is_valid=True)
    if dept_name:
        query = query.filter(dept_name__icontains=dept_name)
    if dept_type:
        query = query.filter(dept_type=dept_type)
    total = await query.count()
    departments = await query.offset((page - 1) * page_size).limit(page_size).order_by('sort_order')
    return total, departments


async def get_department_by_id(dept_id: int) -> Optional[SysDepartment]:
    return await SysDepartment.get_or_none(id=dept_id, is_valid=True)


async def create_department(department: SysDepartmentCreate) -> SysDepartment:
    return await SysDepartment.create(**department.model_dump())


async def update_department(dept_id: int, department: SysDepartmentUpdate) -> Optional[SysDepartment]:
    dept = await SysDepartment.get_or_none(id=dept_id)
    if not dept:
        return None
    await dept.update_from_dict(department.model_dump(exclude_unset=True))
    await dept.save()
    return dept


async def delete_department(dept_id: int) -> bool:
    dept = await SysDepartment.get_or_none(id=dept_id)
    if not dept:
        return False
    dept.is_valid = False
    await dept.save()
    return True


async def get_employees(page: int = 1, page_size: int = 10, job_number: Optional[str] = None,
                        emp_name: Optional[str] = None, dept_id: Optional[int] = None) -> Tuple[int, List[SysEmployee]]:
    query = SysEmployee.filter(is_valid=True)
    if job_number:
        query = query.filter(job_number__icontains=job_number)
    if emp_name:
        query = query.filter(emp_name__icontains=emp_name)
    if dept_id:
        query = query.filter(dept_id=dept_id)
    total = await query.count()
    employees = await query.offset((page - 1) * page_size).limit(page_size)
    return total, employees


async def get_employee_by_id(emp_id: int) -> Optional[SysEmployee]:
    return await SysEmployee.get_or_none(id=emp_id, is_valid=True)


async def create_employee(employee: SysEmployeeCreate) -> SysEmployee:
    return await SysEmployee.create(**employee.model_dump())


async def update_employee(emp_id: int, employee: SysEmployeeUpdate) -> Optional[SysEmployee]:
    emp = await SysEmployee.get_or_none(id=emp_id)
    if not emp:
        return None
    await emp.update_from_dict(employee.model_dump(exclude_unset=True))
    await emp.save()
    return emp


async def delete_employee(emp_id: int) -> bool:
    emp = await SysEmployee.get_or_none(id=emp_id)
    if not emp:
        return False
    emp.is_valid = False
    await emp.save()
    return True


async def get_honor_levels() -> List[DictHonorLevel]:
    return await DictHonorLevel.filter(is_valid=True).order_by('sort_order')


async def create_honor_level(level: DictHonorLevelCreate) -> DictHonorLevel:
    return await DictHonorLevel.create(**level.model_dump())


async def update_honor_level(level_id: int, level: DictHonorLevelUpdate) -> Optional[DictHonorLevel]:
    lvl = await DictHonorLevel.get_or_none(id=level_id)
    if not lvl:
        return None
    await lvl.update_from_dict(level.model_dump(exclude_unset=True))
    await lvl.save()
    return lvl


async def get_honor_info_list(page: int = 1, page_size: int = 10, honor_name: Optional[str] = None,
                              level_id: Optional[int] = None) -> Tuple[int, List[HonorInfo]]:
    query = HonorInfo.filter(is_valid=True)
    if honor_name:
        query = query.filter(honor_name__icontains=honor_name)
    if level_id:
        query = query.filter(level_id=level_id)
    total = await query.count()
    honors = await query.offset((page - 1) * page_size).limit(page_size)
    return total, honors


async def get_honor_info_by_id(honor_id: int) -> Optional[HonorInfo]:
    return await HonorInfo.get_or_none(id=honor_id, is_valid=True)


async def create_honor_info(honor: HonorInfoCreate) -> HonorInfo:
    return await HonorInfo.create(**honor.model_dump())


async def update_honor_info(honor_id: int, honor: HonorInfoUpdate) -> Optional[HonorInfo]:
    info = await HonorInfo.get_or_none(id=honor_id)
    if not info:
        return None
    await info.update_from_dict(honor.model_dump(exclude_unset=True))
    await info.save()
    return info


async def delete_honor_info(honor_id: int) -> bool:
    info = await HonorInfo.get_or_none(id=honor_id)
    if not info:
        return False
    info.is_valid = False
    await info.save()
    return True


async def get_personal_details(page: int = 1, page_size: int = 10, keyword: Optional[str] = None,
                               job_number: Optional[str] = None, honor_id: Optional[int] = None, year: Optional[int] = None,
                               dept_id: Optional[int] = None) -> Tuple[int, List[dict]]:
    query = HonorPersonalDetail.filter(is_valid=True)
    
    if keyword:
        matching_job_numbers = []
        matching_honor_ids = []
        
        employees = await SysEmployee.filter(emp_name__icontains=keyword)
        matching_job_numbers = [e.job_number for e in employees]
        
        honors = await HonorInfo.filter(honor_name__icontains=keyword)
        matching_honor_ids = [h.id for h in honors]
        
        query = query.filter(
            (Q(job_number__icontains=keyword) |
             Q(job_number__in=matching_job_numbers) |
             Q(honor_id__in=matching_honor_ids))
        )
    elif job_number:
        query = query.filter(job_number__icontains=job_number)
    if honor_id:
        query = query.filter(honor_id=honor_id)
    if year:
        query = query.filter(award_time__range=[f"{year}-01-01", f"{year}-12-31"])
    if dept_id:
        query = query.filter(dept_id=dept_id)
    total = await query.count()
    details = await query.offset((page - 1) * page_size).limit(page_size).order_by('-award_time')
    
    honor_info_map = {}
    honor_ids = list(set(d.honor_id for d in details))
    for honor in await HonorInfo.filter(id__in=honor_ids):
        level = await DictHonorLevel.get_or_none(id=honor.level_id)
        honor_info_map[honor.id] = {
            'honor_name': honor.honor_name,
            'level_name': level.level_name if level else '',
            'level_code': level.level_code if level else '',
            'award_unit': honor.award_unit
        }
    
    employee_map = {}
    job_numbers = list(set(d.job_number for d in details))
    for emp in await SysEmployee.filter(job_number__in=job_numbers):
        employee_map[emp.job_number] = emp.emp_name
    
    result = []
    for d in details:
        honor_info = honor_info_map.get(d.honor_id, {})
        result.append({
            'id': d.id,
            'job_number': d.job_number,
            'emp_name': employee_map.get(d.job_number, ''),
            'honor_id': d.honor_id,
            'honor_name': honor_info.get('honor_name', ''),
            'level_name': honor_info.get('level_name', ''),
            'level_code': honor_info.get('level_code', ''),
            'award_unit': honor_info.get('award_unit', ''),
            'award_time': d.award_time,
            'belong_unit': d.belong_unit,
            'remark': d.remark,
            'source_sheet': d.source_sheet
        })
    
    return total, result


async def create_personal_detail(detail: HonorPersonalDetailCreate) -> HonorPersonalDetail:
    return await HonorPersonalDetail.create(**detail.model_dump())


async def update_personal_detail(detail_id: int, detail: HonorPersonalDetailUpdate) -> Optional[HonorPersonalDetail]:
    d = await HonorPersonalDetail.get_or_none(id=detail_id)
    if not d:
        return None
    await d.update_from_dict(detail.model_dump(exclude_unset=True))
    await d.save()
    return d


async def delete_personal_detail(detail_id: int) -> bool:
    d = await HonorPersonalDetail.get_or_none(id=detail_id)
    if not d:
        return False
    d.is_valid = False
    await d.save()
    return True


async def get_collective_details(page: int = 1, page_size: int = 10, keyword: Optional[str] = None,
                                 collective_name: Optional[str] = None, honor_id: Optional[int] = None, year: Optional[int] = None,
                                 dept_id: Optional[int] = None) -> Tuple[int, List[dict]]:
    query = HonorCollectiveDetail.filter(is_valid=True)
    if keyword:
        query = query.filter(
            (Q(collective_name__icontains=keyword) | 
             Q(responsible_person__icontains=keyword) | 
             Q(honor_name__icontains=keyword))
        )
    elif collective_name:
        query = query.filter(collective_name__icontains=collective_name)
    if honor_id:
        query = query.filter(honor_id=honor_id)
    if year:
        query = query.filter(award_time__range=[f"{year}-01-01", f"{year}-12-31"])
    if dept_id:
        query = query.filter(dept_id=dept_id)
    total = await query.count()
    details = await query.offset((page - 1) * page_size).limit(page_size).order_by('-award_time')
    
    honor_info_map = {}
    honor_ids = list(set(d.honor_id for d in details))
    for honor in await HonorInfo.filter(id__in=honor_ids):
        level = await DictHonorLevel.get_or_none(id=honor.level_id)
        honor_info_map[honor.id] = {
            'honor_name': honor.honor_name,
            'level_name': level.level_name if level else '',
            'level_code': level.level_code if level else '',
            'award_unit': honor.award_unit
        }
    
    result = []
    for d in details:
        honor_info = honor_info_map.get(d.honor_id, {})
        result.append({
            'id': d.id,
            'collective_name': d.collective_name,
            'honor_id': d.honor_id,
            'honor_name': honor_info.get('honor_name', ''),
            'level_name': honor_info.get('level_name', ''),
            'level_code': honor_info.get('level_code', ''),
            'award_unit': honor_info.get('award_unit', ''),
            'award_time': d.award_time,
            'belong_unit': d.belong_unit,
            'responsible_person': d.responsible_person,
            'dept_id': d.dept_id,
            'remark': d.remark,
            'source_sheet': d.source_sheet
        })
    
    return total, result


async def create_collective_detail(detail: HonorCollectiveDetailCreate) -> HonorCollectiveDetail:
    return await HonorCollectiveDetail.create(**detail.model_dump())


async def update_collective_detail(detail_id: int, detail: HonorCollectiveDetailUpdate) -> Optional[HonorCollectiveDetail]:
    d = await HonorCollectiveDetail.get_or_none(id=detail_id)
    if not d:
        return None
    await d.update_from_dict(detail.model_dump(exclude_unset=True))
    await d.save()
    return d


async def delete_collective_detail(detail_id: int) -> bool:
    d = await HonorCollectiveDetail.get_or_none(id=detail_id)
    if not d:
        return False
    d.is_valid = False
    await d.save()
    return True


async def get_overview_stats() -> HonorOverviewStats:
    total_personal = await HonorPersonalDetail.filter(is_valid=True).count()
    total_collective = await HonorCollectiveDetail.filter(is_valid=True).count()
    total_employees = await SysEmployee.filter(is_valid=True).count()
    total_depts = await SysDepartment.filter(is_valid=True).count()

    national_count = 0
    provincial_count = 0
    city_count = 0
    group_count = 0
    internal_count = 0

    levels = await DictHonorLevel.filter(is_valid=True).order_by('sort_order')
    for level in levels:
        personal_count = await HonorPersonalDetail.filter(is_valid=True, honor_id__in=
            await HonorInfo.filter(is_valid=True, level_id=level.id).values_list('id', flat=True)).count()
        collective_count = await HonorCollectiveDetail.filter(is_valid=True, honor_id__in=
            await HonorInfo.filter(is_valid=True, level_id=level.id).values_list('id', flat=True)).count()
        total = personal_count + collective_count
        if level.level_code == 'NATIONAL':
            national_count = total
        elif level.level_code == 'PROVINCIAL':
            provincial_count = total
        elif level.level_code == 'CITY':
            city_count = total
        elif level.level_code == 'GROUP':
            group_count = total
        elif level.level_code == 'INTERNAL':
            internal_count = total

    return HonorOverviewStats(
        total_personal_honors=total_personal,
        total_collective_honors=total_collective,
        total_employees=total_employees,
        total_departments=total_depts,
        national_count=national_count,
        provincial_count=provincial_count,
        city_count=city_count,
        group_count=group_count,
        internal_count=internal_count
    )


async def get_year_stats(start_year: int = 2018, end_year: int = 2025) -> List[HonorYearStats]:
    results = []
    for year in range(start_year, end_year + 1):
        personal_count = await HonorPersonalDetail.filter(is_valid=True, award_time__range=[f"{year}-01-01", f"{year}-12-31"]).count()
        collective_count = await HonorCollectiveDetail.filter(is_valid=True, award_time__range=[f"{year}-01-01", f"{year}-12-31"]).count()
        results.append(HonorYearStats(year=year, personal_count=personal_count, collective_count=collective_count))
    return results


async def get_dept_stats() -> List[HonorDeptStats]:
    results = []
    depts = await SysDepartment.filter(is_valid=True)
    for dept in depts:
        personal_count = await HonorPersonalDetail.filter(is_valid=True, job_number__in=
            await SysEmployee.filter(is_valid=True, dept_name=dept.dept_name).values_list('job_number', flat=True)).count()
        collective_count = await HonorCollectiveDetail.filter(is_valid=True, belong_unit=dept.dept_name).count()
        if personal_count > 0 or collective_count > 0:
            results.append(HonorDeptStats(dept_name=dept.dept_name, personal_count=personal_count, collective_count=collective_count))
    return sorted(results, key=lambda x: x.personal_count + x.collective_count, reverse=True)


async def get_personal_ranking(limit: int = 10) -> List[HonorRankingItem]:
    personal_details = await HonorPersonalDetail.filter(is_valid=True).all()
    employee_map = {}
    
    employees = await SysEmployee.filter(is_valid=True).all()
    for emp in employees:
        employee_map[emp.job_number] = emp.emp_name
    
    count_map = {}
    for detail in personal_details:
        job_number = detail.job_number
        if job_number not in count_map:
            count_map[job_number] = 0
        count_map[job_number] += 1
    
    sorted_items = sorted(count_map.items(), key=lambda x: x[1], reverse=True)[:limit]
    
    result = []
    rank = 1
    for job_number, count in sorted_items:
        emp_name = employee_map.get(job_number, job_number)
        result.append(HonorRankingItem(rank=rank, name=emp_name, honor_count=count, type='personal'))
        rank += 1
    return result


async def get_collective_ranking(limit: int = 10) -> List[HonorRankingItem]:
    from tortoise.functions import Count
    
    rows = await HonorCollectiveDetail.filter(is_valid=True).annotate(
        honor_count=Count('id')
    ).group_by('collective_name').order_by('-honor_count').limit(limit)
    
    result = []
    rank = 1
    for row in rows:
        result.append(HonorRankingItem(rank=rank, name=row.collective_name, honor_count=row.honor_count, type='collective'))
        rank += 1
    return result


async def get_high_level_honors() -> List[dict]:
    high_levels = await DictHonorLevel.filter(is_valid=True, level_code__in=['NATIONAL', 'PROVINCIAL']).order_by('sort_order')
    results = []
    
    job_numbers = set()
    collective_names = set()
    temp_honors = []
    
    for level in high_levels:
        honors = await HonorInfo.filter(is_valid=True, level_id=level.id)
        for honor in honors:
            personal_details = await HonorPersonalDetail.filter(is_valid=True, honor_id=honor.id).order_by('-award_time').limit(20)
            collective_details = await HonorCollectiveDetail.filter(is_valid=True, honor_id=honor.id).order_by('-award_time').limit(20)
            
            for d in personal_details:
                job_numbers.add(d.job_number)
            
            temp_honors.append({
                'honor': honor,
                'level': level,
                'personal_details': personal_details,
                'collective_details': collective_details
            })
    
    employee_map = {}
    for emp in await SysEmployee.filter(is_valid=True, job_number__in=list(job_numbers)):
        employee_map[emp.job_number] = emp.emp_name
    
    for temp in temp_honors:
        honor = temp['honor']
        level = temp['level']
        personal_details = temp['personal_details']
        collective_details = temp['collective_details']
        
        personal_count = await HonorPersonalDetail.filter(is_valid=True, honor_id=honor.id).count()
        collective_count = await HonorCollectiveDetail.filter(is_valid=True, honor_id=honor.id).count()
        
        results.append({
            'honor_id': honor.id,
            'honor_name': honor.honor_name,
            'level_name': level.level_name,
            'level_code': level.level_code,
            'award_unit': honor.award_unit,
            'personal_count': personal_count,
            'collective_count': collective_count,
            'total_count': personal_count + collective_count,
            'personal_details': [
                {
                    'id': d.id,
                    'job_number': d.job_number,
                    'emp_name': employee_map.get(d.job_number, d.job_number),
                    'award_time': d.award_time,
                    'belong_unit': d.belong_unit
                } for d in personal_details
            ],
            'collective_details': [
                {
                    'id': d.id,
                    'collective_name': d.collective_name,
                    'responsible_person': d.responsible_person,
                    'award_time': d.award_time,
                    'belong_unit': d.belong_unit
                } for d in collective_details
            ]
        })
    
    return sorted(results, key=lambda x: x['total_count'], reverse=True)


async def get_personal_level_stats() -> dict:
    levels = await DictHonorLevel.filter(is_valid=True).order_by('sort_order')
    results = []
    for level in levels:
        count = await HonorPersonalDetail.filter(is_valid=True, honor_id__in=
            await HonorInfo.filter(is_valid=True, level_id=level.id).values_list('id', flat=True)).count()
        results.append({
            'level_name': level.level_name,
            'level_code': level.level_code,
            'count': count
        })
    
    unique_employees = len(set(await HonorPersonalDetail.filter(is_valid=True).values_list('job_number', flat=True)))
    
    return {
        'level_stats': results,
        'unique_employees': unique_employees
    }


async def get_personal_dept_stats() -> List[dict]:
    depts = await SysDepartment.filter(is_valid=True)
    results = []
    for dept in depts:
        count = await HonorPersonalDetail.filter(is_valid=True, job_number__in=
            await SysEmployee.filter(is_valid=True, dept_name=dept.dept_name).values_list('job_number', flat=True)).count()
        if count > 0:
            results.append({
                'dept_name': dept.dept_name,
                'count': count
            })
    return sorted(results, key=lambda x: x['count'], reverse=True)[:10]


async def get_collective_level_stats() -> List[dict]:
    levels = await DictHonorLevel.filter(is_valid=True).order_by('sort_order')
    results = []
    for level in levels:
        count = await HonorCollectiveDetail.filter(is_valid=True, honor_id__in=
            await HonorInfo.filter(is_valid=True, level_id=level.id).values_list('id', flat=True)).count()
        results.append({
            'level_name': level.level_name,
            'level_code': level.level_code,
            'count': count
        })
    return results


async def get_collective_dept_stats() -> List[dict]:
    depts = await SysDepartment.filter(is_valid=True)
    results = []
    for dept in depts:
        count = await HonorCollectiveDetail.filter(is_valid=True, belong_unit=dept.dept_name).count()
        if count > 0:
            results.append({
                'dept_name': dept.dept_name,
                'count': count
            })
    return sorted(results, key=lambda x: x['count'], reverse=True)[:10]