<template>
  <AppPage :show-footer="false">
    <div flex-1>
      <n-card rounded-10>
        <div flex items-center justify-between>
          <div flex items-center>
            <img rounded-full width="60" :src="userStore.avatar" />
            <div ml-10>
              <p text-20 font-semibold>
                {{ $t('views.workbench.text_hello', { username: userStore.name }) }}
              </p>
              <p mt-5 text-14 op-60>{{ $t('views.workbench.text_welcome') }}</p>
            </div>
          </div>
          <n-space :size="12" :wrap="false">
            <n-statistic v-for="item in statisticData" :key="item.id" v-bind="item"></n-statistic>
          </n-space>
        </div>
      </n-card>

      <!-- 项目经理项目列表 -->
      <n-card
        v-if="workbenchData.is_project_manager && workbenchData.projects.length > 0"
        :title="$t('views.workbench.label_managed_projects')"
        size="small"
        :segmented="true"
        mt-15
        rounded-10
      >
        <template #header-extra>
          <n-button text type="primary" @click="handleMoreProjects">{{ $t('views.workbench.label_more') }}</n-button>
        </template>
        
        <!-- 项目列表 -->
        <div flex flex-wrap justify-between>
          <n-card
            v-for="project in workbenchData.projects"
            :key="project.id"
            class="mb-10 mt-10 w-300 cursor-pointer"
            hover:card-shadow
            :title="project.project_name"
            size="small"
            @click="handleProjectClick(project)"
          >
            <div space-y-8>
              <p text-14>
                <span op-60>项目编号：</span>
                <span font-medium>{{ project.project_number || '未分配' }}</span>
              </p>
              <p text-14>
                <span op-60>计划周期：</span>
                <span>{{ formatDate(project.estimated_start_date) }} ~ {{ formatDate(project.estimated_completion_date) }}</span>
              </p>
              <p text-14>
                <span op-60>任务数：</span>
                <span>{{ project.task_count }} 个</span>
              </p>
              <p text-14>
                <span op-60>完成率：</span>
                <span>{{ project.completion_rate }}%</span>
              </p>
              <p text-14>
                <span op-60>项目状态：</span>
                <n-tag :type="getStatusType(project.project_status)" size="small">
                  {{ project.project_status || '未知' }}
                </n-tag>
              </p>
            </div>
          </n-card>
        </div>
      </n-card>

      <!-- 待完成任务列表 -->
      <n-card
        v-if="workbenchData.tasks.length > 0"
        :title="$t('views.workbench.label_pending_tasks')"
        size="small"
        :segmented="true"
        mt-15
        rounded-10
      >
        <template #header-extra>
          <span text-12 op-60>共 {{ workbenchData.tasks.length }} 项待完成任务</span>
        </template>
        
        <!-- 任务列表 -->
        <div class="task-list">
          <n-card
            v-for="task in workbenchData.tasks"
            :key="task.split_id"
            class="mb-8 cursor-pointer"
            hover:card-shadow
            size="small"
            @click="handleTaskClick(task)"
          >
            <div class="task-content">
              <div class="task-header">
                <span class="task-name">{{ task.task_name }}</span>
                <n-tag :type="getStatusType(task.task_status)" size="small">{{ task.task_status }}</n-tag>
              </div>
              <div class="task-info">
                <span class="project-label">{{ task.project_name }}</span>
                <span class="wbs-code" v-if="task.wbs_code">{{ task.wbs_code }}</span>
              </div>
              <div class="task-meta">
                <span class="meta-item">进度: {{ task.progress }}%</span>
                <span class="meta-item">截止: {{ formatDate(task.planned_end_date) }}</span>
              </div>
            </div>
          </n-card>
        </div>
      </n-card>

      <!-- 空状态提示 -->
      <n-card
        v-if="!workbenchData.is_project_manager && workbenchData.tasks.length === 0 && !loading"
        size="small"
        :segmented="true"
        mt-15
        rounded-10
      >
        <div text-center py-20 op-60>
          <p>暂无项目和任务数据</p>
        </div>
      </n-card>

      <!-- 加载状态 -->
      <n-card v-if="loading" size="small" :segmented="true" mt-15 rounded-10>
        <div flex justify-center py-20>
          <n-spin size="medium" />
        </div>
      </n-card>
    </div>
  </AppPage>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/store'
import { useI18n } from 'vue-i18n'
import { useMessage } from 'naive-ui'
import { projectApi } from '@/api/project'
import dayjs from 'dayjs'

const router = useRouter()
const message = useMessage()
const { t } = useI18n({ useScope: 'global' })
const userStore = useUserStore()

// 响应式数据
const loading = ref(false)
const workbenchData = ref({
  is_project_manager: false,
  projects: [],
  tasks: []
})

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  return dayjs(dateStr).format('YYYY-MM-DD')
}

// 获取状态标签类型
const getStatusType = (status) => {
  if (!status) return 'default'
  const statusMap = {
    '进行中': 'info',
    'in progress': 'info',
    '未开始': 'warning',
    'not started': 'warning',
    '已结项': 'success',
    'completed': 'success',
    '完成': 'success',
    '延期': 'error',
    'delayed': 'error',
    '异常': 'error',
    '异常处理中': 'error',
    '逾期': 'error',
  }
  return statusMap[status] || 'default'
}

// 统计数据
const statisticData = computed(() => [
  {
    id: 0,
    label: t('views.workbench.label_managed_projects'),
    value: workbenchData.value.projects.length.toString(),
  },
  {
    id: 1,
    label: t('views.workbench.label_pending_tasks'),
    value: workbenchData.value.tasks.length.toString(),
  },
  {
    id: 2,
    label: t('views.workbench.label_is_manager'),
    value: workbenchData.value.is_project_manager ? '是' : '否',
  },
])

// 获取工作台数据
const fetchWorkbenchData = async () => {
  loading.value = true
  try {
    // 获取当前登录用户的用户名
    const userName = userStore.name
    if (!userName) {
      console.warn('用户未登录')
      return
    }
    
    const res = await projectApi.getWorkbenchData(userName)
    if (res && res.code === 200 && res.data) {
      workbenchData.value = res.data
    }
  } catch (err) {
    console.error('获取工作台数据失败:', err)
    message.error('获取工作台数据失败')
  } finally {
    loading.value = false
  }
}

// 点击项目卡片
const handleProjectClick = (project) => {
  message.info(`查看项目：${project.project_name}`)
  // router.push(`/project/detail/${project.id}`)
}

// 点击任务卡片
const handleTaskClick = (task) => {
  message.info(`查看任务：${task.task_name}`)
}

// 查看更多项目
const handleMoreProjects = () => {
  router.push('/new-project/views/index')
}

// 组件挂载时获取数据
onMounted(() => {
  fetchWorkbenchData()
})
</script>

<style scoped>
.task-list {
  max-height: 500px;
  overflow-y: auto;
}

.task-content {
  padding: 8px 0;
}

.task-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.task-name {
  font-weight: 500;
  color: #1f2937;
}

.task-info {
  display: flex;
  gap: 12px;
  margin-bottom: 8px;
}

.project-label {
  font-size: 13px;
  color: #6b7280;
  padding: 2px 8px;
  background: #f3f4f6;
  border-radius: 4px;
}

.wbs-code {
  font-size: 12px;
  color: #9ca3af;
  font-family: monospace;
}

.task-meta {
  display: flex;
  gap: 16px;
}

.meta-item {
  font-size: 12px;
  color: #6b7280;
}
</style>
