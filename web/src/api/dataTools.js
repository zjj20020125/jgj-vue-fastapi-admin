import { request } from '@/utils'

export default {
  // 预览数据文件结构（Excel/CSV/TXT）
  previewFile: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return request.post('/tools/data/preview', formData, {
      timeout: 30000
    })
  },

  // 提取指定列/行的数值数据
  extractData: (file, params = {}) => {
    const formData = new FormData()
    formData.append('file', file)
    if (params.sheetName !== undefined && params.sheetName !== null) {
      formData.append('sheet_name', params.sheetName)
    }
    formData.append('index', params.index ?? 0)
    formData.append('orientation', params.orientation || 'column')
    formData.append('has_header', params.hasHeader !== false)
    formData.append('skip_non_numeric', params.skipNonNumeric !== false)
    if (params.delimiter) {
      formData.append('delimiter', params.delimiter)
    }
    return request.post('/tools/data/extract', formData, {
      timeout: 60000
    })
  }
}
