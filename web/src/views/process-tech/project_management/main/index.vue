<template>
  <div class="project-detail-container">
    <div class="page-header">
      <button class="back-btn" @click="$router.push('/project-management/list')">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
          <path d="M15 19l-7-7 7-7"/>
        </svg>
        返回
      </button>
      <h2 class="page-title">{{ projectDetail.project_name }}</h2>
    </div>

    <div class="detail-content" v-if="projectDetail.id">
      <div class="info-section">
        <h3 class="section-title">项目基本信息</h3>
        <div class="info-grid">
          <div class="info-item">
            <span class="info-label">项目编号</span>
            <span class="info-value">{{ projectDetail.project_number }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">项目经理</span>
            <span class="info-value">{{ projectDetail.project_manager }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">计划开始</span>
            <span class="info-value">{{ formatDate(projectDetail.estimated_start_date) }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">计划完成</span>
            <span class="info-value">{{ formatDate(projectDetail.estimated_completion_date) }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">任务总数</span>
            <span class="info-value">{{ projectDetail.task_count }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">完成率</span>
            <span class="info-value">{{ projectDetail.completion_rate }}%</span>
          </div>
        </div>
      </div>

      <div class="progress-section">
        <h3 class="section-title">项目进度</h3>
        <div class="progress-display">
          <div class="progress-bar-large">
            <div 
              class="progress-fill-large" 
              :style="{ width: projectDetail.completion_rate + '%' }"
              :class="getStatusClass(projectDetail.completion_rate)"
            ></div>
          </div>
          <div class="progress-stats">
            <div class="stat-item">
              <span class="stat-value">{{ projectDetail.completion_rate }}%</span>
              <span class="stat-label">完成进度</span>
            </div>
            <div class="stat-item">
              <span class="stat-value">{{ completedTasks }}</span>
              <span class="stat-label">已完成任务</span>
            </div>
            <div class="stat-item">
              <span class="stat-value">{{ pendingTasks }}</span>
              <span class="stat-label">待完成任务</span>
            </div>
          </div>
        </div>
      </div>

      <div class="tasks-section">
        <div class="section-header">
          <h3 class="section-title">任务列表</h3>
          <span class="section-count">共 {{ taskList.length }} 个任务</span>
        </div>
        <div class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>任务ID</th>
                <th>任务名称</th>
                <th>负责人</th>
                <th>状态</th>
                <th>进度</th>
                <th>计划开始</th>
                <th>计划完成</th>
                <th>实际开始</th>
                <th>实际完成</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="task in taskList" :key="task.task_id">
                <td>{{ task.task_id }}</td>
                <td class="task-name">{{ task.task_name }}</td>
                <td>{{ task.task_owner || '-' }}</td>
                <td>
                  <span class="status-badge" :class="getTaskStatusClass(task.task_status)">
                    {{ task.task_status || '-' }}
                  </span>
                </td>
                <td>
                  <div class="progress-cell">
                    <div class="progress-bar">
                      <div 
                        class="progress-fill" 
                        :style="{ width: task.progress + '%' }"
                        :class="getStatusClass(task.progress)"
                      ></div>
                    </div>
                    <span class="progress-text">{{ task.progress }}%</span>
                  </div>
                </td>
                <td>{{ formatDate(task.planned_start_date) }}</td>
                <td>{{ formatDate(task.planned_end_date) }}</td>
                <td>{{ formatDate(task.actual_start_date) }}</td>
                <td>{{ formatDate(task.actual_end_date) }}</td>
                <td>
                  <button class="edit-btn" @click="openEditModal(task)">修改</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- 编辑弹窗 -->
      <div class="modal-overlay" v-if="showModal" @click="closeModal">
        <div class="modal-content" @click.stop>
          <div class="modal-header">
            <h3 class="modal-title">编辑任务</h3>
            <button class="modal-close" @click="closeModal">×</button>
          </div>
          <div class="modal-body">
            <div class="form-group">
              <label>任务名称</label>
              <input 
                v-model="editForm.task_name" 
                link 
                class="form-input"
                placeholder="请输入任务名称"
              />
            </div>
            <div class="form-group">
              <label>任务负责人</label>
              <input 
                v-model="editForm.task_owner" 
                link 
                class="form-input"
                placeholder="请输入负责人"
              />
            </div>
            <div class="form-group">
              <label>任务状态</label>
              <select v-model="editForm.task_status" class="form-select">
                <option value="未开始">未开始</option>
                <option value="进行中">进行中</option>
                <option value="完成">完成</option>
                <option value="已完成">已完成</option>
                <option value="延期">延期</option>
                <option value="异常">异常</option>
              </select>
            </div>
            <div class="form-group">
              <label>进度 (%)</label>
              <input 
                v-model.number="editForm.progress" 
                type="number" 
                class="form-input"
                min="0" 
                max="100"
                placeholder="请输入进度"
              />
            </div>
            <div class="form-row">
              <div class="form-group">
                <label>计划开始日期</label>
                <input 
                  v-model="editForm.planned_start_date" 
                  type="date" 
                  class="form-input"
                />
              </div>
              <div class="form-group">
                <label>计划完成日期</label>
                <input 
                  v-model="editForm.planned_end_date" 
                  type="date" 
                  class="form-input"
                />
              </div>
            </div>
            <div class="form-row">
              <div class="form-group">
                <label>实际开始日期</label>
                <input 
                  v-model="editForm.actual_start_date" 
                  type="date" 
                  class="form-input"
                />
              </div>
              <div class="form-group">
                <label>实际完成日期</label>
                <input 
                  v-model="editForm.actual_end_date" 
                  type="date" 
                  class="form-input"
                />
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button class="btn-cancel" @click="closeModal">取消</button>
            <button class="btn-save" @click="saveTask">保存</button>
          </div>
        </div>
      </div>
    </div>

    <div class="empty-state" v-else>
      <div class="empty-icon">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
          <path d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"/>
        </svg>
      </div>
      <p class="empty-text">请从项目列表中选择一个项目查看详情</p>
      <button class="empty-btn" @click="$router.push('/project-management/list')">
        返回项目列表
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import projectApi from '@/api/project'

const projectDetail = ref({
  id: null,
  project_name: '',
  project_number: '',
  project_manager: '',
  estimated_start_date: '',
  estimated_completion_date: '',
  task_count: 0,
  completion_rate: 0
})

const taskList = ref([])

const showModal = ref(false)
const editForm = ref({
  task_id: null,
  task_name: '',
  task_owner: '',
  task_status: '未开始',
  progress: 0,
  planned_start_date: '',
  planned_end_date: '',
  actual_start_date: '',
  actual_end_date: ''
})

const completedTasks = computed(() => {
  return Math.round((projectDetail.value.completion_rate / 100) * projectDetail.value.task_count)
})

const pendingTasks = computed(() => {
  return projectDetail.value.task_count - completedTasks.value
})

function getStatusClass(rate) {
  if (rate >= 80) return 'success'
  if (rate >= 50) return 'warning'
  return 'danger'
}

function getTaskStatusClass(status) {
  if (['完成', '已完成', '按时完成'].includes(status)) return 'success'
  if (status === '延期完成') return 'warning'
  if (status === '异常') return 'danger'
  return 'info'
}

function formatDate(dateStr) {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return `${date.getFullYear()}/${date.getMonth() + 1}/${date.getDate()}`
}

function formatDateTime(dateStr) {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return `${date.getFullYear()}/${date.getMonth() + 1}/${date.getDate()} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
}

function openEditModal(task) {
  editForm.value = {
    task_id: task.task_id,
    task_name: task.task_name,
    task_owner: task.task_owner || '',
    task_status: task.task_status || '未开始',
    progress: task.progress || 0,
    planned_start_date: task.planned_start_date || '',
    planned_end_date: task.planned_end_date || '',
    actual_start_date: task.actual_start_date || '',
    actual_end_date: task.actual_end_date || ''
  }
  showModal.value = true
}

function closeModal() {
  showModal.value = false
}

async function saveTask() {
  try {
    const response = await projectApi.updateProjectTask(editForm.value)
    if (response && response.code === 200) {
      alert('更新成功')
      closeModal()
      // 刷新任务列表
      loadTasks(projectDetail.value.project_name)
    } else {
      alert('更新失败: ' + (response?.msg || '未知错误'))
    }
  } catch (error) {
    console.error('更新任务失败:', error)
    alert('更新失败，请稍后重试')
  }
}

async function loadProjectDetail(projectId) {
  try {
    const response = await projectApi.getProjectList({ page: 1, size: 100 })
    if (response && response.data) {
      const projects = response.data.items
      const project = projects.find(p => p.id === parseInt(projectId))
      if (project) {
        projectDetail.value = project
        loadTasks(project.project_name)
      }
    }
  } catch (error) {
    console.error('获取项目详情失败:', error)
  }
}

async function loadTasks(projectName) {
  try {
    const response = await projectApi.getProjectTasks(projectName)
    if (response && response.data) {
      taskList.value = response.data
    }
  } catch (error) {
    console.error('获取任务列表失败:', error)
  }
}

onMounted(() => {
  const urlParams = new URLSearchParams(window.location.search)
  const projectId = urlParams.get('id')
  if (projectId) {
    loadProjectDetail(projectId)
  }
})
</script>

<style scoped>
.project-detail-container {
  padding: 20px;
  min-height: calc(100vh - 100px);
  background: #f5f7fa;
}

.page-header {
  display: flex;
  align-items: center;
  margin-bottom: 24px;
}

.back-btn {
  display: flex;
  align-items: center;
  padding: 8px 16px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  background: #fff;
  color: #374151;
  cursor: pointer;
  font-size: 14px;
  margin-right: 20px;
  transition: all 0.2s;
}

.back-btn:hover {
  background: #f3f4f6;
}

.back-btn svg {
  width: 18px;
  height: 18px;
  stroke-width: 2;
  margin-right: 6px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.detail-content {
  max-width: 1200px;
}

.info-section {
  background: #fff;
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 20px;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.info-item {
  display: flex;
  flex-direction: column;
}

.info-label {
  font-size: 13px;
  color: #6b7280;
  margin-bottom: 4px;
}

.info-value {
  font-size: 15px;
  font-weight: 500;
  color: #1f2937;
}

.progress-section {
  background: #fff;
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.progress-display {
  margin-top: 20px;
}

.progress-bar-large {
  height: 24px;
  background: #e5e7eb;
  border-radius: 12px;
  overflow: hidden;
  margin-bottom: 24px;
}

.progress-fill-large {
  height: 100%;
  border-radius: 12px;
  transition: width 0.5s ease;
}

.progress-fill-large.success { background: linear-gradient(90deg, #10b981 0%, #059669 100%); }
.progress-fill-large.warning { background: linear-gradient(90deg, #f59e0b 0%, #d97706 100%); }
.progress-fill-large.danger { background: linear-gradient(90deg, #ef4444 0%, #dc2626 100%); }

.progress-stats {
  display: flex;
  justify-content: space-around;
}

.stat-item {
  text-align: center;
}

.stat-value {
  display: block;
  font-size: 28px;
  font-weight: 700;
  color: #1f2937;
}

.stat-label {
  font-size: 13px;
  color: #6b7280;
}

.tasks-section {
  background: #fff;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.section-count {
  font-size: 13px;
  color: #6b7280;
}

.table-container {
  overflow-x: auto;
  max-height: 500px;
  overflow-y: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.data-table th,
.data-table td {
  padding: 12px 16px;
  text-align: left;
  border-bottom: 1px solid #f3f4f6;
  white-space: nowrap;
}

.data-table th {
  background: #f9fafb;
  font-weight: 600;
  color: #374151;
  position: sticky;
  top: 0;
  z-index: 10;
}

.data-table tbody tr:hover {
  background: #f9fafb;
}

.data-table .task-name {
  font-weight: 500;
  color: #1f2937;
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
}

.progress-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.progress-bar {
  width: 60px;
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

.progress-fill.success { background: #10b981; }
.progress-fill.warning { background: #f59e0b; }
.progress-fill.danger { background: #ef4444; }

.progress-text {
  font-size: 12px;
  color: #6b7280;
  min-width: 35px;
}

.status-badge {
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;
  display: inline-block;
}

.status-badge.success {
  background: #dcfce7;
  color: #16a34a;
}

.status-badge.warning {
  background: #fef3c7;
  color: #d97706;
}

.status-badge.danger {
  background: #fee2e2;
  color: #dc2626;
}

.status-badge.info {
  background: #dbeafe;
  color: #2563eb;
}

.edit-btn {
  padding: 6px 14px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 6px;
  color: #fff;
  font-size: 12px;
  cursor: pointer;
  transition: opacity 0.2s;
}

.edit-btn:hover {
  opacity: 0.9;
}

/* 弹窗样式 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: #fff;
  border-radius: 16px;
  width: 90%;
  max-width: 500px;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid #f3f4f6;
}

.modal-title {
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.modal-close {
  width: 32px;
  height: 32px;
  border: none;
  border-radius: 8px;
  background: #f3f4f6;
  color: #6b7280;
  font-size: 20px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.modal-close:hover {
  background: #e5e7eb;
}

.modal-body {
  padding: 24px;
}

.form-group {
  margin-bottom: 16px;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.form-group label {
  display: block;
  font-size: 13px;
  font-weight: 500;
  color: #374151;
  margin-bottom: 6px;
}

.form-input,
.form-select {
  width: 100%;
  padding: 10px 14px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s;
  box-sizing: border-box;
}

.form-input:focus,
.form-select:focus {
  border-color: #667eea;
}

.form-select {
  cursor: pointer;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 20px 24px;
  border-top: 1px solid #f3f4f6;
}

.btn-cancel {
  padding: 10px 24px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  background: #fff;
  color: #374151;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-cancel:hover {
  background: #f3f4f6;
}

.btn-save {
  padding: 10px 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 8px;
  color: #fff;
  font-size: 14px;
  cursor: pointer;
  transition: opacity 0.2s;
}

.btn-save:hover {
  opacity: 0.9;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
}

.empty-icon {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: #f3f4f6;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #9ca3af;
  margin-bottom: 20px;
}

.empty-icon svg {
  width: 40px;
  height: 40px;
  stroke-width: 1.5;
}

.empty-text {
  font-size: 16px;
  color: #6b7280;
  margin: 0 0 20px;
}

.empty-btn {
  padding: 12px 32px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 8px;
  color: #fff;
  font-size: 14px;
  cursor: pointer;
  transition: opacity 0.2s;
}

.empty-btn:hover {
  opacity: 0.9;
}

@media (max-width: 900px) {
  .info-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 600px) {
  .info-grid {
    grid-template-columns: 1fr;
  }
  
  .progress-stats {
    flex-direction: column;
    gap: 16px;
  }
}
</style>
