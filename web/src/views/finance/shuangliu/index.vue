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

    <div class="insight-section">
      <div class="section-title-row">
        <div class="section-title-wrapper">
          <component :is="chartsIcon" class="section-icon" />
          <h2 class="section-title">管理洞察 - {{ selectedSection }}关键指标</h2>
        </div>
        <NButton type="primary" @click="showImportModal = true" size="tiny">
          <template #icon>
            <NIcon><CloudUploadOutline /></NIcon>
          </template>
          导入数据
        </NButton>
      </div>

      <div class="insight-stats-grid">
        <div class="insight-stat-card insight-stat--danger">
          <div class="insight-stat-icon">
            <component :is="Warning" />
          </div>
          <div class="insight-stat-body">
            <div class="insight-stat-value">{{ formatNumber(insightMetrics.totalRecords) }}</div>
            <div class="insight-stat-label">异常总数</div>
            <div class="insight-stat-hint">全部异常记录</div>
          </div>
        </div>

        <div class="insight-stat-card insight-stat--warning">
          <div class="insight-stat-icon">
            <component :is="ShoppingCart" />
          </div>
          <div class="insight-stat-body">
            <div class="insight-stat-value">{{ insightMetrics.affectedMaterials }}</div>
            <div class="insight-stat-label">涉及物料种类</div>
            <div class="insight-stat-hint">不同物料编码数</div>
          </div>
        </div>

        <div class="insight-stat-card insight-stat--info">
          <div class="insight-stat-icon">
            <component :is="FolderOpened" />
          </div>
          <div class="insight-stat-body">
            <div class="insight-stat-value">{{ insightMetrics.affectedProjects }}</div>
            <div class="insight-stat-label">涉及项目数</div>
            <div class="insight-stat-hint">不同项目号数</div>
          </div>
        </div>

        <div class="insight-stat-card insight-stat--primary">
          <div class="insight-stat-icon">
            <component :is="Document" />
          </div>
          <div class="insight-stat-body">
            <div class="insight-stat-value">{{ insightMetrics.affectedOrders }}</div>
            <div class="insight-stat-label">涉及单据数</div>
            <div class="insight-stat-hint">不同单据编号数</div>
          </div>
        </div>

        <div class="insight-stat-card insight-stat--success">
          <div class="insight-stat-icon">
            <component :is="House" />
          </div>
          <div class="insight-stat-body">
            <div class="insight-stat-value">{{ insightMetrics.affectedCars }}</div>
            <div class="insight-stat-label">涉及车号数</div>
            <div class="insight-stat-hint">不同车号数</div>
          </div>
        </div>

        <div class="insight-stat-card insight-stat--error">
          <div class="insight-stat-icon">
            <component :is="WarnTriangleFilled" />
          </div>
          <div class="insight-stat-body">
            <div class="insight-stat-value">{{ insightMetrics.affectedWorkCenters }}</div>
            <div class="insight-stat-label">涉及工作中心数</div>
            <div class="insight-stat-hint">不同工序数</div>
          </div>
        </div>
      </div>

      <div class="insight-charts-row">
        <div class="insight-chart-card">
          <div class="insight-chart-header">
            <h3 class="insight-chart-title">
              <component :is="ShoppingCart" class="insight-chart-icon" />
              异常最多物料 TOP 5
            </h3>
            <NTag type="error" size="small" round>重点关注</NTag>
          </div>
          <div ref="topMaterialChartRef" class="insight-chart-box"></div>
        </div>

        <div class="insight-chart-card">
          <div class="insight-chart-header">
            <h3 class="insight-chart-title">
              <component :is="FolderOpened" class="insight-chart-icon" />
              异常最多项目 TOP 5
            </h3>
            <NTag type="warning" size="small" round>集中度分析</NTag>
          </div>
          <div ref="topProjectChartRef" class="insight-chart-box"></div>
        </div>

        <div class="insight-chart-card">
          <div class="insight-chart-header">
            <h3 class="insight-chart-title">
              <component :is="House" class="insight-chart-icon" />
              异常最多车号 TOP 5
            </h3>
            <NTag type="info" size="small" round>瓶颈定位</NTag>
          </div>
          <div ref="topWorkCenterChartRef" class="insight-chart-box"></div>
        </div>
      </div>

      <div class="insight-alerts-row" v-if="insightAlerts.length > 0">
        <div class="insight-alerts-header">
          <component :is="Warning" class="insight-alerts-icon" />
          <h3 class="insight-alerts-title">管理预警提醒</h3>
          <NTag type="error" size="small" round>{{ insightAlerts.length }} 条预警</NTag>
        </div>
        <div class="insight-alerts-list">
          <div
            v-for="(alert, idx) in insightAlerts"
            :key="idx"
            class="insight-alert-item"
            :class="`insight-alert--${alert.level}`"
          >
            <div class="insight-alert-icon-wrap">
              <component :is="alert.icon" />
            </div>
            <div class="insight-alert-content">
              <div class="insight-alert-title">{{ alert.title }}</div>
              <div class="insight-alert-desc">{{ alert.desc }}</div>
            </div>
            <div class="insight-alert-action">
              <NTag :type="alert.tagType" size="small">{{ alert.tagText }}</NTag>
            </div>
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

