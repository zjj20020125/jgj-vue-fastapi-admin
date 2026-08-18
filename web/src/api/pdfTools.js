import { request } from '@/utils'

export default {
  // PDF 压缩
  compressPdf: (file, quality = 75) => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('quality', quality)
    return request.post('/tools/pdf/compress', formData, {
      responseType: 'blob',
      timeout: 60000 // 60秒超时
    })
  },

  // PDF 转图片
  pdfToImage: (file, pageNumber = 1, format = 'png') => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('page_number', pageNumber)
    formData.append('format', format)
    return request.post('/tools/pdf/convert/to-image', formData, {
      responseType: 'blob',
      timeout: 60000
    })
  },

  // PDF 转 Word
  pdfToWord: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return request.post('/tools/pdf/convert/to-word', formData, {
      responseType: 'blob',
      timeout: 180000 // 180秒超时，PDF转Word较慢
    })
  },

  // PDF 转 Excel
  pdfToExcel: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return request.post('/tools/pdf/convert/to-excel', formData, {
      responseType: 'blob',
      timeout: 180000
    })
  },

  // PDF 转 PPT
  pdfToPpt: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return request.post('/tools/pdf/convert/to-ppt', formData, {
      responseType: 'blob',
      timeout: 180000
    })
  },

  // Word 转 PDF
  wordToPdf: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return request.post('/tools/pdf/convert/from-word', formData, {
      responseType: 'blob',
      timeout: 120000 // 120秒超时，Word转换较慢
    })
  },

  // PDF 加密
  encryptPdf: (file, password) => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('password', password)
    return request.post('/tools/pdf/encrypt', formData, {
      responseType: 'blob',
      timeout: 60000
    })
  },

  // PDF 添加水印
  addWatermark: (file, text, opacity = 0.3, position = 'center') => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('text', text)
    formData.append('opacity', opacity)
    formData.append('position', position)
    return request.post('/tools/pdf/watermark', formData, {
      responseType: 'blob',
      timeout: 60000
    })
  },

  // 合并 PDF
  mergePdfs: (files) => {
    const formData = new FormData()
    files.forEach(file => {
      formData.append('files', file)
    })
    return request.post('/tools/pdf/merge', formData, {
      responseType: 'blob',
      timeout: 120000
    })
  },

  // 拆分 PDF
  splitPdf: (file, pageRanges) => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('page_ranges', pageRanges)
    return request.post('/tools/pdf/split', formData, {
      responseType: 'blob',
      timeout: 120000
    })
  },

  // PDF 文本提取
  extractText: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return request.post('/tools/pdf/extract-text', formData, {
      responseType: 'blob',
      timeout: 120000
    })
  },

  // PDF 图片提取
  extractImages: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return request.post('/tools/pdf/extract-images', formData, {
      responseType: 'blob',
      timeout: 180000
    })
  },

  // PDF 页面旋转
  rotatePdf: (file, pageNumbers, angle) => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('page_numbers', pageNumbers)
    formData.append('angle', angle)
    return request.post('/tools/pdf/rotate', formData, {
      responseType: 'blob',
      timeout: 120000
    })
  },

  // PDF 元数据 - 查看
  getMetadata: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('action', 'get')
    return request.post('/tools/pdf/metadata', formData, {
      timeout: 60000
    })
  },

  // PDF 元数据 - 修改
  setMetadata: (file, meta) => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('action', 'set')
    Object.keys(meta).forEach(key => {
      if (meta[key] !== null && meta[key] !== undefined) {
        formData.append(key, meta[key])
      }
    })
    return request.post('/tools/pdf/metadata', formData, {
      responseType: 'blob',
      timeout: 60000
    })
  },

  // JSON 格式化
  formatJson: (text, action = 'format', indent = 2, sortKeys = false) => {
    const formData = new FormData()
    formData.append('text', text)
    formData.append('action', action)
    formData.append('indent', indent)
    formData.append('sort_keys', sortKeys)
    return request.post('/tools/common/json/format', formData, {
      timeout: 30000
    })
  },

  // Word 文档合并
  mergeWordDocs: (files) => {
    const formData = new FormData()
    files.forEach(file => formData.append('files', file))
    return request.post('/tools/common/word/merge', formData, {
      responseType: 'blob',
      timeout: 120000
    })
  },

  // Excel 文件合并
  mergeExcelFiles: (files, mode = 'sheets') => {
    const formData = new FormData()
    files.forEach(file => formData.append('files', file))
    formData.append('mode', mode)
    return request.post('/tools/common/excel/merge', formData, {
      responseType: 'blob',
      timeout: 120000
    })
  },

  // OCR 文字识别
  ocrImage: (file, lang = 'chi_sim+eng') => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('lang', lang)
    return request.post('/tools/common/ocr', formData, {
      timeout: 120000
    })
  }
}
