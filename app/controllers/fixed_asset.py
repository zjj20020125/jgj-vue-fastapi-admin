from typing import List, Optional, Tuple
from datetime import date
from fastapi import UploadFile
import pandas as pd
from app.models.fixed_asset import AssetCategoryDict, FixedAsset
from app.schemas.fixed_asset import FixedAssetCreate, FixedAssetUpdate, ImportResult


async def get_asset_list(page: int = 1, page_size: int = 10,
                         asset_name: Optional[str] = None,
                         dept_name: Optional[str] = None,
                         asset_status: Optional[str] = None,
                         is_over_age: Optional[bool] = None) -> Tuple[int, List[FixedAsset]]:
    query = FixedAsset.filter(is_valid=True)
    if asset_name:
        query = query.filter(asset_name__icontains=asset_name)
    if dept_name:
        query = query.filter(dept_name__icontains=dept_name)
    if asset_status:
        query = query.filter(asset_status=asset_status)
    if is_over_age is not None:
        query = query.filter(is_over_age=is_over_age)
    
    total = await query.count()
    assets = await query.offset((page - 1) * page_size).limit(page_size).order_by('-entry_date')
    return total, assets


async def get_asset_by_id(asset_id: int) -> Optional[FixedAsset]:
    return await FixedAsset.get_or_none(id=asset_id, is_valid=True)


async def create_asset(asset: FixedAssetCreate) -> FixedAsset:
    return await FixedAsset.create(**asset.model_dump())


async def update_asset(asset_id: int, asset: FixedAssetUpdate) -> Optional[FixedAsset]:
    asset_obj = await FixedAsset.get_or_none(id=asset_id)
    if not asset_obj:
        return None
    await asset_obj.update_from_dict(asset.model_dump(exclude_unset=True))
    await asset_obj.save()
    return asset_obj


async def delete_asset(asset_id: int) -> bool:
    asset_obj = await FixedAsset.get_or_none(id=asset_id)
    if not asset_obj:
        return False
    asset_obj.is_valid = False
    await asset_obj.save()
    return True


