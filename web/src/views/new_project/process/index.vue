<template>
  <CommonPage>
    <div class="p-20">
      <div class="flex justify-between items-center mb-20">
        <h2 class="text-xl font-bold">项目进度</h2>
        <div>
          <n-button type="primary" class="mr-10">导出进度</n-button>
          <n-button type="primary">添加进度</n-button>
        </div>
      </div>
      
      <div class="mb-20">
        <div class="rounded-8 p-20 bg-white shadow">
          <h3 class="text-lg font-bold mb-15">项目进度概览</h3>
          
          <!-- 项目进度条 -->
          <div class="mb-20">
            <div class="flex justify-between mb-5">
              <span class="font-medium">结构件A项目</span>
              <span class="text-primary">85%</span>
            </div>
            <n-progress 
              type="line" 
              status="success" 
              :percentage="85" 
              indicator-placement="inside"
            />
          </div>
          
          <div class="mb-20">
            <div class="flex justify-between mb-5">
              <span class="font-medium">结构件B项目</span>
              <span class="text-primary">60%</span>
            </div>
            <n-progress 
              type="line" 
              status="success" 
              :percentage="60" 
              indicator-placement="inside"
            />
          </div>
          
          <div class="mb-20">
            <div class="flex justify-between mb-5">
              <span class="font-medium">结构件C项目</span>
              <span class="text-primary">30%</span>
            </div>
            <n-progress 
              type="line" 
              status="success" 
              :percentage="30" 
              indicator-placement="inside"
            />
          </div>
          
          <div class="mb-20">
            <div class="flex justify-between mb-5">
              <span class="font-medium">结构件D项目</span>
              <span class="text-primary">95%</span>
            </div>
            <n-progress 
              type="line" 
              status="success" 
              :percentage="95" 
              indicator-placement="inside"
            />
          </div>
        </div>
      </div>
      
      <div class="rounded-8 p-20 bg-white shadow">
        <h3 class="text-lg font-bold mb-15">详细进度列表</h3>
        
        <n-data-table
          :columns="columns"
          :data="progressData"
          :pagination="pagination"
        />
      </div>
    </div>
  </CommonPage>
</template>

<script setup>
import { h, ref } from 'vue'
import { NDataTable, NProgress, NButton, NTag } from 'naive-ui'
import CommonPage from '@/components/page/CommonPage.vue'
import TheIcon from '@/components/icon/TheIcon.vue'

// 模拟进度数据
const progressData = ref([
  {
    id: 1,
    projectName: '结构件A项目',
    progress: 85,
    status: '进行中',
    startDate: '2023-01-01',
    endDate: '2023-06-30',
   负责人: '张三'
  },
  {
    id: 2,
    projectName: '结构件B项目',
    progress: 60,
    status: '进行中',
    startDate: '2023-02-15',
    endDate: '2023-08-20',
   负责人: '李四'
  },
  {
    id: 3,
    projectName: '结构件C项目',
    progress: 30,
    status: '进行中',
    startDate: '2023-03-10',
    endDate: '2023-09-15',
   负责人: '王五'
  },
  {
    id: 4,
    projectName: '结构件D项目',
    progress: 95,
    status: '即将完成',
    startDate: '2023-01-15',
    endDate: '2023-05-30',
   负责人: '赵六'
  },
  {
    id: 5,
    projectName: '结构件E项目',
    progress: 15,
    status: '初期阶段',
    startDate: '2023-04-01',
    endDate: '2023-10-31',
   负责人: '钱七'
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
    title: '进度',
    key: 'progress',
    width: 150,
    render(row) {
      return h(NProgress, {
        type: 'line',
        status: 'success',
        percentage: row.progress,
        indicatorPlacement: 'inside'
      })
    }
  },
  {
    title: '状态',
    key: 'status',
    width: 100,
    render(row) {
      let type = 'info'
      if (row.status === '进行中') type = 'success'
      if (row.status === '即将完成') type = 'warning'
      if (row.status === '初期阶段') type = 'info'
      
      return h(NTag, { type, size: 'small' }, { default: () => row.status })
    }
  },
  {
    title: '开始日期',
    key: 'startDate',
    width: 120
  },
  {
    title: '结束日期',
    key: 'endDate',
    width: 120
  },
  {
    title: '负责人',
    key: '负责人',
    width: 100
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
</script>