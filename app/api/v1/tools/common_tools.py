"""
通用工具 API
提供二维码生成、哈希计算、JSON格式化、Word/Excel合并、OCR识别等通用工具
"""
import io
import json
import logging
import hashlib
import zipfile
from urllib.parse import quote
from fastapi import APIRouter, HTTPException, Query, UploadFile, File, Form
from fastapi.responses import StreamingResponse, Response, JSONResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/common", tags=["通用工具"])


@router.get("/qrcode", summary="生成二维码")
async def generate_qrcode(
    text: str = Query(..., description="二维码内容", max_length=2000),
    size: int = Query(200, description="二维码大小(像素)", ge=100, le=2000),
    error_correction: str = Query("M", description="容错级别 (L/M/Q/H)"),
    format: str = Query("png", description="输出格式 (png/svg)")
):
    """
    生成二维码图片

    - 支持 PNG 和 SVG 格式
    - 支持 L/M/Q/H 四级容错
    - 可自定义大小
    """
    try:
        import qrcode
        from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H

        level_map = {
            "L": ERROR_CORRECT_L,
            "M": ERROR_CORRECT_M,
            "Q": ERROR_CORRECT_Q,
            "H": ERROR_CORRECT_H,
        }
        level = level_map.get(error_correction.upper(), ERROR_CORRECT_M)

        qr = qrcode.QRCode(
            version=1,
            error_correction=level,
            box_size=10,
            border=4,
        )
        qr.add_data(text)
        qr.make(fit=True)

        fmt = format.lower()
        if fmt == "svg":
            import qrcode.image.svg
            img = qr.make_image(image_factory=qrcode.image.svg.SvgImage)
            stream = io.BytesIO()
            img.save(stream)
            stream.seek(0)
            content = stream.read()
            media_type = "image/svg+xml"
            ext = "svg"
        else:
            img = qr.make_image(fill_color="black", back_color="white")
            img = img.resize((size, size), img.LANCZOS)
            stream = io.BytesIO()
            img.save(stream, format="PNG")
            stream.seek(0)
            content = stream.read()
            media_type = "image/png"
            ext = "png"

        logger.info(f"二维码生成成功: {len(content)} bytes")

        return Response(
            content=content,
            media_type=media_type,
            headers={
                "Content-Disposition": f"inline; filename=qrcode.{ext}"
            }
        )
    except ImportError:
        raise HTTPException(status_code=501, detail="此功能需要安装 qrcode 库。请联系管理员配置。")
    except Exception as e:
        logger.error(f"二维码生成失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"生成失败: {str(e)}")


@router.post("/hash/md5", summary="MD5 哈希计算")
async def calc_md5(text: str = Query(..., description="要计算哈希的文本")):
    """计算字符串的 MD5 哈希值"""
    try:
        result = hashlib.md5(text.encode("utf-8")).hexdigest()
        return {"algorithm": "md5", "input": text, "hash": result, "length": len(result)}
    except Exception as e:
        logger.error(f"MD5 计算失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"计算失败: {str(e)}")


@router.post("/hash/sha1", summary="SHA1 哈希计算")
async def calc_sha1(text: str = Query(..., description="要计算哈希的文本")):
    """计算字符串的 SHA-1 哈希值"""
    try:
        result = hashlib.sha1(text.encode("utf-8")).hexdigest()
        return {"algorithm": "sha1", "input": text, "hash": result, "length": len(result)}
    except Exception as e:
        logger.error(f"SHA1 计算失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"计算失败: {str(e)}")


@router.post("/hash/sha256", summary="SHA256 哈希计算")
async def calc_sha256(text: str = Query(..., description="要计算哈希的文本")):
    """计算字符串的 SHA-256 哈希值"""
    try:
        result = hashlib.sha256(text.encode("utf-8")).hexdigest()
        return {"algorithm": "sha256", "input": text, "hash": result, "length": len(result)}
    except Exception as e:
        logger.error(f"SHA256 计算失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"计算失败: {str(e)}")


@router.post("/hash/sha512", summary="SHA512 哈希计算")
async def calc_sha512(text: str = Query(..., description="要计算哈希的文本")):
    """计算字符串的 SHA-512 哈希值"""
    try:
        result = hashlib.sha512(text.encode("utf-8")).hexdigest()
        return {"algorithm": "sha512", "input": text, "hash": result, "length": len(result)}
    except Exception as e:
        logger.error(f"SHA512 计算失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"计算失败: {str(e)}")


# ============================================================
# JSON 格式化工具
# ============================================================

@router.post("/json/format", summary="JSON 格式化/校验")
async def format_json(
    text: str = Form(..., description="要格式化的 JSON 文本"),
    indent: int = Form(2, description="缩进空格数", ge=0, le=8),
    sort_keys: bool = Form(False, description="是否按 key 排序"),
    action: str = Form("format", description="操作: format=格式化, minify=压缩, validate=仅校验")
):
    """
    JSON 格式化工具

    - format: 美化 JSON
    - minify: 压缩 JSON
    - validate: 仅校验是否合法
    """
    try:
        try:
            data = json.loads(text)
        except json.JSONDecodeError as e:
            return JSONResponse(
                status_code=200,
                content={
                    "code": 400,
                    "msg": f"JSON 解析失败：{str(e)}",
                    "data": {"valid": False, "error": str(e)}
                }
            )

        if action == "validate":
            return {"code": 200, "msg": "ok", "data": {"valid": True}}

        if action == "minify":
            result = json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=sort_keys)
        else:  # format
            result = json.dumps(data, ensure_ascii=False, indent=indent, sort_keys=sort_keys)

        return {
            "code": 200,
            "msg": "ok",
            "data": {
                "valid": True,
                "result": result,
                "length": len(result),
                "originalLength": len(text),
            }
        }
    except Exception as e:
        logger.error(f"JSON 格式化失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"处理失败: {str(e)}")


# ============================================================
# Word 文档合并
# ============================================================

@router.post("/word/merge", summary="Word 文档合并")
async def merge_word_docs(
    files: list[UploadFile] = File(..., description="Word 文件列表 (.docx)"),
):
    """
    合并多个 Word 文档为一个

    - 按上传顺序合并
    - 每个文档之间插入分页符
    - 依赖 python-docx 库
    """
    try:
        if len(files) < 2:
            raise HTTPException(status_code=400, detail="至少需要 2 个 Word 文件")

        for f in files:
            if not f.filename or not f.filename.lower().endswith(".docx"):
                raise HTTPException(status_code=400, detail=f"文件 {f.filename} 不是 .docx 格式")

        logger.info(f"开始合并 {len(files)} 个 Word 文件")

        from docx import Document
        from docx.enum.text import WD_BREAK

        merged_doc = Document()

        for idx, f in enumerate(files):
            content = await f.read()
            sub_doc = Document(io.BytesIO(content))

            # 第一个文档：复制其内容到结果文档
            # 后续文档：先插入分页符
            if idx > 0:
                # 添加分页符
                last_para = merged_doc.add_paragraph()
                last_para.add_run().add_break(WD_BREAK.PAGE)

            # 复制段落
            for para in sub_doc.paragraphs:
                new_para = merged_doc.add_paragraph()
                new_para.style = para.style
                for run in para.runs:
                    new_run = new_para.add_run(run.text)
                    new_run.bold = run.bold
                    new_run.italic = run.italic
                    new_run.underline = run.underline
                    if run.font.size:
                        new_run.font.size = run.font.size
                    if run.font.name:
                        new_run.font.name = run.font.name

            # 复制表格
            for table in sub_doc.tables:
                new_table = merged_doc.add_table(rows=0, cols=len(table.columns))
                new_table.style = table.style
                for row in table.rows:
                    new_row = new_table.add_row().cells
                    for i, cell in enumerate(row.cells):
                        new_row[i].text = cell.text

        output = io.BytesIO()
        merged_doc.save(output)
        merged_content = output.getvalue()

        logger.info(f"Word 合并成功: {len(merged_content)} bytes")

        return StreamingResponse(
            io.BytesIO(merged_content),
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{quote('merged.docx')}",
                "X-Merged-Count": str(len(files)),
            }
        )

    except HTTPException:
        raise
    except ImportError:
        raise HTTPException(
            status_code=501,
            detail="此功能需要安装 python-docx 库。请联系管理员配置。"
        )
    except Exception as e:
        logger.error(f"Word 合并失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"合并失败: {str(e)}")


# ============================================================
# Excel 文件合并
# ============================================================

@router.post("/excel/merge", summary="Excel 文件合并")
async def merge_excel_files(
    files: list[UploadFile] = File(..., description="Excel 文件列表 (.xlsx)"),
    mode: str = Form("sheets", description="合并模式: sheets=多工作表, rows=合并数据行"),
):
    """
    合并多个 Excel 文件

    - mode=sheets: 每个文件作为一个独立工作表（按文件名命名）
    - mode=rows: 所有文件的第一张表数据合并到同一工作表（首行作为表头）
    - 依赖 openpyxl 库
    """
    try:
        if len(files) < 2:
            raise HTTPException(status_code=400, detail="至少需要 2 个 Excel 文件")

        for f in files:
            if not f.filename or not f.filename.lower().endswith(".xlsx"):
                raise HTTPException(status_code=400, detail=f"文件 {f.filename} 不是 .xlsx 格式")

        logger.info(f"开始合并 {len(files)} 个 Excel 文件, 模式: {mode}")

        from openpyxl import Workbook, load_workbook

        wb_out = Workbook()
        wb_out.remove(wb_out.active)

        if mode == "sheets":
            for f in files:
                content = await f.read()
                wb_in = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
                for ws_in in wb_in.worksheets:
                    sheet_name = f"{f.filename[:20]}_{ws_in.title}"[:31]
                    ws_out = wb_out.create_sheet(title=sheet_name)
                    for row in ws_in.iter_rows(values_only=True):
                        ws_out.append([c if c is not None else "" for c in row])
                wb_in.close()
        elif mode == "rows":
            ws_out = wb_out.create_sheet(title="合并结果")
            headers_written = False
            for f in files:
                content = await f.read()
                wb_in = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
                ws_in = wb_in.worksheets[0]
                rows_iter = ws_in.iter_rows(values_only=True)
                if not headers_written:
                    # 写入第一个文件的表头
                    try:
                        headers = next(rows_iter)
                        ws_out.append([c if c is not None else "" for c in headers])
                        headers_written = True
                    except StopIteration:
                        pass
                else:
                    # 跳过表头
                    try:
                        next(rows_iter)
                    except StopIteration:
                        pass
                for row in rows_iter:
                    ws_out.append([c if c is not None else "" for c in row])
                wb_in.close()
        else:
            raise HTTPException(status_code=400, detail="mode 必须为 sheets 或 rows")

        output = io.BytesIO()
        wb_out.save(output)
        merged_content = output.getvalue()

        logger.info(f"Excel 合并成功: {len(merged_content)} bytes")

        return StreamingResponse(
            io.BytesIO(merged_content),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{quote('merged.xlsx')}",
                "X-Merged-Count": str(len(files)),
            }
        )

    except HTTPException:
        raise
    except ImportError:
        raise HTTPException(
            status_code=501,
            detail="此功能需要安装 openpyxl 库。请联系管理员配置。"
        )
    except Exception as e:
        logger.error(f"Excel 合并失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"合并失败: {str(e)}")


# ============================================================
# 图片 OCR 文字识别
# ============================================================

@router.post("/ocr", summary="图片 OCR 文字识别")
async def ocr_image(
    file: UploadFile = File(..., description="图片文件 (png/jpg/jpeg/bmp/tiff)"),
    lang: str = Form("chi_sim+eng", description="识别语言，默认简体中文+英文"),
):
    """
    识别图片中的文字内容

    - 支持中文、英文等多种语言
    - 返回纯文本结果
    - 依赖 pytesseract 和 Pillow 库（系统需安装 Tesseract OCR）
    """
    try:
        if not file.content_type or not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="请上传图片文件")

        content = await file.read()
        if not content:
            raise HTTPException(status_code=400, detail="文件内容为空")

        logger.info(f"开始 OCR 识别: {file.filename}, 大小: {len(content)} bytes, 语言: {lang}")

        import pytesseract
        from PIL import Image

        image = Image.open(io.BytesIO(content))
        text = pytesseract.image_to_string(image, lang=lang)

        logger.info(f"OCR 识别成功: 识别 {len(text)} 个字符")

        return {
            "code": 200,
            "msg": "ok",
            "data": {
                "text": text.strip(),
                "length": len(text.strip()),
                "language": lang,
                "filename": file.filename,
            }
        }

    except HTTPException:
        raise
    except ImportError:
        raise HTTPException(
            status_code=501,
            detail="此功能需要安装 pytesseract 和 Pillow 库，并配置 Tesseract OCR 引擎。请联系管理员配置。"
        )
    except Exception as e:
        logger.error(f"OCR 识别失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"OCR 识别失败: {str(e)}")
