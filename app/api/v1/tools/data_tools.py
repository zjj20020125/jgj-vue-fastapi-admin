"""
数据导入分析工具 API
支持从 Excel/CSV/TXT 文件预览数据结构，并提取指定列/行的数值用于统计分析
"""
import csv
import io
import logging
import os
from typing import Optional

from fastapi import APIRouter, UploadFile, File, Form, HTTPException

from app.schemas.base import Success

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/data", tags=["数据导入工具"])

# 预览时最多返回的行数
PREVIEW_ROW_LIMIT = 10
# 预览时最多返回的列数
PREVIEW_COL_LIMIT = 50


def _detect_file_type(filename: str) -> str:
    """根据文件扩展名判断文件类型"""
    ext = os.path.splitext(filename or "")[1].lower()
    if ext == ".xlsx":
        return "xlsx"
    if ext == ".xls":
        return "xls"
    if ext == ".csv":
        return "csv"
    if ext == ".txt":
        return "txt"
    return ""


def _detect_encoding(content: bytes) -> str:
    """尝试检测文本编码"""
    # 先尝试常见编码
    for enc in ("utf-8-sig", "utf-8", "gbk", "gb2312", "latin-1"):
        try:
            content.decode(enc)
            return enc
        except (UnicodeDecodeError, LookupError):
            continue
    # 兜底使用 chardet
    try:
        import chardet
        result = chardet.detect(content)
        if result and result.get("encoding"):
            return result["encoding"]
    except Exception:
        pass
    return "utf-8"


def _cell_to_str(value) -> str:
    """将单元格值转为字符串"""
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def _parse_xlsx(content: bytes):
    """解析 xlsx 文件，返回 sheet 列表"""
    from openpyxl import load_workbook

    wb = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
    sheets = []
    for ws in wb.worksheets:
        rows_iter = ws.iter_rows(values_only=True)
        headers = []
        data_rows = []
        row_count = 0
        for i, row in enumerate(rows_iter):
            row_count += 1
            if i == 0:
                headers = [_cell_to_str(c) for c in row[:PREVIEW_COL_LIMIT]]
            if i < PREVIEW_ROW_LIMIT:
                data_rows.append([_cell_to_str(c) for c in row[:PREVIEW_COL_LIMIT]])
            # 如果超过预览限制，继续计数但不存储
        # 如果没有数据行，headers 可能为空，用列字母代替
        if not headers:
            headers = [f"列{i+1}" for i in range(ws.max_column or 0)]
        column_count = ws.max_column or len(headers)
        sheets.append({
            "name": ws.title,
            "rowCount": row_count,
            "columnCount": min(column_count, PREVIEW_COL_LIMIT),
            "headers": headers[:PREVIEW_COL_LIMIT],
            "previewRows": data_rows,
        })
    wb.close()
    return sheets


def _parse_xls(content: bytes):
    """解析 xls 文件，返回 sheet 列表"""
    import xlrd

    wb = xlrd.open_workbook(file_contents=content)
    sheets = []
    for sheet in wb.sheets():
        headers = []
        data_rows = []
        row_count = sheet.nrows
        col_count = min(sheet.ncols, PREVIEW_COL_LIMIT)
        for i in range(min(row_count, PREVIEW_ROW_LIMIT)):
            row = [_cell_to_str(sheet.cell_value(i, j)) for j in range(col_count)]
            if i == 0:
                headers = row
            data_rows.append(row)
        if not headers and col_count > 0:
            headers = [f"列{j+1}" for j in range(col_count)]
        sheets.append({
            "name": sheet.name,
            "rowCount": row_count,
            "columnCount": col_count,
            "headers": headers[:col_count],
            "previewRows": data_rows,
        })
    return sheets


