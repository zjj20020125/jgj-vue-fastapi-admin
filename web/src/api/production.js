import { request } from '@/utils'

export default {
  getOverview: () => request.get('/production/overview'),
  getExceptionTypeStats: () => request.get('/production/exception-type-stats'),
  getWorkCenterStats: () => request.get('/production/work-center-stats'),
  getSupplierStats: () => request.get('/production/supplier-stats'),
  getDailyStats: (params = {}) => request.get('/production/daily-stats', { params }),
  
  getExceptionList: (params = {}) => request.get('/production/exceptions', { params }),
  createException: (data = {}) => request.post('/production/exceptions', data),
  getException: (exception_id) => request.get(`/production/exceptions/${exception_id}`),
  updateException: (exception_id, data = {}) => request.put(`/production/exceptions/${exception_id}`, data),
  deleteException: (exception_id) => request.delete(`/production/exceptions/${exception_id}`),
  
  getWorkCenterList: (params = {}) => request.get('/production/work-centers', { params }),
  createWorkCenter: (data = {}) => request.post('/production/work-centers', data),
  getWorkCenter: (work_center_id) => request.get(`/production/work-centers/${work_center_id}`),
  updateWorkCenter: (work_center_id, data = {}) => request.put(`/production/work-centers/${work_center_id}`, data),
  deleteWorkCenter: (work_center_id) => request.delete(`/production/work-centers/${work_center_id}`),
  
  getSupplierList: (params = {}) => request.get('/production/suppliers', { params }),
  createSupplier: (data = {}) => request.post('/production/suppliers', data),
  getSupplier: (supplier_id) => request.get(`/production/suppliers/${supplier_id}`),
  updateSupplier: (supplier_id, data = {}) => request.put(`/production/suppliers/${supplier_id}`, data),
  deleteSupplier: (supplier_id) => request.delete(`/production/suppliers/${supplier_id}`),
  
  getMaterialList: (params = {}) => request.get('/production/materials', { params }),
  createMaterial: (data = {}) => request.post('/production/materials', data),
  getMaterial: (material_id) => request.get(`/production/materials/${material_id}`),
  updateMaterial: (material_id, data = {}) => request.put(`/production/materials/${material_id}`, data),
  deleteMaterial: (material_id) => request.delete(`/production/materials/${material_id}`),
  
  getOrderList: (params = {}) => request.get('/production/orders', { params }),
  createOrder: (data = {}) => request.post('/production/orders', data),
  getOrder: (order_id) => request.get(`/production/orders/${order_id}`),
  updateOrder: (order_id, data = {}) => request.put(`/production/orders/${order_id}`, data),
  deleteOrder: (order_id) => request.delete(`/production/orders/${order_id}`),
  
  getSectionTypes: () => request.get('/production/section-types'),
  getSectionDetails: (params = {}) => request.get('/production/section-details', { params }),

  // 仓储预警
  getWarehouseOverview: () => request.get('/production/warehouse/overview'),
  getWarehouseList: (params = {}) => request.get('/production/warehouse/list', { params }),
  
  importData: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    console.log('=== 准备发送导入请求 ===')
    console.log('文件名:', file.name)
    console.log('文件大小:', file.size)
    console.log('FormData内容:', formData)
    return request.post('/production/import', formData, { 
      timeout: 300000,
      headers: { 'Content-Type': undefined }
    }).then(response => {
      console.log('=== 导入请求响应 ===')
      console.log('响应:', response)
      return response
    }).catch(error => {
      console.error('=== 导入请求失败 ===')
      console.error('错误:', error)
      throw error
    })
  }
}