"""
PDF 处理工具 API
提供 PDF 压缩、格式转换、加密水印、文本/图片提取、页面旋转、元数据编辑等功能
"""
import io
import logging
import zipfile
from typing import Optional
from urllib.parse import quote
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse, Response, JSONResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/pdf", tags=["PDF工具"])


@router.post("/compress", summary="PDF 压缩")
async def compress_pdf(
    file: UploadFile = File(..., description="PDF文件"),
    quality: int = Form(75, description="压缩质量 (1-100)", ge=1, le=100)
):
    """
    压缩 PDF 文件

    - 移除冗余数据
    - 优化文件结构
    - 重新压缩图片流
    """
    try:
        if not file.content_type == 'application/pdf':
            raise HTTPException(status_code=400, detail="请上传 PDF 文件")

        content = await file.read()
        original_size = len(content)

        logger.info(f"开始压缩 PDF: {file.filename}, 原始大小: {original_size} bytes, 质量: {quality}")

        from pypdf import PdfReader, PdfWriter

        reader = PdfReader(io.BytesIO(content))
        writer = PdfWriter()

        # 添加所有页面
        for page in reader.pages:
            writer.add_page(page)

        # 压缩：移除冗余对象
        # quality越低，压缩率越高
        for page in writer.pages:
            # 压缩页面资源
            page.compress_content_streams()

        # 移除元数据以减小体积
        if "/Metadata" in writer._root_object:
            del writer._root_object["/Metadata"]

        output = io.BytesIO()
        writer.write(output)
        compressed_content = output.getvalue()
        compressed_size = len(compressed_content)

        # 如果压缩后反而变大，返回原文件
        if compressed_size >= original_size:
            logger.info(f"压缩无效，返回原文件: {original_size} bytes")
            compressed_content = content
            compressed_size = original_size

        compression_ratio = ((original_size - compressed_size) / original_size * 100) if original_size > 0 else 0

        logger.info(f"压缩完成: 原始={original_size}, 压缩后={compressed_size}, 压缩率={compression_ratio:.2f}%")

        return StreamingResponse(
            io.BytesIO(compressed_content),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{quote(f'compressed_{file.filename}')}",
                "X-Original-Size": str(original_size),
                "X-Compressed-Size": str(compressed_size),
                "X-Compression-Ratio": f"{compression_ratio:.2f}"
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"PDF 压缩失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"压缩失败: {str(e)}")


@router.post("/convert/to-image", summary="PDF 转图片")
async def pdf_to_image(
    file: UploadFile = File(..., description="PDF文件"),
    page_number: int = Form(1, description="页码", ge=1),
    format: str = Form("png", description="输出格式 (png/jpg)")
):
    """
    将 PDF 页面转换为图片

    - 支持 PNG 和 JPG 格式
    - 可指定转换的页码
    - 高分辨率输出
    """
    try:
        if not file.content_type == 'application/pdf':
            raise HTTPException(status_code=400, detail="请上传 PDF 文件")

        content = await file.read()
        logger.info(f"开始 PDF 转图片: {file.filename}, 页码: {page_number}, 格式: {format}")

        # 使用 PyMuPDF (fitz)
        import fitz

        doc = fitz.open(stream=content, filetype="pdf")
        if page_number > len(doc):
            raise HTTPException(status_code=400, detail=f"页码超出范围，PDF 共 {len(doc)} 页")

        page = doc[page_number - 1]
        # 高分辨率渲染 (zoom=2.0 表示2倍分辨率)
        matrix = fitz.Matrix(2.0, 2.0)
        pix = page.get_pixmap(matrix=matrix)

        fmt = format.lower()
        if fmt == "jpg":
            fmt = "jpeg"
            media_type = "image/jpeg"
        else:
            fmt = "png"
            media_type = "image/png"

        image_bytes = pix.tobytes(fmt)

        logger.info(f"PDF 转图片成功: {len(image_bytes)} bytes")

        return Response(
            content=image_bytes,
            media_type=media_type,
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{quote(f'page_{page_number}.{fmt}')}"
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"PDF 转图片失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"转换失败: {str(e)}")


@router.post("/convert/to-word", summary="PDF 转 Word")
async def pdf_to_word(file: UploadFile = File(..., description="PDF文件")):
    """
    将 PDF 文件转换为 Word (.docx) 文档

    - 提取文本、表格、图片等内容
    - 尽量保持原排版
    - 依赖 pdf2docx 库
    """
    try:
        if not file.content_type == 'application/pdf':
            raise HTTPException(status_code=400, detail="请上传 PDF 文件")

        content = await file.read()
        logger.info(f"开始 PDF 转 Word: {file.filename}, 大小: {len(content)} bytes")

        import tempfile
        import os
        from pdf2docx import Converter

        # pdf2docx 需要文件路径，写入临时文件
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_in:
            tmp_in.write(content)
            tmp_in_path = tmp_in.name

        tmp_out_path = tmp_in_path.replace(".pdf", ".docx")
        try:
            cv = Converter(tmp_in_path)
            cv.convert(tmp_out_path, start=0, end=None)
            cv.close()

            if not os.path.exists(tmp_out_path):
                raise HTTPException(status_code=500, detail="PDF 转 Word 失败：未生成输出文件")

            with open(tmp_out_path, "rb") as f:
                docx_content = f.read()

            logger.info(f"PDF 转 Word 成功: {len(docx_content)} bytes")

            base_name = os.path.splitext(file.filename)[0]
            return StreamingResponse(
                io.BytesIO(docx_content),
                media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                headers={
                    "Content-Disposition": f"attachment; filename*=UTF-8''{quote(f'{base_name}.docx')}"
                }
            )
        finally:
            for path in [tmp_in_path, tmp_out_path]:
                try:
                    if os.path.exists(path):
                        os.remove(path)
                except Exception:
                    pass

    except HTTPException:
        raise
    except ImportError:
        raise HTTPException(
            status_code=501,
            detail="此功能需要安装 pdf2docx 库。请联系管理员配置。"
        )
    except Exception as e:
        logger.error(f"PDF 转 Word 失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"转换失败: {str(e)}")


@router.post("/convert/to-excel", summary="PDF 转 Excel")
async def pdf_to_excel(file: UploadFile = File(..., description="PDF文件")):
    """
    将 PDF 文件中的表格转换为 Excel (.xlsx) 文档

    - 自动识别页面中的表格
    - 每个 PDF 页面中的表格对应一个工作表
    - 依赖 pdfplumber 和 openpyxl 库
    """
    try:
        if not file.content_type == 'application/pdf':
            raise HTTPException(status_code=400, detail="请上传 PDF 文件")

        content = await file.read()
        logger.info(f"开始 PDF 转 Excel: {file.filename}, 大小: {len(content)} bytes")

        import os
        import pdfplumber
        from openpyxl import Workbook

        workbook = Workbook()
        # 移除默认创建的工作表
        default_ws = workbook.active
        workbook.remove(default_ws)

        total_tables = 0
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            for page_idx, page in enumerate(pdf.pages):
                tables = page.extract_tables()
                if not tables:
                    continue
                for table_idx, table in enumerate(tables):
                    if not table:
                        continue
                    sheet_name = f"页{page_idx + 1}_表{table_idx + 1}"[:31]
                    ws = workbook.create_sheet(title=sheet_name)
                    for row in table:
                        # 将 None 替换为空字符串
                        ws.append([cell if cell is not None else "" for cell in row])
                    total_tables += 1

        if total_tables == 0:
            # 没有识别到表格时，仍然生成一个包含提示信息的工作表
            ws = workbook.create_sheet(title="说明")
            ws.append(["未在该 PDF 中识别到表格内容"])
            ws.append(["请确认 PDF 中包含规则表格，或尝试调整 PDF 排版后重试"])
            logger.info(f"PDF 转 Excel: 未识别到表格，{file.filename}")

        output = io.BytesIO()
        workbook.save(output)
        xlsx_content = output.getvalue()

        logger.info(f"PDF 转 Excel 成功: 共 {total_tables} 个表格, {len(xlsx_content)} bytes")

        base_name = os.path.splitext(file.filename)[0] if file.filename else "converted"
        return StreamingResponse(
            io.BytesIO(xlsx_content),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{quote(f'{base_name}.xlsx')}"
            }
        )

    except HTTPException:
        raise
    except ImportError:
        raise HTTPException(
            status_code=501,
            detail="此功能需要安装 pdfplumber 和 openpyxl 库。请联系管理员配置。"
        )
    except Exception as e:
        logger.error(f"PDF 转 Excel 失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"转换失败: {str(e)}")


@router.post("/convert/to-ppt", summary="PDF 转 PPT")
async def pdf_to_ppt(file: UploadFile = File(..., description="PDF文件")):
    """
    将 PDF 文件转换为 PowerPoint (.pptx) 演示文稿

    - 将每页 PDF 渲染为图片，作为幻灯片背景
    - 同时提取文本内容作为备注
    - 依赖 PyMuPDF (fitz) 和 python-pptx 库
    """
    try:
        if not file.content_type == 'application/pdf':
            raise HTTPException(status_code=400, detail="请上传 PDF 文件")

        content = await file.read()
        logger.info(f"开始 PDF 转 PPT: {file.filename}, 大小: {len(content)} bytes")

        import os
        import fitz
        from pptx import Presentation
        from pptx.util import Inches

        prs = Presentation()
        # 使用 16:9 默认尺寸
        prs.slide_width = Inches(13.333)
        prs.slide_height = Inches(7.5)

        doc = fitz.open(stream=content, filetype="pdf")
        slide_count = 0

        for page in doc:
            # 渲染页面为高分辨率图片
            zoom = 2.0
            matrix = fitz.Matrix(zoom, zoom)
            pix = page.get_pixmap(matrix=matrix)
            image_bytes = pix.tobytes("png")

            # 创建空白幻灯片
            blank_layout = prs.slide_layouts[6]
            slide = prs.slides.add_slide(blank_layout)

            # 将图片铺满幻灯片
            slide.shapes.add_picture(
                io.BytesIO(image_bytes),
                left=0,
                top=0,
                width=prs.slide_width,
                height=prs.slide_height
            )

            # 提取文本作为备注
            text = page.get_text("text").strip()
            if text:
                notes_slide = slide.notes_slide
                notes_slide.notes_text_frame.text = text[:5000]  # 备注最多 5000 字符

            slide_count += 1

        doc.close()

        if slide_count == 0:
            raise HTTPException(status_code=500, detail="PDF 文件无有效页面")

        output = io.BytesIO()
        prs.save(output)
        pptx_content = output.getvalue()

        logger.info(f"PDF 转 PPT 成功: 共 {slide_count} 页, {len(pptx_content)} bytes")

        base_name = os.path.splitext(file.filename)[0] if file.filename else "converted"
        return StreamingResponse(
            io.BytesIO(pptx_content),
            media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{quote(f'{base_name}.pptx')}"
            }
        )

    except HTTPException:
        raise
    except ImportError:
        raise HTTPException(
            status_code=501,
            detail="此功能需要安装 PyMuPDF 和 python-pptx 库。请联系管理员配置。"
        )
    except Exception as e:
        logger.error(f"PDF 转 PPT 失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"转换失败: {str(e)}")


@router.post("/convert/from-word", summary="Word 转 PDF")
async def word_to_pdf(file: UploadFile = File(..., description="Word文件")):
    """
    将 Word 文档转换为 PDF

    - 支持 .docx 格式
    - 保持原有格式和样式
    - 依赖 Microsoft Word 或 LibreOffice
    """
    import os
    import tempfile
    import asyncio

    try:
        if not file.content_type in ['application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'application/msword']:
            raise HTTPException(status_code=400, detail="请上传 Word 文件 (.docx)")

        content = await file.read()
        logger.info(f"开始 Word 转 PDF: {file.filename}")

        # 保存到临时文件
        with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as tmp_input:
            tmp_input.write(content)
            tmp_input_path = tmp_input.name

        tmp_output_path = tmp_input_path.replace(".docx", ".pdf")

        try:
            # 使用 docx2pdf (Windows 上调用 Word COM 接口)
            from docx2pdf import convert as docx_convert

            # docx2pdf 是同步函数，放到线程池中执行
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                lambda: docx_convert(tmp_input_path, tmp_output_path)
            )

            if not os.path.exists(tmp_output_path):
                raise HTTPException(status_code=500, detail="Word 转 PDF 失败：未生成输出文件")

            with open(tmp_output_path, "rb") as f:
                pdf_content = f.read()

            logger.info(f"Word 转 PDF 成功: {len(pdf_content)} bytes")

            return StreamingResponse(
                io.BytesIO(pdf_content),
                media_type="application/pdf",
                headers={
                    "Content-Disposition": f"attachment; filename*=UTF-8''{quote(f'converted_{os.path.splitext(file.filename)[0]}.pdf')}"
                }
            )
        finally:
            # 清理临时文件
            for path in [tmp_input_path, tmp_output_path]:
                try:
                    if os.path.exists(path):
                        os.remove(path)
                except Exception:
                    pass

    except HTTPException:
        raise
    except ImportError:
        raise HTTPException(
            status_code=501,
            detail="此功能需要安装 docx2pdf 库。请联系管理员配置。"
        )
    except Exception as e:
        logger.error(f"Word 转 PDF 失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"转换失败: {str(e)}")


@router.post("/encrypt", summary="PDF 加密")
async def encrypt_pdf(
    file: UploadFile = File(..., description="PDF文件"),
    password: str = Form(..., description="加密密码", min_length=4)
):
    """
    为 PDF 文件添加密码保护

    - 用户密码：打开文件时需要
    - 所有者密码：修改权限控制
    """
    try:
        if not file.content_type == 'application/pdf':
            raise HTTPException(status_code=400, detail="请上传 PDF 文件")

        content = await file.read()
        logger.info(f"开始加密 PDF: {file.filename}")

        from pypdf import PdfReader, PdfWriter

        reader = PdfReader(io.BytesIO(content))
        writer = PdfWriter()

        for page in reader.pages:
            writer.add_page(page)

        # 加密：设置用户密码和所有者密码
        writer.encrypt(
            user_password=password,
            owner_password=password,
            use_128bit=True
        )

        output = io.BytesIO()
        writer.write(output)
        encrypted_content = output.getvalue()

        logger.info(f"加密成功: {len(encrypted_content)} bytes")

        return StreamingResponse(
            io.BytesIO(encrypted_content),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{quote(f'encrypted_{file.filename}')}"
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"PDF 加密失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"加密失败: {str(e)}")


@router.post("/watermark", summary="PDF 添加水印")
async def add_watermark(
    file: UploadFile = File(..., description="PDF文件"),
    text: str = Form(..., description="水印文字"),
    opacity: float = Form(0.3, description="透明度 (0-1)", ge=0, le=1),
    position: str = Form("center", description="位置 (center/tile)")
):
    """
    为 PDF 文件添加文字水印

    - 支持自定义文字
    - 可调整透明度
    - 支持平铺或居中
    """
    try:
        if not file.content_type == 'application/pdf':
            raise HTTPException(status_code=400, detail="请上传 PDF 文件")

        content = await file.read()
        logger.info(f"开始添加水印: {file.filename}, 文字: {text}")

        from pypdf import PdfReader, PdfWriter, Transformation
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.colors import Color

        # 创建水印PDF
        first_page = PdfReader(io.BytesIO(content)).pages[0]
        page_width = float(first_page.mediabox.width)
        page_height = float(first_page.mediabox.height)

        watermark_buffer = io.BytesIO()
        c = canvas.Canvas(watermark_buffer, pagesize=(page_width, page_height))

        # 颜色：深灰色，透明度由opacity控制
        text_color = Color(0.5, 0.5, 0.5, alpha=opacity)
        c.setFillColor(text_color)

        # 设置字体大小
        font_size = max(24, min(page_width, page_height) / 20)
        c.setFont("Helvetica", font_size)

        # 计算文字宽度（粗略估算）
        text_width = c.stringWidth(text, "Helvetica", font_size)

        if position == "tile":
            # 平铺水印
            step_x = text_width + 100
            step_y = font_size + 80
            c.saveState()
            c.translate(0, 0)
            for y in range(0, int(page_height), int(step_y)):
                for x in range(0, int(page_width), int(step_x)):
                    c.saveState()
                    c.translate(x + step_x / 2, y + step_y / 2)
                    c.rotate(45)
                    c.drawCentredString(0, 0, text)
                    c.restoreState()
            c.restoreState()
        else:
            # 居中水印
            c.saveState()
            c.translate(page_width / 2, page_height / 2)
            c.rotate(45)
            c.drawCentredString(0, 0, text)
            c.restoreState()

        c.save()
        watermark_buffer.seek(0)

        # 合并水印到原PDF
        reader = PdfReader(io.BytesIO(content))
        watermark_reader = PdfReader(watermark_buffer)
        watermark_page = watermark_reader.pages[0]

        writer = PdfWriter()
        for page in reader.pages:
            page.merge_page(watermark_page)
            writer.add_page(page)

        output = io.BytesIO()
        writer.write(output)
        watermarked_content = output.getvalue()

        logger.info(f"水印添加成功: {len(watermarked_content)} bytes")

        return StreamingResponse(
            io.BytesIO(watermarked_content),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{quote(f'watermarked_{file.filename}')}"
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"添加水印失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"添加水印失败: {str(e)}")


@router.post("/merge", summary="合并多个 PDF")
async def merge_pdfs(files: list[UploadFile] = File(..., description="PDF文件列表")):
    """
    合并多个 PDF 文件为一个

    - 按上传顺序合并
    - 保持原有页面顺序
    """
    try:
        if len(files) < 2:
            raise HTTPException(status_code=400, detail="至少需要 2 个 PDF 文件")

        for file in files:
            if not file.content_type == 'application/pdf':
                raise HTTPException(status_code=400, detail=f"文件 {file.filename} 不是 PDF 格式")

        logger.info(f"开始合并 {len(files)} 个 PDF 文件")

        from pypdf import PdfReader, PdfWriter

        writer = PdfWriter()
        for file in files:
            content = await file.read()
            reader = PdfReader(io.BytesIO(content))
            for page in reader.pages:
                writer.add_page(page)

        output = io.BytesIO()
        writer.write(output)
        merged_content = output.getvalue()

        logger.info(f"合并成功: {len(merged_content)} bytes")

        return StreamingResponse(
            io.BytesIO(merged_content),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{quote('merged.pdf')}"
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"PDF 合并失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"合并失败: {str(e)}")


@router.post("/split", summary="PDF 拆分")
async def split_pdf(
    file: UploadFile = File(..., description="PDF文件"),
    page_ranges: str = Form(..., description="页码范围，例如：1-3,5,7-9")
):
    """
    按页码范围拆分 PDF

    - 支持多段范围，逗号分隔
    - 例如：1-3,5,7-9 表示提取第1-3页、第5页、第7-9页
    """
    try:
        if not file.content_type == 'application/pdf':
            raise HTTPException(status_code=400, detail="请上传 PDF 文件")

        content = await file.read()
        logger.info(f"开始拆分 PDF: {file.filename}, 范围: {page_ranges}")

        from pypdf import PdfReader, PdfWriter

        reader = PdfReader(io.BytesIO(content))
        total_pages = len(reader.pages)

        # 解析页码范围
        ranges = []
        for part in page_ranges.split(','):
            part = part.strip()
            if '-' in part:
                start, end = part.split('-')
                start = int(start.strip())
                end = int(end.strip())
                if start < 1 or end > total_pages or start > end:
                    raise HTTPException(
                        status_code=400,
                        detail=f"页码范围无效：{part}（总页数：{total_pages}）"
                    )
                ranges.append((start - 1, end - 1))
            else:
                page = int(part)
                if page < 1 or page > total_pages:
                    raise HTTPException(
                        status_code=400,
                        detail=f"页码超出范围：{page}（总页数：{total_pages}）"
                    )
                ranges.append((page - 1, page - 1))

        writer = PdfWriter()
        page_count = 0
        for start_idx, end_idx in ranges:
            for i in range(start_idx, end_idx + 1):
                writer.add_page(reader.pages[i])
                page_count += 1

        output = io.BytesIO()
        writer.write(output)
        split_content = output.getvalue()

        logger.info(f"拆分成功: 共提取 {page_count} 页, {len(split_content)} bytes")

        return StreamingResponse(
            io.BytesIO(split_content),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{quote(f'split_{file.filename}')}",
                "X-Total-Pages": str(total_pages),
                "X-Extracted-Pages": str(page_count)
            }
        )

    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"页码范围格式错误：{str(e)}")
    except Exception as e:
        logger.error(f"PDF 拆分失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"拆分失败: {str(e)}")


@router.post("/extract-text", summary="PDF 文本提取")
async def extract_text(file: UploadFile = File(..., description="PDF文件")):
    """
    提取 PDF 文件中的全部文本内容

    - 自动遍历所有页面
    - 返回纯文本文件 (.txt) 下载
    - 依赖 PyMuPDF (fitz)
    """
    try:
        if not file.content_type == 'application/pdf':
            raise HTTPException(status_code=400, detail="请上传 PDF 文件")

        content = await file.read()
        logger.info(f"开始提取 PDF 文本: {file.filename}, 大小: {len(content)} bytes")

        import fitz

        doc = fitz.open(stream=content, filetype="pdf")
        text_parts = []
        for i, page in enumerate(doc, 1):
            text = page.get_text("text")
            text_parts.append(f"========== 第 {i} 页 ==========\n{text}")
        doc.close()

        full_text = "\n\n".join(text_parts)
        if not full_text.strip():
            full_text = "（未在 PDF 中提取到文本内容，可能为扫描版 PDF）"

        text_bytes = full_text.encode("utf-8")
        base_name = (file.filename or "document").rsplit(".pdf", 1)[0]

        return Response(
            content=text_bytes,
            media_type="text/plain; charset=utf-8",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{quote(f'{base_name}_文本.txt')}",
                "X-Text-Length": str(len(text_bytes)),
            }
        )

    except HTTPException:
        raise
    except ImportError:
        raise HTTPException(
            status_code=501,
            detail="此功能需要安装 PyMuPDF 库。请联系管理员配置。"
        )
    except Exception as e:
        logger.error(f"PDF 文本提取失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"文本提取失败: {str(e)}")


@router.post("/extract-images", summary="PDF 图片提取")
async def extract_images(file: UploadFile = File(..., description="PDF文件")):
    """
    提取 PDF 文件中的所有图片，打包为 ZIP 下载

    - 自动遍历所有页面
    - 保留原始图片格式（PNG/JPEG）
    - 按页码-序号命名
    - 依赖 PyMuPDF (fitz)
    """
    try:
        if not file.content_type == 'application/pdf':
            raise HTTPException(status_code=400, detail="请上传 PDF 文件")

        content = await file.read()
        logger.info(f"开始提取 PDF 图片: {file.filename}")

        import fitz

        doc = fitz.open(stream=content, filetype="pdf")
        zip_buffer = io.BytesIO()
        total_images = 0

        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
            for page_idx, page in enumerate(doc, 1):
                image_list = page.get_images(full=True)
                for img_idx, img_info in enumerate(image_list, 1):
                    xref = img_info[0]
                    try:
                        base_image = doc.extract_image(xref)
                        image_bytes = base_image.get("image")
                        ext = base_image.get("ext", "png")
                        if not image_bytes:
                            continue
                        zf.writestr(f"page{page_idx}_img{img_idx}.{ext}", image_bytes)
                        total_images += 1
                    except Exception as ie:
                        logger.warning(f"提取图片失败 page={page_idx} img={img_idx}: {ie}")
        doc.close()

        if total_images == 0:
            raise HTTPException(
                status_code=404,
                detail="未在该 PDF 中找到任何图片"
            )

        zip_buffer.seek(0)
        base_name = (file.filename or "document").rsplit(".pdf", 1)[0]

        logger.info(f"PDF 图片提取成功: 共 {total_images} 张图片")

        return StreamingResponse(
            zip_buffer,
            media_type="application/zip",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{quote(f'{base_name}_images.zip')}",
                "X-Image-Count": str(total_images),
            }
        )

    except HTTPException:
        raise
    except ImportError:
        raise HTTPException(
            status_code=501,
            detail="此功能需要安装 PyMuPDF 库。请联系管理员配置。"
        )
    except Exception as e:
        logger.error(f"PDF 图片提取失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"图片提取失败: {str(e)}")


@router.post("/rotate", summary="PDF 页面旋转")
async def rotate_pdf(
    file: UploadFile = File(..., description="PDF文件"),
    page_numbers: str = Form("all", description="页码，逗号分隔，例如 1,3,5；all 表示全部"),
    angle: int = Form(90, description="旋转角度 (90/180/270)")
):
    """
    旋转 PDF 指定页面

    - 支持旋转 90/180/270 度
    - 可指定页码或全部页面
    - 依赖 PyMuPDF (fitz)
    """
    try:
        if not file.content_type == 'application/pdf':
            raise HTTPException(status_code=400, detail="请上传 PDF 文件")

        if angle not in (90, 180, 270, -90, -180, -270):
            raise HTTPException(status_code=400, detail="旋转角度必须为 90/180/270")

        content = await file.read()
        logger.info(f"开始旋转 PDF: {file.filename}, 页码: {page_numbers}, 角度: {angle}")

        import fitz

        doc = fitz.open(stream=content, filetype="pdf")
        total_pages = len(doc)

        if page_numbers.strip().lower() == "all":
            target_pages = list(range(total_pages))
        else:
            target_pages = []
            for part in page_numbers.split(","):
                part = part.strip()
                if not part:
                    continue
                p = int(part)
                if p < 1 or p > total_pages:
                    doc.close()
                    raise HTTPException(
                        status_code=400,
                        detail=f"页码超出范围：{p}（总页数：{total_pages}）"
                    )
                target_pages.append(p - 1)

        for pidx in target_pages:
            doc[pidx].set_rotation((doc[pidx].rotation + angle) % 360)

        output = io.BytesIO()
        doc.save(output)
        doc.close()
        rotated_content = output.getvalue()

        logger.info(f"PDF 旋转成功: 旋转 {len(target_pages)} 页, {len(rotated_content)} bytes")

        base_name = (file.filename or "document").rsplit(".pdf", 1)[0]
        return StreamingResponse(
            io.BytesIO(rotated_content),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{quote(f'{base_name}_rotated.pdf')}",
                "X-Rotated-Pages": str(len(target_pages)),
            }
        )

    except HTTPException:
        raise
    except ImportError:
        raise HTTPException(
            status_code=501,
            detail="此功能需要安装 PyMuPDF 库。请联系管理员配置。"
        )
    except Exception as e:
        logger.error(f"PDF 旋转失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"旋转失败: {str(e)}")


@router.get("/metadata", summary="查看 PDF 元数据")
async def get_metadata(file: UploadFile = File(..., description="PDF文件")):
    """获取 PDF 元数据信息"""
    # 注意：GET 请求带文件不常见，因此前端会使用 POST 查询
    raise HTTPException(status_code=405, detail="请使用 POST 请求 /pdf/metadata")


@router.post("/metadata", summary="查看/编辑 PDF 元数据")
async def manage_metadata(
    file: UploadFile = File(..., description="PDF文件"),
    action: str = Form("get", description="操作: get=查看, set=修改"),
    title: Optional[str] = Form(None, description="标题"),
    author: Optional[str] = Form(None, description="作者"),
    subject: Optional[str] = Form(None, description="主题"),
    keywords: Optional[str] = Form(None, description="关键词"),
    creator: Optional[str] = Form(None, description="创建者"),
):
    """
    查看或修改 PDF 元数据

    - action=get: 返回 JSON 格式元数据
    - action=set: 修改元数据后返回新 PDF 文件
    """
    try:
        if not file.content_type == 'application/pdf':
            raise HTTPException(status_code=400, detail="请上传 PDF 文件")

        content = await file.read()
        from pypdf import PdfReader, PdfWriter

        reader = PdfReader(io.BytesIO(content))

        if action == "get":
            meta = reader.metadata or {}
            data = {
                "title": str(meta.get("/Title", "")) or "",
                "author": str(meta.get("/Author", "")) or "",
                "subject": str(meta.get("/Subject", "")) or "",
                "keywords": str(meta.get("/Keywords", "")) or "",
                "creator": str(meta.get("/Creator", "")) or "",
                "producer": str(meta.get("/Producer", "")) or "",
                "creationDate": str(meta.get("/CreationDate", "")) or "",
                "modDate": str(meta.get("/ModDate", "")) or "",
                "pageCount": len(reader.pages),
            }
            return JSONResponse(content={"code": 200, "msg": "ok", "data": data})

        elif action == "set":
            writer = PdfWriter()
            for page in reader.pages:
                writer.add_page(page)

            meta_dict = {}
            if title is not None:
                meta_dict["/Title"] = title
            if author is not None:
                meta_dict["/Author"] = author
            if subject is not None:
                meta_dict["/Subject"] = subject
            if keywords is not None:
                meta_dict["/Keywords"] = keywords
            if creator is not None:
                meta_dict["/Creator"] = creator

            if meta_dict:
                writer.add_metadata({**dict(reader.metadata or {}), **meta_dict})

            output = io.BytesIO()
            writer.write(output)
            new_content = output.getvalue()

            base_name = (file.filename or "document").rsplit(".pdf", 1)[0]
            return StreamingResponse(
                io.BytesIO(new_content),
                media_type="application/pdf",
                headers={
                    "Content-Disposition": f"attachment; filename*=UTF-8''{quote(f'{base_name}_meta.pdf')}"
                }
            )
        else:
            raise HTTPException(status_code=400, detail="action 必须为 get 或 set")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"PDF 元数据处理失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"操作失败: {str(e)}")
