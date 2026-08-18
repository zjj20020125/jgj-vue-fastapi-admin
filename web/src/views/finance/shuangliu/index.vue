<template>
  <div class="shuangliu-container">
    <div class="page-header">
      <div class="header-icon-wrapper">
        <component :is="headerIcon" class="header-icon" />
      </div>
      <div class="header-content">
        <h1 class="page-title">双流一致数据平台</h1>
        <p class="page-subtitle">实时监控生产异常，追踪处理进度，保障生产顺畅</p>
      </div>
    </div>

    <div class="section-nav-section">
      <div class="section-nav-tabs">
        <div
          v-for="section in sectionTypes"
          :key="section.section_type"
          class="nav-tab-item"
          :class="{ 'nav-tab-item--active': selectedSection === section.section_type }"
          @click="handleSectionNavClick(section.section_type)"
        >
          <span class="nav-tab-label">{{ section.section_type }}</span>
          <NTag
            v-if="section.count > 0"
            :type="getTagTypeByIndex(getSectionIndex(section.section_type))"
            size="small"
            round
            style="margin-left: 8px;"
          >
            {{ section.count }}
          </NTag>
        </div>
      </div>
    </div>

    <div class="overview-section">
      <div class="section-title-row">
        <div class="section-title-wrapper">
          <component :is="overviewIcon" class="section-icon" />
          <h2 class="section-title">{{ selectedSection }} - 统计概览</h2>
        </div>
        <NButton type="primary" @click="showImportModal = true" size="small">
          <template #icon>
            <NIcon><CloudUploadOutline /></NIcon>
          </template>
          导入异常数据
        </NButton>
      </div>
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-icon error-bg">
            <component :is="statIcons.total" />
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ currentSectionStats.total }}</div>
            <div class="stat-label">异常总数</div>
          </div>
          <div class="stat-trend">
            <component :is="currentSectionStats.total > 0 ? TrendCharts : Minus" class="trend-icon" />
            <span class="trend-text">全部</span>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon warning-bg">
            <component :is="statIcons.pending" />
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ currentSectionStats.pending }}</div>
            <div class="stat-label">待处理</div>
          </div>
          <div class="stat-trend">
            <component :is="currentSectionStats.pending > 0 ? Warning : Minus" class="trend-icon" />
            <span class="trend-text">{{ getPendingPercentSection }}%</span>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon info-bg">
            <component :is="statIcons.processing" />
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ currentSectionStats.processing }}</div>
            <div class="stat-label">处理中</div>
          </div>
          <div class="stat-trend">
            <component :is="Refresh" class="trend-icon" />
            <span class="trend-text">{{ getProcessingPercentSection }}%</span>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon success-bg">
            <component :is="statIcons.closed" />
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ currentSectionStats.closed }}</div>
            <div class="stat-label">已闭环</div>
          </div>
          <div class="stat-trend">
            <component :is="CircleCheck" class="trend-icon" />
            <span class="trend-text">{{ getClosedPercentSection }}%</span>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon danger-bg">
            <component :is="statIcons.urgent" />
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ currentSectionStats.urgent }}</div>
            <div class="stat-label">紧急异常</div>
          </div>
          <div class="stat-trend">
            <component :is="Timer" class="trend-icon" />
            <span class="trend-text">需优先</span>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon primary-bg">
            <component :is="statIcons.important" />
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ currentSectionStats.important }}</div>
            <div class="stat-label">重要异常</div>
          </div>
          <div class="stat-trend">
            <component :is="Star" class="trend-icon" />
            <span class="trend-text">关注</span>
          </div>
        </div>
      </div>
    </div>

    <div class="section-detail-section">
      <div class="section-title-row">
        <div class="section-title-wrapper">
          <component :is="detailIcon" class="section-icon" />
          <h2 class="section-title">{{ selectedSection }} - 详细数据</h2>
        </div>
        <NSpace size="small">
          <NInput
            v-model:value="sectionSearchParams.keyword"
            placeholder="搜索数据..."
            clearable
            style="width: 240px"
            @keyup.enter="handleSectionSearch"
          >
            <template #prefix>
              <NIcon><SearchOutline /></NIcon>
            </template>
          </NInput>
          <NButton type="primary" @click="handleSectionSearch" size="small">
            搜索
          </NButton>
          <NButton @click="handleSectionReset" size="small">
            重置
          </NButton>
        </NSpace>
      </div>
      <NDataTable
        :columns="sectionColumns"
        :data="sectionTableData"
        :loading="sectionLoading"
        :pagination="sectionPagination"
        remote
        :row-key="(row) => row.detail_id"
        striped
        bordered
        :max-height="500"
        @update:page="handleSectionPageChange"
        @update:page-size="handleSectionPageSizeChange"
      />
    </div>

    <NModal v-model:show="showDetailModal" preset="card" title="异常详情" style="width: 700px">
      <NDescriptions label-placement="left" bordered :column="2">
        <NDescriptionsItem label="异常类型">
          <NTag type="warning">{{ currentRecord?.exception_type }}</NTag>
        </NDescriptionsItem>
        <NDescriptionsItem label="异常等级">
          <NTag :type="getLevelType(currentRecord?.exception_level)">
            {{ currentRecord?.exception_level }}
          </NTag>
        </NDescriptionsItem>
        <NDescriptionsItem label="处理状态">
          <NTag :type="getStatusType(currentRecord?.handle_status)">
            {{ currentRecord?.handle_status }}
          </NTag>
        </NDescriptionsItem>
        <NDescriptionsItem label="单据编号">{{ currentRecord?.order_no }}</NDescriptionsItem>
        <NDescriptionsItem label="项目号">{{ currentRecord?.project_no }}</NDescriptionsItem>
        <NDescriptionsItem label="项目名称">{{ currentRecord?.project_name }}</NDescriptionsItem>
        <NDescriptionsItem label="工作中心">{{ currentRecord?.work_center_name }}</NDescriptionsItem>
        <NDescriptionsItem label="供应商">{{ currentRecord?.supplier_name }}</NDescriptionsItem>
        <NDescriptionsItem label="物料编码">{{ currentRecord?.material_code }}</NDescriptionsItem>
        <NDescriptionsItem label="物料名称">{{ currentRecord?.material_name }}</NDescriptionsItem>
        <NDescriptionsItem label="异常数量">{{ currentRecord?.exception_qty || '-' }}</NDescriptionsItem>
        <NDescriptionsItem label="异常天数">{{ currentRecord?.exception_days || '-' }}</NDescriptionsItem>
        <NDescriptionsItem label="确认日期">{{ currentRecord?.confirm_date || '-' }}</NDescriptionsItem>
        <NDescriptionsItem label="异常描述" :span="2">{{ currentRecord?.exception_desc || '无' }}</NDescriptionsItem>
        <NDescriptionsItem label="处理结果" :span="2">{{ currentRecord?.handle_result || '无' }}</NDescriptionsItem>
        <NDescriptionsItem label="数据来源">{{ currentRecord?.source_sheet }}</NDescriptionsItem>
        <NDescriptionsItem label="创建时间">{{ currentRecord?.create_time }}</NDescriptionsItem>
      </NDescriptions>
      <template #footer>
        <NSpace justify="end">
          <NButton @click="showDetailModal = false">关闭</NButton>
        </NSpace>
      </template>
    </NModal>

    <NModal v-model:show="showImportModal" preset="card" title="导入生产异常数据" style="width: 500px">
      <NSpace vertical size="medium">
        <div>
          <NButton
            type="primary"
            @click="triggerFileInput"
            :loading="importLoading"
          >
            <template #icon>
              <NIcon><CloudUploadOutline /></NIcon>
            </template>
            {{ importLoading ? '正在导入...' : '选择Excel文件' }}
          </NButton>
          <input
            ref="fileInputRef"
            type="file"
            accept=".xls,.xlsx"
            style="display: none"
            @change="handleFileChange"
          />
        </div>
        <NText type="info" size="small">
          支持 .xls 和 .xlsx 格式的Excel文件，请确保文件包含所需的字段列
        </NText>
      </NSpace>
      <template #footer>
        <NSpace justify="end">
          <NButton @click="showImportModal = false">关闭</NButton>
        </NSpace>
      </template>
    </NModal>

    <NModal v-model:show="showResultModal" preset="card" title="导入结果" style="width: 450px">
      <NSpace vertical size="small">
        <NAlert :type="importResult.success ? 'success' : 'error'" :title="importResult.success ? '导入成功' : '导入失败'">
          {{ importResult.message }}
        </NAlert>
        <NDescriptions label-placement="left" bordered :column="2" v-if="importResult.success">
          <NDescriptionsItem label="工作中心">
            <NTag type="success">{{ importResult.work_center_count }} 条</NTag>
          </NDescriptionsItem>
          <NDescriptionsItem label="供应商">
            <NTag type="success">{{ importResult.supplier_count }} 条</NTag>
          </NDescriptionsItem>
          <NDescriptionsItem label="物料">
            <NTag type="success">{{ importResult.material_count }} 条</NTag>
          </NDescriptionsItem>
          <NDescriptionsItem label="订单">
            <NTag type="success">{{ importResult.order_count }} 条</NTag>
          </NDescriptionsItem>
          <NDescriptionsItem label="异常明细" :span="2">
            <NTag type="success">{{ importResult.exception_count }} 条</NTag>
          </NDescriptionsItem>
          <NDescriptionsItem label="版块明细">
            <NTag type="success">{{ importResult.section_detail_count }} 条</NTag>
          </NDescriptionsItem>
        </NDescriptions>
      </NSpace>
      <template #footer>
        <NSpace justify="end">
          <NButton @click="showResultModal = false">确定</NButton>
        </NSpace>
      </template>
    </NModal>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick, computed } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { useMessage, NTag, NButton, NSpace, NAlert, NText, NInput } from 'naive-ui'
