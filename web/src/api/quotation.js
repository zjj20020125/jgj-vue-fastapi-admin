import { request } from '@/utils'

export default {
  getList(params = {}) {
    return request.get('/quotation/list', { params })
  },
  getById(id) {
    return request.get(`/quotation/${id}`)
  },
  create(data = {}) {
    return request.post('/quotation/', data)
  },
  update(id, data = {}) {
    return request.put(`/quotation/${id}`, data)
  },
  delete(id) {
    return request.delete(`/quotation/${id}`)
  },
  importFile(file) {
    const formData = new FormData()
    formData.append('file', file)
    return request.post('/quotation/import', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
  deleteAll() {
    return request.delete('/quotation/all')
  }
}
