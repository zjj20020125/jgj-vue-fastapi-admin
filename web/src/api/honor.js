import { request } from '@/utils'

export default {
  getOverview: () => request.get('/honor/overview'),
  getYearStats: (params = {}) => request.get('/honor/year-stats', { params }),
  getDeptStats: () => request.get('/honor/dept-stats'),
  getPersonalRanking: (params = {}) => request.get('/honor/personal-ranking', { params }),
  getCollectiveRanking: (params = {}) => request.get('/honor/collective-ranking', { params }),
  getHighLevelHonors: () => request.get('/honor/high-level'),
  getPersonalLevelStats: () => request.get('/honor/personal-level-stats'),
  getPersonalDeptStats: () => request.get('/honor/personal-dept-stats'),
  getCollectiveLevelStats: () => request.get('/honor/collective-level-stats'),
  getCollectiveDeptStats: () => request.get('/honor/collective-dept-stats'),
  
  getDepartments: (params = {}) => request.get('/honor/departments', { params }),
  createDepartment: (data = {}) => request.post('/honor/departments', data),
  getDepartment: (dept_id) => request.get(`/honor/departments/${dept_id}`),
  updateDepartment: (dept_id, data = {}) => request.put(`/honor/departments/${dept_id}`, data),
  deleteDepartment: (dept_id) => request.delete(`/honor/departments/${dept_id}`),
  
  getEmployees: (params = {}) => request.get('/honor/employees', { params }),
  createEmployee: (data = {}) => request.post('/honor/employees', data),
  getEmployee: (emp_id) => request.get(`/honor/employees/${emp_id}`),
  updateEmployee: (emp_id, data = {}) => request.put(`/honor/employees/${emp_id}`, data),
  deleteEmployee: (emp_id) => request.delete(`/honor/employees/${emp_id}`),
  
  getHonorLevels: () => request.get('/honor/honor-levels'),
  createHonorLevel: (data = {}) => request.post('/honor/honor-levels', data),
  updateHonorLevel: (level_id, data = {}) => request.put(`/honor/honor-levels/${level_id}`, data),
  
  getHonorInfo: (params = {}) => request.get('/honor/honor-info', { params }),
  createHonorInfo: (data = {}) => request.post('/honor/honor-info', data),
  getHonorInfoById: (honor_id) => request.get(`/honor/honor-info/${honor_id}`),
  updateHonorInfo: (honor_id, data = {}) => request.put(`/honor/honor-info/${honor_id}`, data),
  deleteHonorInfo: (honor_id) => request.delete(`/honor/honor-info/${honor_id}`),
  
  getPersonalDetails: (params = {}) => request.get('/honor/personal-details', { params }),
  createPersonalDetail: (data = {}) => request.post('/honor/personal-details', data),
  getPersonalDetail: (detail_id) => request.get(`/honor/personal-details/${detail_id}`),
  updatePersonalDetail: (detail_id, data = {}) => request.put(`/honor/personal-details/${detail_id}`, data),
  deletePersonalDetail: (detail_id) => request.delete(`/honor/personal-details/${detail_id}`),
  
  getCollectiveDetails: (params = {}) => request.get('/honor/collective-details', { params }),
  createCollectiveDetail: (data = {}) => request.post('/honor/collective-details', data),
  getCollectiveDetail: (detail_id) => request.get(`/honor/collective-details/${detail_id}`),
  updateCollectiveDetail: (detail_id, data = {}) => request.put(`/honor/collective-details/${detail_id}`, data),
  deleteCollectiveDetail: (detail_id) => request.delete(`/honor/collective-details/${detail_id}`),
}