import {
  AlertCircleOutline,
  TimeOutline,
  CheckmarkCircleOutline,
  RefreshOutline,
  SearchOutline,
  CloudUploadOutline,
  EyeOutline,
  CreateOutline,
  TrashOutline,
} from '@vicons/ionicons5'
import {
  HomeFilled,
  PieChart,
  Document,
  Clock,
  Refresh,
  CircleCheck,
  WarnTriangleFilled,
  Timer,
  Star,
  TrendCharts,
  Minus,
  ShoppingCart,
  Stopwatch,
  Calendar,
  FolderOpened,
  Van,
  House,
  DocumentChecked,
  Link,
  List,
  Warning,
} from '@element-plus/icons-vue'
import productionApi from '@/api/production'

const message = useMessage()
const router = useRouter()
const loading = ref(false)
const showDetailModal = ref(false)
const currentRecord = ref(null)
const showImportModal = ref(false)
const showResultModal = ref(false)
const importLoading = ref(false)
const fileInputRef = ref(null)

const headerIcon = HomeFilled
const overviewIcon = PieChart
const chartsIcon = TrendCharts
const detailIcon = Document

const statIcons = {
  total: Warning,
  pending: Clock,
  processing: Refresh,
  closed: CircleCheck,
  urgent: WarnTriangleFilled,
  important: Star,
}

