"""
设计BOM转换服务

将需求文件（流程表）按物料分类→设计BOM工艺流程对照表转换为 EAS 设计BOM导入模板。
逻辑与原前端实现保持一致：
- 流程表解析（需求.xls「流程表」Sheet，数据从第4行开始）
- 层级序号 → 父零件编码 / 装配序号 / 装配数量
- 物料分类1/2/3 → 工艺流程（对照表来自 bom_flow_rule 表）
- 结果写入设计BOM模板.xlsx 并保留模板其余内容
"""
import io
from typing import Dict, List, Optional

import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

# ---------- 需求文件「流程表」Sheet 列索引（0-based） ----------
FLOW_COLS = {
    "顺号": 0,
    "图号": 1,
    "名称": 2,
    "序号": 3,
    "台车数量": 4,
    "计量单位": 5,
    "物料分类1": 6,
    "物料分类2": 7,
    "物料分类3": 8,
    "长": 9,
    "宽": 10,
    "厚": 11,
    "单重": 12,
    "材料代号及材料规格": 13,
}
FLOW_DATA_START_ROW = 3  # 0-based，前3行为表头

# ---------- 设计BOM模板（代码生成标准模板） ----------
BOM_EN_HEADER_ROW = 3  # 1-based，英文字段名所在行
BOM_CN_HEADER_ROW = 4  # 1-based，中文表头所在行
BOM_DATA_START_ROW = 5  # 1-based，数据起始行

# 英文字段名（第3行）
EN_HEADERS = [
    "FDesignMode_number", "FBatch", "FPartNo", "FName", "FModel", "FParentNo", "FParentName",
    "FSeqNo", "FQuantity", "FMakeFlow", "FGtmeno", "FParentQty", "FPMUnit", "FUnit",
    "FStruffName", "FWeight", "FNote", "FChartno", "FStuffNo", "FProjectNo", "FProjectName",
    "FBeginCarNo", "FEndCarNo", "FProject_number", "FErpbatchno1_number", "FErpbatchno2_number",
    "FStuffCKRation",
]
# 中文表头（第4行）
CN_HEADERS = [
    "*设计模式_编码", "*设计批次", "*零件编码", "*零件名称", "规格型号", "*所属零件编码", "*所属零件名称",
    "*装配序号", "*装配数量", "*工艺流程", "工艺流程备注", "*所属零件数量", "*所属零件计量单位", "*计量单位",
    "材料名称", "单重", "设计附注", "工程图号", "材料编码", "PLM项目号", "PLM项目名称",
    "PLM开始跟踪号", "PLM结束跟踪号", "*项目(EAS)_编码", "EAS开始跟踪号_编码", "EAS结束跟踪号_编码",
    "材料参考定额",
]


def _to_text(v) -> str:
    """单元格值转字符串，处理 NaN / 浮点整数"""
    if v is None:
        return ''
    if isinstance(v, float) and pd.isna(v):
        return ''
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v).strip()


def _to_number(v):
    """转数字，无法转换返回 None"""
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return v
    text = str(v).strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def parse_level_no(seq_str) -> List[int]:
    """解析层级序号 '1-1-1' => [1, 1, 1]"""
    if not seq_str:
        return []
    return [int(x) for x in str(seq_str).split('-') if x.strip()]


def get_parent_level(arr: List[int]):
    """获取父层级 [1,1,1] => [1,1]"""
    if len(arr) <= 1:
        return None
    return arr[:-1]


def level_arr_to_string(arr):
    """层级数组转字符串 [1,1] => '1-1'"""
    if not arr:
        return None
    return '-'.join(str(x) for x in arr)


def get_assembly_seq(seq_str) -> str:
    """获取装配序号：取序号最后一位 1-1-1-2 => 2"""
    arr = parse_level_no(seq_str)
    if not arr:
        return ''
    return str(arr[-1])


