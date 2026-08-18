from fastapi import APIRouter
from typing import Dict, Any

from app.core.dependency import DependAuth
from app.models.project import Project
from app.models.project_main import ProjectMain
from app.models.projects import Projects
from app.models.project_tasks import ProjectTasks, ProjectTasksSplit
from app.models.quality_issue import QualityIssue
from app.models.equipment import OfficeEquipment, EquipmentRepair, EquipmentApply
from app.models.fixed_asset import FixedAsset
from app.models.honor import HonorInfo
from app.models.production import ProductionOrderMain, ProductionExceptionDetail, WarehouseInventory
from app.models.quotation import QuotationProduct
from app.models.admin import User, Menu, Dept
from app.models.lcoa import Lcoa
from app.models.jgjncr_copy import JgjNcrCopy
from app.models.production import SysWorkCenter, SysSupplier, SysMaterial

router = APIRouter()


@router.get("/overview", summary="工作台概览统计", dependencies=[DependAuth])
async def get_overview() -> Dict[str, Any]:
    try:
        try:
            project_count = await Projects.all().count()
        except Exception:
            project_count = 0
        try:
            project_main_count = await ProjectMain.all().count()
        except Exception:
            project_main_count = 0
        try:
            task_count = await ProjectTasks.all().count()
        except Exception:
            task_count = 0
        try:
            task_split_count = await ProjectTasksSplit.all().count()
        except Exception:
            task_split_count = 0

        try:
            ncr_count = await JgjNcrCopy.all().count()
        except Exception:
            ncr_count = 0

        try:
            quality_issue_count = await QualityIssue.all().count()
        except Exception:
            quality_issue_count = 0

        try:
            equipment_count = await OfficeEquipment.all().count()
        except Exception:
            equipment_count = 0

        try:
            repair_count = await EquipmentRepair.all().count()
        except Exception:
            repair_count = 0

        try:
            apply_count = await EquipmentApply.all().count()
        except Exception:
            apply_count = 0

        try:
            asset_count = await FixedAsset.all().count()
        except Exception:
            asset_count = 0

        try:
            honor_count = await HonorInfo.all().count()
        except Exception:
            honor_count = 0

        try:
            production_count = await ProductionOrderMain.all().count()
        except Exception:
            production_count = 0

        try:
            exception_count = await ProductionExceptionDetail.all().count()
        except Exception:
            exception_count = 0

        try:
            warehouse_count = await WarehouseInventory.all().count()
        except Exception:
            warehouse_count = 0

        try:
            quotation_count = await QuotationProduct.all().count()
        except Exception:
            quotation_count = 0

        try:
            user_count = await User.all().count()
        except Exception:
            user_count = 0
        try:
            dept_count = await Dept.all().count()
        except Exception:
            dept_count = 0
        try:
            menu_count = await Menu.all().count()
        except Exception:
            menu_count = 0

        try:
            lcoa_count = await Lcoa.all().count()
        except Exception:
            lcoa_count = 0

        try:
            material_count = await SysMaterial.all().count()
        except Exception:
            material_count = 0

        try:
            supplier_count = await SysSupplier.all().count()
        except Exception:
            supplier_count = 0

        try:
            workcenter_count = await SysWorkCenter.all().count()
        except Exception:
            workcenter_count = 0

        modules = [
            {
                "key": "system",
                "name": "系统管理",
                "icon": "carbon:gui-management",
                "color": "bg-blue-500",
                "path": "/system/user",
                "stats": [
                    {"label": "用户数", "value": user_count},
                    {"label": "部门数", "value": dept_count},
                    {"label": "菜单数", "value": menu_count},
                ],
                "desc": "用户、角色、菜单、部门、API、审计日志",
            },
            {
                "key": "project",
                "name": "新制项目",
                "icon": "material-symbols:construction",
                "color": "bg-emerald-500",
                "path": "/new-project-views/index",
                "stats": [
                    {"label": "项目数", "value": project_count + project_main_count},
                    {"label": "任务数", "value": task_count + task_split_count},
                    {"label": "异常数", "value": exception_count},
                ],
                "desc": "项目总览、项目列表、项目详情、异常任务",
            },
            {
                "key": "quality",
                "name": "质量管理",
                "icon": "carbon:quality-standards",
                "color": "bg-purple-500",
                "path": "/quality/ncr-overview",
                "stats": [
                    {"label": "NCR数", "value": ncr_count},
                    {"label": "质量问题", "value": quality_issue_count},
                ],
                "desc": "NCR总览、文件上传、质量问题、客户反馈",
            },
            {
                "key": "oa",
                "name": "OA管理",
                "icon": "carbon:ibm-watson-workspace",
                "color": "bg-cyan-500",
                "path": "/oa/dashboard",
                "stats": [
                    {"label": "看板", "value": 1},
                    {"label": "流程", "value": 1},
                    {"label": "HR", "value": 1},
                ],
                "desc": "数据看板、流程查询、人力资源",
            },
            {
                "key": "equipment",
                "name": "设备管理",
                "icon": "material-symbols:factory",
                "color": "bg-orange-500",
                "path": "/equipment-management",
                "stats": [
                    {"label": "办公设备", "value": equipment_count},
                    {"label": "维修单", "value": repair_count},
                    {"label": "申请单", "value": apply_count},
                ],
                "desc": "办公设备、生产设备（IOT物联平台）",
            },
            {
                "key": "production",
                "name": "生产动态",
                "icon": "material-symbols:monitor",
                "color": "bg-amber-500",
                "path": "/production/equipment-management",
                "stats": [
                    {"label": "生产订单", "value": production_count},
                    {"label": "异常", "value": exception_count},
                    {"label": "库存", "value": warehouse_count},
                ],
                "desc": "重点项目、仓库预警、AGV管理",
            },
            {
                "key": "basedata",
                "name": "基础数据",
                "icon": "carbon:data-base",
                "color": "bg-indigo-500",
                "path": "/basedata",
                "stats": [
                    {"label": "物料", "value": material_count},
                    {"label": "供应商", "value": supplier_count},
                    {"label": "工作中心", "value": workcenter_count},
                ],
                "desc": "物料定义、BOM管理、工艺路线、图纸文档",
            },
            {
                "key": "honor",
                "name": "荣誉管理",
                "icon": "material-symbols:workspace-premium",
                "color": "bg-rose-500",
                "path": "/honor",
                "stats": [
                    {"label": "荣誉数", "value": honor_count},
                ],
                "desc": "个人荣誉、集体荣誉、荣誉等级",
            },
            {
                "key": "marketing",
                "name": "营销管理",
                "icon": "material-symbols:volunteer-activism",
                "color": "bg-pink-500",
                "path": "/marketing/quotation",
                "stats": [
                    {"label": "报价单", "value": quotation_count},
                ],
                "desc": "产品报价、成本分析",
            },
            {
                "key": "tools",
                "name": "办公工具",
                "icon": "carbon:document",
                "color": "bg-violet-500",
                "path": "/oa/tools",
                "stats": [
                    {"label": "PDF工具", "value": 8},
                    {"label": "Word工具", "value": 3},
                    {"label": "Excel工具", "value": 3},
                    {"label": "通用工具", "value": 6},
                ],
                "desc": "PDF/Word/Excel处理、OCR识别、JSON格式化等20+工具",
            },
            {
                "key": "lcoa",
                "name": "LCOA管理",
                "icon": "carbon:chart-line",
                "color": "bg-teal-500",
                "path": "/lcoa",
                "stats": [
                    {"label": "LCOA", "value": lcoa_count},
                ],
                "desc": "LCOA数据管理",
            },
            {
                "key": "asset",
                "name": "资产管理",
                "icon": "carbon:asset-library",
                "color": "bg-sky-500",
                "path": "/fixed-asset",
                "stats": [
                    {"label": "资产数", "value": asset_count},
                ],
                "desc": "固定资产管理",
            },
        ]

        return {
            "code": 200,
            "msg": "ok",
            "data": {
                "overview": {
                    "total_projects": project_count + project_main_count,
                    "total_tasks": task_count + task_split_count,
                    "total_ncr": ncr_count,
                    "total_users": user_count,
                    "total_equipment": equipment_count + asset_count,
                    "total_tools": 20,
                },
                "modules": modules,
            },
        }
    except Exception as e:
        return {
            "code": 500,
            "msg": f"获取概览数据失败: {str(e)}",
            "data": {"overview": {}, "modules": []},
        }
