import { request } from '@/utils'

export default {
  // 获取NCR列表
  getNcrList: (params = {}) => request.get('/jgjncr/', { params }),
  
  // 获取NCR详情
  getNcrById: (id) => request.get(`/jgjncr/${id}`),
  
  // 创建NCR
  createNcr: (data) => request.post('/jgjncr/', data),
  
  // 更新NCR
  updateNcr: (id, data) => request.put(`/jgjncr/${id}`, data),
  
  // 删除NCR
  deleteNcr: (id) => request.delete(`/jgjncr/${id}`),
  
  // 获取NCR统计信息
  getNcrStatistics: () => request.get('/jgjncr/statistics/overview'),
  
  // 获取月度统计信息
  getMonthlyStatistics: () => request.get('/jgjncr/statistics/monthly'),
  
  // 更新NCR状态
  updateNcrStatus: (id) => request.patch(`/jgjncr/${id}/status`),
  
  // 关闭NCR
  closeNcr: (id, remarks) => request.post(`/jgjncr/${id}/close`, { closure_remarks: remarks }),
  
  // 获取NCR历史记录
  getNcrHistory: (id) => request.get(`/jgjncr/${id}/history`),
  
  // 导出所有NCR数据
  exportAllNcrData: () => request.get('/jgjncr/export/all'),
  
  // NCR管理核心统计分析接口
  getTypeDistribution: () => request.get('/jgjncr/type-distribution'),
  getStageDistribution: () => request.get('/jgjncr/stage-distribution'),
  getResponsibilityAnalysis: () => request.get('/jgjncr/responsibility-analysis'),
  
  // NCR数据查询接口
  getNcrByStage: (params = {}) => request.get('/jgjncr/by-stage', { params }),
  getNcrDetail: (processNo) => request.get(`/jgjncr/detail/${processNo}`),
  getNcrListSimple: (params = {}) => request.get('/jgjncr/list', { params }),
  
  // NCR专项统计接口
  getDqjdWczzData: () => request.get('/jgjncr/dqjd-wczz-data'),
  getUnreviewedStageResponsibility: () => request.get('/jgjncr/unreviewed-stage-responsibility'),
  getUnreviewedResponsibility: () => request.get('/jgjncr/unreviewed-responsibility'),
  
  // NCR趋势分析接口
  getSscxStatistics: () => request.get('/jgjncr/sscx-statistics'),
  getSscxTrend: () => request.get('/jgjncr/sscx-trend'),
}