const importResult = ref({
  success: false,
  message: '',
  work_center_count: 0,
  supplier_count: 0,
  material_count: 0,
  order_count: 0,
  exception_count: 0,
  section_detail_count: 0
})

const statistics = ref({
  total: 0,
  pending: 0,
  processing: 0,
  closed: 0,
  urgent: 0,
  important: 0,
})

const getPendingPercentOverall = computed(() => {
  if (statistics.value.total === 0) return 0
  return ((statistics.value.pending / statistics.value.total) * 100).toFixed(1)
})

const getProcessingPercentOverall = computed(() => {
  if (statistics.value.total === 0) return 0
  return ((statistics.value.processing / statistics.value.total) * 100).toFixed(1)
})

const getClosedPercentOverall = computed(() => {
  if (statistics.value.total === 0) return 0
  return ((statistics.value.closed / statistics.value.total) * 100).toFixed(1)
})

const searchParams = ref({
  keyword: '',
})

const selectedSection = ref('齐套化领料异常')
const activeSectionTab = ref('齐套化领料异常')
const sectionTypes = ref([
  { section_type: '齐套化领料异常', count: 0, columns: [] },
  { section_type: '已开工超7天未完全领料', count: 0, columns: [] },
  { section_type: '华晟超生产周期未回异常', count: 0, columns: [] },
  { section_type: '生产订单关闭及时性', count: 0, columns: [] },
  { section_type: '超1个月委外未回', count: 0, columns: [] },
  { section_type: '采购收货单超2天未入库', count: 0, columns: [] },
  { section_type: '入库单审核及时性', count: 0, columns: [] },
  { section_type: '生产缺料清单', count: 0, columns: [] },
  { section_type: '前工序已完工后工序未及时开工', count: 0, columns: [] },
  { section_type: '后工序已完工前工序还未完工', count: 0, columns: [] },
])
const sectionLoading = ref(false)
const sectionTableData = ref([])
const sectionPagination = ref({
  page: 1,
  pageSize: 10,
  itemCount: 0,
  showSizePicker: true,
  pageSizes: [10, 20, 50, 100],
})
const sectionSearchParams = ref({
  keyword: '',
})

const sectionColumns = computed(() => {
  const currentSection = sectionTypes.value.find(s => s.section_type === selectedSection.value)
  if (!currentSection || !currentSection.columns) {
    return []
  }
  return currentSection.columns.map(col => ({
    title: col.title,
    key: col.key,
    width: col.width || 150,
    ellipsis: { tooltip: true },
    render: (row) => {
      const val = row.data?.[col.key]
      return val ?? '-'
    }
  }))
})

const filteredExceptionTypes = computed(() => {
  return exceptionTypes.value.filter(type => type.label === selectedSection.value)
})

const currentSectionStats = computed(() => {
  const currentType = exceptionTypes.value.find(type => type.label === selectedSection.value)
  if (currentType) {
    return {
      total: currentType.count || 0,
      pending: currentType.pending || 0,
      processing: currentType.processing || 0,
      closed: currentType.closed || 0,
      urgent: 0,
      important: 0,
    }
  }
  return {
    total: 0,
    pending: 0,
    processing: 0,
    closed: 0,
    urgent: 0,
    important: 0,
  }
})

const getPendingPercentSection = computed(() => {
  if (currentSectionStats.value.total === 0) return '0'
  return ((currentSectionStats.value.pending / currentSectionStats.value.total) * 100).toFixed(1)
})

const getProcessingPercentSection = computed(() => {
  if (currentSectionStats.value.total === 0) return '0'
  return ((currentSectionStats.value.processing / currentSectionStats.value.total) * 100).toFixed(1)
})

