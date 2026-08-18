<template>
  <CommonPage show-footer title="总NCR数量详情" title-center>
    <template #action>
      <NButton type="info" @click="refreshData">
        <TheIcon icon="material-symbols:refresh" :size="18" class="mr-2" />刷新
      </NButton>
      <NButton type="primary" @click="exportData" class="ml-2">
        <TheIcon icon="material-symbols:download" :size="18" class="mr-2" />导出
      </NButton>
    </template>
    
    <!-- 统计概览 -->
    <n-grid :cols="4" :x-gap="16" :y-gap="16" class="mb-4">
      <n-grid-item>
        <n-card title="今日新增" size="small" class="stat-card today">
          <div class="stat-value">{{ todayCount }}</div>
          <div class="stat-trend" :class="todayTrendClass">
            {{ todayTrendIcon }} {{ todayChange }}%
          </div>
        </n-card>
      </n-grid-item>
      <n-grid-item>
        <n-card title="本周新增" size="small" class="stat-card week">
          <div class="stat-value">{{ weekCount }}</div>
          <div class="stat-trend" :class="weekTrendClass">
            {{ weekTrendIcon }} {{ weekChange }}%
          </div>
        </n-card>
      </n-grid-item>
      <n-grid-item>
        <n-card title="本月新增" size="small" class="stat-card month">
          <div class="stat-value">{{ monthCount }}</div>
          <div class="stat-trend" :class="monthTrendClass">
            {{ monthTrendIcon }} {{ monthChange }}%
          </div>
        </n-card>
      </n-grid-item>
      <n-grid-item>
        <n-card title="总计" size="small" class="stat-card total">
          <div class="stat-value">{{ totalCount }}</div>
          <div class="stat-label">所有NCR记录</div>
        </n-card>
      </n-grid-item>
    </n-grid>
    
    <!-- 图表区域 -->
    <n-grid :cols="2" :x-gap="16" :y-gap="16" class="mb-4">
      <n-grid-item>
        <n-card title="NCR趋势分析" size="small">
          <div ref="trendChartRef" class="chart-wrapper"></div>
        </n-card>
      </n-grid-item>
      <n-grid-item>
        <n-card title="项目分布" size="small">
          <div ref="projectChartRef" class="chart-wrapper"></div>
        </n-card>
      </n-grid-item>
    </n-grid>
    
    <!-- 详细列表 -->
    <n-card title="NCR详细列表" size="small">
      <template #header-extra>
        <n-space>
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
import { ref, onMounted, nextTick, computed, h } from 'vue'
import { 
  NButton, 
  NCard, 
  NGrid, 
  NGridItem, 
  NInput, 
  NSpace, 
  NDataTable,
  useMessage
} from 'naive-ui'
import CommonPage from '@/components/page/CommonPage.vue'
import TheIcon from '@/components/icon/TheIcon.vue'
import * as echarts from 'echarts'
import api from '@/api/jgjncr'

const $message = useMessage()

// 图表引用
const trendChartRef = ref(null)
const projectChartRef = ref(null)
let trendChart = null
let projectChart = null

// 统计数据
const todayCount = ref(0)
const weekCount = ref(0)
const monthCount = ref(0)
const totalCount = ref(0)

// 趋势数据
const todayChange = ref(0)
const weekChange = ref(0)
const monthChange = ref(0)

// 搜索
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
    title: '产品名称',
    key: 'product_name',
    width: 150
  },
  {
    title: '缺陷类型',
    key: 'defect_type',
    width: 120
  },
  {
    title: '状态',
    key: 'status',
    width: 100,
    render: (row) => {
      const statusColors = {
        '待处理': 'warning',
        '处理中': 'info',
        '已完成': 'success',
        '关闭': 'default'
      }
      return h(NTag, { type: statusColors[row.status] || 'default' }, { default: () => row.status })
    }
  },
  {
    title: '优先级',
    key: 'priority',
    width: 80,
    render: (row) => {
      const priorityColors = {
        '高': 'error',
        '中': 'warning',
        '低': 'success'
      }
      return h(NTag, { type: priorityColors[row.priority] || 'default' }, { default: () => row.priority })
    }
  },
  {
    title: '创建时间',
    key: 'created_at',
    width: 120,
    render: (row) => formatDate(row.created_at)
  },
  {
    title: '操作',
    key: 'actions',
    width: 120,
    fixed: 'right',
    render: (row) => [
      h(NButton, {
        size: 'small',
        type: 'primary',
        onClick: () => viewDetail(row)
      }, { default: () => '查看详情' })
    ]
  }
]

