import sys
import os
from pathlib import Path
import asyncio
from datetime import datetime

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
os.chdir(project_root)

import pandas as pd
from tortoise import Tortoise
from app.models.honor import (
    SysDepartment, SysEmployee, DictHonorLevel,
    HonorInfo, HonorPersonalDetail, HonorCollectiveDetail
)
from app.settings.config import settings

EXCEL_FILE = r'd:\desktop\2026.6.12=结构件事业部先进评比汇总=个人汇总=张俊杰.xlsx'

SHEET_LEVEL_MAP = {
    '集团公司表彰（个人）': '集团公司级',
    '集团公司表彰（集体）': '集团公司级',
    '内部表彰（个人）': '内部级',
    '内部表彰（集体）': '内部级',
}

def parse_date(date_str):
    if pd.isna(date_str):
        return '1900-01-01'
    
    date_str = str(date_str).strip()
    
    if date_str.isdigit():
        try:
            excel_date = int(date_str)
            if 1 <= excel_date <= 60000:
                base_date = datetime(1899, 12, 30)
                result = base_date + pd.Timedelta(days=excel_date)
                return result.strftime('%Y-%m-%d')
        except (ValueError, OverflowError):
            pass
    
    parts = date_str.split('.')
    try:
        if len(parts) == 1:
            if len(date_str) == 4:
                return f"{date_str}-01-01"
        elif len(parts) == 2:
            return f"{parts[0]}-{int(parts[1]):02d}-01"
        elif len(parts) == 3:
            return f"{parts[0]}-{int(parts[1]):02d}-{int(parts[2]):02d}"
    except (ValueError, IndexError):
        pass
    
    try:
        return datetime.strptime(date_str, '%Y-%m-%d').strftime('%Y-%m-%d')
    except ValueError:
        pass
    
    return '1900-01-01'

def infer_level_from_award_unit(award_unit, honor_name):
    text = f"{award_unit or ''} {honor_name or ''}"
    if any(kw in text for kw in ['中国', '全国', '国务院', '中华人民共和国', '中央']):
        return '国家级'
    if any(kw in text for kw in ['省', '自治区', '直辖市']):
        if '市' in text and ('省' not in text.split('市')[0]):
            pass
        else:
            return '省级'
    if any(kw in text for kw in ['市', '地区', '州']):
        return '市级'
    return '集团公司级'

def clean_text(value):
    if pd.isna(value):
        return None
    result = str(value).strip()
    return result if result else None

async def bulk_insert(model, items, batch_size=500):
    for i in range(0, len(items), batch_size):
        batch = items[i:i+batch_size]
        await model.bulk_create(batch)