const getClosedPercentSection = computed(() => {
  if (currentSectionStats.value.total === 0) return '0'
  return ((currentSectionStats.value.closed / currentSectionStats.value.total) * 100).toFixed(1)
})

const loadSectionTypes = async () => {
  try {
    const response = await productionApi.getSectionTypes()
    if (response && response.data) {
      const apiData = response.data
      apiData.forEach(apiSection => {
        const existing = sectionTypes.value.find(s => s.section_type === apiSection.section_type)
        if (existing) {
          existing.count = apiSection.count
          existing.columns = apiSection.columns
        }
      })
      await loadSectionData()
    }
  } catch (error) {
    console.error('加载版块类型失败:', error)
  }
}

const loadSectionData = async () => {
  if (!activeSectionTab.value) return
  try {
    sectionLoading.value = true
    const params = {
      section_type: activeSectionTab.value,
      page: sectionPagination.value.page,
      page_size: sectionPagination.value.pageSize,
      ...sectionSearchParams.value,
    }
    Object.keys(params).forEach(key => {
      if (params[key] === null || params[key] === '') {
        delete params[key]
      }
    })
    const response = await productionApi.getSectionDetails(params)
    if (response) {
      sectionTableData.value = response.data || []
      sectionPagination.value.itemCount = response.total || 0
    }
  } catch (error) {
    console.error('加载版块详细数据失败:', error)
  } finally {
    sectionLoading.value = false
  }
}

const handleSectionSearch = () => {
  sectionPagination.value.page = 1
  loadSectionData()
}

const handleSectionReset = () => {
  sectionSearchParams.value.keyword = ''
  sectionPagination.value.page = 1
  loadSectionData()
}

const handleSectionPageChange = (page) => {
  sectionPagination.value.page = page
  loadSectionData()
}

const handleSectionPageSizeChange = (pageSize) => {
  sectionPagination.value.pageSize = pageSize
  sectionPagination.value.page = 1
  loadSectionData()
}

const handleSectionNavClick = async (value) => {
  selectedSection.value = value
  activeSectionTab.value = value
  sectionPagination.value.page = 1
  sectionSearchParams.value.keyword = ''
  await loadSectionData()
  await nextTick()
  initCharts()
}

const getSectionIndex = (sectionType) => {
  return sectionTypes.value.findIndex(s => s.section_type === sectionType)
}

const exceptionTypes = ref([
  { key: 'chart1', label: '齐套化领料异常', iconComponent: ShoppingCart, iconBgClass: 'icon-bg-purple', count: 0, pending: 0, processing: 0, closed: 0, chart: null },
  { key: 'chart2', label: '已开工超7天未完全领料', iconComponent: Stopwatch, iconBgClass: 'icon-bg-orange', count: 0, pending: 0, processing: 0, closed: 0, chart: null },
  { key: 'chart3', label: '华晟超生产周期未回异常', iconComponent: Calendar, iconBgClass: 'icon-bg-blue', count: 0, pending: 0, processing: 0, closed: 0, chart: null },
  { key: 'chart4', label: '生产订单关闭及时性', iconComponent: FolderOpened, iconBgClass: 'icon-bg-green', count: 0, pending: 0, processing: 0, closed: 0, chart: null },
  { key: 'chart5', label: '超1个月委外未回', iconComponent: Van, iconBgClass: 'icon-bg-cyan', count: 0, pending: 0, processing: 0, closed: 0, chart: null },
  { key: 'chart6', label: '采购收货单超2天未入库', iconComponent: House, iconBgClass: 'icon-bg-pink', count: 0, pending: 0, processing: 0, closed: 0, chart: null },
  { key: 'chart7', label: '入库单审核及时性', iconComponent: DocumentChecked, iconBgClass: 'icon-bg-teal', count: 0, pending: 0, processing: 0, closed: 0, chart: null },
  { key: 'chart8', label: '生产缺料清单', iconComponent: WarnTriangleFilled, iconBgClass: 'icon-bg-red', count: 0, pending: 0, processing: 0, closed: 0, chart: null },
  { key: 'chart9', label: '前工序已完工后工序未及时开工', iconComponent: Link, iconBgClass: 'icon-bg-indigo', count: 0, pending: 0, processing: 0, closed: 0, chart: null },
  { key: 'chart10', label: '后工序已完工前工序还未完工', iconComponent: List, iconBgClass: 'icon-bg-yellow', count: 0, pending: 0, processing: 0, closed: 0, chart: null },
])

const pieChartRefs = ref([])

function getTypeTagType(index) {
  const types = ['info', 'success', 'warning', 'error', 'info', 'success', 'warning', 'error', 'info', 'success']
  return types[index % types.length]
}

function getTagTypeByIndex(index) {
  const types = ['info', 'success', 'warning', 'error', 'info', 'success', 'warning', 'error', 'info', 'success']
  return types[index % types.length]
}