// ===== 管理洞察数据（通用版块） =====
// 一次性拉取全量数据用于统计分析（避免分页导致统计不完整）
const insightData = ref([])
const insightLoading = ref(false)
const topMaterialChartRef = ref(null)
const topProjectChartRef = ref(null)
const topWorkCenterChartRef = ref(null)
let topMaterialChart = null
let topProjectChart = null
let topWorkCenterChart = null

// 数字格式化：千分位
function formatNumber(val) {
  if (val === null || val === undefined || isNaN(val)) return '0'
  return Number(val).toLocaleString('zh-CN')
}

// 从 row.data 中安全取数值字段
function safeNum(val) {
  const n = Number(val)
  return isNaN(n) ? 0 : n
}

// 关键洞察指标（基于全部 insightData 计算，通用字段）
const insightMetrics = computed(() => {
  const list = insightData.value
  if (!list || list.length === 0) {
    return {
      totalRecords: 0,
      affectedMaterials: 0,
      affectedProjects: 0,
      affectedOrders: 0,
      affectedCars: 0,
      affectedWorkCenters: 0,
    }
  }
  const materialSet = new Set()
  const projectSet = new Set()
  const orderSet = new Set()
  const carSet = new Set()
  const workCenterSet = new Set()
  list.forEach(row => {
    const d = row.data || {}
    if (d['物料编码']) materialSet.add(d['物料编码'])
    if (d['项目号']) projectSet.add(d['项目号'])
    if (d['单据编号']) orderSet.add(d['单据编号'])
    if (d['车号']) carSet.add(d['车号'])
    const wc = d['工作中心'] || d['工作中心名称']
    if (wc) workCenterSet.add(wc)
  })
  return {
    totalRecords: list.length,
    affectedMaterials: materialSet.size,
    affectedProjects: projectSet.size,
    affectedOrders: orderSet.size,
    affectedCars: carSet.size,
    affectedWorkCenters: workCenterSet.size,
  }
})

// TOP 排行数据（通用：按异常条数统计）
const topMaterials = computed(() => {
  const list = insightData.value
  const map = new Map()
  list.forEach(row => {
    const d = row.data || {}
    const code = d['物料编码'] || '未指定'
    const name = d['物料名称'] || code
    const existing = map.get(code) || { name, value: 0 }
    existing.value += 1
    map.set(code, existing)
  })
  return Array.from(map.values()).sort((a, b) => b.value - a.value).slice(0, 5)
})

const topProjects = computed(() => {
  const list = insightData.value
  const map = new Map()
  list.forEach(row => {
    const d = row.data || {}
    const project = d['项目号'] || d['项目名称'] || '未指定'
    const existing = map.get(project) || { name: project, value: 0 }
    existing.value += 1
    map.set(project, existing)
  })
  return Array.from(map.values()).sort((a, b) => b.value - a.value).slice(0, 5)
})

const topCars = computed(() => {
  const list = insightData.value
  const map = new Map()
  list.forEach(row => {
    const d = row.data || {}
    const car = d['车号'] || '未指定'
    const existing = map.get(car) || { name: car, value: 0 }
    existing.value += 1
    map.set(car, existing)
  })
  return Array.from(map.values()).sort((a, b) => b.value - a.value).slice(0, 5)
})

