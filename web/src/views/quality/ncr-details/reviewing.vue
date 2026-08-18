<template>
  <CommonPage show-footer title="评审中NCR详情" title-center>
    <template #action>
      <NButton type="info" @click="refreshData">
        <TheIcon icon="material-symbols:refresh" :size="18" class="mr-2" />刷新
      </NButton>
      <NButton type="primary" @click="exportData" class="ml-2">
        <TheIcon icon="material-symbols:download" :size="18" class="mr-2" />导出
      </NButton>
    </template>
    
    <!-- 评审统计概览 -->
    <n-grid :cols="4" :x-gap="16" :y-gap="16" class="mb-4">
      <n-grid-item>
        <n-card title="待评审" size="small" class="stat-card pending">
          <div class="stat-value">{{ pendingCount }}</div>
          <div class="stat-trend trend-down">↓ {{ pendingChange }}%</div>
        </n-card>
      </n-grid-item>
      <n-grid-item>
        <n-card title="评审中" size="small" class="stat-card reviewing">
          <div class="stat-value">{{ reviewingCount }}</div>
          <div class="stat-trend trend-up">↑ {{ reviewingChange }}%</div>
        </n-card>
      </n-grid-item>
      <n-grid-item>
        <n-card title="已评审" size="small" class="stat-card reviewed">
          <div class="stat-value">{{ reviewedCount }}</div>
          <div class="stat-trend trend-up">↑ {{ reviewedChange }}%</div>
        </n-card>
      </n-grid-item>
      <n-grid-item>
        <n-card title="评审率" size="small" class="stat-card rate">
          <div class="stat-value">{{ reviewRate }}%</div>
          <div class="stat-label">总体评审完成度</div>
        </n-card>
      </n-grid-item>
    </n-grid>
    
    <!-- 评审流程状态 -->
    <n-card title="评审流程状态" size="small" class="mb-4">
      <n-steps :current="currentStep" vertical>
        <n-step title="提交评审" description="NCR已提交至评审系统">
          <template #icon>
            <TheIcon icon="material-symbols:upload" />
          </template>
        </n-step>
        <n-step title="专家评审" description="专业人员正在进行技术评审">
          <template #icon>
            <TheIcon icon="material-symbols:engineering" />
          </template>
        </n-step>
        <n-step title="管理层审批" description="等待管理层最终审批">
          <template #icon>
            <TheIcon icon="material-symbols:approval" />
          </template>
        </n-step>
        <n-step title="评审完成" description="评审流程已结束">
          <template #icon>
            <TheIcon icon="material-symbols:check-circle" />
          </template>
        </n-step>
      </n-steps>
    </n-card>
    
    <!-- 评审详情列表 -->
    <n-card title="评审中NCR列表" size="small">
      <template #header-extra>
        <n-space>
          <n-select 
            v-model:value="filterStatus" 
            :options="statusOptions" 
            placeholder="筛选状态"
            style="width: 120px;"
            @update:value="handleFilterChange"
          />
          <n-input 
            v-model:value="searchKeyword" 
            placeholder="搜索NCR编号或项目名称" 
            clearable
            style="width: 200px;"
            @keyup.enter="handleSearch"
          >
            <template #prefix>
              <TheIcon icon="material-symbols:search" />
            </template>
          </n-input>
          <n-button type="primary" @click="handleSearch">搜索</n-button>
        </n-space>
      </template>
      
      <n-data-table
        ref="$table"
        :columns="columns"
        :data="tableData"
        :loading="loading"
        :pagination="pagination"
        remote
        @update:page="handlePageChange"
        @update:page-size="handlePageSizeChange"
      />
    </n-card>
  </CommonPage>
</template>

<script setup>
import { ref, computed, onMounted, h } from 'vue'
import { 
  NButton, 
  NCard, 
  NGrid, 
  NGridItem, 
  NInput, 
  NSelect,
  NSpace, 
  NDataTable,
  NSteps,
  NStep,
  NTag,
  useMessage
} from 'naive-ui'
import CommonPage from '@/components/page/CommonPage.vue'
import TheIcon from '@/components/icon/TheIcon.vue'
import api from '@/api/jgjncr'

const $message = useMessage()

// 统计数据
const pendingCount = ref(0)
const reviewingCount = ref(0)
const reviewedCount = ref(0)
const reviewRate = ref(0)

// 趋势数据
const pendingChange = ref(0)
const reviewingChange = ref(0)
const reviewedChange = ref(0)

// 当前步骤
const currentStep = ref(1)

// 筛选和搜索
const filterStatus = ref(null)
const searchKeyword = ref('')
const loading = ref(false)

// 表格数据
const $table = ref(null)
const tableData = ref([])
const pagination = ref({
  page: 1,
  pageSize: 10,
  itemCount: 0,
  showSizePicker: true,
  pageSizes: [10, 20, 50, 100]
})

// 状态选项
const statusOptions = [
  { label: '待评审', value: 'pending' },
  { label: '评审中', value: 'reviewing' },
  { label: '已评审', value: 'reviewed' }
]

