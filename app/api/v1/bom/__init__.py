"""
BOM 相关 API 路由
"""
import io
import json
import zipfile
from urllib.parse import quote

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import StreamingResponse

from app.core.dependency import DependAuth
from app.log import logger
from app.models.bom import BomFlowRule, MaterialGroupDict, MaterialMaster
from app.schemas.base import Success
from app.services.bom_convert import (
    build_material_quota,
    build_self_made_apply,
    convert_bom,
    parse_flow_sheet,
)

router = APIRouter(prefix="/bom", tags=["BOM管理"])


@router.get("/flow-rules", summary="获取设计BOM工艺流程对照表", dependencies=[DependAuth])
async def get_flow_rules():
    """获取 bom_flow_rule 表中的物料分类→设计BOM工艺流程对照数据"""
    rules = await BomFlowRule.all().order_by("id")
    data = [
        {"id": r.id, "cat1": r.cat1, "cat2": r.cat2, "cat3": r.cat3, "flow": r.flow}
        for r in rules
    ]
    return Success(data=data)


@router.get("/material-groups", summary="获取物料组编码字典（自制件/虚拟件系列）", dependencies=[DependAuth])
async def get_material_groups(material_type: str = "自制件"):
    """获取 material_group_dict 表中的物料组系列编码，用于自制件申请表下拉选择"""
    rows = await MaterialGroupDict.filter(material_type=material_type).order_by("group_code")
    data = [
        {"id": r.id, "material_type": r.material_type,
         "group_name": r.group_name, "group_code": r.group_code}
        for r in rows
    ]
    return Success(data=data)


@router.post("/convert", summary="设计BOM转换（EAS模板+原材料定额表+自制件申请表）", dependencies=[DependAuth])
async def convert(
    batch_code: str = Form("DKH", description="设计批次：DKH/CG/JC"),
    outputs: str = Form("design,quota,selfmade", description="要输出的表格，逗号分隔：design/quota/selfmade"),
    quota_type: str = Form("台", description="定额类型：台/列/柜/个/批"),
    group_code: int = Form(0, description="物料组编码（自制件申请表，取自material_group_dict）"),
    technician_name: str = Form("", description="技术员姓名（自制件申请表备注）"),
    req_file: UploadFile = File(..., description="需求文件（需求.xls，包含流程表）"),
):
    """
    上传需求文件，按数据库物料分类对照表执行转换。
    根据前端勾选的 outputs 参数，仅生成选定的表格（均由代码按标准模板生成，无需上传模板）：
    - design：设计BOM转换结果.xlsx
    - quota：原材料定额表.xlsx
    - selfmade：自制件申请表.xlsx
    返回包含选定 xlsx 的 zip 压缩包，警告信息通过 X-Bom-Warnings 响应头返回。
    """
    try:
        req_bytes = await req_file.read()
        if not req_bytes:
            raise HTTPException(status_code=400, detail="上传文件内容为空")

        # 解析选定的输出表格
        selected = set()
        for k in outputs.replace("，", ",").split(","):
            k = k.strip().lower()
            if k in ("design", "quota", "selfmade"):
                selected.add(k)
        if not selected:
            raise HTTPException(status_code=400, detail="请至少选择一种输出表格")

        # 从数据库加载物料分类对照表
        rules = await BomFlowRule.all().order_by("id")
        flow_rules = [
            {"cat1": r.cat1, "cat2": r.cat2, "cat3": r.cat3, "flow": r.flow}
            for r in rules
        ]

        warnings: list = []
        flow_rows = parse_flow_sheet(req_bytes)
        bom_bytes = quota_bytes = self_made_bytes = None

        # 1. 设计BOM转换（代码生成标准模板）
        if "design" in selected:
            bom_bytes, w = convert_bom(flow_rows, batch_code, flow_rules)
            warnings.extend(w)

        # 2. 原材料定额表：用流程表「材料代号及材料规格」批量匹配 material_master.图纸材料名称
        if "quota" in selected:
            drawing_names = list({
                r["材料代号及材料规格"]
                for r in flow_rows
                if r["材料代号及材料规格"]
            })
            material_map = {}
            if drawing_names:
                mats = await MaterialMaster.filter(
                    drawing_material_name__in=drawing_names
                ).order_by("material_code")
                for m in mats:
                    material_map.setdefault(m.drawing_material_name, []).append({
                        "material_code": m.material_code,
                        "material_name": m.material_name,
                        "spec_model": m.spec_model,
                        "material_grade": m.material_grade,
                        "base_unit": m.base_unit,
                        "material_basic_category": m.material_basic_category,
                        "approval_doc": m.approval_doc,
                    })

            quota_bytes, quota_warnings = build_material_quota(
                req_bytes, material_map, quota_type
            )
            warnings.extend(quota_warnings)

        # 3. 自制件申请表：仅自制相关行，使用所选物料组编码
        if "selfmade" in selected:
            self_made_bytes = build_self_made_apply(
                flow_rows, group_code, technician_name
            )

        # 4. 打包 zip（仅打包选定的表格）
        zip_buf = io.BytesIO()
        with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
            if bom_bytes is not None:
                zf.writestr("设计BOM转换结果.xlsx", bom_bytes)
            if quota_bytes is not None:
                zf.writestr("原材料定额表.xlsx", quota_bytes)
            if self_made_bytes is not None:
                zf.writestr("自制件申请表.xlsx", self_made_bytes)
        zip_bytes = zip_buf.getvalue()

        logger.info(
            f"设计BOM转换成功: 批次={batch_code}, 输出={sorted(selected)}, "
            f"定额类型={quota_type}, 物料组={group_code}, 技术员={technician_name}, "
            f"zip={len(zip_bytes)} bytes, 警告={len(warnings)}条"
        )

        headers = {
            "Content-Disposition": f"attachment; filename*=UTF-8''{quote('BOM转换输出结果.zip')}",
            # HTTP 头仅支持 latin-1，中文警告需 URL 编码，前端 decodeURIComponent 后解析
            "X-Bom-Warnings": quote(json.dumps(warnings, ensure_ascii=False)),
        }
        return StreamingResponse(
            io.BytesIO(zip_bytes),
            media_type="application/zip",
            headers=headers,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"设计BOM转换失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"转换失败：{str(e)}")
