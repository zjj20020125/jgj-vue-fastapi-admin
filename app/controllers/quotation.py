from typing import List, Optional, Tuple
from fastapi import UploadFile
import pandas as pd
from app.models.quotation import QuotationProduct
from app.schemas.quotation import QuotationProductCreate, QuotationProductUpdate, ImportResult


EXCEL_COLUMN_MAP = {
    1: 'name',
    2: 'drawing_no',
    3: 'material',
    4: 'quantity',
    5: 'net_weight',
    6: 'finance_backlog_price',
    7: 'finance_outsourced',
    8: 'finance_profile',
    9: 'finance_plate',
    10: 'finance_material_total',
    11: 'finance_processing',
    12: 'finance_surface',
    13: 'finance_direct_cost',
    14: 'finance_manufacturing',
    15: 'finance_packaging',
    16: 'finance_transport',
    17: 'finance_unit_cost',
    18: 'finance_one_time_fee',
    19: 'packaging_plan',
    20: 'has_moq',
    21: 'remark',
    24: 'marketing_direct_cost',
    25: 'marketing_manufacturing',
    26: 'marketing_packaging',
    27: 'marketing_transport',
    28: 'marketing_unit_cost',
}


def _safe_float(value) -> Optional[float]:
    if pd.isna(value) or value is None:
        return None
    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def _safe_int(value) -> Optional[int]:
    if pd.isna(value) or value is None:
        return None
    try:
        return int(float(value))
    except (ValueError, TypeError):
        return None


def _safe_str(value) -> Optional[str]:
    if pd.isna(value) or value is None:
        return None
    s = str(value).strip()
    return s if s else None


async def get_quotation_list(
    page: int = 1,
    page_size: int = 10,
    name: Optional[str] = None,
    material: Optional[str] = None,
) -> Tuple[int, List[QuotationProduct]]:
    query = QuotationProduct.filter(is_valid=True)
    if name:
        query = query.filter(name__icontains=name)
    if material:
        query = query.filter(material=material)

    total = await query.count()
    products = await query.offset((page - 1) * page_size).limit(page_size).order_by('-created_at')
    return total, products


async def get_quotation_by_id(product_id: int) -> Optional[QuotationProduct]:
    return await QuotationProduct.get_or_none(id=product_id, is_valid=True)


async def create_quotation(data: QuotationProductCreate) -> QuotationProduct:
    return await QuotationProduct.create(**data.model_dump())


async def update_quotation(product_id: int, data: QuotationProductUpdate) -> Optional[QuotationProduct]:
    product = await QuotationProduct.get_or_none(id=product_id)
    if not product:
        return None
    await product.update_from_dict(data.model_dump(exclude_unset=True))
    await product.save()
    return product


async def delete_quotation(product_id: int) -> bool:
    product = await QuotationProduct.get_or_none(id=product_id)
    if not product:
        return False
    product.is_valid = False
    await product.save()
    return True


