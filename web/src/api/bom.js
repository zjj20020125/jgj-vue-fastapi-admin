import { request } from '@/utils'

export default {
  // 获取设计BOM工艺流程对照表（物料分类 → 流程）
  getFlowRules() {
    return request.get('/bom/flow-rules')
  },

  // 获取物料组编码字典（自制件/虚拟件系列，用于自制件申请表下拉）
  getMaterialGroups(materialType = '自制件') {
    return request.get('/bom/material-groups', { params: { material_type: materialType } })
  },

  // 设计BOM转换（流程表 → 勾选的输出表格，代码生成模板，仅需上传需求文件），返回包含选定xlsx的zip
  convertBom({ reqFile, batchCode, outputs, quotaType, groupCode, technicianName }) {
    const formData = new FormData()
    formData.append('req_file', reqFile)
    formData.append('batch_code', batchCode)
    formData.append('outputs', outputs || 'design,quota,selfmade')
    formData.append('quota_type', quotaType || '台')
    formData.append('group_code', groupCode || '')
    formData.append('technician_name', technicianName || '')
    return request.post('/bom/convert', formData, {
      responseType: 'blob',
      timeout: 120000, // 120秒超时
    })
  },
}
