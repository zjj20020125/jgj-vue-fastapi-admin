// 项目管理首页相关 API 接口
// 基于后端接口文档实现

import { request } from '@/utils'

export const projectApi = {
  // 1. 项目总览仪表盘相关 (新增)
  
  /**
   * 获取项目统计概览
   * GET /v1/projects/dashboard/stats
   */
  getDashboardStats: () => request.get('/projects/dashboard/stats'),
  
  /**
   * 获取任务状态分布
   * GET /v1/projects/dashboard/task-status
   */
  getTaskStatusDistribution: () => request.get('/projects/dashboard/task-status'),
  
  /**
   * 获取任务负责人排名
   * GET /v1/projects/dashboard/task-owners
   */
  getTaskOwnerRank: (limit = 10) => request.get('/projects/dashboard/task-owners', { params: { limit } }),
  
  /**
   * 获取项目分类统计
   * GET /v1/projects/dashboard/project-category-stats
   */
  getProjectCategoryStats: () => request.get('/projects/dashboard/project-category-stats'),
  
  /**
   * 获取项目经理负载统计
   * GET /v1/projects/dashboard/manager-load
   */
  getManagerLoadStats: () => request.get('/projects/dashboard/manager-load'),
  
  /**
   * 获取客户项目分布
   * GET /v1/projects/dashboard/customer-distribution
   */
  getCustomerDistribution: () => request.get('/projects/dashboard/customer-distribution'),
  
  /**
   * 获取异常任务负责人统计
   * GET /v1/projects/dashboard/abnormal-task-owner-stats
   */
  getAbnormalTaskOwnerStats: () => request.get('/projects/dashboard/abnormal-task-owner-stats'),
  
  /**
   * 获取风险任务列表
   * GET /v1/projects/dashboard/risk-tasks
   */
  getRiskTasks: (limit = 20) => request.get('/projects/dashboard/risk-tasks', { params: { limit } }),
  
  /**
   * 获取项目列表（支持分页）
   * GET /v1/projects/dashboard/project-list
   */
  getProjectList: (params = {}) => request.get('/projects/dashboard/project-list', { params }),
  
  /**
   * 获取项目子任务列表
   * GET /v1/projects/dashboard/project-tasks
   */
  getProjectTasks: (projectName) => request.get('/projects/dashboard/project-tasks', { params: { project_name: projectName } }),

  /**
   * 获取异常任务列表
   * GET /v1/projects/dashboard/abnormal-tasks
   */
  getAbnormalTasks: () => request.get('/projects/dashboard/abnormal-tasks'),

  /**
   * 获取工作台数据
   * GET /v1/projects/dashboard/workbench
   */
  getWorkbenchData: (userName) => request.get('/projects/dashboard/workbench', { params: { user_name: userName } }),

  /**
   * 更新任务信息
   * PUT /v1/projects/dashboard/project-task
   */
  updateProjectTask: (data) => request.put('/projects/dashboard/project-task', data),
  
  // 2. 原有项目统计相关（兼容旧接口）
  
  /**
   * 获取项目统计数据
   * GET /v1/projects/stats
   */
  getProjectStats: () => request.get('/projects/stats'),
  
  /**
   * 获取项目详细数据并自动分类
   * GET /v1/projects/detail
   */
  getProjectsDetail: () => request.get('/projects/detail'),
  
  /**
   * 获取项目详细列表（备用）
   * GET /v1/projects/details
   */
  getProjectDetails: (params = {}) => request.get('/projects/details', { params }),

  /**
   * 获取项目列表
   * GET /v1/projects/list
   */
  getProjectsList: () => request.get('/projects/list'),

  // 3. 任务统计相关
  
  /**
   * 获取任务统计数据
   * GET /v1/projects/task/stats
   */
  getTaskStats: () => request.get('/projects/task/stats'),
  
  /**
   * 分页获取任务列表
   * GET /v1/projects/task/list
   */
  getTaskList: (params = {}) => request.get('/projects/task/list', { params }),
  
  /**
   * 获取甘特图数据
   * GET /v1/projects/task/gantt
   */
  getTaskGanttData: (projectName) => {
    const params = projectName ? { project_name: projectName } : {};
    return request.get('/projects/task/gantt', { params });
  },
  
  // 4. 异常任务相关
  
  /**
   * 获取负责人异常任务详情
   * GET /v1/projects/owner-abnormal-tasks/{owner}
   */
  getOwnerAbnormalTasks: (owner, params = {}) => request.get(`/projects/owner-abnormal-tasks/${owner}`, { params }),
  
  // 5. 数据导入导出
  
  /**
   * 导入项目数据
   * POST /v1/projects/import
   */
  importProjects: (formData) => request.post('/projects/import', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  }),
  
  /**
   * 导出项目数据
   * POST /v1/projects/export
   */
  exportProjects: (projectIds = []) => {
    return request.post('/projects/export', { project_ids: projectIds }, {
      responseType: 'blob'
    });
  },
  
  // 6. 项目操作
  
  /**
   * 更新项目信息
   * PUT /v1/projects/{project_id}
   */
  updateProject: (projectId, data) => request.put(`/projects/${projectId}`, data),
  
  /**
   * 删除单个项目
   * DELETE /v1/projects/{project_id}
   */
  deleteProject: (projectId) => request.delete(`/projects/${projectId}`),
  
  /**
   * 批量删除项目
   * POST /v1/projects/batch-delete
   */
  batchDeleteProjects: (projectIds) => request.post('/projects/batch-delete', { project_ids: projectIds }),
  
  // 7. 其他辅助接口
  
  /**
   * 获取简化项目统计
   * GET /v1/projects/stats/simple
   */
  getSimpleProjectStats: () => request.get('/projects/stats/simple'),
  
  /**
   * 获取项目分类列表
   * GET /v1/projects/category/list
   */
  getProjectDetailList: (params) => request.get('/projects/category/list', { params }),
  
  /**
   * 获取项目状态分布（饼图数据）
   * GET /v1/projects/project/status/stats
   */
  getProjectStatusStats: () => request.get('/projects/project/status/stats'),
  
  /**
   * 获取图表数据（项目经理负载）
   * GET /v1/projects/project/manager/load/stats
   */
  getChartData: () => request.get('/projects/project/manager/load/stats'),
  
  /**
   * 按状态获取项目任务
   * GET /v1/projects/project/tasks/by-status/{status}
   */
  getProjectTasksByStatus: (status) => request.get(`/projects/project/tasks/by-status/${status}`),
};

export default projectApi;