async def import_quotations(file: UploadFile) -> ImportResult:
    success_count = 0
    fail_count = 0
    fail_messages = []

    try:
        df = pd.read_excel(file.file, header=None)

        data_df = df.iloc[3:].reset_index(drop=True)

        for index, row in data_df.iterrows():
            row_num = index + 4
            try:
                name = _safe_str(row.iloc[1]) if len(row) > 1 else None
                if not name:
                    fail_count += 1
                    fail_messages.append(f"第{row_num}行：产品名称为空")
                    continue

                drawing_no = _safe_str(row.iloc[2]) if len(row) > 2 else None
                material = _safe_str(row.iloc[3]) if len(row) > 3 else None
                quantity = _safe_int(row.iloc[4]) if len(row) > 4 else None
                net_weight = _safe_float(row.iloc[5]) if len(row) > 5 else None

                finance_backlog_price = _safe_float(row.iloc[6]) if len(row) > 6 else None
                finance_outsourced = _safe_float(row.iloc[7]) if len(row) > 7 else None
                finance_profile = _safe_float(row.iloc[8]) if len(row) > 8 else None
                finance_plate = _safe_float(row.iloc[9]) if len(row) > 9 else None
                finance_material_total = _safe_float(row.iloc[10]) if len(row) > 10 else None
                finance_processing = _safe_float(row.iloc[11]) if len(row) > 11 else None
                finance_surface = _safe_float(row.iloc[12]) if len(row) > 12 else None
                finance_direct_cost = _safe_float(row.iloc[13]) if len(row) > 13 else None
                finance_manufacturing = _safe_float(row.iloc[14]) if len(row) > 14 else None
                finance_packaging = _safe_float(row.iloc[15]) if len(row) > 15 else None
                finance_transport = _safe_float(row.iloc[16]) if len(row) > 16 else None
                finance_unit_cost = _safe_float(row.iloc[17]) if len(row) > 17 else None
                finance_one_time_fee = _safe_float(row.iloc[18]) if len(row) > 18 else None

                packaging_plan = _safe_str(row.iloc[19]) if len(row) > 19 else None
                has_moq = _safe_str(row.iloc[20]) if len(row) > 20 else None
                remark = _safe_str(row.iloc[21]) if len(row) > 21 else None

                marketing_direct_cost = _safe_float(row.iloc[24]) if len(row) > 24 else None
                marketing_manufacturing = _safe_float(row.iloc[25]) if len(row) > 25 else None
                marketing_packaging = _safe_float(row.iloc[26]) if len(row) > 26 else None
                marketing_transport = _safe_float(row.iloc[27]) if len(row) > 27 else None
                marketing_unit_cost = _safe_float(row.iloc[28]) if len(row) > 28 else None

                drawing_no_str = drawing_no or ''
                existing = await QuotationProduct.filter(
                    name=name, drawing_no=drawing_no_str, is_valid=True
                ).first()

                if existing:
                    existing.material = material
                    existing.quantity = quantity or 1
                    existing.net_weight = net_weight
                    existing.finance_backlog_price = finance_backlog_price
                    existing.finance_outsourced = finance_outsourced
                    existing.finance_profile = finance_profile
                    existing.finance_plate = finance_plate
                    existing.finance_material_total = finance_material_total
                    existing.finance_processing = finance_processing
                    existing.finance_surface = finance_surface
                    existing.finance_direct_cost = finance_direct_cost
                    existing.finance_manufacturing = finance_manufacturing
                    existing.finance_packaging = finance_packaging
                    existing.finance_transport = finance_transport
                    existing.finance_unit_cost = finance_unit_cost
                    existing.finance_one_time_fee = finance_one_time_fee
                    existing.packaging_plan = packaging_plan
                    existing.has_moq = has_moq
                    existing.remark = remark
                    existing.marketing_direct_cost = marketing_direct_cost
                    existing.marketing_manufacturing = marketing_manufacturing
                    existing.marketing_packaging = marketing_packaging
                    existing.marketing_transport = marketing_transport
                    existing.marketing_unit_cost = marketing_unit_cost
                    await existing.save()
                else:
                    await QuotationProduct.create(
                        name=name,
                        drawing_no=drawing_no,
                        material=material,
                        quantity=quantity or 1,
                        net_weight=net_weight,
                        finance_backlog_price=finance_backlog_price,
                        finance_outsourced=finance_outsourced,
                        finance_profile=finance_profile,
                        finance_plate=finance_plate,
                        finance_material_total=finance_material_total,
                        finance_processing=finance_processing,
                        finance_surface=finance_surface,
                        finance_direct_cost=finance_direct_cost,
                        finance_manufacturing=finance_manufacturing,
                        finance_packaging=finance_packaging,
                        finance_transport=finance_transport,
                        finance_unit_cost=finance_unit_cost,
                        finance_one_time_fee=finance_one_time_fee,
                        packaging_plan=packaging_plan,
                        has_moq=has_moq,
                        remark=remark,
                        marketing_direct_cost=marketing_direct_cost,
                        marketing_manufacturing=marketing_manufacturing,
                        marketing_packaging=marketing_packaging,
                        marketing_transport=marketing_transport,
                        marketing_unit_cost=marketing_unit_cost,
                    )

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


async def delete_all_quotations() -> dict:
    count = await QuotationProduct.filter(is_valid=True).count()
    await QuotationProduct.filter(is_valid=True).update(is_valid=False)
    return {"deleted_count": count}