// 管理预警提醒生成（通用规则）
const insightAlerts = computed(() => {
  const alerts = []
  const m = insightMetrics.value
  const list = insightData.value
  if (!list || list.length === 0) return alerts

  // 1. 异常总量预警
  if (m.totalRecords >= 1000) {
    alerts.push({
      level: m.totalRecords >= 10000 ? 'danger' : 'warning',
      icon: m.totalRecords >= 10000 ? WarnTriangleFilled : Warning,
      title: `异常记录达 ${formatNumber(m.totalRecords)} 条`,
      desc: `数据量较大，建议管理层重点关注此版块异常趋势，协调资源专项排查。`,
      tagType: m.totalRecords >= 10000 ? 'error' : 'warning',
      tagText: m.totalRecords >= 10000 ? '紧急' : '关注',
    })
  }

  // 2. 物料集中度预警
  const topMat = topMaterials.value[0]
  if (topMat && topMat.value >= 10) {
    alerts.push({
      level: topMat.value >= 100 ? 'danger' : 'warning',
      icon: ShoppingCart,
      title: `物料「${topMat.name}」异常最多`,
      desc: `该物料出现 ${formatNumber(topMat.value)} 条异常记录，建议核查该物料供应状态与质量。`,
      tagType: topMat.value >= 100 ? 'error' : 'warning',
      tagText: topMat.value >= 100 ? '紧急' : '关注',
    })
  }

  // 3. 项目集中度预警
  const topProj = topProjects.value[0]
  if (topProj && topProj.value >= 5) {
    alerts.push({
      level: topProj.value >= 50 ? 'danger' : 'info',
      icon: FolderOpened,
      title: `项目「${topProj.name}」异常集中`,
      desc: `该项目出现 ${topProj.value} 条异常记录，建议项目组专项排查并调整生产计划。`,
      tagType: topProj.value >= 50 ? 'error' : 'info',
      tagText: '集中度高',
    })
  }

  // 4. 车号集中度预警
  const topCar = topCars.value[0]
  if (topCar && topCar.name !== '未指定' && topCar.value >= 3) {
    alerts.push({
      level: topCar.value >= 20 ? 'warning' : 'info',
      icon: House,
      title: `车号「${topCar.name}」异常频发`,
      desc: `该车号出现 ${topCar.value} 条异常记录，建议核查该批次生产进度与物料齐套性。`,
      tagType: topCar.value >= 20 ? 'warning' : 'info',
      tagText: '重点关注',
    })
  }

  // 5. 影响范围预警
  if (m.affectedProjects >= 3) {
    alerts.push({
      level: m.affectedProjects >= 10 ? 'warning' : 'info',
      icon: Warning,
      title: `异常影响 ${m.affectedProjects} 个项目`,
      desc: '影响范围较广，建议管理层召开专项协调会，统一调度资源。',
      tagType: m.affectedProjects >= 10 ? 'warning' : 'info',
      tagText: '影响面广',
    })
  }

  return alerts
})

// 拉取当前版块全部数据（分批获取，用于洞察统计）
const loadInsightData = async () => {
  if (!selectedSection.value) {
    insightData.value = []
    return
  }
  try {
    insightLoading.value = true
    const allData = []
    let page = 1
    const batchSize = 10000
    let total = 0
    // 分批拉取全部数据
    do {
      const response = await productionApi.getSectionDetails({
        section_type: selectedSection.value,
        page,
        page_size: batchSize,
      })
      if (response && response.data) {
        allData.push(...response.data)
        total = response.total || 0
      } else {
        break
      }
      page++
    } while (allData.length < total)
    insightData.value = allData
  } catch (error) {
    console.error('加载洞察数据失败:', error)
    insightData.value = []
  } finally {
    insightLoading.value = false
  }
}

