<template>
  <CommonPage>
    <div class="p-20">
      <div class="flex justify-between items-center mb-20">
        <h2 class="text-xl font-bold">项目报告</h2>
        <div>
          <n-button type="primary" class="mr-10">生成报告</n-button>
          <n-button type="primary">导出报告</n-button>
        </div>
      </div>
      
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-20">
        <div class="rounded-8 p-20 bg-white shadow">
          <div class="flex items-center">
            <div class="p-10 rounded-full bg-primary bg-opacity-10 mr-15">
              <TheIcon icon="material-symbols:work" :size="24" class="text-primary" />
            </div>
            <div>
              <p class="text-24 font-bold">12</p>
              <p class="text-gray-500">总项目数</p>
            </div>
          </div>
        </div>
        
        <div class="rounded-8 p-20 bg-white shadow">
          <div class="flex items-center">
            <div class="p-10 rounded-full bg-success bg-opacity-10 mr-15">
              <TheIcon icon="material-symbols:check-circle" :size="24" class="text-success" />
            </div>
            <div>
              <p class="text-24 font-bold">3</p>
              <p class="text-gray-500">已完成</p>
            </div>
          </div>
        </div>
        
        <div class="rounded-8 p-20 bg-white shadow">
          <div class="flex items-center">
            <div class="p-10 rounded-full bg-warning bg-opacity-10 mr-15">
              <TheIcon icon="material-symbols:schedule" :size="24" class="text-warning" />
            </div>
            <div>
              <p class="text-24 font-bold">1</p>
              <p class="text-gray-500">逾期项目</p>
            </div>
          </div>
        </div>
      </div>
      
      <div class="rounded-8 p-20 bg-white shadow mb-20">
        <h3 class="text-lg font-bold mb-15">报告类型</h3>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div 
            v-for="report in reportTypes" 
            :key="report.id"
            class="border rounded-8 p-20 hover:border-primary cursor-pointer transition-colors"
            @click="viewReport(report.id)"
          >
            <div class="flex items-center mb-10">
              <div class="p-10 rounded-full mr-10" :class="report.colorClass">
                <TheIcon :icon="report.icon" :size="20" :class="report.textColor" />
              </div>
              <h4 class="text-lg font-bold">{{ report.title }}</h4>
            </div>
            <p class="text-gray-500 text-sm">{{ report.description }}</p>
          </div>
        </div>
      </div>
      
      <div class="rounded-8 p-20 bg-white shadow">
        <div class="flex justify-between items-center mb-15">
          <h3 class="text-lg font-bold">近期报告</h3>
          <n-button type="primary" size="small">查看全部</n-button>
        </div>
        
        <n-data-table
          :columns="columns"
          :data="reportData"
          :pagination="pagination"
        />
      </div>
    </div>
  </CommonPage>
</template>

<script setup>
import { h, ref } from 'vue'
import { NDataTable, NButton, NTag } from 'naive-ui'
import CommonPage from '@/components/page/CommonPage.vue'
import TheIcon from '@/components/icon/TheIcon.vue'

// 报告类型
const reportTypes = ref([
  {
    id: 1,
    title: '项目进度报告',
    description: '显示项目当前进度和完成情况',
    icon: 'material-symbols:timeline',
    colorClass: 'bg-blue-100',
    textColor: 'text-blue-500'
  },
  {
    id: 2,
    title: '资源使用报告',
    description: '分析项目资源使用情况',
    icon: 'material-symbols:workspaces-outline',
    colorClass: 'bg-green-100',
    textColor: 'text-green-500'
  },
  {
    id: 3,
    title: '成本分析报告',
    description: '项目成本支出和预算分析',
    icon: 'material-symbols:analytics',
    colorClass: 'bg-purple-100',
    textColor: 'text-purple-500'
  },
  {
    id: 4,
    title: '风险评估报告',
    description: '识别和评估项目风险',
    icon: 'material-symbols:warning',
    colorClass: 'bg-orange-100',
    textColor: 'text-orange-500'
  }
])

// 模拟报告数据
const reportData = ref([
  {
    id: 1,
    reportName: 'Q1季度项目进度报告',
    reportType: '进度报告',
    projectName: '结构件A项目',
    author: '张三',
    createdDate: '2023-03-31',
    status: '已发布'
  },
  {
    id: 2,
    reportName: '项目资源使用分析',
    reportType: '资源报告',
    projectName: '结构件B项目',
    author: '李四',
    createdDate: '2023-03-28',
    status: '草稿'
  },
  {
    id: 3,
    reportName: '项目成本预算分析',
    reportType: '成本报告',
    projectName: '结构件C项目',
    author: '王五',
    createdDate: '2023-03-25',
    status: '已发布'
  },
  {
    id: 4,
    reportName: '项目风险评估报告',
    reportType: '风险报告',
    projectName: '结构件D项目',
    author: '赵六',
    createdDate: '2023-03-20',
    status: '审核中'
  },
  {
    id: 5,
    reportName: '月度项目总结报告',
    reportType: '总结报告',
    projectName: '结构件E项目',
    author: '钱七',
    createdDate: '2023-03-15',
    status: '已发布'
  }
])

const columns = [
  {
    title: '报告名称',
    key: 'reportName',
    width: 200,
    ellipsis: { tooltip: true }
  },
  {
    title: '报告类型',
    key: 'reportType',
    width: 120
  },
  {
    title: '项目名称',
    key: 'projectName',
    width: 150
  },
  {
    title: '作者',
    key: 'author',
    width: 100
  },
  {
    title: '创建日期',
    key: 'createdDate',
    width: 120
  },
  {
    title: '状态',
    key: 'status',
    width: 100,
    render(row) {
      let type = 'info'
      if (row.status === '已发布') type = 'success'
      if (row.status === '草稿') type = 'warning'
      if (row.status === '审核中') type = 'primary'
      
      return h(NTag, { type, size: 'small' }, { default: () => row.status })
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

// 查看报告
const viewReport = (reportId) => {
  console.log('查看报告:', reportId)
  // 这里可以导航到具体的报告详情页面
}
</script>