def calc_bom_flow(c1, c2, c3, flow_rules: List[Dict]) -> str:
    """根据物料分类1/2/3匹配对照表计算工艺流程"""
    # 业务特殊规则1：顶层01柜体组装 分类1=组装件，分类2/3为空 → 钢构交出
    if c1 == '组装件' and not c2 and not c3:
        return '钢构交出'
    cat1 = c1 or ''
    # 分类2为空统一替换为“无”，和对照表对齐
    cat2 = c2 or '无'
    cat3 = c3 or ''
    # 业务特殊规则2：分类1=外购件，分类3为空，默认补分类3=委外（与对照表一致）
    if cat1 == '外购件' and not cat3:
        cat3 = '委外'
    for rule in flow_rules:
        if rule["cat1"] == cat1 and rule["cat2"] == cat2 and rule["cat3"] == cat3:
            return rule["flow"]
    return ''


def parse_flow_sheet(req_bytes: bytes) -> List[Dict]:
    """解析需求文件中的「流程表」Sheet"""
    df = pd.read_excel(io.BytesIO(req_bytes), sheet_name="流程表", header=None)
    rows = []
    for idx in range(FLOW_DATA_START_ROW, len(df)):
        row = df.iloc[idx]
        # 图号为空的行跳过
        if not _to_text(row[FLOW_COLS["图号"]]):
            continue
        rows.append({
            "顺号": _to_text(row[FLOW_COLS["顺号"]]),
            "图号": _to_text(row[FLOW_COLS["图号"]]),
            "名称": _to_text(row[FLOW_COLS["名称"]]),
            "序号": _to_text(row[FLOW_COLS["序号"]]),
            "台车数量": _to_number(row[FLOW_COLS["台车数量"]]),
            "计量单位": _to_text(row[FLOW_COLS["计量单位"]]),
            "物料分类1": _to_text(row[FLOW_COLS["物料分类1"]]),
            "物料分类2": _to_text(row[FLOW_COLS["物料分类2"]]),
            "物料分类3": _to_text(row[FLOW_COLS["物料分类3"]]),
            "长": _to_number(row[FLOW_COLS["长"]]),
            "宽": _to_number(row[FLOW_COLS["宽"]]),
            "厚": _to_number(row[FLOW_COLS["厚"]]),
            "单重": _to_number(row[FLOW_COLS["单重"]]),
            "材料代号及材料规格": _to_text(row[FLOW_COLS["材料代号及材料规格"]]),
        })
    return rows


