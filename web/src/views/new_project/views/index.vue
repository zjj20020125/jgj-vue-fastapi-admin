<template>
  <CommonPage>
    <div class="p-20">
      <div class="flex justify-between items-center mb-20">
        <h2 class="text-xl font-bold">项目视图</h2>
        <div>
          <n-select 
            v-model:value="currentView" 
            :options="viewOptions" 
            class="w-150 mr-10"
            @update:value="changeView"
          />
          <n-button type="primary">刷新视图</n-button>
        </div>
      </div>
      
      <div v-if="currentView === 'kanban'" class="rounded-8 p-20 bg-white shadow">
        <h3 class="text-lg font-bold mb-15">看板视图</h3>
        <div class="flex space-x-10 overflow-x-auto">
          <div v-for="stage in kanbanStages" :key="stage.id" class="w-300 flex-shrink-0">
            <div class="bg-gray-100 p-10 rounded-t-4">
              <h4 class="font-bold flex items-center">
                <span :class="stage.colorClass" class="w-3 h-3 rounded-full mr-5"></span>
                {{ stage.title }}
                <span class="ml-5 text-gray-500 text-sm">({{ stage.items.length }})</span>
              </h4>
            </div>
            <div class="bg-gray-50 min-h-400 rounded-b-4 p-10">
              <div 
                v-for="item in stage.items" 
                :key="item.id"
                class="bg-white rounded-4 p-15 mb-10 shadow-sm cursor-pointer hover:shadow-md transition-shadow"
              >
                <h5 class="font-bold mb-5">{{ item.title }}</h5>
                <p class="text-gray-600 text-sm mb-10">{{ item.description }}</p>
                <div class="flex justify-between items-center">
                  <n-tag size="small" :type="item.priorityTag">{{ item.priority }}</n-tag>
                  <div class="flex items-center">
                    <img :src="item.avatar" class="w-6 h-6 rounded-full mr-5" />
                    <span class="text-xs">{{ item.assignee }}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <div v-else-if="currentView === 'gantt'" class="rounded-8 p-20 bg-white shadow">
        <h3 class="text-lg font-bold mb-15">甘特图视图</h3>
        <div class="h-600 overflow-auto">
          <div class="text-center py-100 text-gray-500">
            <TheIcon icon="material-symbols:table-chart" :size="64" class="mx-auto mb-10 text-gray-300" />
            <p>甘特图视图（示意）</p>
            <p class="text-sm mt-5">项目时间轴和依赖关系可视化</p>
          </div>
        </div>
      </div>
      
      <div v-else-if="currentView === 'list'" class="rounded-8 p-20 bg-white shadow">
        <h3 class="text-lg font-bold mb-15">列表视图</h3>
        <n-data-table
          :columns="columns"
          :data="projectData"
          :pagination="pagination"
        />
      </div>
      
      <div v-else class="rounded-8 p-20 bg-white shadow">
        <h3 class="text-lg font-bold mb-15">日历视图</h3>
        <div class="h-600">
          <n-calendar 
            :value="currentDate"
            @update:value="handleChangeDate"
          >
            <template #default="{ year, month, date }">
              <div class="p-5 text-center" v-if="hasProjectOnDate(year, month, date)">
                <div class="w-2 h-2 bg-primary rounded-full mx-auto"></div>
              </div>
            </template>
          </n-calendar>
        </div>
      </div>
    </div>
  </CommonPage>
</template>

<script setup>
import { h, ref } from 'vue'
import { 
  NDataTable, 
  NButton, 
  NSelect, 
  NTag, 
  NCalendar,
  useMessage 
} from 'naive-ui'
import CommonPage from '@/components/page/CommonPage.vue'
import TheIcon from '@/components/icon/TheIcon.vue'

const $message = useMessage()

// 当前视图类型
const currentView = ref('kanban')

// 视图选项
const viewOptions = ref([
  { label: '看板视图', value: 'kanban' },
  { label: '甘特图', value: 'gantt' },
  { label: '列表视图', value: 'list' },
  { label: '日历视图', value: 'calendar' }
])