def _parse_csv(content: bytes, delimiter: str = ","):
    """解析 CSV 文件，返回单个 sheet"""
    encoding = _detect_encoding(content)
    text = content.decode(encoding, errors="replace")
    reader = csv.reader(io.StringIO(text), delimiter=delimiter)
    headers = []
    data_rows = []
    row_count = 0
    for i, row in enumerate(reader):
        row_count += 1
        trimmed = row[:PREVIEW_COL_LIMIT]
        if i == 0:
            headers = [_cell_to_str(c) for c in trimmed]
        if i < PREVIEW_ROW_LIMIT:
            data_rows.append([_cell_to_str(c) for c in trimmed])
    column_count = max(len(headers), max((len(r) for r in data_rows), default=0))
    if not headers and column_count > 0:
        headers = [f"列{i+1}" for i in range(column_count)]
    return [{
        "name": "CSV",
        "rowCount": row_count,
        "columnCount": column_count,
        "headers": headers,
        "previewRows": data_rows,
    }]


def _parse_txt(content: bytes):
    """解析 TXT 文件，将每行作为一个数据行，按空白/逗号分列"""
    encoding = _detect_encoding(content)
    text = content.decode(encoding, errors="replace")
    lines = [line for line in text.splitlines() if line.strip()]
    headers = []
    data_rows = []
    for i, line in enumerate(lines[:PREVIEW_ROW_LIMIT]):
        # 按逗号或空白分隔
        parts = [p.strip() for p in line.replace(",", " ").split() if p.strip()]
        if i == 0:
            headers = [f"列{j+1}" for j in range(len(parts))]
        data_rows.append(parts[:PREVIEW_COL_LIMIT])
    column_count = max((len(r) for r in data_rows), default=0) if data_rows else 0
    if not headers and column_count > 0:
        headers = [f"列{i+1}" for i in range(column_count)]
    return [{
        "name": "TXT",
        "rowCount": len(lines),
        "columnCount": column_count,
        "headers": headers,
        "previewRows": data_rows,
    }]


def _parse_file(content: bytes, file_type: str, delimiter: str = ","):
    """根据文件类型解析文件，返回 sheet 列表"""
    if file_type == "xlsx":
        return _parse_xlsx(content)
    if file_type == "xls":
        return _parse_xls(content)
    if file_type == "csv":
        return _parse_csv(content, delimiter)
    if file_type == "txt":
        return _parse_txt(content)
    raise HTTPException(status_code=400, detail=f"不支持的文件类型: {file_type}")


@router.post("/preview", summary="预览数据文件结构")
async def preview_data_file(
    file: UploadFile = File(..., description="数据文件 (xlsx/xls/csv/txt)")
):
    """
    上传数据文件并返回其结构预览

    - Excel 文件返回所有工作表信息
    - CSV/TXT 文件返回单个数据表信息
    - 每个工作表包含：名称、行列数、表头、前 10 行预览数据
    """
    try:
        file_type = _detect_file_type(file.filename)
        if not file_type:
            raise HTTPException(
                status_code=400,
                detail="不支持的文件格式，请上传 .xlsx/.xls/.csv/.txt 文件"
            )

        content = await file.read()
        if not content:
            raise HTTPException(status_code=400, detail="文件内容为空")

        logger.info(f"预览数据文件: {file.filename}, 类型: {file_type}, 大小: {len(content)} bytes")

        sheets = _parse_file(content, file_type)
        data = {
            "fileName": file.filename,
            "fileType": file_type,
            "sheets": sheets,
        }
        return Success(data=data)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"预览数据文件失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"预览失败: {str(e)}")


def _try_parse_float(value) -> Optional[float]:
    """尝试将值转为 float，失败返回 None"""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip()
    if s == "":
        return None
    try:
        # 处理百分数、千分位等
        s = s.replace("%", "").replace(",", "").replace("，", "")
        return float(s)
    except (ValueError, TypeError):
        return None


