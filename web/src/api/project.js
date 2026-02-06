import { request } from '@/utils'

export default {
  // 获取项目列表（使用projects表）
  getProjectList: (params = {}) => request.get('/projects/', { params }),
  
  // 创建项目
  createProject: (data = {}) => request.post('/projects/', data),
  
  // 更新项目
  updateProject: (id, data = {}) => request.put(`/projects/${id}`, data),
  
  // 删除项目
  deleteProject: (id) => request.delete(`/projects/${id}`),
  
  // 获取单个项目
  getProjectById: (id) => request.get(`/projects/${id}`),
}