// 计算属性
const todayTrendClass = computed(() => todayChange.value >= 0 ? 'trend-up' : 'trend-down')
const weekTrendClass = computed(() => weekChange.value >= 0 ? 'trend-up' : 'trend-down')
const monthTrendClass = computed(() => monthChange.value >= 0 ? 'trend-up' : 'trend-down')

const todayTrendIcon = computed(() => todayChange.value >= 0 ? '↑' : '↓')
const weekTrendIcon = computed(() => weekChange.value >= 0 ? '↑' : '↓')
const monthTrendIcon = computed(() => monthChange.value >= 0 ? '↑' : '↓')

// 方法
async function loadData() {
  try {
    loading.value = true
    
    // 获取统计数据
    const statsResponse = await api.getNcrStatistics()
    todayCount.value = statsResponse.today_count || 0
    weekCount.value = statsResponse.week_count || 0
    monthCount.value = statsResponse.month_count || 0
    totalCount.value = statsResponse.total_count || 0
    
    // 计算趋势变化
    todayChange.value = statsResponse.today_change || 0
    weekChange.value = statsResponse.week_change || 0
    monthChange.value = statsResponse.month_change || 0
    
    // 获取列表数据
    await loadTableData()
    
    // 初始化图表
    await nextTick()
    initCharts()
    
  } catch (error) {
    $message.error('数据加载失败: ' + error.message)
  } finally {
    loading.value = false
  }
}

async function loadTableData() {
  try {
    const params = {
      page: pagination.value.page,
      page_size: pagination.value.pageSize,
      search: searchKeyword.value
    }
    
    const response = await api.getNcrList(params)
    tableData.value = response.data || []
    pagination.value.itemCount = response.total || 0
  } catch (error) {
    $message.error('列表数据加载失败: ' + error.message)
  }
}

function initCharts() {
  // 趋势图表
  if (trendChartRef.value) {
    trendChart = echarts.init(trendChartRef.value)
    const option = {
      title: {
        text: 'NCR数量趋势',
        left: 'center',
        top: '5%'
      },
      tooltip: {
        trigger: 'axis'
      },
      xAxis: {
        type: 'category',
        data: ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
      },
      yAxis: {
        type: 'value'
      },
      series: [{
        data: [120, 200, 150, 80, 70, 110, 130],
        type: 'line',
        smooth: true,
        areaStyle: {}
      }]
    }
    trendChart.setOption(option)
  }
  
  // 项目分布图表
  if (projectChartRef.value) {
    projectChart = echarts.init(projectChartRef.value)
    const option = {
      title: {
        text: '项目分布',
        left: 'center',
        top: '5%'
      },
      tooltip: {
        trigger: 'item'
      },
      series: [{
        type: 'pie',
        radius: ['40%', '70%'],
        data: [
          { value: 335, name: '项目A' },
          { value: 310, name: '项目B' },
          { value: 234, name: '项目C' },
          { value: 135, name: '项目D' },
          { value: 1548, name: '其他' }
        ]
      }]
    }
    projectChart.setOption(option)
  }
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

function viewDetail(row) {
  // 跳转到详情页面或打开详情弹窗
  console.log('查看详情:', row)
}

function refreshData() {
  loadData()
}

function exportData() {
  $message.success('导出功能开发中...')
}

onMounted(() => {
  loadData()
  
  // 监听窗口大小变化
  window.addEventListener('resize', () => {
    trendChart?.resize()
    projectChart?.resize()
  })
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

.today {
  background: linear-gradient(135deg, #4285f4 0%, #34a853 100%) !important;
  color: white;
}

.week {
  background: linear-gradient(135deg, #fbbc05 0%, #ea4335 100%) !important;
  color: white;
}

.month {
  background: linear-gradient(135deg, #4285f4 0%, #fbbc05 100%) !important;
  color: white;
}

.total {
  background: linear-gradient(135deg, #34a853 0%, #0f9d58 100%) !important;
  color: white;
}

.chart-wrapper {
  width: 100%;
  height: 300px;
}

.ml-2 {
  margin-left: 8px;
}

.mb-4 {
  margin-bottom: 16px;
}
</style>