@router.post("/extract", summary="提取指定列/行的数值数据")
async def extract_data(
    file: UploadFile = File(..., description="数据文件 (xlsx/xls/csv/txt)"),
    sheet_name: Optional[str] = Form(None, description="工作表名称（Excel 多工作表时使用）"),
    index: int = Form(0, description="列索引或行索引（从 0 开始）", ge=0),
    orientation: str = Form("column", description="提取方向: column=按列, row=按行"),
    has_header: bool = Form(True, description="首行是否为表头（按列提取时跳过表头）"),
    skip_non_numeric: bool = Form(True, description="是否跳过非数值单元格"),
    delimiter: str = Form(",", description="CSV 分隔符")
):
    """
    从数据文件中提取指定列或行的数值，用于统计分析

    - 按列提取：提取某列所有数值（可跳过表头）
    - 按行提取：提取某行所有数值
    - 自动过滤非数值单元格（可配置）
    """
    try:
        file_type = _detect_file_type(file.filename)
        if not file_type:
            raise HTTPException(
                status_code=400,
                detail="不支持的文件格式，请上传 .xlsx/.xls/.csv/.txt 文件"
            )

        content = await file.read()
        if not content:
            raise HTTPException(status_code=400, detail="文件内容为空")

        logger.info(
            f"提取数据: {file.filename}, sheet={sheet_name}, index={index}, "
            f"orientation={orientation}, has_header={has_header}"
        )

        sheets = _parse_file(content, file_type, delimiter)

        # 选择工作表
        target_sheet = None
        if sheet_name:
            for s in sheets:
                if s["name"] == sheet_name:
                    target_sheet = s
                    break
            if not target_sheet:
                raise HTTPException(
                    status_code=400,
                    detail=f"未找到工作表: {sheet_name}，可用: {[s['name'] for s in sheets]}"
                )
        else:
            target_sheet = sheets[0]

        # 重新解析获取原始值（预览时已转为字符串，这里需要原始数值）
        raw_rows = _get_raw_rows(content, file_type, target_sheet["name"], delimiter)

        numbers = []
        skipped = 0

        if orientation == "row":
            # 按行提取
            if index >= len(raw_rows):
                raise HTTPException(
                    status_code=400,
                    detail=f"行索引 {index} 超出范围，共 {len(raw_rows)} 行"
                )
            for cell in raw_rows[index]:
                num = _try_parse_float(cell)
                if num is not None:
                    numbers.append(num)
                elif skip_non_numeric:
                    skipped += 1
        else:
            # 按列提取
            start_row = 1 if has_header else 0
            if index >= target_sheet["columnCount"]:
                raise HTTPException(
                    status_code=400,
                    detail=f"列索引 {index} 超出范围，共 {target_sheet['columnCount']} 列"
                )
            for row in raw_rows[start_row:]:
                if index < len(row):
                    num = _try_parse_float(row[index])
                    if num is not None:
                        numbers.append(num)
                    elif skip_non_numeric:
                        skipped += 1

        logger.info(f"提取完成: {len(numbers)} 个数值, 跳过 {skipped} 个非数值")

        return Success(data={
            "numbers": numbers,
            "count": len(numbers),
            "skipped": skipped,
        })

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"提取数据失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"提取失败: {str(e)}")


def _get_raw_rows(content: bytes, file_type: str, sheet_name: str, delimiter: str = ","):
    """获取原始行数据（保留原始类型，用于数值提取）"""
    if file_type == "xlsx":
        from openpyxl import load_workbook
        wb = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
        ws = wb[sheet_name]
        rows = [[cell for cell in row] for row in ws.iter_rows(values_only=True)]
        wb.close()
        return rows

    if file_type == "xls":
        import xlrd
        wb = xlrd.open_workbook(file_contents=content)
        sheet = wb.sheet_by_name(sheet_name)
        return [[sheet.cell_value(i, j) for j in range(sheet.ncols)] for i in range(sheet.nrows)]

    if file_type == "csv":
        encoding = _detect_encoding(content)
        text = content.decode(encoding, errors="replace")
        reader = csv.reader(io.StringIO(text), delimiter=delimiter)
        return [list(row) for row in reader]

    if file_type == "txt":
        encoding = _detect_encoding(content)
        text = content.decode(encoding, errors="replace")
        lines = [line for line in text.splitlines() if line.strip()]
        return [[p.strip() for p in line.replace(",", " ").split() if p.strip()] for line in lines]

    return []