// 初始化 TOP 排行图表
const initInsightCharts = () => {
  const charts = [
    { ref: topMaterialChartRef, data: topMaterials.value, color: '#ef4444', name: '异常条数' },
    { ref: topProjectChartRef, data: topProjects.value, color: '#f59e0b', name: '异常条数' },
    { ref: topWorkCenterChartRef, data: topCars.value, color: '#3b82f6', name: '异常条数' },
  ]

  charts.forEach((cfg, idx) => {
    const container = cfg.ref.value
    if (!container) return

    // 销毁旧图表
    if (idx === 0 && topMaterialChart) topMaterialChart.dispose()
    if (idx === 1 && topProjectChart) topProjectChart.dispose()
    if (idx === 2 && topWorkCenterChart) topWorkCenterChart.dispose()

    const chart = echarts.init(container)
    if (idx === 0) topMaterialChart = chart
    if (idx === 1) topProjectChart = chart
    if (idx === 2) topWorkCenterChart = chart

    const items = cfg.data
    const names = items.map(i => i.name.length > 12 ? i.name.substring(0, 12) + '...' : i.name)
    const values = items.map(i => i.value)

    chart.setOption({
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'shadow' },
        formatter: (params) => {
          const p = params[0]
          return `${items[p.dataIndex].name}<br/>${cfg.name}: <b>${formatNumber(p.value)}</b>`
        }
      },
      grid: { left: '5%', right: '10%', top: '8%', bottom: '8%', containLabel: true },
      xAxis: { type: 'value', axisLabel: { fontSize: 11 } },
      yAxis: {
        type: 'category',
        data: names.reverse(),
        axisLabel: { fontSize: 11, width: 100, overflow: 'truncate' },
      },
      series: [{
        name: cfg.name,
        type: 'bar',
        data: values.reverse(),
        itemStyle: {
          color: cfg.color,
          borderRadius: [0, 4, 4, 0],
        },
        label: {
          show: true,
          position: 'right',
          formatter: (p) => formatNumber(p.value),
          fontSize: 11,
        },
        barMaxWidth: 24,
      }],
    })
  })
}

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
  await loadInsightData()
  await nextTick()
  initCharts()
  initInsightCharts()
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
  if (topMaterialChart) topMaterialChart.resize()
  if (topProjectChart) topProjectChart.resize()
  if (topWorkCenterChart) topWorkCenterChart.resize()
}

onMounted(async () => {
  await loadOverviewData()
  await loadExceptionTypeStats()
  await loadSectionTypes()
  await loadInsightData()
  await nextTick()
  initCharts()
  initInsightCharts()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  exceptionTypes.value.forEach(type => {
    if (type.chart) {
      type.chart.dispose()
    }
  })
  if (topMaterialChart) topMaterialChart.dispose()
  if (topProjectChart) topProjectChart.dispose()
  if (topWorkCenterChart) topWorkCenterChart.dispose()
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

/* ===== 管理洞察区样式 ===== */
.section-title-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  flex-wrap: wrap;
  gap: 12px;
}

.insight-section {
  margin-bottom: 28px;
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  border-radius: 24px;
  padding: 28px;
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.9);
}

.insight-stats-grid {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.insight-stat-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 20px 18px;
  border-radius: 16px;
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  border: 1px solid #f1f5f9;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.insight-stat-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  opacity: 0.85;
}

.insight-stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
}

