from typing import List, Tuple, Optional
from datetime import datetime, timedelta
import pandas as pd
import os

from app.models.production import (
    SysWorkCenter as SysWorkCenterModel, SysSupplier as SysSupplierModel, 
    SysMaterial as SysMaterialModel, ProductionOrderMain as ProductionOrderMainModel, 
    ProductionExceptionDetail as ProductionExceptionDetailModel,
    ProductionSectionDetail as ProductionSectionDetailModel,
    SECTION_COLUMNS
)
from app.schemas.production import (
    SysWorkCenter, SysWorkCenterCreate, SysWorkCenterUpdate,
    SysSupplier, SysSupplierCreate, SysSupplierUpdate,
    SysMaterial, SysMaterialCreate, SysMaterialUpdate,
    ProductionOrderMain, ProductionOrderMainCreate, ProductionOrderMainUpdate,
    ProductionExceptionDetail, ProductionExceptionDetailCreate, ProductionExceptionDetailUpdate,
    ProductionSectionDetail, ProductionSectionDetailCreate, ProductionSectionDetailUpdate,
    ProductionOverviewStats, ExceptionTypeStats, ExceptionWorkCenterStats,
    ExceptionSupplierStats, ExceptionDailyStats, SectionTypeSchema
)

EXCEPTION_TYPE_MAP = {
    '表1、齐套化领料': '齐套化领料异常',
    '表2、已开工超7天未完全领料': '已开工超7天未完全领料',
    '表3、华晟超生产周期未回异常明细': '华晟超生产周期未回异常',
    '表4、生产订单关闭及时性': '生产订单关闭及时性',
    '表5、超1个月委外未回': '超1个月委外未回',
    '表6、采购收货单超2天未入库': '采购收货单超2天未入库',
    '表7、入库单审核及时性': '入库单审核及时性',
    '表8、生产缺料清单': '生产缺料清单',
    '表9、前工序完工后工序未开工': '前工序已完工后工序未及时开工',
    '表10、后工序完工前工序未完工': '后工序已完工前工序还未完工'
}


