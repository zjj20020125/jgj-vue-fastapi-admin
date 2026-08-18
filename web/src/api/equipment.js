import { request } from '@/utils'

export default {
  getOverview: () => request.get('/equipment/overview'),
  getStatusStats: () => request.get('/equipment/status-stats'),
  getDeptStats: () => request.get('/equipment/dept-stats'),
  
  getEquipmentList: (params = {}) => request.get('/equipment/list', { params }),
  createEquipment: (data = {}) => request.post('/equipment/', data),
  getEquipment: (equipment_id) => request.get(`/equipment/${equipment_id}`),
  updateEquipment: (equipment_id, data = {}) => request.put(`/equipment/${equipment_id}`, data),
  deleteEquipment: (equipment_id) => request.delete(`/equipment/${equipment_id}`),
  
  getRepairList: (params = {}) => request.get('/equipment/repair/list', { params }),
  createRepair: (data = {}) => request.post('/equipment/repair', data),
  getRepair: (repair_id) => request.get(`/equipment/repair/${repair_id}`),
  updateRepair: (repair_id, data = {}) => request.put(`/equipment/repair/${repair_id}`, data),
  deleteRepair: (repair_id) => request.delete(`/equipment/repair/${repair_id}`),
  
  getApplyList: (params = {}) => request.get('/equipment/apply/list', { params }),
  createApply: (data = {}) => request.post('/equipment/apply', data),
  getApply: (apply_id) => request.get(`/equipment/apply/${apply_id}`),
  updateApply: (apply_id, data = {}) => request.put(`/equipment/apply/${apply_id}`, data),
  deleteApply: (apply_id) => request.delete(`/equipment/apply/${apply_id}`),
}