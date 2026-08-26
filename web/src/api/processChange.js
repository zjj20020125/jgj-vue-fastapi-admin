// 工艺变更管理 API

import { request } from '@/utils'

export const processChangeApi = {
  /**
   * 获取工艺变更主表列表（分页 + 过滤）
   * GET /v1/process-change/list
   */
  getList: (params = {}) => request.get('/process-change/list', { params }),

  /**
   * 获取工艺变更详情（主表 + 明细列表）
   * GET /v1/process-change/detail/{change_id}
   */
  getDetail: (changeId) => request.get(`/process-change/detail/${changeId}`),

  /**
   * 创建工艺变更（主表 + 明细）
   * POST /v1/process-change/create
   */
  create: (data) => request.post('/process-change/create', data),

  /**
   * 更新工艺变更（主表 + 明细整体替换）
   * POST /v1/process-change/update?change_id=xxx
   */
  update: (changeId, data) => request.post('/process-change/update', data, { params: { change_id: changeId } }),

  /**
   * 删除工艺变更（级联删除明细）
   * DELETE /v1/process-change/delete?change_id=xxx
   */
  remove: (changeId) => request.delete('/process-change/delete', { params: { change_id: changeId } }),

  /**
   * 获取变更单明细列表
   * GET /v1/process-change/items/{change_id}
   */
  getItems: (changeId) => request.get(`/process-change/items/${changeId}`),
}

export default processChangeApi