// 表格列定义
const columns = [
  {
    title: 'NCR编号',
    key: 'ncr_number',
    width: 120,
    fixed: 'left'
  },
  {
    title: '项目名称',
    key: 'project_name',
    width: 150
  },
  {
    title: '缺陷类型',
    key: 'defect_type',
    width: 120
  },
  {
    title: '评审状态',
    key: 'review_status',
    width: 100,
    render: (row) => {
      const statusConfig = {
        'pending': { type: 'warning', text: '待评审' },
        'reviewing': { type: 'info', text: '评审中' },
        'reviewed': { type: 'success', text: '已评审' }
      }
      const config = statusConfig[row.review_status] || { type: 'default', text: row.review_status }
      return h(NTag, { type: config.type }, { default: () => config.text })
    }
  },
  {
    title: '评审专家',
    key: 'review_expert',
    width: 100
  },
  {
    title: '提交时间',
    key: 'submit_time',
    width: 120,
    render: (row) => formatDate(row.submit_time)
  },
  {
    title: '预计完成',
    key: 'expected_completion',
    width: 120,
    render: (row) => formatDate(row.expected_completion)
  },
  {
    title: '紧急程度',
    key: 'urgency',
    width: 80,
    render: (row) => {
      const urgencyColors = {
        '紧急': 'error',
        '重要': 'warning',
        '一般': 'success'
      }
      return h(NTag, { type: urgencyColors[row.urgency] || 'default' }, { default: () => row.urgency })
    }
  },
  {
    title: '操作',
    key: 'actions',
    width: 150,
    fixed: 'right',
    render: (row) => [
      h(NButton, {
        size: 'small',
        type: 'primary',
        style: 'margin-right: 8px;',
        onClick: () => viewReviewDetail(row)
      }, { default: () => '查看详情' }),
      h(NButton, {
        size: 'small',
        type: 'info',
        onClick: () => participateReview(row)
      }, { default: () => '参与评审' })
    ]
  }
]

// 方法
async function loadData() {
  try {
    loading.value = true
    
    // 获取评审统计数据
    // 这里应该调用专门的评审统计API
    pendingCount.value = 15
    reviewingCount.value = 23
    reviewedCount.value = 60
    reviewRate.value = Math.round((reviewedCount.value / (pendingCount.value + reviewingCount.value + reviewedCount.value)) * 100)
    
    // 设置趋势数据（模拟）
    pendingChange.value = -5
    reviewingChange.value = 12
    reviewedChange.value = 8
    
    // 获取列表数据
    await loadTableData()
    
  } catch (error) {
    $message.error('数据加载失败: ' + error.message)
  } finally {
    loading.value = false
  }
}

async function loadTableData() {
  try {
    // 模拟数据 - 实际应该调用API
    const mockData = [
      {
        id: 1,
        ncr_number: 'NCR-202401001',
        project_name: '结构件A项目',
        defect_type: '尺寸偏差',
        review_status: 'reviewing',
        review_expert: '张工程师',
        submit_time: '2024-01-15',
        expected_completion: '2024-01-20',
        urgency: '紧急'
      },
      {
        id: 2,
        ncr_number: 'NCR-202401002',
        project_name: '结构件B项目',
        defect_type: '表面缺陷',
        review_status: 'pending',
        review_expert: '待分配',
        submit_time: '2024-01-16',
        expected_completion: '2024-01-22',
        urgency: '重要'
      }
    ]
    
    tableData.value = mockData
    pagination.value.itemCount = mockData.length
    
  } catch (error) {
    $message.error('列表数据加载失败: ' + error.message)
  }
}

function handleFilterChange() {
  pagination.value.page = 1
  loadTableData()
}

function handleSearch() {
  pagination.value.page = 1
  loadTableData()
}

function handlePageChange(page) {
  pagination.value.page = page
  loadTableData()
}

function handlePageSizeChange(pageSize) {
  pagination.value.pageSize = pageSize
  pagination.value.page = 1
  loadTableData()
}

function viewReviewDetail(row) {
  $message.info(`查看 ${row.ncr_number} 的评审详情`)
  // 实际应该跳转到详情页面或打开详情弹窗
}

function participateReview(row) {
  $message.success(`开始参与 ${row.ncr_number} 的评审`)
  // 实际应该打开评审界面
}

function refreshData() {
  loadData()
}

function exportData() {
  $message.success('评审数据导出功能开发中...')
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.stat-card {
  text-align: center;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  margin-bottom: 8px;
}

.stat-trend {
  font-size: 12px;
}

.stat-label {
  font-size: 12px;
  color: #666;
}

.trend-up {
  color: #00cc66;
}

.trend-down {
  color: #ff4d4f;
}

.pending {
  background: linear-gradient(135deg, #fbbc05 0%, #ea4335 100%) !important;
  color: white;
}

.reviewing {
  background: linear-gradient(135deg, #4285f4 0%, #fbbc05 100%) !important;
  color: white;
}

.reviewed {
  background: linear-gradient(135deg, #34a853 0%, #0f9d58 100%) !important;
  color: white;
}

.rate {
  background: linear-gradient(135deg, #9c27b0 0%, #673ab7 100%) !important;
  color: white;
}

.ml-2 {
  margin-left: 8px;
}

.mb-4 {
  margin-bottom: 16px;
}
</style>