async def import_honor_data():
    await Tortoise.init(config=settings.TORTOISE_ORM)
    
    try:
        print("=" * 60)
        print("开始导入荣誉数据...")
        print("=" * 60)
        
        print("\n[1/6] 删除现有数据...")
        await DictHonorLevel.all().delete()
        await SysDepartment.all().delete()
        await SysEmployee.all().delete()
        await HonorInfo.all().delete()
        await HonorPersonalDetail.all().delete()
        await HonorCollectiveDetail.all().delete()
        print("✓ 已删除所有现有数据")
        
        print("\n[2/6] 创建荣誉等级字典...")
        level_items = [
            DictHonorLevel(level_name='国家级', level_code='NATIONAL', sort_order=1),
            DictHonorLevel(level_name='省级', level_code='PROVINCIAL', sort_order=2),
            DictHonorLevel(level_name='市级', level_code='CITY', sort_order=3),
            DictHonorLevel(level_name='集团公司级', level_code='GROUP', sort_order=4),
            DictHonorLevel(level_name='内部级', level_code='INTERNAL', sort_order=5),
        ]
        await bulk_insert(DictHonorLevel, level_items)
        levels = {l.level_name: l for l in await DictHonorLevel.all()}
        print(f"✓ 创建了 {len(levels)} 个荣誉等级")
        
        print("\n[3/6] 读取Excel文件并收集数据...")
        employees = {}
        departments = {}
        honors = {}
        personal_details = []
        collective_details = []
        
        xl = pd.ExcelFile(EXCEL_FILE, engine='openpyxl')
        for sheet_name in xl.sheet_names:
            print(f"  处理工作表: {sheet_name}")
            df = pd.read_excel(EXCEL_FILE, sheet_name=sheet_name, header=1, engine='openpyxl')
            
            df = df.dropna(how='all')
            df.columns = [str(c).strip() for c in df.columns]
            
            for _, row in df.iterrows():
                try:
                    if '个人' in sheet_name:
                        job_number = clean_text(row.get('工号'))
                        emp_name = clean_text(row.get('姓名'))
                        gender = clean_text(row.get('性别'))
                        team = clean_text(row.get('班组'))
                        belong_unit = clean_text(row.get('所属单位'))
                        award_time = parse_date(row.get('表彰时间'))
                        honor_name = clean_text(row.get('所获荣誉'))
                        remark = clean_text(row.get('备注'))
                        
                        if '荣誉颁发单位' in df.columns:
                            award_unit = clean_text(row.get('荣誉颁发单位'))
                        else:
                            award_unit = '集团公司' if '集团公司' in sheet_name else '结构件事业部'
                        
                        if sheet_name in SHEET_LEVEL_MAP:
                            level_name = SHEET_LEVEL_MAP[sheet_name]
                        else:
                            level_name = infer_level_from_award_unit(award_unit, honor_name)
                        
                        if job_number and emp_name:
                            if job_number not in employees:
                                employees[job_number] = {
                                    'job_number': job_number,
                                    'emp_name': emp_name,
                                    'gender': gender,
                                    'dept_name': team or belong_unit
                                }
                            
                            if team and team not in departments:
                                departments[team] = {'dept_name': team, 'dept_type': '班组'}
                            if belong_unit and belong_unit not in departments:
                                departments[belong_unit] = {'dept_name': belong_unit, 'dept_type': '事业部'}
                        
                        honor_key = f"{honor_name}_{level_name}"
                        if honor_key not in honors:
                            honors[honor_key] = {
                                'honor_name': honor_name,
                                'level_name': level_name,
                                'award_unit': award_unit
                            }
                        
                        if job_number and honor_name and award_time:
                            personal_details.append({
                                'job_number': job_number,
                                'honor_key': honor_key,
                                'award_time': award_time,
                                'belong_unit': belong_unit,
                                'remark': remark,
                                'source_sheet': sheet_name
                            })
                    
                    elif '集体' in sheet_name:
                        collective_name = clean_text(row.get('先进集体名称'))
                        belong_unit = clean_text(row.get('所属单位')) if '所属单位' in df.columns else '结构件事业部'
                        award_time_col = '表彰时间' if '表彰时间' in df.columns else '荣誉颁发时间' if '荣誉颁发时间' in df.columns else None
                        award_time = parse_date(row.get(award_time_col)) if award_time_col else '1900-01-01'
                        honor_name = clean_text(row.get('所获荣誉'))
                        remark = clean_text(row.get('备注'))
                        
                        if '先进集体负责人' in df.columns:
                            responsible_person = clean_text(row.get('先进集体负责人'))
                        elif '先进集体/负责人' in df.columns:
                            responsible_person = clean_text(row.get('先进集体/负责人'))
                        else:
                            responsible_person = None
                        
                        if '荣誉颁发单位' in df.columns:
                            award_unit = clean_text(row.get('荣誉颁发单位'))
                        else:
                            award_unit = '集团公司' if '集团公司' in sheet_name else '结构件事业部'
                        
                        if sheet_name in SHEET_LEVEL_MAP:
                            level_name = SHEET_LEVEL_MAP[sheet_name]
                        else:
                            level_name = infer_level_from_award_unit(award_unit, honor_name)
                        
                        if collective_name:
                            if collective_name not in departments:
                                departments[collective_name] = {'dept_name': collective_name, 'dept_type': '班组'}
                            if belong_unit and belong_unit not in departments:
                                departments[belong_unit] = {'dept_name': belong_unit, 'dept_type': '事业部'}
                        
                        honor_key = f"{honor_name}_{level_name}"
                        if honor_key not in honors:
                            honors[honor_key] = {
                                'honor_name': honor_name,
                                'level_name': level_name,
                                'award_unit': award_unit
                            }
                        
                        if collective_name and honor_name and award_time:
                            collective_details.append({
                                'collective_name': collective_name,
                                'honor_key': honor_key,
                                'award_time': award_time,
                                'belong_unit': belong_unit,
                                'responsible_person': responsible_person,
                                'remark': remark,
                                'source_sheet': sheet_name
                            })
                except Exception:
                    continue
        
        print(f"  收集到: {len(employees)} 员工, {len(departments)} 部门, {len(honors)} 荣誉")
        print(f"  个人荣誉明细: {len(personal_details)} 条, 集体荣誉明细: {len(collective_details)} 条")
        
        print("\n[4/6] 导入部门数据...")
        dept_items = []
        sort_order = 1
        for dept_name, info in departments.items():
            dept_items.append(SysDepartment(
                dept_name=dept_name,
                dept_type=info['dept_type'],
                sort_order=sort_order
            ))
            sort_order += 1
        await bulk_insert(SysDepartment, dept_items, batch_size=100)
        dept_map = {d.dept_name: d for d in await SysDepartment.all()}
        print(f"✓ 导入了 {len(dept_map)} 个部门")
        
        print("\n[5/6] 导入员工数据...")
        emp_items = []
        for job_number, info in employees.items():
            dept_id = dept_map[info['dept_name']].id if info['dept_name'] in dept_map else None
            emp_items.append(SysEmployee(
                job_number=job_number,
                emp_name=info['emp_name'],
                gender=info['gender'],
                dept_id=dept_id,
                dept_name=info['dept_name']
            ))
        await bulk_insert(SysEmployee, emp_items, batch_size=100)
        emp_map = {e.job_number: e for e in await SysEmployee.all()}
        print(f"✓ 导入了 {len(emp_map)} 个员工")
        
        print("\n[6/6] 导入荣誉信息...")
        honor_items = []
        for honor_key, info in honors.items():
            level = levels[info['level_name']]
            honor_items.append(HonorInfo(
                honor_name=info['honor_name'],
                level_id=level.id,
                award_unit=info['award_unit']
            ))
        await bulk_insert(HonorInfo, honor_items, batch_size=100)
        
        levels_by_id = {l.id: l for l in await DictHonorLevel.all()}
        honor_map = {}
        for h in await HonorInfo.all():
            level_name = levels_by_id[h.level_id].level_name
            honor_map[f"{h.honor_name}_{level_name}"] = h
        print(f"✓ 导入了 {len(honor_map)} 个荣誉信息")
        
        print("  导入个人荣誉明细...")
        personal_items = []
        for detail in personal_details:
            if detail['honor_key'] in honor_map:
                personal_items.append(HonorPersonalDetail(
                    job_number=detail['job_number'],
                    honor_id=honor_map[detail['honor_key']].id,
                    award_time=detail['award_time'],
                    belong_unit=detail['belong_unit'],
                    remark=detail['remark'],
                    source_sheet=detail['source_sheet']
                ))
        await bulk_insert(HonorPersonalDetail, personal_items, batch_size=500)
        print(f"  ✓ 导入了 {len(personal_items)} 条个人荣誉明细")
        
        print("  导入集体荣誉明细...")
        collective_items = []
        for detail in collective_details:
            if detail['honor_key'] in honor_map:
                dept_id = dept_map[detail['belong_unit']].id if detail['belong_unit'] in dept_map else None
                collective_items.append(HonorCollectiveDetail(
                    collective_name=detail['collective_name'],
                    honor_id=honor_map[detail['honor_key']].id,
                    award_time=detail['award_time'],
                    belong_unit=detail['belong_unit'],
                    responsible_person=detail['responsible_person'],
                    dept_id=dept_id,
                    remark=detail['remark'],
                    source_sheet=detail['source_sheet']
                ))
        await bulk_insert(HonorCollectiveDetail, collective_items, batch_size=500)
        print(f"  ✓ 导入了 {len(collective_items)} 条集体荣誉明细")
        
        print("\n" + "=" * 60)
        print("🎉 数据导入完成！")
        print("=" * 60)
        print(f"  - 荣誉等级: {len(levels)} 条")
        print(f"  - 部门: {len(dept_map)} 条")
        print(f"  - 员工: {len(emp_map)} 条")
        print(f"  - 荣誉信息: {len(honor_map)} 条")
        print(f"  - 个人荣誉明细: {len(personal_items)} 条")
        print(f"  - 集体荣誉明细: {len(collective_items)} 条")
        
    except Exception as e:
        print(f"\n❌ 导入失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await Tortoise.close_connections()


if __name__ == "__main__":
    asyncio.run(import_honor_data())
