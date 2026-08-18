import { request } from '@/utils'

export default {
  getOverview() {
    return request.get('/fixed-asset/overview')
  },
  getStatusStats() {
    return request.get('/fixed-asset/status-stats')
  },
  getDeptStats() {
    return request.get('/fixed-asset/dept-stats')
  },
  getAssetList(params) {
    return request.get('/fixed-asset/list', { params })
  },
  getAssetById(id) {
    return request.get(`/fixed-asset/${id}`)
  },
  createAsset(data) {
    return request.post('/fixed-asset/', data)
  },
  updateAsset(id, data) {
    return request.put(`/fixed-asset/${id}`, data)
  },
  deleteAsset(id) {
    return request.delete(`/fixed-asset/${id}`)
  },
  importAssets(file) {
    const formData = new FormData()
    formData.append('file', file)
    return request.post('/fixed-asset/import', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
  getCategoryList() {
    return request.get('/fixed-asset/category/list')
  },
  createCategory(data) {
    return request.post('/fixed-asset/category', data)
  },
  updateCategory(id, data) {
    return request.put(`/fixed-asset/category/${id}`, data)
  },
  deleteCategory(id) {
    return request.delete(`/fixed-asset/category/${id}`)
  }
}
