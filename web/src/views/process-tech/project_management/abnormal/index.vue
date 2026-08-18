<template>
  <div class="abnormal-container">
    <div class="page-header">
      <h2 class="page-title">异常任务</h2>
      <p class="page-subtitle">查看所有异常状态的子任务详细数据</p>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-bar">
      <div class="stat-item">
        <span class="stat-num">{{ abnormalTasks.length }}</span>
        <span class="stat-label">异常任务总数</span>
      </div>
    </div>

    <!-- 任务列表表格 -->
    <div class="table-container">
      <table class="data-table">
        <thead>
          <tr>
            <th>任务ID</th>
            <th>项目名称</th>
            <th>任务名称</th>
            <th>负责人</th>
            <th>状态</th>
            <th>进度</th>
            <th>计划开始</th>
            <th>计划完成</th>
            <th>实际开始</th>
            <th>实际完成</th>
            <th>备注</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="task in abnormalTasks" :key="task.task_id">
            <td>{{ task.task_id }}</td>
            <td class="project-name">{{ task.project_name }}</td>
            <td class="task-name">{{ task.task_name }}</td>
            <td>{{ task.task_owner || '-' }}</td>
            <td>
              <span class="status-badge danger">{{ task.task_status }}</span>
            </td>
            <td>
              <div class="progress-cell">
                <div class="progress-bar">
                  <div 
                    class="progress-fill danger" 
                    :style="{ width: task.progress + '%' }"
                  ></div>
                </div>
                <span class="progress-text">{{ task.progress }}%</span>
              </div>
            </td>
            <td>{{ formatDate(task.planned_start_date) }}</td>
            <td>{{ formatDate(task.planned_end_date) }}</td>
            <td>{{ formatDate(task.actual_start_date) }}</td>
            <td>{{ formatDate(task.actual_end_date) }}</td>
            <td class="remarks-cell">{{ task.remarks || '-' }}</td>
          </tr>
        </tbody>
      </table>

      <div class="empty-state" v-if="abnormalTasks.length === 0">
        <div class="empty-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
          </svg>
        </div>
        <p class="empty-text">暂无异常任务</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import projectApi from '@/api/project'

const abnormalTasks = ref([])

function formatDate(dateStr) {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return `${date.getFullYear()}/${date.getMonth() + 1}/${date.getDate()}`
}

async function loadAbnormalTasks() {
  try {
    const response = await projectApi.getAbnormalTasks()
    if (response && response.code === 200) {
      abnormalTasks.value = response.data || []
    }
  } catch (error) {
    console.error('获取异常任务失败:', error)
  }
}

onMounted(() => {
  loadAbnormalTasks()
})
</script>

<style scoped>
.abnormal-container {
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

.stats-bar {
  display: flex;
  gap: 16px;
  margin-bottom: 24px;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 24px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.stat-num {
  font-size: 28px;
  font-weight: 700;
  color: #ef4444;
}

.stat-label {
  font-size: 14px;
  color: #6b7280;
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

.data-table thead {
  background: #f9fafb;
}

.data-table th {
  padding: 14px 16px;
  text-align: left;
  font-size: 13px;
  font-weight: 600;
  color: #374151;
  border-bottom: 1px solid #e5e7eb;
}

.data-table td {
  padding: 12px 16px;
  font-size: 13px;
  color: #4b5563;
  border-bottom: 1px solid #f3f4f6;
}

.data-table tr:hover td {
  background: #f9fafb;
}

.project-name,
.task-name {
  font-weight: 500;
  color: #1f2937;
}

.status-badge {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;
}

.status-badge.danger {
  background: #fee2e2;
  color: #dc2626;
}

.progress-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.progress-bar {
  flex: 1;
  max-width: 80px;
  height: 6px;
  background: #e5e7eb;
  border-radius: 3px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  border-radius: 3px;
  transition: width 0.3s ease;
}

.progress-fill.danger {
  background: linear-gradient(90deg, #ef4444, #f87171);
}

.progress-text {
  font-size: 12px;
  color: #6b7280;
  min-width: 36px;
}

.remarks-cell {
  max-width: 150px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
}

.empty-icon {
  width: 64px;
  height: 64px;
  color: #d1d5db;
  margin-bottom: 16px;
}

.empty-icon svg {
  width: 100%;
  height: 100%;
  stroke-width: 1.5;
}

.empty-text {
  font-size: 14px;
  color: #9ca3af;
}
</style>