function getPendingPercent(type) {
  if (type.count === 0) return 0
  return (type.pending / type.count) * 100
}

function getProcessingPercent(type) {
  if (type.count === 0) return 0
  return (type.processing / type.count) * 100
}

function getClosedPercent(type) {
  if (type.count === 0) return 0
  return (type.closed / type.count) * 100
}

const loadOverviewData = async () => {
  try {
    const response = await productionApi.getOverview()
    if (response && response.data) {
      statistics.value = {
        total: response.data.total_exceptions || 0,
        pending: response.data.pending_count || 0,
        processing: response.data.processing_count || 0,
        closed: response.data.closed_count || 0,
        urgent: response.data.urgent_count || 0,
        important: response.data.important_count || 0,
      }
    }
  } catch (error) {
    console.error('加载概览数据失败:', error)
    message.error('加载概览数据失败')
  }
}

const loadExceptionTypeStats = async () => {
  try {
    const response = await productionApi.getExceptionTypeStats()
    if (response && response.data) {
      const stats = response.data
      const typeNameMap = {
        '齐套化领料异常': 'chart1',
        '已开工超7天未完全领料': 'chart2',
        '华晟超生产周期未回异常': 'chart3',
        '生产订单关闭及时性': 'chart4',
        '超1个月委外未回': 'chart5',
        '采购收货单超2天未入库': 'chart6',
        '入库单审核及时性': 'chart7',
        '生产缺料清单': 'chart8',
        '前工序已完工后工序未及时开工': 'chart9',
        '后工序已完工前工序还未完工': 'chart10',
      }
      
      stats.forEach(stat => {
        const typeKey = typeNameMap[stat.exception_type]
        if (typeKey) {
          const type = exceptionTypes.value.find(t => t.key === typeKey)
          if (type) {
            type.count = stat.count || 0
            type.pending = stat.pending_count || 0
            type.processing = stat.processing_count || 0
            type.closed = stat.closed_count || 0
          }
        }
      })
    }
  } catch (error) {
    console.error('加载异常类型统计失败:', error)
  }
}

const triggerFileInput = () => {
  fileInputRef.value?.click()
}

const handleFileChange = async (event) => {
  const file = event.target.files?.[0]
  if (!file) return

  const fileExt = file.name.split('.').pop().toLowerCase()
  if (!['xls', 'xlsx'].includes(fileExt)) {
    message.error('只支持Excel文件(.xls, .xlsx)')
    return
  }

  importLoading.value = true
  try {
    const response = await productionApi.importData(file)
    if (response && response.data) {
      const result = response.data
      importResult.value = {
        success: result.success || true,
        message: result.message || '导入成功',
        work_center_count: result.work_center_count || 0,
        supplier_count: result.supplier_count || 0,
        material_count: result.material_count || 0,
        order_count: result.order_count || 0,
        exception_count: result.exception_count || 0,
        section_detail_count: result.section_detail_count || 0
      }
      showImportModal.value = false
      showResultModal.value = true
      await loadOverviewData()
      await loadExceptionTypeStats()
      await loadSectionTypes()
      await nextTick()
      initCharts()
    }
  } catch (error) {
    console.error('导入失败:', error)
    message.error(`导入失败：${error.message || '未知错误'}`)
  } finally {
    importLoading.value = false
    event.target.value = ''
  }
}

const initCharts = () => {
  exceptionTypes.value.forEach((type, index) => {
    const chartContainer = pieChartRefs.value[index]
    
    if (!chartContainer) {
      console.warn(`Chart container not found for ${type.key}`)
      return
    }
    
    if (type.chart) {
      type.chart.dispose()
    }
    
    type.chart = echarts.init(chartContainer)
    
    const chartColors = {
      'icon-bg-purple': ['#8b5cf6', '#a78bfa', '#c4b5fd'],
      'icon-bg-orange': ['#f97316', '#fb923c', '#fdba74'],
      'icon-bg-blue': ['#3b82f6', '#60a5fa', '#93c5fd'],
      'icon-bg-green': ['#10b981', '#34d399', '#6ee7b7'],
      'icon-bg-cyan': ['#06b6d4', '#22d3ee', '#67e8f9'],
      'icon-bg-pink': ['#ec4899', '#f472b6', '#f9a8d4'],
      'icon-bg-teal': ['#14b8a6', '#2dd4bf', '#5eead4'],
      'icon-bg-red': ['#ef4444', '#f87171', '#fca5a5'],
      'icon-bg-indigo': ['#6366f1', '#818cf8', '#a5b4fc'],
      'icon-bg-yellow': ['#eab308', '#facc15', '#fde047'],
    }
    
    const colors = chartColors[type.iconBgClass] || ['#ef4444', '#f59e0b', '#10b981']
    
    const option = {
      tooltip: {
        trigger: 'item',
        formatter: '{b}: {c} ({d}%)',
      },
      series: [
        {
          name: type.label,
          type: 'pie',
          radius: ['50%', '75%'],
          center: ['50%', '50%'],
          avoidLabelOverlap: false,
          itemStyle: {
            borderRadius: 6,
            borderColor: '#fff',
            borderWidth: 3,
          },
          label: {
            show: false,
            position: 'center',
          },
          emphasis: {
            label: {
              show: true,
              fontSize: 18,
              fontWeight: 'bold',
              formatter: '{b}\n{c}',
            },
          },
          labelLine: {
            show: false,
          },
          data: [
            { value: type.pending, name: '未处理', itemStyle: { color: colors[0] } },
            { value: type.processing, name: '处理中', itemStyle: { color: colors[1] } },
            { value: type.closed, name: '已闭环', itemStyle: { color: colors[2] } },
          ],
        },
      ],
    }
    
    type.chart.setOption(option)
  })
}