.insight-stat--danger::before { background: linear-gradient(90deg, #ef4444, #f87171); }
.insight-stat--warning::before { background: linear-gradient(90deg, #f59e0b, #fbbf24); }
.insight-stat--info::before { background: linear-gradient(90deg, #3b82f6, #60a5fa); }
.insight-stat--primary::before { background: linear-gradient(90deg, #8b5cf6, #a78bfa); }
.insight-stat--success::before { background: linear-gradient(90deg, #10b981, #34d399); }
.insight-stat--error::before { background: linear-gradient(90deg, #dc2626, #ef4444); }

.insight-stat--danger .insight-stat-icon { background: linear-gradient(135deg, #fee2e2, #fecaca); color: #dc2626; }
.insight-stat--warning .insight-stat-icon { background: linear-gradient(135deg, #fef3c7, #fde68a); color: #d97706; }
.insight-stat--info .insight-stat-icon { background: linear-gradient(135deg, #dbeafe, #bfdbfe); color: #2563eb; }
.insight-stat--primary .insight-stat-icon { background: linear-gradient(135deg, #ede9fe, #ddd6fe); color: #7c3aed; }
.insight-stat--success .insight-stat-icon { background: linear-gradient(135deg, #dcfce7, #bbf7d0); color: #16a34a; }
.insight-stat--error .insight-stat-icon { background: linear-gradient(135deg, #fef2f2, #fee2e2); color: #ef4444; }

.insight-stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.insight-stat-icon :deep(svg) {
  width: 26px;
  height: 26px;
}

.insight-stat-body {
  flex: 1;
  min-width: 0;
}

.insight-stat-value {
  font-size: 26px;
  font-weight: 800;
  color: #1e293b;
  line-height: 1.1;
  margin-bottom: 4px;
}

.insight-stat-label {
  font-size: 13px;
  font-weight: 600;
  color: #475569;
  margin-bottom: 2px;
}

.insight-stat-hint {
  font-size: 11px;
  color: #94a3b8;
}

.insight-charts-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.insight-chart-card {
  background: #ffffff;
  border-radius: 16px;
  padding: 20px;
  border: 1px solid #f1f5f9;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

.insight-chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.insight-chart-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 15px;
  font-weight: 700;
  color: #1e293b;
  margin: 0;
}

.insight-chart-icon {
  width: 20px;
  height: 20px;
  color: #6366f1;
}

.insight-chart-box {
  width: 100%;
  height: 240px;
}

.insight-alerts-row {
  background: #ffffff;
  border-radius: 16px;
  padding: 20px 24px;
  border: 1px solid #fee2e2;
  box-shadow: 0 2px 12px rgba(239, 68, 68, 0.08);
}

.insight-alerts-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px dashed #fecaca;
}

.insight-alerts-icon {
  width: 24px;
  height: 24px;
  color: #ef4444;
}

.insight-alerts-title {
  font-size: 16px;
  font-weight: 700;
  color: #1e293b;
  margin: 0;
  flex: 1;
}

.insight-alerts-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.insight-alert-item {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  padding: 14px 16px;
  border-radius: 12px;
  border-left: 4px solid;
  transition: all 0.3s ease;
}

.insight-alert-item:hover {
  transform: translateX(4px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.insight-alert--danger {
  background: linear-gradient(90deg, #fef2f2 0%, #ffffff 100%);
  border-left-color: #ef4444;
}

.insight-alert--warning {
  background: linear-gradient(90deg, #fffbeb 0%, #ffffff 100%);
  border-left-color: #f59e0b;
}

.insight-alert--info {
  background: linear-gradient(90deg, #eff6ff 0%, #ffffff 100%);
  border-left-color: #3b82f6;
}

.insight-alert-icon-wrap {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.insight-alert--danger .insight-alert-icon-wrap { background: #fee2e2; color: #dc2626; }
.insight-alert--warning .insight-alert-icon-wrap { background: #fef3c7; color: #d97706; }
.insight-alert--info .insight-alert-icon-wrap { background: #dbeafe; color: #2563eb; }

.insight-alert-icon-wrap :deep(svg) {
  width: 22px;
  height: 22px;
}

.insight-alert-content {
  flex: 1;
  min-width: 0;
}

.insight-alert-title {
  font-size: 14px;
  font-weight: 700;
  color: #1e293b;
  margin-bottom: 4px;
}

.insight-alert-desc {
  font-size: 13px;
  color: #64748b;
  line-height: 1.5;
}

.insight-alert-action {
  flex-shrink: 0;
}

@media (max-width: 1400px) {
  .stats-grid {
    grid-template-columns: repeat(3, 1fr);
  }

  .insight-stats-grid {
    grid-template-columns: repeat(3, 1fr);
  }

  .insight-charts-row {
    grid-template-columns: repeat(2, 1fr);
  }

  .modules-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 1000px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .insight-stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .insight-charts-row {
    grid-template-columns: 1fr;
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

  .insight-stats-grid {
    grid-template-columns: 1fr;
  }

  .insight-stat-value {
    font-size: 22px;
  }

  .module-card {
    padding: 20px;
  }

  .pie-chart {
    height: 150px;
  }
}
</style>