async def import_assets(file: UploadFile) -> ImportResult:
    success_count = 0
    fail_count = 0
    fail_messages = []
    
    try:
        df = pd.read_excel(file.file)
        
        category_map = {}
        categories = await AssetCategoryDict.all()
        for cat in categories:
            category_map[cat.category_code] = cat
        
        for index, row in df.iterrows():
            row_num = index + 2
            try:
                asset_code = str(row.get('资产编码', '')).strip()
                if not asset_code:
                    fail_count += 1
                    fail_messages.append(f"第{row_num}行：资产编码为空")
                    continue
                
                asset_name = str(row.get('资产名称', '')).strip()
                if not asset_name:
                    fail_count += 1
                    fail_messages.append(f"第{row_num}行：资产名称为空")
                    continue
                
                dept_name = str(row.get('使用部门', '')).strip()
                if not dept_name:
                    fail_count += 1
                    fail_messages.append(f"第{row_num}行：使用部门为空")
                    continue
                
                location = str(row.get('存放地点', '')).strip()
                if not location:
                    fail_count += 1
                    fail_messages.append(f"第{row_num}行：存放地点为空")
                    continue
                
                entry_date = row.get('实物入账日期')
                if isinstance(entry_date, pd.Timestamp):
                    entry_date = entry_date.date()
                elif isinstance(entry_date, str):
                    entry_date = date.fromisoformat(entry_date)
                elif not entry_date:
                    fail_count += 1
                    fail_messages.append(f"第{row_num}行：实物入账日期为空")
                    continue
                
                existing = await FixedAsset.get_or_none(asset_code=asset_code)
                if existing:
                    existing.asset_name = asset_name
                    existing.asset_model = str(row.get('规格型号', '')).strip() if pd.notna(row.get('规格型号')) else None
                    existing.asset_qty = int(row.get('资产数量', 1)) if pd.notna(row.get('资产数量')) else 1
                    existing.dept_name = dept_name
                    existing.user_name = str(row.get('使用人', '')).strip() if pd.notna(row.get('使用人')) else None
                    existing.location = location
                    existing.entry_date = entry_date
                    existing.original_value = float(row.get('资产原值', 0)) if pd.notna(row.get('资产原值')) else 0
                    existing.accum_depreciation = float(row.get('累计折旧', 0)) if pd.notna(row.get('累计折旧')) else 0
                    existing.net_value = float(row.get('净值', 0)) if pd.notna(row.get('净值')) else 0
                    existing.is_over_age = True if str(row.get('逾龄资产', '')).strip() == '是' else False
                    existing.asset_status = str(row.get('使用状态', '在用')).strip()
                    await existing.save()
                else:
                    await FixedAsset.create(
                        asset_code=asset_code,
                        asset_name=asset_name,
                        asset_model=str(row.get('规格型号', '')).strip() if pd.notna(row.get('规格型号')) else None,
                        asset_qty=int(row.get('资产数量', 1)) if pd.notna(row.get('资产数量')) else 1,
                        dept_name=dept_name,
                        user_name=str(row.get('使用人', '')).strip() if pd.notna(row.get('使用人')) else None,
                        location=location,
                        entry_date=entry_date,
                        original_value=float(row.get('资产原值', 0)) if pd.notna(row.get('资产原值')) else 0,
                        accum_depreciation=float(row.get('累计折旧', 0)) if pd.notna(row.get('累计折旧')) else 0,
                        net_value=float(row.get('净值', 0)) if pd.notna(row.get('净值')) else 0,
                        is_over_age=True if str(row.get('逾龄资产', '')).strip() == '是' else False,
                        asset_status=str(row.get('使用状态', '在用')).strip()
                    )
                
                category_code = asset_code.split('-')[0] if '-' in asset_code else ''
                if category_code and category_code not in category_map:
                    await AssetCategoryDict.create(
                        category_code=category_code,
                        category_name=asset_name
                    )
                    category_map[category_code] = True
                
                success_count += 1
                
            except Exception as e:
                fail_count += 1
                fail_messages.append(f"第{row_num}行：{str(e)}")
    
    except Exception as e:
        fail_count += 1
        fail_messages.append(f"文件解析失败：{str(e)}")
    
    return ImportResult(
        success_count=success_count,
        fail_count=fail_count,
        fail_messages=fail_messages[:50]
    )


async def get_overview_stats() -> dict:
    total = await FixedAsset.filter(is_valid=True).count()
    in_use = await FixedAsset.filter(is_valid=True, asset_status='在用').count()
    idle = await FixedAsset.filter(is_valid=True, asset_status='闲置').count()
    to_scrap = await FixedAsset.filter(is_valid=True, asset_status='待报废').count()
    over_age = await FixedAsset.filter(is_valid=True, is_over_age=True).count()
    
    total_value = 0
    assets = await FixedAsset.filter(is_valid=True).all()
    for asset in assets:
        if asset.original_value:
            total_value += float(asset.original_value)
    
    return {
        'total_assets': total,
        'in_use_count': in_use,
        'idle_count': idle,
        'to_scrap_count': to_scrap,
        'over_age_count': over_age,
        'total_value': round(total_value, 2)
    }


async def get_dept_stats() -> List[dict]:
    depts = await FixedAsset.filter(is_valid=True).distinct().values_list('dept_name', flat=True)
    results = []
    for dept in depts:
        count = await FixedAsset.filter(is_valid=True, dept_name=dept).count()
        total_value = 0
        assets = await FixedAsset.filter(is_valid=True, dept_name=dept).all()
        for asset in assets:
            if asset.original_value:
                total_value += float(asset.original_value)
        results.append({
            'dept_name': dept,
            'count': count,
            'total_value': round(total_value, 2)
        })
    return sorted(results, key=lambda x: x['count'], reverse=True)


async def get_status_stats() -> List[dict]:
    status_map = {'在用': '正常使用', '闲置': '闲置', '待报废': '待报废'}
    results = []
    for status_code, status_name in status_map.items():
        count = await FixedAsset.filter(is_valid=True, asset_status=status_code).count()
        results.append({
            'status_code': status_code,
            'status_name': status_name,
            'count': count
        })
    return results


async def get_category_list() -> List[AssetCategoryDict]:
    return await AssetCategoryDict.all().order_by('category_code')
