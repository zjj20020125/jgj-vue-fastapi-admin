# PDF 工具后端依赖安装指南

## 概述
PDF工具的后端API已经创建完成，但需要安装相应的Python库才能实现真实功能。

## 必需安装的库

### 1. PyPDF2 - PDF 基础处理
```bash
pip install PyPDF2
```
**用途：**
- PDF 加密/解密
- PDF 合并/拆分
- PDF 页面操作

### 2. pdfplumber - PDF 文本提取和分析
```bash
pip install pdfplumber
```
**用途：**
- PDF 压缩分析
- PDF 内容提取

### 3. reportlab - PDF 水印生成
```bash
pip install reportlab
```
**用途：**
- 创建文字水印
- 自定义水印样式

### 4. docx2pdf - Word 转 PDF（Windows）
```bash
pip install docx2pdf
```
**用途：**
- Word (.docx) 转 PDF
- 保持原有格式和样式

**注意：** Windows系统需要安装Microsoft Word

### 5. LibreOffice - Word 转 PDF（Linux/Mac替代方案）
```bash
# Ubuntu/Debian
sudo apt-get install libreoffice

# macOS
brew install libreoffice
```

### 6. pdf2image 或 PyMuPDF - PDF 转图片
```bash
# 选项1: pdf2image (需要安装 poppler)
pip install pdf2image

# Windows: 下载并安装 poppler
# https://github.com/oschwartz10612/poppler-windows/releases/

# 选项2: PyMuPDF (推荐，无需额外依赖)
pip install PyMuPDF
```

## 快速安装所有依赖

```bash
pip install PyPDF2 pdfplumber reportlab docx2pdf PyMuPDF
```

## 验证安装

运行以下Python代码验证安装：

```python
# test_pdf_libs.py
import sys

libs = {
    'PyPDF2': 'PyPDF2',
    'pdfplumber': 'pdfplumber',
    'reportlab': 'reportlab',
    'docx2pdf': 'docx2pdf',
    'PyMuPDF': 'fitz'
}

for name, module in libs.items():
    try:
        __import__(module)
        print(f"✅ {name} 已安装")
    except ImportError:
        print(f"❌ {name} 未安装")
        sys.exit(1)

print("\n🎉 所有PDF库安装成功！")
```

## API 端点说明

安装完成后，以下API将完全可用：

1. **POST /api/v1/tools/pdf/compress** - PDF 压缩
2. **POST /api/v1/tools/pdf/convert/to-image** - PDF 转图片
3. **POST /api/v1/tools/pdf/convert/to-word** - PDF 转 Word
4. **POST /api/v1/tools/pdf/convert/to-excel** - PDF 转 Excel
5. **POST /api/v1/tools/pdf/convert/to-ppt** - PDF 转 PPT
6. **POST /api/v1/tools/pdf/convert/from-word** - Word 转 PDF
7. **POST /api/v1/tools/pdf/encrypt** - PDF 加密
8. **POST /api/v1/tools/pdf/watermark** - PDF 添加水印
9. **POST /api/v1/tools/pdf/merge** - PDF 合并
10. **POST /api/v1/tools/pdf/split** - PDF 拆分
11. **POST /api/v1/tools/pdf/extract-text** - PDF 文本提取
12. **POST /api/v1/tools/pdf/extract-images** - PDF 图片提取
13. **POST /api/v1/tools/pdf/rotate** - PDF 页面旋转
14. **POST /api/v1/tools/pdf/metadata** - PDF 元数据查看/编辑
15. **POST /api/v1/tools/common/qrcode** - 二维码生成
16. **POST /api/v1/tools/common/hash/md5** - MD5 哈希
17. **POST /api/v1/tools/common/hash/sha1** - SHA1 哈希
18. **POST /api/v1/tools/common/hash/sha256** - SHA256 哈希
19. **POST /api/v1/tools/common/hash/sha512** - SHA512 哈希
20. **POST /api/v1/tools/common/json/format** - JSON 格式化/校验
21. **POST /api/v1/tools/common/word/merge** - Word 文档合并
22. **POST /api/v1/tools/common/excel/merge** - Excel 文件合并
23. **POST /api/v1/tools/common/ocr** - 图片 OCR 文字识别
24. **POST /api/v1/tools/data/preview** - 数据文件预览
25. **POST /api/v1/tools/data/extract** - 数据提取

## 新增功能依赖（v1.1 扩展）

### 7. python-docx - Word 文档处理
```bash
pip install python-docx
```
**用途：**
- Word 文档合并
- 段落、表格、字体样式复制

### 8. Pillow - 图片处理基础库
```bash
pip install Pillow
```
**用途：**
- 图片打开与基础操作
- OCR 识别输入处理

### 9. pytesseract - OCR 文字识别
```bash
pip install pytesseract
```
**用途：**
- 图片文字识别
- 支持中英文等多种语言

**系统依赖：** 需安装 Tesseract OCR 引擎
- Windows: https://github.com/UB-Mannheim/tesseract/wiki
- Linux: `sudo apt-get install tesseract-ocr tesseract-ocr-chi-sim`
- macOS: `brew install tesseract tesseract-lang`

## 一键安装所有依赖

```bash
pip install PyPDF2 pdfplumber reportlab docx2pdf PyMuPDF pdf2docx python-pptx openpyxl xlrd chardet qrcode python-docx Pillow pytesseract
```

## 当前状态

- ✅ 后端API框架已完成
- ✅ 前端调用逻辑已完成
- ⚠️ 需要安装上述依赖库才能启用真实功能
- ℹ️ 未安装依赖时，API会返回501错误并提供友好的替代方案提示

## 注意事项

1. **生产环境建议：**
   - 使用虚拟环境隔离依赖
   - 定期更新库版本以获取安全补丁
   - 考虑使用异步PDF处理避免阻塞

2. **性能优化：**
   - 大文件处理建议使用队列异步处理
   - 设置合理的超时时间
   - 添加文件大小限制

3. **安全性：**
   - 验证上传文件类型
   - 限制文件大小
   - 清理临时文件
   - 防止路径遍历攻击

## 故障排除

### 问题：导入错误
```
ImportError: No module named 'PyPDF2'
```
**解决：** `pip install PyPDF2`

### 问题：docx2pdf 在Linux上无法工作
**解决：** 使用LibreOffice替代方案

### 问题：pdf2image 找不到 poppler
**解决：** 安装poppler或使用PyMuPDF替代

### 问题：OCR 识别报错 "tesseract is not installed"
**解决：** 系统需安装 Tesseract OCR 引擎，并配置 PATH 环境变量

### 问题：OCR 中文识别乱码
**解决：** 安装中文语言包 `tesseract-ocr-chi-sim`，并使用 `lang=chi_sim+eng`

## 联系支持

如有问题，请联系系统管理员或查看项目文档。