def convert_bom(flow_rows: List[Dict], batch_code: str, flow_rules: List[Dict]):
    """
    执行设计BOM转换（代码生成标准模板，无需上传模板文件）

    :param flow_rows: 流程表解析结果
    :param batch_code: 设计批次
    :param flow_rules: 物料分类对照表
    :return: (输出xlsx字节, 警告列表)
    """
    warnings = []

    # 构建映射：序号 -> 图号；序号 -> 台车数量；图号 -> 名称
    seq_map: Dict[str, str] = {}
    seq_trolley_map: Dict[str, float] = {}
    name_map: Dict[str, str] = {}
    for row in flow_rows:
        s = row["序号"]
        if s:
            seq_map[s] = row["图号"]
            seq_trolley_map[s] = row["台车数量"] or 0
        name_map[row["图号"]] = row["名称"]

    # 生成标准模板（标题行 + 英文表头 + 中文表头）
    wb = Workbook()
    ws = wb.active
    ws.title = "设计BOM引入引出模板"
    ws.cell(row=1, column=1, value="EAS")
    ws.cell(row=1, column=2, value="8.5.0")
    ws.cell(row=1, column=3, value="设计BOM模板引入引出")
    ws.cell(row=2, column=1, value="DesignBOM")
    ws.cell(row=2, column=2, value="设计BOM模板引入引出")
    ws.merge_cells(start_row=1, start_column=3, end_row=2, end_column=len(CN_HEADERS))
    for idx, (en, cn) in enumerate(zip(EN_HEADERS, CN_HEADERS), start=1):
        ws.cell(row=BOM_EN_HEADER_ROW, column=idx, value=en)
        ws.cell(row=BOM_CN_HEADER_ROW, column=idx, value=cn)

    # 逐行转换并写入
    out_row = BOM_DATA_START_ROW
    for row in flow_rows:
        current_seq = row["序号"]
        level_arr = parse_level_no(current_seq)
        parent_arr = get_parent_level(level_arr)
        parent_seq_str = level_arr_to_string(parent_arr)

        # 父零件编码
        parent_part_no = seq_map.get(parent_seq_str, '') if parent_seq_str else ''
        # *所属零件名称 = 父零件图号在流程表中对应的名称
        parent_part_name = name_map.get(parent_part_no, '')

        # *装配序号：取序号最后一位
        asm_seq = get_assembly_seq(current_seq)

        # *装配数量 = 当前台车数量 / 父级台车数量；顶层直接取台车数量
        curr_trolley = row["台车数量"] or 0
        if not parent_seq_str:
            assembly_qty = curr_trolley
        else:
            parent_trolley = seq_trolley_map.get(parent_seq_str, 0)
            assembly_qty = curr_trolley / parent_trolley if parent_trolley else 0

        # *工艺流程
        bom_flow = calc_bom_flow(row["物料分类1"], row["物料分类2"],
                                 row["物料分类3"], flow_rules)
        if not bom_flow:
            warnings.append(f"图号【{row['图号']}】没有匹配到工艺流程规则")

        # 按中文表头逐列赋值
        line = {h: '' for h in CN_HEADERS}
        line['*设计模式_编码'] = 'M02'
        line['*设计批次'] = batch_code
        line['*零件编码'] = row["图号"]
        line['*零件名称'] = row["名称"]
        line['规格型号'] = row["材料代号及材料规格"]

        line['*所属零件编码'] = parent_part_no
        line['*所属零件名称'] = parent_part_name

        line['*装配序号'] = asm_seq
        line['*装配数量'] = assembly_qty

        line['*工艺流程'] = bom_flow
        line['工艺流程备注'] = ''

        line['*所属零件数量'] = 1
        line['*所属零件计量单位'] = 'PCS'
        line['*计量单位'] = row["计量单位"]

        line['材料名称'] = row["材料代号及材料规格"]
        line['单重'] = row["单重"]
        line['设计附注'] = ''
        line['工程图号'] = row["图号"]
        line['材料编码'] = ''

        # 固定DKH字段（与原有逻辑保持一致）
        line['PLM项目号'] = ''
        line['PLM项目名称'] = ''
        line['PLM开始跟踪号'] = 'DKH'
        line['PLM结束跟踪号'] = 'DKH'
        line['*项目(EAS)_编码'] = 'DKH'
        line['EAS开始跟踪号_编码'] = 'DKH'
        line['EAS结束跟踪号_编码'] = 'DKH'
        line['材料参考定额'] = ''

        for c_idx, h in enumerate(CN_HEADERS, start=1):
            ws.cell(row=out_row, column=c_idx, value=line[h])
        out_row += 1

    # 合理列宽
    for idx, name in enumerate(CN_HEADERS, start=1):
        ws.column_dimensions[ws.cell(row=BOM_CN_HEADER_ROW, column=idx).column_letter].width = max(14, len(name) * 2 + 2)

    out_buf = io.BytesIO()
    wb.save(out_buf)
    return out_buf.getvalue(), warnings


# ---------- 自制件申请表 ----------
SELF_MADE_HEADERS = [
    "编码", "简体中文_名称", "老物料编码", "物料分类标准编码", "物料组编码",
    "规格型号", "基本计量单位编码", "工程图号", "净重", "重量单位编码",
    "长度", "宽度", "高度", "长度单位编码", "状态", "客户编码",
    "备注", "生产周期", "质量等级",
]
# 物料分类标准编码固定值
SELF_MADE_BASE_GROUP_STANDARD = "BaseGroupStandard"