const handleResize = () => {
  exceptionTypes.value.forEach(type => {
    if (type.chart) {
      type.chart.resize()
    }
  })
}

onMounted(async () => {
  await loadOverviewData()
  await loadExceptionTypeStats()
  await loadSectionTypes()
  await nextTick()
  initCharts()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  exceptionTypes.value.forEach(type => {
    if (type.chart) {
      type.chart.dispose()
    }
  })
})
</script>

<style scoped>
.shuangliu-container {
  padding: 24px;
  min-height: 100vh;
  background: linear-gradient(135deg, #f0f4f8 0%, #e8ecf0 50%, #f5f7fa 100%);
  background-size: 400% 400%;
  animation: gradientShift 15s ease infinite;
}

@keyframes gradientShift {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

.page-header {
  margin-bottom: 28px;
  display: flex;
  align-items: center;
  gap: 20px;
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  padding: 28px 32px;
  border-radius: 24px;
  box-shadow: 0 8px 32px rgba(99, 102, 241, 0.12);
  position: relative;
  overflow: hidden;
}

.page-header::before {
  content: '';
  position: absolute;
  top: -50%;
  right: -20%;
  width: 300px;
  height: 300px;
  background: radial-gradient(circle, rgba(99, 102, 241, 0.08) 0%, transparent 70%);
  border-radius: 50%;
}

.header-icon-wrapper {
  width: 72px;
  height: 72px;
  border-radius: 20px;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #a855f7 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: 0 8px 24px rgba(99, 102, 241, 0.35);
  animation: iconPulse 3s ease-in-out infinite;
}

@keyframes iconPulse {
  0%, 100% { transform: scale(1); box-shadow: 0 8px 24px rgba(99, 102, 241, 0.35); }
  50% { transform: scale(1.05); box-shadow: 0 12px 32px rgba(99, 102, 241, 0.45); }
}

.header-icon {
  width: 40px;
  height: 40px;
  color: white;
}

.header-content {
  flex: 1;
  position: relative;
  z-index: 1;
}

.page-title {
  font-size: 32px;
  font-weight: 800;
  color: #1e293b;
  margin: 0 0 8px 0;
  letter-spacing: -0.5px;
  background: linear-gradient(135deg, #1e293b 0%, #475569 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.page-subtitle {
  font-size: 15px;
  color: #64748b;
  margin: 0;
  font-weight: 500;
}

.section-nav-section {
  margin-bottom: 24px;
}

.section-nav-tabs {
  background: white;
  border-radius: 16px;
  padding: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.nav-tab-item {
  display: inline-flex;
  align-items: center;
  padding: 10px 20px;
  border-radius: 12px;
  font-weight: 600;
  font-size: 14px;
  cursor: pointer;
  background: #f1f5f9;
  color: #475569;
  transition: all 0.3s ease;
  border: 1px solid transparent;
  white-space: nowrap;
}

.nav-tab-item:hover {
  background: rgba(99, 102, 241, 0.08);
  color: #6366f1;
}

.nav-tab-item--active {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%) !important;
  color: white !important;
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
}

.nav-tab-item--active .nav-tab-label {
  color: white !important;
}

.nav-tab-label {
  font-size: 14px;
}

.nav-tab-item--active .n-tag {
  background: rgba(255, 255, 255, 0.25) !important;
  border-color: rgba(255, 255, 255, 0.3) !important;
  color: white !important;
}

.overview-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.section-title-wrapper {
  display: flex;
  align-items: center;
  gap: 12px;
}

.section-icon {
  width: 28px;
  height: 28px;
  color: #6366f1;
}

.section-title {
  font-size: 22px;
  font-weight: 700;
  color: #1e293b;
  margin: 0;
  background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.overview-section {
  margin-bottom: 28px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 20px;
}

.stat-card {
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  border-radius: 20px;
  padding: 28px;
  display: flex;
  flex-direction: column;
  gap: 14px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
  transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
  border: 1px solid rgba(255, 255, 255, 0.9);
  position: relative;
  overflow: hidden;
}

.stat-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, transparent 0%, rgba(99, 102, 241, 0.3) 50%, transparent 100%);
  opacity: 0;
  transition: opacity 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 16px 48px rgba(0, 0, 0, 0.12);
}

.stat-card:hover::before {
  opacity: 1;
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
  transition: transform 0.3s ease;
}

.stat-card:hover .stat-icon {
  transform: scale(1.1) rotate(5deg);
}

.stat-icon.error-bg {
  background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
  color: #dc2626;
  box-shadow: 0 4px 16px rgba(220, 38, 38, 0.15);
}

.stat-icon.warning-bg {
  background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
  color: #d97706;
  box-shadow: 0 4px 16px rgba(217, 119, 6, 0.15);
}

.stat-icon.info-bg {
  background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
  color: #2563eb;
  box-shadow: 0 4px 16px rgba(37, 99, 235, 0.15);
}

.stat-icon.success-bg {
  background: linear-gradient(135deg, #dcfce7 0%, #bbf7d0 100%);
  color: #16a34a;
  box-shadow: 0 4px 16px rgba(22, 163, 74, 0.15);
}

.stat-icon.danger-bg {
  background: linear-gradient(135deg, #fef2f2 0%, #fee2e2 100%);
  color: #ef4444;
  box-shadow: 0 4px 16px rgba(239, 68, 68, 0.15);
}

.stat-icon.primary-bg {
  background: linear-gradient(135deg, #ede9fe 0%, #ddd6fe 100%);
  color: #7c3aed;
  box-shadow: 0 4px 16px rgba(124, 58, 237, 0.15);
}

.stat-info {
  display: flex;
  flex-direction: column;
}

.stat-value {
  font-size: 36px;
  font-weight: 800;
  color: #1e293b;
  line-height: 1.1;
  background: linear-gradient(135deg, #1e293b 0%, #475569 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.stat-label {
  font-size: 14px;
  color: #64748b;
  font-weight: 600;
  letter-spacing: 0.5px;
}

.stat-trend {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: auto;
  padding-top: 8px;
  border-top: 1px solid #f1f5f9;
}

.trend-icon {
  width: 18px;
  height: 18px;
  color: #64748b;
  transition: color 0.3s ease;
}

.stat-card:hover .trend-icon {
  color: #6366f1;
}

.trend-text {
  font-size: 13px;
  color: #64748b;
  font-weight: 600;
}

.charts-section {
  margin-bottom: 28px;
}

.modules-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 28px;
}

.modules-grid-single {
  display: grid;
  grid-template-columns: 1fr;
  gap: 28px;
}

.module-card {
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  border-radius: 24px;
  padding: 28px;
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.06);
  transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
  border: 1px solid rgba(255, 255, 255, 0.9);
  position: relative;
  overflow: hidden;
}

.module-card::before {
  content: '';
  position: absolute;
  top: -100%;
  right: -100%;
  width: 200px;
  height: 200px;
  background: radial-gradient(circle, rgba(99, 102, 241, 0.05) 0%, transparent 70%);
  border-radius: 50%;
  transition: all 0.4s ease;
}

.module-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 16px 48px rgba(0, 0, 0, 0.14);
}

.module-card:hover::before {
  top: -50%;
  right: -50%;
}

.module-header {
  display: flex;
  align-items: flex-start;
  gap: 18px;
  margin-bottom: 24px;
}

.module-icon-wrapper {
  width: 56px;
  height: 56px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: transform 0.3s ease;
}

.module-card:hover .module-icon-wrapper {
  transform: scale(1.15);
}

.icon-bg-purple {
  background: linear-gradient(135deg, #ede9fe 0%, #ddd6fe 100%);
  color: #7c3aed;
  box-shadow: 0 4px 16px rgba(124, 58, 237, 0.2);
}

.icon-bg-orange {
  background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
  color: #d97706;
  box-shadow: 0 4px 16px rgba(217, 119, 6, 0.2);
}

.icon-bg-blue {
  background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
  color: #2563eb;
  box-shadow: 0 4px 16px rgba(37, 99, 235, 0.2);
}

.icon-bg-green {
  background: linear-gradient(135deg, #dcfce7 0%, #bbf7d0 100%);
  color: #16a34a;
  box-shadow: 0 4px 16px rgba(22, 163, 74, 0.2);
}

.icon-bg-cyan {
  background: linear-gradient(135deg, #cffafe 0%, #a5f3fc 100%);
  color: #0891b2;
  box-shadow: 0 4px 16px rgba(8, 145, 178, 0.2);
}

.icon-bg-pink {
  background: linear-gradient(135deg, #fce7f3 0%, #fbcfe8 100%);
  color: #db2777;
  box-shadow: 0 4px 16px rgba(219, 39, 119, 0.2);
}

.icon-bg-teal {
  background: linear-gradient(135deg, #ccfbf1 0%, #99f6e4 100%);
  color: #0d9488;
  box-shadow: 0 4px 16px rgba(13, 148, 136, 0.2);
}

.icon-bg-red {
  background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
  color: #dc2626;
  box-shadow: 0 4px 16px rgba(220, 38, 38, 0.2);
}

.icon-bg-indigo {
  background: linear-gradient(135deg, #e0e7ff 0%, #c7d2fe 100%);
  color: #4f46e5;
  box-shadow: 0 4px 16px rgba(79, 70, 229, 0.2);
}

.icon-bg-yellow {
  background: linear-gradient(135deg, #fef9c3 0%, #fef08a 100%);
  color: #ca8a04;
  box-shadow: 0 4px 16px rgba(202, 138, 4, 0.2);
}

.module-icon {
  width: 28px;
  height: 28px;
}

.module-info {
  flex: 1;
}

.module-title {
  font-size: 18px;
  font-weight: 700;
  color: #1e293b;
  margin: 0 0 12px 0;
  background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.module-summary {
  display: flex;
  gap: 20px;
  flex-wrap: wrap;
}

.summary-item {
  font-size: 13px;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 20px;
  background: rgba(0, 0, 0, 0.02);
  transition: all 0.3s ease;
}

.module-card:hover .summary-item {
  background: rgba(0, 0, 0, 0.05);
}

.summary-icon {
  width: 14px;
  height: 14px;
}

.summary-item.error {
  color: #dc2626;
}

.summary-item.warning {
  color: #d97706;
}

.summary-item.success {
  color: #16a34a;
}

.module-charts {
  display: flex;
  gap: 20px;
}

.chart-wrapper {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.pie-chart {
  height: 190px;
}

.pie-legend {
  display: flex;
  justify-content: center;
  gap: 32px;
  margin-top: 12px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #64748b;
  font-weight: 500;
}

.legend-color {
  width: 14px;
  height: 14px;
  border-radius: 4px;
  transition: transform 0.3s ease;
}

.legend-item:hover .legend-color {
  transform: scale(1.3);
}

.legend-color.error {
  background-color: #ef4444;
}

.legend-color.warning {
  background-color: #f59e0b;
}

.legend-color.success {
  background-color: #10b981;
}

.module-footer {
  margin-top: 24px;
  padding-top: 24px;
  border-top: 1px solid #f1f5f9;
}

.progress-bar {
  height: 12px;
  background-color: #f1f5f9;
  border-radius: 8px;
  overflow: hidden;
  display: flex;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.05);
}

.progress-fill {
  height: 100%;
  transition: width 0.6s cubic-bezier(0.4, 0, 0.2, 1);
  border-radius: 8px;
}

.progress-fill.error {
  background: linear-gradient(90deg, #ef4444 0%, #f87171 100%);
  box-shadow: 0 0 10px rgba(239, 68, 68, 0.3);
}

.progress-fill.warning {
  background: linear-gradient(90deg, #f59e0b 0%, #fbbf24 100%);
  box-shadow: 0 0 10px rgba(245, 158, 11, 0.3);
}

.progress-fill.success {
  background: linear-gradient(90deg, #10b981 0%, #34d399 100%);
  box-shadow: 0 0 10px rgba(16, 185, 129, 0.3);
}

.progress-text {
  margin-top: 14px;
  font-size: 14px;
  color: #64748b;
  text-align: right;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 8px;
}

.progress-icon {
  width: 16px;
  height: 16px;
  color: #64748b;
}

.success-text {
  color: #16a34a;
  font-weight: 700;
  font-size: 16px;
}

.detail-section {
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  border-radius: 24px;
  padding: 28px;
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.9);
}

.section-detail-section {
  margin-bottom: 28px;
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  border-radius: 24px;
  padding: 28px;
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.9);
}

.section-tabs {
  margin-bottom: 20px;
}

.tab-label {
  font-size: 14px;
  font-weight: 600;
}

.section-detail-toolbar {
  margin-bottom: 16px;
  display: flex;
  justify-content: flex-end;
}

.section-detail-content {
  overflow-x: auto;
}

@media (max-width: 1400px) {
  .stats-grid {
    grid-template-columns: repeat(3, 1fr);
  }
  
  .modules-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 1000px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .modules-grid {
    grid-template-columns: 1fr;
  }
  
  .page-title {
    font-size: 26px;
  }
  
  .header-icon-wrapper {
    width: 60px;
    height: 60px;
  }
  
  .header-icon {
    width: 32px;
    height: 32px;
  }
}

@media (max-width: 600px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .section-title-row {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
  
  .page-header {
    flex-direction: column;
    text-align: center;
    padding: 20px;
  }
  
  .header-content {
    text-align: center;
  }
  
  .page-title {
    font-size: 22px;
  }
  
  .header-icon-wrapper {
    width: 56px;
    height: 56px;
  }
  
  .header-icon {
    width: 28px;
    height: 28px;
  }
  
  .stat-card {
    padding: 20px;
  }
  
  .stat-value {
    font-size: 28px;
  }
  
  .module-card {
    padding: 20px;
  }
  
  .pie-chart {
    height: 150px;
  }
}
</style>