class ProductionController:

    async def get_overview_stats(self) -> ProductionOverviewStats:
        total_exceptions = await ProductionExceptionDetailModel.filter().count()
        pending_count = await ProductionExceptionDetailModel.filter(handle_status='未处理').count()
        processing_count = await ProductionExceptionDetailModel.filter(handle_status='处理中').count()
        closed_count = await ProductionExceptionDetailModel.filter(handle_status='已闭环').count()
        general_count = await ProductionExceptionDetailModel.filter(exception_level='一般').count()
        important_count = await ProductionExceptionDetailModel.filter(exception_level='重要').count()
        urgent_count = await ProductionExceptionDetailModel.filter(exception_level='紧急').count()
        total_orders = await ProductionOrderMainModel.filter().count()
        total_work_centers = await SysWorkCenterModel.filter(is_valid=True).count()

        return {
            "total_exceptions": total_exceptions,
            "pending_count": pending_count,
            "processing_count": processing_count,
            "closed_count": closed_count,
            "general_count": general_count,
            "important_count": important_count,
            "urgent_count": urgent_count,
            "total_orders": total_orders,
            "total_work_centers": total_work_centers
        }

    async def get_exception_type_stats(self) -> List[ExceptionTypeStats]:
        results = []
        types = await ProductionExceptionDetailModel.filter().distinct().values_list('exception_type', flat=True)
        
        for exception_type in types:
            count = await ProductionExceptionDetailModel.filter(exception_type=exception_type).count()
            pending_count = await ProductionExceptionDetailModel.filter(exception_type=exception_type, handle_status='未处理').count()
            processing_count = await ProductionExceptionDetailModel.filter(exception_type=exception_type, handle_status='处理中').count()
            closed_count = await ProductionExceptionDetailModel.filter(exception_type=exception_type, handle_status='已闭环').count()
            results.append({
                "exception_type": exception_type,
                "count": count,
                "pending_count": pending_count,
                "processing_count": processing_count,
                "closed_count": closed_count
            })
        
        return sorted(results, key=lambda x: x['count'], reverse=True)

    async def get_work_center_stats(self) -> List[ExceptionWorkCenterStats]:
        results = []
        work_centers = await SysWorkCenterModel.filter(is_valid=True).all()
        
        for wc in work_centers:
            count = await ProductionExceptionDetailModel.filter(work_center_id=wc.work_center_id).count()
            results.append({
                "work_center_name": wc.work_center_name,
                "count": count
            })
        
        return sorted(results, key=lambda x: x['count'], reverse=True)

    async def get_supplier_stats(self) -> List[ExceptionSupplierStats]:
        results = []
        suppliers = await SysSupplierModel.filter(is_valid=True).all()
        
        for supplier in suppliers:
            count = await ProductionExceptionDetailModel.filter(supplier_id=supplier.supplier_id).count()
            if count > 0:
                results.append({
                    "supplier_name": supplier.supplier_name,
                    "count": count
                })
        
        return sorted(results, key=lambda x: x['count'], reverse=True)

    async def get_daily_stats(self, days: int = 7) -> List[ExceptionDailyStats]:
        results = []
        today = datetime.now().date()
        
        for i in range(days - 1, -1, -1):
            date_str = (today - timedelta(days=i)).strftime('%Y-%m-%d')
            count = await ProductionExceptionDetailModel.filter(
                confirm_date=(today - timedelta(days=i))
            ).count()
            results.append({"date": date_str, "count": count})
        
        return results

    async def get_exception_list(
        self, page: int, page_size: int,
        exception_type: Optional[str] = None,
        handle_status: Optional[str] = None,
        exception_level: Optional[str] = None,
        work_center_id: Optional[int] = None,
        supplier_id: Optional[int] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Tuple[int, List[ProductionExceptionDetail]]:
        query = ProductionExceptionDetailModel.filter()
        
        if exception_type:
            query = query.filter(exception_type=exception_type)
        if handle_status:
            query = query.filter(handle_status=handle_status)
        if exception_level:
            query = query.filter(exception_level=exception_level)
        if work_center_id:
            query = query.filter(work_center_id=work_center_id)
        if supplier_id:
            query = query.filter(supplier_id=supplier_id)
        if start_date:
            query = query.filter(confirm_date__gte=start_date)
        if end_date:
            query = query.filter(confirm_date__lte=end_date)
        
        total = await query.count()
        details_orm = await query.order_by('-create_time').offset((page - 1) * page_size).limit(page_size).all()
        
        details = [ProductionExceptionDetail.model_validate(detail).model_dump() for detail in details_orm]
        
        return total, details

    async def get_work_centers(self, page: int, page_size: int, work_center_name: Optional[str] = None) -> Tuple[int, List[SysWorkCenter]]:
        query = SysWorkCenterModel.filter(is_valid=True)
        if work_center_name:
            query = query.filter(work_center_name__contains=work_center_name)
        
        total = await query.count()
        work_centers_orm = await query.order_by('work_center_id').offset((page - 1) * page_size).limit(page_size).all()
        
        work_centers = [SysWorkCenter.model_validate(wc).model_dump() for wc in work_centers_orm]
        
        return total, work_centers

    async def create_work_center(self, data: SysWorkCenterCreate) -> SysWorkCenter:
        return await SysWorkCenterModel.create(**data.model_dump())

    async def get_work_center_by_id(self, work_center_id: int) -> Optional[SysWorkCenter]:
        return await SysWorkCenterModel.filter(id=work_center_id, is_valid=True).first()

    async def update_work_center(self, work_center_id: int, data: SysWorkCenterUpdate) -> Optional[SysWorkCenter]:
        work_center = await self.get_work_center_by_id(work_center_id)
        if not work_center:
            return None
        
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(work_center, key, value)
        await work_center.save()
        return work_center

    async def delete_work_center(self, work_center_id: int) -> bool:
        work_center = await self.get_work_center_by_id(work_center_id)
        if not work_center:
            return False
        
        work_center.is_valid = False
        await work_center.save()
        return True

    async def get_suppliers(self, page: int, page_size: int, supplier_name: Optional[str] = None) -> Tuple[int, List[SysSupplier]]:
        query = SysSupplierModel.filter(is_valid=True)
        if supplier_name:
            query = query.filter(supplier_name__contains=supplier_name)
        
        total = await query.count()
        suppliers_orm = await query.order_by('supplier_name').offset((page - 1) * page_size).limit(page_size).all()
        
        suppliers = [SysSupplier.model_validate(s).model_dump() for s in suppliers_orm]
        
        return total, suppliers

    async def create_supplier(self, data: SysSupplierCreate) -> SysSupplier:
        return await SysSupplierModel.create(**data.model_dump())

    async def get_supplier_by_id(self, supplier_id: int) -> Optional[SysSupplier]:
        return await SysSupplierModel.filter(id=supplier_id, is_valid=True).first()

    async def update_supplier(self, supplier_id: int, data: SysSupplierUpdate) -> Optional[SysSupplier]:
        supplier = await self.get_supplier_by_id(supplier_id)
        if not supplier:
            return None
        
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(supplier, key, value)
        await supplier.save()
        return supplier

    async def delete_supplier(self, supplier_id: int) -> bool:
        supplier = await self.get_supplier_by_id(supplier_id)
        if not supplier:
            return False
        
        supplier.is_valid = False
        await supplier.save()
        return True

    async def get_materials(self, page: int, page_size: int, material_name: Optional[str] = None) -> Tuple[int, List[SysMaterial]]:
        query = SysMaterialModel.filter(is_valid=True)
        if material_name:
            query = query.filter(material_name__contains=material_name)
        
        total = await query.count()
        materials_orm = await query.order_by('material_code').offset((page - 1) * page_size).limit(page_size).all()
        
        materials = [SysMaterial.model_validate(m).model_dump() for m in materials_orm]
        
        return total, materials

    async def create_material(self, data: SysMaterialCreate) -> SysMaterial:
        return await SysMaterialModel.create(**data.model_dump())

    async def get_material_by_id(self, material_id: int) -> Optional[SysMaterial]:
        return await SysMaterialModel.filter(id=material_id, is_valid=True).first()

    async def update_material(self, material_id: int, data: SysMaterialUpdate) -> Optional[SysMaterial]:
        material = await self.get_material_by_id(material_id)
        if not material:
            return None
        
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(material, key, value)
        await material.save()
        return material

    async def delete_material(self, material_id: int) -> bool:
        material = await self.get_material_by_id(material_id)
        if not material:
            return False
        
        material.is_valid = False
        await material.save()
        return True

    async def get_orders(self, page: int, page_size: int, order_no: Optional[str] = None, project_no: Optional[str] = None) -> Tuple[int, List[ProductionOrderMain]]:
        query = ProductionOrderMainModel.filter()
        if order_no:
            query = query.filter(order_no__contains=order_no)
        if project_no:
            query = query.filter(project_no__contains=project_no)
        
        total = await query.count()
        orders_orm = await query.order_by('-create_time').offset((page - 1) * page_size).limit(page_size).all()
        
        orders = [ProductionOrderMain.model_validate(o).model_dump() for o in orders_orm]
        
        return total, orders

    async def create_order(self, data: ProductionOrderMainCreate) -> ProductionOrderMain:
        return await ProductionOrderMainModel.create(**data.model_dump())

    async def get_order_by_id(self, order_id: int) -> Optional[ProductionOrderMain]:
        return await ProductionOrderMainModel.filter(id=order_id).first()

    async def update_order(self, order_id: int, data: ProductionOrderMainUpdate) -> Optional[ProductionOrderMain]:
        order = await self.get_order_by_id(order_id)
        if not order:
            return None
        
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(order, key, value)
        await order.save()
        return order

    async def delete_order(self, order_id: int) -> bool:
        order = await self.get_order_by_id(order_id)
        if not order:
            return False
        
        await order.delete()
        return True

    async def create_exception(self, data: ProductionExceptionDetailCreate) -> ProductionExceptionDetail:
        return await ProductionExceptionDetailModel.create(**data.model_dump())

    async def get_exception_by_id(self, exception_id: int) -> Optional[ProductionExceptionDetail]:
        return await ProductionExceptionDetailModel.filter(id=exception_id).first()

    async def update_exception(self, exception_id: int, data: ProductionExceptionDetailUpdate) -> Optional[ProductionExceptionDetail]:
        exception = await self.get_exception_by_id(exception_id)
        if not exception:
            return None
        
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(exception, key, value)
        await exception.save()
        return exception

    async def delete_exception(self, exception_id: int) -> bool:
        exception = await self.get_exception_by_id(exception_id)
        if not exception:
            return False
        
        await exception.delete()
        return True

    async def get_section_types(self) -> List[SectionTypeSchema]:
        results = []
        for section_type in SECTION_COLUMNS.keys():
            count = await ProductionSectionDetailModel.filter(section_type=section_type).count()
            results.append({
                "section_type": section_type,
                "count": count,
                "columns": SECTION_COLUMNS.get(section_type, [])
            })
        return results

    async def get_section_details(
        self, section_type: str, page: int = 1, page_size: int = 10,
        keyword: Optional[str] = None
    ) -> Tuple[int, List[ProductionSectionDetail]]:
        query = ProductionSectionDetailModel.filter(section_type=section_type)
        
        if keyword:
            query = query.filter(data__icontains=keyword)
        
        total = await query.count()
        details_orm = await query.order_by('-create_time').offset((page - 1) * page_size).limit(page_size).all()
        
        details = []
        for detail in details_orm:
            item = {
                "detail_id": detail.detail_id,
                "section_type": detail.section_type,
                "order_no": detail.order_no,
                "data": detail.data,
                "create_time": detail.create_time,
                "update_time": detail.update_time,
            }
            details.append(item)
        
        return total, details

    async def import_from_excel(self, file_path: str) -> dict:
        if not os.path.exists(file_path):
            return {"success": False, "message": "文件不存在"}
        
        file_ext = os.path.splitext(file_path)[1].lower()
        engine = 'openpyxl' if file_ext == '.xlsx' else 'xlrd'
        
        try:
            excel_file = pd.ExcelFile(file_path, engine=engine)
            available_sheets = excel_file.sheet_names
            excel_file.close()
        except Exception as e:
            return {"success": False, "message": f"读取Excel文件失败: {str(e)}"}
        
        result = {
            "success": True,
            "message": "导入完成",
            "work_center_count": 0,
            "supplier_count": 0,
            "material_count": 0,
            "order_count": 0,
            "exception_count": 0,
            "section_detail_count": 0
        }
        
        await ProductionSectionDetailModel.all().delete()
        await ProductionExceptionDetailModel.all().delete()
        await ProductionOrderMainModel.all().delete()
        
        sheet_data = {}
        for sheet_name in EXCEPTION_TYPE_MAP.keys():
            if sheet_name not in available_sheets:
                continue
            sheet_data[sheet_name] = pd.read_excel(file_path, sheet_name=sheet_name, engine=engine)
            sheet_data[sheet_name] = sheet_data[sheet_name].dropna(how='all')
        
        work_center_list = []
        material_list = []
        supplier_list = []
        
        for sheet_name, df in sheet_data.items():
            if '工作中心名称' in df.columns:
                work_center_list.extend(df['工作中心名称'].dropna().unique().tolist())
            if '工作中心编码' in df.columns:
                work_center_list.extend(df['工作中心编码'].dropna().unique().tolist())
            if '物料编码' in df.columns and '物料名称' in df.columns:
                for _, row in df.dropna(subset=['物料编码', '物料名称']).iterrows():
                    code = str(row['物料编码']).strip()
                    name = str(row['物料名称']).strip()
                    if code and name:
                        material_list.append((code, name))
            if '供应商名称' in df.columns:
                for name in df['供应商名称'].dropna().unique():
                    name = str(name).strip()
                    if name:
                        supplier_list.append(name)
            elif '供应商' in df.columns:
                for name in df['供应商'].dropna().unique():
                    name = str(name).strip()
                    if name:
                        supplier_list.append(name)
        
        work_center_list = list(set([str(w).strip() for w in work_center_list if str(w).strip() != '']))
        existing_wc_codes = set(wc.work_center_code for wc in await SysWorkCenterModel.filter().all())
        new_wc_list = [wc for wc in work_center_list if wc not in existing_wc_codes]
        wc_objects = [SysWorkCenterModel(work_center_code=wc_name, work_center_name=wc_name) for wc_name in new_wc_list]
        if wc_objects:
            await SysWorkCenterModel.bulk_create(wc_objects, batch_size=500)
            result["work_center_count"] = len(wc_objects)
        
        material_df = pd.DataFrame(material_list, columns=['code', 'name']).drop_duplicates(subset=['code'])
        existing_mat_codes = set(m.material_code for m in await SysMaterialModel.filter().all())
        mat_objects = [SysMaterialModel(material_code=row['code'], material_name=row['name']) 
                      for _, row in material_df.iterrows() if row['code'] not in existing_mat_codes]
        if mat_objects:
            await SysMaterialModel.bulk_create(mat_objects, batch_size=500)
            result["material_count"] = len(mat_objects)
        
        supplier_list = list(set(supplier_list))
        existing_sup_names = set(s.supplier_name for s in await SysSupplierModel.filter().all())
        new_sup_list = [s for s in supplier_list if s not in existing_sup_names]
        sup_objects = [SysSupplierModel(supplier_code=sup_name, supplier_name=sup_name) for sup_name in new_sup_list]
        if sup_objects:
            await SysSupplierModel.bulk_create(sup_objects, batch_size=500)
            result["supplier_count"] = len(sup_objects)
        
        work_centers = await SysWorkCenterModel.filter(is_valid=True).all()
        work_center_map = {wc.work_center_name: wc.work_center_id for wc in work_centers}
        materials = await SysMaterialModel.filter(is_valid=True).all()
        material_map = {m.material_code: m.material_id for m in materials}
        suppliers = await SysSupplierModel.filter(is_valid=True).all()
        supplier_map = {s.supplier_name: s.supplier_id for s in suppliers}
        
        order_objects = []
        order_no_set = set()
        for sheet_name, df in sheet_data.items():
            order_col = '订单号' if '订单号' in df.columns else '单据编号'
            project_col = '项目号' if '项目号' in df.columns else ('项目编号' if '项目编号' in df.columns else None)
            
            if order_col not in df.columns:
                continue
            
            for _, row in df.iterrows():
                order_no = str(row[order_col]).strip()
                if not order_no or order_no in order_no_set:
                    continue
                order_no_set.add(order_no)
                
                project_no = str(row.get(project_col, '')).strip() if project_col else ''
                project_no = project_no if project_no else None
                project_name = str(row.get('项目名称', '')).strip()
                product_code = str(row.get('产品编码', '')).strip()
                product_name = str(row.get('产品名称', '')).strip()
                car_no = str(row.get('车号', '')).strip()
                order_qty = int(row.get('订单数量')) if pd.notna(row.get('订单数量')) else None
                wc_name = str(row.get('工作中心名称', '')).strip()
                order_status = str(row.get('单据状态', '')).strip()
                actual_start_date = None
                if pd.notna(row.get('实际开工日期')):
                    try:
                        actual_start_date = pd.to_datetime(row.get('实际开工日期')).date()
                    except:
                        pass
                
                order_objects.append(ProductionOrderMainModel(
                    order_no=order_no,
                    project_no=project_no,
                    project_name=project_name if project_name else None,
                    product_code=product_code if product_code else None,
                    product_name=product_name if product_name else None,
                    car_no=car_no if car_no else None,
                    order_qty=order_qty,
                    work_center_name=wc_name if wc_name else None,
                    order_status=order_status if order_status else None,
                    actual_start_date=actual_start_date
                ))
        
        if order_objects:
            await ProductionOrderMainModel.bulk_create(order_objects, batch_size=500)
            result["order_count"] = len(order_objects)
        
        orders = await ProductionOrderMainModel.filter().all()
        order_map = {o.order_no: o.order_id for o in orders}
        
        exception_objects = []
        for sheet_name, exception_type in EXCEPTION_TYPE_MAP.items():
            if sheet_name not in sheet_data:
                continue
            df = sheet_data[sheet_name]
            order_col = '订单号' if '订单号' in df.columns else '单据编号'
            project_col = '项目号' if '项目号' in df.columns else ('项目编号' if '项目编号' in df.columns else None)
            
            for _, row in df.iterrows():
                order_no = str(row.get(order_col, '')).strip()
                if not order_no:
                    continue
                
                project_no = str(row.get(project_col, '')).strip() if project_col else ''
                project_no = project_no if project_no else None
                order_id = order_map.get(order_no)
                wc_name = str(row.get('工作中心名称', '')).strip()
                work_center_id = work_center_map.get(wc_name)
                material_code = str(row.get('物料编码', '')).strip()
                material_id = material_map.get(material_code)
                supplier_name = str(row.get('供应商名称', '')).strip()
                supplier_id = supplier_map.get(supplier_name)
                
                project_name = str(row.get('项目名称', '')).strip()
                material_name = str(row.get('物料名称', '')).strip()
                exception_desc = str(row.get('异常描述', '')).strip()
                exception_qty = int(row.get('异常数量')) if pd.notna(row.get('异常数量')) else None
                exception_days = int(row.get('异常天数')) if pd.notna(row.get('异常天数')) else None
                confirm_date = None
                if pd.notna(row.get('确认日期')):
                    try:
                        confirm_date = pd.to_datetime(row.get('确认日期')).date()
                    except:
                        pass
                handle_status = str(row.get('处理状态', '未处理')).strip()
                handle_result = str(row.get('处理结果', '')).strip()
                exception_level = str(row.get('异常等级', '一般')).strip()
                
                exception_objects.append(ProductionExceptionDetailModel(
                    exception_type=exception_type,
                    exception_level=exception_level,
                    order_id=order_id,
                    order_no=order_no,
                    project_no=project_no,
                    project_name=project_name if project_name else None,
                    material_id=material_id,
                    material_code=material_code if material_code else None,
                    material_name=material_name if material_name else None,
                    work_center_id=work_center_id,
                    work_center_name=wc_name if wc_name else None,
                    supplier_id=supplier_id,
                    supplier_name=supplier_name if supplier_name else None,
                    exception_desc=exception_desc if exception_desc else None,
                    exception_qty=exception_qty,
                    exception_days=exception_days,
                    confirm_date=confirm_date,
                    handle_status=handle_status,
                    handle_result=handle_result if handle_result else None,
                    source_sheet=sheet_name
                ))
        
        if exception_objects:
            await ProductionExceptionDetailModel.bulk_create(exception_objects, batch_size=500)
            result["exception_count"] = len(exception_objects)
        
        section_objects = []
        for sheet_name, exception_type in EXCEPTION_TYPE_MAP.items():
            if sheet_name not in sheet_data:
                continue
            df = sheet_data[sheet_name]
            
            for _, row in df.iterrows():
                if '单据编号' in df.columns:
                    order_no = str(row.get('单据编号', '')).strip()
                elif '生产订单号' in df.columns:
                    order_no = str(row.get('生产订单号', '')).strip()
                else:
                    order_no = str(row.get('订单号', '')).strip()
                
                raw_data = {}
                for col in df.columns:
                    col_name = str(col)
                    if col_name.startswith('Unnamed'):
                        continue
                    val = row[col]
                    if pd.notna(val):
                        if isinstance(val, datetime):
                            raw_data[col_name] = val.strftime('%Y-%m-%d %H:%M:%S')
                        elif hasattr(val, 'item'):
                            raw_data[col_name] = val.item()
                        else:
                            raw_data[col_name] = str(val)
                
                section_objects.append(ProductionSectionDetailModel(
                    section_type=exception_type,
                    order_no=order_no if order_no and order_no != 'nan' else None,
                    data=raw_data
                ))
        
        if section_objects:
            await ProductionSectionDetailModel.bulk_create(section_objects, batch_size=500)
            result["section_detail_count"] = len(section_objects)
        
        return result


production_controller = ProductionController()