// 看板阶段
const kanbanStages = ref([
  {
    id: 1,
    title: '待处理',
    colorClass: 'bg-gray-500',
    items: [
      {
        id: 1,
        title: '结构件A项目',
        description: '完成初步设计和需求分析',
        priority: '高',
        priorityTag: 'error',
        assignee: '张三',
        avatar: 'https://avatars.githubusercontent.com/u/54677442?v=4'
      }
    ]
  },
  {
    id: 2,
    title: '进行中',
    colorClass: 'bg-blue-500',
    items: [
      {
        id: 2,
        title: '结构件B项目',
        description: '开发阶段，完成50%',
        priority: '中',
        priorityTag: 'warning',
        assignee: '李四',
        avatar: 'https://avatars.githubusercontent.com/u/54677442?v=4'
      },
      {
        id: 3,
        title: '结构件C项目',
        description: '测试阶段，等待反馈',
        priority: '高',
        priorityTag: 'error',
        assignee: '王五',
        avatar: 'https://avatars.githubusercontent.com/u/54677442?v=4'
      }
    ]
  },
  {
    id: 3,
    title: '测试中',
    colorClass: 'bg-yellow-500',
    items: [
      {
        id: 4,
        title: '结构件D项目',
        description: '功能测试，修复bug',
        priority: '中',
        priorityTag: 'warning',
        assignee: '赵六',
        avatar: 'https://avatars.githubusercontent.com/u/54677442?v=4'
      }
    ]
  },
  {
    id: 4,
    title: '已完成',
    colorClass: 'bg-green-500',
    items: [
      {
        id: 5,
        title: '结构件E项目',
        description: '项目完成，等待交付',
        priority: '低',
        priorityTag: 'success',
        assignee: '钱七',
        avatar: 'https://avatars.githubusercontent.com/u/54677442?v=4'
      }
    ]
  }
])

// 模拟项目数据（用于列表视图）
const projectData = ref([
  {
    id: 1,
    projectName: '结构件A项目',
    status: '待处理',
    progress: 0,
    startDate: '2023-04-01',
    endDate: '2023-09-30',
   负责人: '张三',
    priority: '高'
  },
  {
    id: 2,
    projectName: '结构件B项目',
    status: '进行中',
    progress: 50,
    startDate: '2023-03-15',
    endDate: '2023-08-20',
   负责人: '李四',
    priority: '中'
  },
  {
    id: 3,
    projectName: '结构件C项目',
    status: '进行中',
    progress: 30,
    startDate: '2023-03-20',
    endDate: '2023-09-15',
   负责人: '王五',
    priority: '高'
  },
  {
    id: 4,
    projectName: '结构件D项目',
    status: '测试中',
    progress: 90,
    startDate: '2023-02-01',
    endDate: '2023-07-31',
   负责人: '赵六',
    priority: '中'
  },
  {
    id: 5,
    projectName: '结构件E项目',
    status: '已完成',
    progress: 100,
    startDate: '2023-01-10',
    endDate: '2023-06-15',
   负责人: '钱七',
    priority: '低'
  }
])

const columns = [
  {
    title: '项目名称',
    key: 'projectName',
    width: 150,
    ellipsis: { tooltip: true }
  },
  {
    title: '状态',
    key: 'status',
    width: 100,
    render(row) {
      let type = 'info'
      if (row.status === '进行中') type = 'success'
      if (row.status === '已完成') type = 'success'
      if (row.status === '测试中') type = 'warning'
      if (row.status === '待处理') type = 'info'
      
      return h(NTag, { type, size: 'small' }, { default: () => row.status })
    }
  },
  {
    title: '进度',
    key: 'progress',
    width: 100,
    render(row) {
      return `${row.progress}%`
    }
  },
  {
    title: '开始日期',
    key: 'startDate',
    width: 100
  },
  {
    title: '结束日期',
    key: 'endDate',
    width: 100
  },
  {
    title: '负责人',
    key: '负责人',
    width: 100
  },
  {
    title: '优先级',
    key: 'priority',
    width: 100,
    render(row) {
      let type = 'info'
      if (row.priority === '高') type = 'error'
      if (row.priority === '中') type = 'warning'
      if (row.priority === '低') type = 'success'
      
      return h(NTag, { type, size: 'small' }, { default: () => row.priority })
    }
  },
  {
    title: '操作',
    key: 'actions',
    width: 150,
    render(row) {
      return [
        h(NButton, {
          size: 'small',
          type: 'primary',
          style: 'margin-right: 8px;'
        }, { default: () => '查看' }),
        h(NButton, {
          size: 'small',
          type: 'info'
        }, { default: () => '编辑' })
      ]
    }
  }
]

const pagination = ref({
  page: 1,
  pageSize: 10,
  showSizePicker: true,
  pageSizes: [10, 20, 30]
})

const currentDate = ref(new Date())

// 切换视图
const changeView = (value) => {
  currentView.value = value
  $message.success(`切换到${getViewName(value)}视图`)
}

// 获取视图名称
const getViewName = (value) => {
  const view = viewOptions.value.find(option => option.value === value)
  return view ? view.label.replace('视图', '') : ''
}

// 处理日期变化
const handleChangeDate = (value) => {
  currentDate.value = value
}

// 检查某日期是否有项目
const hasProjectOnDate = (year, month, date) => {
  // 简单模拟，实际应用中需要根据项目日期范围判断
  return date % 5 === 0 // 每月5日的倍数显示项目标记
}
</script>