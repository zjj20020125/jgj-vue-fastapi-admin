<template>
  <div class="dashboard-container">
    <div class="page-header">
      <h2 class="page-title">项目总览</h2>
      <p class="page-subtitle">实时监控项目进度与任务状态</p>
    </div>

    <!-- 统计卡片区域 -->
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon project-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/>
          </svg>
        </div>
        <div class="stat-info">
          <p class="stat-value">{{ stats.total_projects }}</p>
          <p class="stat-label">项目总数</p>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon ongoing-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <circle cx="12" cy="12" r="10"/>
            <polyline points="12 6 12 12 16 14"/>
          </svg>
        </div>
        <div class="stat-info">
          <p class="stat-value">{{ categoryStats.ongoing_projects }}</p>
          <p class="stat-label">进行中项目</p>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon task-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
          </svg>
        </div>
        <div class="stat-info">
          <p class="stat-value">{{ stats.total_tasks }}</p>
          <p class="stat-label">任务总数</p>
        </div>
      </div>

      <div class="stat-card success">
        <div class="stat-icon success-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>
            <polyline points="22 4 12 14.01 9 11.01"/>
          </svg>
        </div>
        <div class="stat-info">
          <p class="stat-value">{{ stats.completion_rate }}%</p>
          <p class="stat-label">任务完成率</p>
        </div>
      </div>

      <div class="stat-card warning">
        <div class="stat-icon warning-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path d="M12 9v2m0 4h.01M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z"/>
          </svg>
        </div>
        <div class="stat-info">
          <p class="stat-value">{{ stats.abnormal_tasks }}</p>
          <p class="stat-label">异常任务</p>
        </div>
      </div>

      <div class="stat-card danger">
        <div class="stat-icon danger-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path d="M12 9v2m0 4h.01M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z"/>
          </svg>
        </div>
        <div class="stat-info">
          <p class="stat-value">{{ stats.delayed_tasks }}</p>
          <p class="stat-label">延期任务</p>
        </div>
      </div>
    </div>

    <!-- 图表区域 -->
    <div class="chart-section">
      <div class="chart-card">
        <h3 class="chart-title">项目状态分布</h3>
        <div class="category-chart">
          <div class="category-item">
            <div class="category-bar ongoing" :style="{ height: ongoingPercent + '%' }"></div>
            <span class="category-label">进行中</span>
            <span class="category-count">{{ categoryStats.ongoing_projects }}</span>
          </div>
          <div class="category-item">
            <div class="category-bar completed" :style="{ height: completedPercent + '%' }"></div>
            <span class="category-label">已结项</span>
            <span class="category-count">{{ categoryStats.completed_projects }}</span>
          </div>
          <div class="category-item">
            <div class="category-bar not-started" :style="{ height: notStartedPercent + '%' }"></div>
            <span class="category-label">未开始</span>
            <span class="category-count">{{ categoryStats.not_started_projects }}</span>
          </div>
        </div>
      </div>

      <div class="chart-card">
        <h3 class="chart-title">任务状态分布</h3>
        <div class="task-status-chart">
          <div v-for="(status, index) in taskStatusData" :key="index" class="task-status-item">
            <div class="status-bar" :style="{ width: getTaskStatusPercent(status.count) + '%' }" :class="getStatusClass(index)"></div>
            <div class="status-info">
              <span class="status-label">{{ status.status }}</span>
              <span class="status-count">{{ status.count }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="chart-section">
      <div class="chart-card">
        <h3 class="chart-title">项目经理负载 TOP5</h3>
        <div class="manager-list">
          <div v-for="(manager, index) in managerLoadData.slice(0, 5)" :key="manager.manager_name" class="manager-item">
            <span class="manager-rank" :class="getRankClass(index)">{{ index + 1 }}</span>
            <span class="manager-name">{{ manager.manager_name }}</span>
            <div class="manager-bar-wrapper">
              <div class="manager-bar" :style="{ width: getManagerBarWidth(manager.project_count) + '%' }"></div>
            </div>
            <span class="manager-count">{{ manager.project_count }} 个项目</span>
          </div>
        </div>
      </div>

      <div class="chart-card">
        <h3 class="chart-title">任务负责人任务量 TOP5</h3>
        <div class="customer-list">
          <div v-for="(customer, index) in customerData.slice(0, 5)" :key="customer.customer_name" class="customer-item">
            <div class="customer-info">
              <span class="customer-name">{{ customer.customer_name }}</span>
              <span class="customer-count">{{ customer.project_count }} 个任务</span>
            </div>
            <div class="customer-bar-wrapper">
              <div class="customer-bar" :style="{ width: getCustomerBarWidth(customer.project_count) + '%' }"></div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 数据表格区域 -->
    <div class="section-row">
      <div class="data-card">
        <div class="card-header">
          <h3 class="card-title">项目列表</h3>
          <span class="card-count">共 {{ projectList.total }} 个项目</span>
        </div>
        <div class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>项目名称</th>
                <th>项目经理</th>
                <th>任务数</th>
                <th>完成率</th>
                <th>状态</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="project in projectList.items" :key="project.id">
                <td class="project-name">{{ project.project_name }}</td>
                <td>{{ project.project_manager }}</td>
                <td>{{ project.task_count }}</td>
                <td>
                  <div class="progress-bar">
                    <div class="progress-fill" :style="{ width: project.completion_rate + '%' }" :class="getProgressClass(project.completion_rate)"></div>
                  </div>
                  <span class="progress-text">{{ project.completion_rate }}%</span>
                </td>
                <td>
                  <span class="status-badge" :class="getProjectStatusClass(project.project_status)">
                    {{ project.project_status }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div class="data-card">
        <div class="card-header">
          <h3 class="card-title">风险预警</h3>
          <span class="card-badge danger">异常：{{ stats.abnormal_tasks }}</span>
          <span class="card-badge warning">延期：{{ stats.delayed_tasks }}</span>
        </div>
        <div class="risk-list">
          <div v-for="task in riskTasks" :key="task.id" class="risk-item" :class="task.task_status === '异常' ? 'danger' : 'warning'">
            <div class="risk-header">
              <span class="risk-badge">{{ task.task_status }}</span>
              <span class="risk-project">{{ task.project_name }}</span>
            </div>
            <p class="risk-task">{{ task.task_name }}</p>
            <div class="risk-info">
              <span class="risk-owner">负责人：{{ task.task_owner }}</span>
              <span class="risk-progress">进度：{{ task.progress }}%</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import projectApi from '@/api/project'

const stats = ref({
  total_projects: 0,
  total_tasks: 0,
  completed_tasks: 0,
  delayed_tasks: 0,
  abnormal_tasks: 0,
  completion_rate: 0,
  avg_progress: 0
})

const categoryStats = ref({
  total_projects: 0,
  not_started_projects: 0,
  ongoing_projects: 0,
  completed_projects: 0
})

const taskStatusData = ref([])
const managerLoadData = ref([])
const customerData = ref([])

const projectList = ref({
  items: [],
  total: 0,
  page: 1,
  size: 8
})

const riskTasks = ref([])

// 计算百分比
const ongoingPercent = computed(() => {
  const total = categoryStats.value.total_projects || 1
  return (categoryStats.value.ongoing_projects / total) * 100
})

const completedPercent = computed(() => {
  const total = categoryStats.value.total_projects || 1
  return (categoryStats.value.completed_projects / total) * 100
})

const notStartedPercent = computed(() => {
  const total = categoryStats.value.total_projects || 1
  return (categoryStats.value.not_started_projects / total) * 100
})

function getTaskStatusPercent(count) {
  const total = taskStatusData.value.reduce((sum, item) => sum + item.count, 0) || 1
  return (count / total) * 100
}

function getManagerBarWidth(count) {
  const maxCount = Math.max(...managerLoadData.value.map(item => item.project_count), 1)
  return (count / maxCount) * 100
}

function getCustomerBarWidth(count) {
  const maxCount = Math.max(...customerData.value.map(item => item.project_count), 1)
  return (count / maxCount) * 100
}

function getProgressClass(rate) {
  if (rate >= 80) return 'success'
  if (rate >= 50) return 'warning'
  return 'danger'
}

function getStatusClass(index) {
  const classes = ['success', 'warning', 'info', 'danger']
  return classes[index] || 'info'
}

function getRankClass(index) {
  if (index === 0) return 'gold'
  if (index === 1) return 'silver'
  if (index === 2) return 'bronze'
  return ''
}

function getProjectStatusClass(status) {
  if (status === '进行中') return 'ongoing'
  if (status === '已结项' || status === '已完成') return 'completed'
  if (status === '未开始') return 'not-started'
  return 'info'
}

// 获取数据
async function getDashboardStats() {
  try {
    const response = await projectApi.getDashboardStats()
    if (response && response.data) {
      stats.value = response.data
    }
  } catch (error) {
    console.error('获取统计数据失败:', error)
  }
}

async function getProjectCategoryStats() {
  try {
    const response = await projectApi.getProjectCategoryStats()
    if (response && response.data) {
      categoryStats.value = response.data
    }
  } catch (error) {
    console.error('获取项目分类统计失败:', error)
  }
}

async function getTaskStatusDistribution() {
  try {
    const response = await projectApi.getTaskStatusDistribution()
    if (response && response.data) {
      taskStatusData.value = response.data
    }
  } catch (error) {
    console.error('获取任务状态分布失败:', error)
  }
}

async function getManagerLoad() {
  try {
    const response = await projectApi.getManagerLoadStats()
    if (response && response.data) {
      managerLoadData.value = response.data
    }
  } catch (error) {
    console.error('获取项目经理负载失败:', error)
  }
}

async function getCustomerDistribution() {
  try {
    const response = await projectApi.getCustomerDistribution()
    if (response && response.data) {
      customerData.value = response.data
    }
  } catch (error) {
    console.error('获取客户分布失败:', error)
  }
}

async function loadProjects() {
  try {
    const response = await projectApi.getProjectList({ page: 1, size: 8 })
    if (response && response.data) {
      projectList.value = response.data
    }
  } catch (error) {
    console.error('获取项目列表失败:', error)
  }
}

async function getRiskTasks() {
  try {
    const response = await projectApi.getRiskTasks(6)
    if (response && response.data) {
      riskTasks.value = response.data
    }
  } catch (error) {
    console.error('获取风险任务失败:', error)
  }
}

onMounted(() => {
  getDashboardStats()
  getProjectCategoryStats()
  getTaskStatusDistribution()
  getManagerLoad()
  getCustomerDistribution()
  loadProjects()
  getRiskTasks()
})
</script>

<style scoped>
.dashboard-container {
  padding: 20px;
  min-height: calc(100vh - 100px);
  background: #f5f7fa;
}

.page-header {
  margin-bottom: 24px;
  text-align: center;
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

.stats-grid {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.stat-card.success { border-left: 4px solid #10b981; }
.stat-card.warning { border-left: 4px solid #f59e0b; }
.stat-card.danger { border-left: 4px solid #ef4444; }

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 16px;
  color: #fff;
  font-size: 20px;
}

.project-icon { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
.ongoing-icon { background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); }
.task-icon { background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); }
.success-icon { background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); }
.warning-icon { background: linear-gradient(135deg, #fc4a1a 0%, #f7b733 100%); }
.danger-icon { background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%); }

.stat-icon svg {
  width: 24px;
  height: 24px;
  stroke-width: 2;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: #1f2937;
  margin: 0;
}

.stat-label {
  font-size: 12px;
  color: #6b7280;
  margin: 4px 0 0;
}

.chart-section {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 24px;
}

.chart-card {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.chart-title {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 20px;
}

.category-chart {
  display: flex;
  justify-content: space-around;
  align-items: flex-end;
  height: 200px;
}

.category-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex: 1;
}

.category-bar {
  width: 40px;
  border-radius: 8px 8px 0 0;
  transition: height 0.5s ease;
  min-height: 10px;
}

.category-bar.ongoing { background: linear-gradient(180deg, #43e97b 0%, #38f9d7 100%); }
.category-bar.completed { background: linear-gradient(180deg, #4facfe 0%, #00f2fe 100%); }
.category-bar.not-started { background: linear-gradient(180deg, #f093fb 0%, #f5576c 100%); }

.category-label {
  font-size: 12px;
  color: #6b7280;
  margin-top: 8px;
}

.category-count {
  font-size: 16px;
  font-weight: 700;
  color: #1f2937;
}

.task-status-chart {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.task-status-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.status-bar {
  height: 24px;
  border-radius: 6px;
  min-width: 40px;
  transition: width 0.3s ease;
}

.status-bar.success { background: linear-gradient(90deg, #10b981 0%, #059669 100%); }
.status-bar.warning { background: linear-gradient(90deg, #f59e0b 0%, #d97706 100%); }
.status-bar.info { background: linear-gradient(90deg, #3b82f6 0%, #2563eb 100%); }
.status-bar.danger { background: linear-gradient(90deg, #ef4444 0%, #dc2626 100%); }

.status-info {
  display: flex;
  justify-content: space-between;
  min-width: 120px;
}

.status-label {
  font-size: 13px;
  color: #6b7280;
}

.status-count {
  font-size: 14px;
  font-weight: 600;
  color: #1f2937;
}

.manager-list {
  display: flex;
  flex-direction: column;
}

.manager-item {
  display: flex;
  align-items: center;
  margin-bottom: 12px;
}

.manager-rank {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 600;
  margin-right: 12px;
}

.manager-rank.gold { background: linear-gradient(135deg, #fbbf24 0%, #f59e0b 100%); color: #fff; }
.manager-rank.silver { background: linear-gradient(135deg, #e5e7eb 0%, #9ca3af 100%); color: #fff; }
.manager-rank.bronze { background: linear-gradient(135deg, #d97706 0%, #b45309 100%); color: #fff; }
.manager-rank:not(.gold):not(.silver):not(.bronze) { background: #e5e7eb; color: #6b7280; }

.manager-name {
  width: 100px;
  font-size: 13px;
  color: #4b5563;
  margin-right: 12px;
}

.manager-bar-wrapper {
  flex: 1;
  height: 12px;
  background: #f3f4f6;
  border-radius: 6px;
  overflow: hidden;
  margin-right: 12px;
}

.manager-bar {
  height: 100%;
  background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
  border-radius: 6px;
  transition: width 0.3s ease;
}

.manager-count {
  font-size: 13px;
  font-weight: 600;
  color: #1f2937;
  width: 80px;
  text-align: right;
}

.customer-list {
  display: flex;
  flex-direction: column;
}

.customer-item {
  margin-bottom: 16px;
}

.customer-info {
  display: flex;
  justify-content: space-between;
  margin-bottom: 6px;
}

.customer-name {
  font-size: 13px;
  font-weight: 500;
  color: #4b5563;
}

.customer-count {
  font-size: 12px;
  color: #6b7280;
}

.customer-bar-wrapper {
  height: 10px;
  background: #f3f4f6;
  border-radius: 5px;
  overflow: hidden;
}

.customer-bar {
  height: 100%;
  background: linear-gradient(90deg, #10b981 0%, #059669 100%);
  border-radius: 5px;
  transition: width 0.3s ease;
}

.section-row {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 16px;
}

.data-card {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  overflow: hidden;
}

.card-header {
  display: flex;
  align-items: center;
  padding: 16px 24px;
  border-bottom: 1px solid #f3f4f6;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.card-count {
  font-size: 13px;
  color: #6b7280;
  margin-left: 12px;
}

.card-badge {
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;
  margin-left: 8px;
}

.card-badge.danger {
  background: #fee2e2;
  color: #dc2626;
}

.card-badge.warning {
  background: #fef3c7;
  color: #d97706;
}

.table-container {
  max-height: 350px;
  overflow-y: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th,
.data-table td {
  padding: 12px 24px;
  text-align: left;
  border-bottom: 1px solid #f3f4f6;
  font-size: 13px;
}

.data-table th {
  background: #f9fafb;
  font-weight: 600;
  color: #374151;
  position: sticky;
  top: 0;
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
  font-size: 12px;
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

.risk-list {
  padding: 16px;
}

.risk-item {
  padding: 12px;
  border-radius: 8px;
  margin-bottom: 12px;
  border-left: 4px solid;
}

.risk-item.danger {
  background: #fef2f2;
  border-color: #ef4444;
}

.risk-item.warning {
  background: #fffbeb;
  border-color: #f59e0b;
}

.risk-header {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
}

.risk-badge {
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 600;
  margin-right: 8px;
}

.risk-item.danger .risk-badge {
  background: #ef4444;
  color: #fff;
}

.risk-item.warning .risk-badge {
  background: #f59e0b;
  color: #fff;
}

.risk-project {
  font-size: 12px;
  color: #6b7280;
}

.risk-task {
  font-size: 14px;
  font-weight: 500;
  color: #1f2937;
  margin: 0 0 8px;
}

.risk-info {
  display: flex;
  gap: 16px;
  font-size: 12px;
  color: #6b7280;
}

@media (max-width: 1200px) {
  .stats-grid {
    grid-template-columns: repeat(3, 1fr);
  }
  
  .chart-section {
    grid-template-columns: 1fr;
  }
  
  .section-row {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>