def build_self_made_apply(flow_rows: List[Dict], group_code: Optional[int],
                          technician_name: str = ""):
    """
    生成自制件申请表（仅输出自制相关行，排除外购件）

    :param flow_rows: 流程表解析结果
    :param group_code: 物料组编码（material_group_dict 中选中的系列编码）
    :param technician_name: 技术员姓名（用于备注拼接）
    :return: (xlsx字节, 警告列表)
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "自制件申请表"

    # 表头
    for idx, name in enumerate(SELF_MADE_HEADERS, start=1):
        ws.cell(row=1, column=idx, value=name)

    # 备注固定格式：技术员姓名 确认自制
    remark = f"{technician_name} 确认自制" if technician_name else "确认自制"

    out_row = 2
    for row in flow_rows:
        # 仅自制相关行：排除外购件
        if row["物料分类1"] == "外购件":
            continue
        values = {
            1: "",                                  # 编码（留空待人工填）
            2: row["名称"],                          # 简体中文_名称
            3: "",                                  # 老物料编码（留空）
            4: SELF_MADE_BASE_GROUP_STANDARD,        # 物料分类标准编码
            5: group_code,                           # 物料组编码
            6: row["材料代号及材料规格"],              # 规格型号
            7: "PCS",                                # 基本计量单位编码
            8: row["图号"],                           # 工程图号
            9: row["单重"],                           # 净重
            10: "KG",                                # 重量单位编码
            11: row["长"],                            # 长度
            12: row["宽"],                            # 宽度
            13: row["厚"],                            # 高度
            14: "mm",                                # 长度单位编码
            15: "核准",                               # 状态
            16: "",                                  # 客户编码（留空）
            17: remark,                              # 备注
            18: 15,                                  # 生产周期
            19: "C1",                                # 质量等级
        }
        for col_idx in range(1, 20):
            ws.cell(row=out_row, column=col_idx, value=values[col_idx])
        out_row += 1

    # 合理列宽
    for idx, name in enumerate(SELF_MADE_HEADERS, start=1):
        ws.column_dimensions[ws.cell(row=1, column=idx).column_letter].width = max(10, len(name) * 2 + 2)

    out_buf = io.BytesIO()
    wb.save(out_buf)
    return out_buf.getvalue()


# ---------- 原材料定额表 ----------
# 17 列表头（A-Q）
QUOTA_HEADERS = [
    "EAS编码", "物资编码", "物资名称", "规格型号", "材质", "计量单位", "定额数量",
    "定额类型", "所属产品车型用途", "米重", "项目名称", "物资类别", "版本号",
    "备注", "型材界面图号", "标准", "技术建议首批投放数量",
]
# 标红必填列（1-based）：A-H、L、P
QUOTA_RED_COLS = {1, 2, 3, 4, 5, 6, 7, 8, 12, 16}
# 灰底留空列（1-based）：I/J/K/M/N/O/Q
QUOTA_GRAY_COLS = {9, 10, 11, 13, 14, 15, 17}
# 定额类型下拉值（与原模板 hidesheet0 一致）
QUOTA_TYPES = ["台", "列", "柜", "个", "批"]
# 定额数量系数
QUOTA_QTY_FACTOR = 1.5

QUOTA_TITLE_ROW = 1   # 标题行
QUOTA_HEADER_ROW = 2  # 表头行
QUOTA_DATA_START_ROW = 3  # 数据起始行


def build_material_quota(req_bytes: bytes,
                         material_map: Dict[str, List[Dict]],
                         quota_type: str = "台"):
    """
    生成原材料定额表

    :param req_bytes: 需求文件字节（流程表）
    :param material_map: 图纸材料名称 -> material_master 记录列表（0/1/N 条）
    :param quota_type: 定额类型默认值（台/列/柜/个/批）
    :return: (xlsx字节, 警告列表)
    """
    flow_rows = parse_flow_sheet(req_bytes)
    warnings: List[str] = []

    wb = Workbook()
    ws = wb.active
    ws.title = "明细表1"

    red_font = Font(color="FFFF0000")
    gray_fill = PatternFill(fill_type="solid", fgColor="E5E5E5")

    # 第1行：标题（与原模板一致）
    ws.cell(row=QUOTA_TITLE_ROW, column=1, value="明细表1.xlsx")

    # 第2行：表头（标红 / 灰底）
    for idx, name in enumerate(QUOTA_HEADERS, start=1):
        cell = ws.cell(row=QUOTA_HEADER_ROW, column=idx, value=name)
        if idx in QUOTA_RED_COLS:
            cell.font = red_font
        elif idx in QUOTA_GRAY_COLS:
            cell.fill = gray_fill

    # hidesheet0：定额类型下拉数据源
    ws_hidden = wb.create_sheet("hidesheet0")
    for i, t in enumerate(QUOTA_TYPES, start=1):
        ws_hidden.cell(row=i, column=1, value=t)
    ws_hidden.sheet_state = "hidden"

    # H 列定额类型下拉
    dv = DataValidation(type="list", formula1="=hidesheet0!$A$1:$A$%d" % len(QUOTA_TYPES),
                        allow_blank=True)
    ws.add_data_validation(dv)

    # 逐行写入
    out_row = QUOTA_DATA_START_ROW
    for row in flow_rows:
        drawing_name = row["材料代号及材料规格"]
        records = material_map.get(drawing_name, [])

        # G 定额数量 = 单重 × 台车数量 × 1.5（不依赖物料主数据）
        weight = row["单重"]
        trolley_qty = row["台车数量"]
        quota_qty: Optional[float] = None
        if weight is not None and trolley_qty is not None:
            quota_qty = round(weight * trolley_qty * QUOTA_QTY_FACTOR, 4)

        # 默认整行留空
        values = {i: "" for i in range(1, 18)}
        values[7] = quota_qty if quota_qty is not None else ""
        values[8] = quota_type

        if not drawing_name:
            warnings.append(f"图号【{row['图号']}】材料代号及材料规格为空，未匹配物料主数据")
        elif len(records) == 0:
            warnings.append(
                f"图号【{row['图号']}】材料【{drawing_name}】未匹配到物料主数据，相关字段留空"
            )
        elif len(records) > 1:
            warnings.append(
                f"图号【{row['图号']}】材料【{drawing_name}】匹配到 {len(records)} 条物料主数据，"
                f"相关字段留空，请人工选择"
            )
        else:
            rec = records[0]
            values[1] = rec.get("material_code") or ""   # A EAS编码
            # B 物资编码：未在映射关系中，置空
            values[3] = rec.get("material_name") or ""   # C 物资名称
            values[4] = rec.get("spec_model") or ""      # D 规格型号
            values[5] = rec.get("material_grade") or ""  # E 材质
            values[6] = rec.get("base_unit") or ""       # F 计量单位
            values[12] = rec.get("material_basic_category") or ""  # L 物资类别
            values[16] = rec.get("approval_doc") or ""   # P 标准

        for col_idx in range(1, 18):
            ws.cell(row=out_row, column=col_idx, value=values[col_idx])
        dv.add(ws.cell(row=out_row, column=8))
        out_row += 1

    # 合理列宽
    for idx, name in enumerate(QUOTA_HEADERS, start=1):
        ws.column_dimensions[ws.cell(row=QUOTA_HEADER_ROW, column=idx).column_letter].width = max(12, len(name) * 2)

    out_buf = io.BytesIO()
    wb.save(out_buf)
    return out_buf.getvalue(), warnings
