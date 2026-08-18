<template>
  <div class="project-list-container">
    <div class="page-header">
      <h2 class="page-title">项目列表</h2>
      <p class="page-subtitle">浏览和管理所有项目</p>
    </div>

    <div class="search-bar">
      <input 
        link 
        v-model="searchKeyword" 
        placeholder="搜索项目名称..." 
        class="search-input"
        @keyup.enter="handleSearch"
      />
      <button class="search-btn" @click="handleSearch">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
          <path d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
        </svg>
      </button>
    </div>

    <div class="filter-tabs">
      <button 
        v-for="tab in filterTabs" 
        :key="tab.value"
        class="filter-tab"
        :class="{ active: activeFilter === tab.value }"
        @click="activeFilter = tab.value; handleSearch()"
      >
        {{ tab.label }}
      </button>
    </div>

    <div class="table-container">
      <table class="data-table">
        <thead>
          <tr>
            <th>项目编号</th>
            <th>项目名称</th>
            <th>项目经理</th>
            <th>任务数</th>
            <th>完成率</th>
            <th>项目状态</th>
            <th>预计完成日期</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="project in projectList.items" :key="project.id">
            <td>{{ project.project_number || '-' }}</td>
            <td class="project-name">{{ project.project_name }}</td>
            <td>{{ project.project_manager }}</td>
            <td>{{ project.task_count }}</td>
            <td>
              <div class="progress-bar">
                <div 
                  class="progress-fill" 
                  :style="{ width: project.completion_rate + '%' }"
                  :class="getStatusClass(project.completion_rate)"
                ></div>
              </div>
              <span class="progress-text">{{ project.completion_rate }}%</span>
            </td>
            <td>
              <span class="status-badge" :class="getProjectStatusClass(project.project_status)">
                {{ project.project_status }}
              </span>
            </td>
            <td>{{ formatDate(project.estimated_completion_date) }}</td>
            <td>
              <button class="action-btn" @click="viewProject(project.id)">查看详情</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="pagination" v-if="projectList.total > projectList.size">
      <button 
        class="page-btn" 
        :disabled="projectList.page <= 1"
        @click="loadProjects(projectList.page - 1)"
      >上一页</button>
      <span class="page-info">第 {{ projectList.page }} / {{ totalPages }} 页</span>
      <button 
        class="page-btn" 
        :disabled="projectList.page >= totalPages"
        @click="loadProjects(projectList.page + 1)"
      >下一页</button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import projectApi from '@/api/project'

const searchKeyword = ref('')
const activeFilter = ref('all')
const projectList = ref({
  items: [],
  total: 0,
  page: 1,
  size: 10
})

const filterTabs = [
  { label: '全部', value: 'all' },
  { label: '进行中', value: 'ongoing' },
  { label: '已结项', value: 'completed' },
  { label: '未开始', value: 'not_started' }
]

const totalPages = computed(() => Math.ceil(projectList.value.total / projectList.value.size))

function getStatusClass(rate) {
  if (rate >= 80) return 'success'
  if (rate >= 50) return 'warning'
  return 'danger'
}

function getProjectStatusClass(status) {
  if (status === '进行中') return 'ongoing'
  if (status === '已结项' || status === '已完成') return 'completed'
  if (status === '未开始') return 'not-started'
  return 'info'
}

function formatDate(dateStr) {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return `${date.getFullYear()}/${date.getMonth() + 1}/${date.getDate()}`
}

function viewProject(projectId) {
  window.location.href = `/project-management/main?id=${projectId}`
}

async function loadProjects(page = 1) {
  try {
    const response = await projectApi.getProjectList({ page, size: projectList.value.size })
    if (response && response.data) {
      projectList.value = response.data
    }
  } catch (error) {
    console.error('获取项目列表失败:', error)
  }
}

function handleSearch() {
  projectList.value.page = 1
  loadProjects(1)
}

onMounted(() => {
  loadProjects()
})
</script>

<style scoped>
.project-list-container {
  padding: 20px;
  min-height: calc(100vh - 100px);
  background: #f5f7fa;
}

.page-header {
  margin-bottom: 24px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.page-subtitle {
  font-size: 14px;
  color: #6b7280;
  margin: 8px 0 0;
}

.search-bar {
  display: flex;
  max-width: 400px;
  margin-bottom: 20px;
}

.search-input {
  flex: 1;
  padding: 12px 16px;
  border: 1px solid #d1d5db;
  border-radius: 8px 0 0 8px;
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s;
}

.search-input:focus {
  border-color: #667eea;
}

.search-btn {
  padding: 12px 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 0 8px 8px 0;
  color: #fff;
  cursor: pointer;
  transition: opacity 0.2s;
}

.search-btn:hover {
  opacity: 0.9;
}

.search-btn svg {
  width: 20px;
  height: 20px;
  stroke-width: 2;
}

.filter-tabs {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
}

.filter-tab {
  padding: 8px 20px;
  border: 1px solid #d1d5db;
  border-radius: 20px;
  background: #fff;
  font-size: 13px;
  color: #6b7280;
  cursor: pointer;
  transition: all 0.2s;
}

.filter-tab:hover {
  border-color: #667eea;
  color: #667eea;
}

.filter-tab.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-color: transparent;
  color: #fff;
}

.table-container {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  overflow: hidden;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th,
.data-table td {
  padding: 14px 20px;
  text-align: left;
  border-bottom: 1px solid #f3f4f6;
  font-size: 14px;
}

.data-table th {
  background: #f9fafb;
  font-weight: 600;
  color: #374151;
  position: sticky;
  top: 0;
}

.data-table tbody tr:hover {
  background: #f9fafb;
}

.project-name {
  font-weight: 500;
  color: #1f2937;
}

.progress-bar {
  width: 80px;
  height: 8px;
  background: #e5e7eb;
  border-radius: 4px;
  overflow: hidden;
  display: inline-block;
  vertical-align: middle;
}

.progress-fill {
  height: 100%;
  border-radius: 4px;
  transition: width 0.3s ease;
}

.progress-fill.success { background: #10b981; }
.progress-fill.warning { background: #f59e0b; }
.progress-fill.danger { background: #ef4444; }

.progress-text {
  margin-left: 8px;
  font-size: 13px;
  color: #6b7280;
}

.status-badge {
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;
}

.status-badge.ongoing {
  background: #dbeafe;
  color: #2563eb;
}

.status-badge.completed {
  background: #dcfce7;
  color: #16a34a;
}

.status-badge.not-started {
  background: #f3f4f6;
  color: #6b7280;
}

.status-badge.info {
  background: #fef3c7;
  color: #d97706;
}

.action-btn {
  padding: 6px 16px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 6px;
  color: #fff;
  font-size: 12px;
  cursor: pointer;
  transition: opacity 0.2s;
}

.action-btn:hover {
  opacity: 0.9;
}

.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: 30px;
}

.page-btn {
  padding: 10px 20px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  background: #fff;
  color: #374151;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s;
}

.page-btn:hover:not(:disabled) {
  background: #f3f4f6;
}

.page-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.page-info {
  margin: 0 20px;
  font-size: 14px;
  color: #6b7280;
}

@media (max-width: 768px) {
  .data-table th,
  .data-table td {
    padding: 10px 12px;
    font-size: 12px;
  }
  
  .progress-bar {
    width: 60px;
  }
}
</style>
