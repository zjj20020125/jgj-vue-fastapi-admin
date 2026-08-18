<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import {
  NDataTable,
  NButton,
  NInput,
  NSpace,
  NIcon,
  NTabs,
  NTabPane,
  NTag,
  NCard,
  NSkeleton,
} from 'naive-ui'
import {
  SearchOutline,
  ShoppingCart,
  Stopwatch,
  Calendar,
  CheckCircleOutline,
  Package,
  FileTextOutline,
  AlertTriangleOutline,
  ArrowRightOutline,
  Refresh,
  Minus,
  Warning,
  CircleCheck,
  TrendCharts,
  Timer,
} from '@vicons/ionicons5'

import productionApi from '@/api/production'

const route = useRoute()

const sectionType = ref('')
const sectionTitle = ref('')
const sectionDescription = ref('')
const sectionIcon = ref(ShoppingCart)

const sectionConfig = {
  '齐套化领料异常': { title: '齐套化领料异常', description: '实时监控齐套化领料异常情况，追踪物料供应状态', icon: ShoppingCart },
  '已开工超7天未完全领料': { title: '已开工超7天未完全领料', description: '监控开工超过7天但未完全领料的订单', icon: Stopwatch },
  '华晟超生产周期未回异常': { title: '华晟超生产周期未回异常', description: '监控华晟供应商超生产周期未回的异常', icon: Calendar },
  '生产订单关闭及时性': { title: '生产订单关闭及时性', description: '监控生产订单关闭的及时性', icon: CheckCircleOutline },
  '超1个月委外未回': { title: '超1个月委外未回', description: '监控超过1个月委外未回的异常', icon: Package },
  '采购收货单超2天未入库': { title: '采购收货单超2天未入库', description: '监控采购收货单超2天未入库的异常', icon: FileTextOutline },
  '入库单审核及时性': { title: '入库单审核及时性', description: '监控入库单审核的及时性', icon: AlertTriangleOutline },
  '生产缺料清单': { title: '生产缺料清单', description: '实时监控生产缺料情况', icon: ShoppingCart },
  '前工序已完工后工序未及时开工': { title: '前工序已完工后工序未及时开工', description: '监控工序衔接问题', icon: ArrowRightOutline },
  '后工序已完工前工序还未完工': { title: '后工序已完工前工序还未完工', description: '监控工序顺序异常', icon: ArrowRightOutline },
}

const sectionLoading = ref(false)
const statsLoading = ref(false)
const sectionTableData = ref([])
const sectionColumns = ref([])
const sectionTypes = ref([])

const statistics = ref({
  total: 0,
  pending: 0,
  processing: 0,
  closed: 0,
  urgent: 0,
  important: 0,
})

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

const statIcons = {
  total: AlertTriangleOutline,
  pending: Warning,
  processing: Refresh,
  closed: CircleCheck,
  urgent: Timer,
  important: AlertTriangleOutline,
}

const getPendingPercentOverall = computed(() => {
  if (statistics.value.total === 0) return 0
  return ((statistics.value.pending / statistics.value.total) * 100)
})

const getProcessingPercentOverall = computed(() => {
  if (statistics.value.total === 0) return 0
  return ((statistics.value.processing / statistics.value.total) * 100)
})

const getClosedPercentOverall = computed(() => {
  if (statistics.value.total === 0) return 0
  return ((statistics.value.closed / statistics.value.total) * 100)
})

const loadSectionTypes = async () => {
  try {
    const response = await productionApi.getSectionTypes()
    if (response && response.data) {
      sectionTypes.value = response.data
    }
  } catch (error) {
    console.error('加载版块类型失败:', error)
  }
}

const loadStatistics = async () => {
  try {
    statsLoading.value = true
    const response = await productionApi.getOverview()
    if (response && response.data) {
      statistics.value = response.data
    }
  } catch (error) {
    console.error('加载统计数据失败:', error)
  } finally {
    statsLoading.value = false
  }
}

const loadSectionData = async () => {
  if (!sectionType.value) return
  try {
    sectionLoading.value = true
    const params = {
      section_type: sectionType.value,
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

const getTagTypeByIndex = (index) => {
  const types = ['error', 'warning', 'info', 'success', 'primary', 'error', 'warning', 'info', 'success', 'primary']
  return types[index % types.length]
}

const getSectionIndex = (sectionType) => {
  return sectionTypes.value.findIndex(s => s.section_type === sectionType)
}

const handleSectionTabChange = async (value) => {
  sectionType.value = value
  const config = sectionConfig[value]
  if (config) {
    sectionTitle.value = config.title
    sectionDescription.value = config.description
    sectionIcon.value = config.icon
  }
  sectionPagination.value.page = 1
  sectionSearchParams.value.keyword = ''
  
  const currentSection = sectionTypes.value.find(s => s.section_type === value)
  if (currentSection && currentSection.columns) {
    sectionColumns.value = currentSection.columns.map(col => ({
      title: col.title,
      key: col.key,
      width: col.width || 150,
      ellipsis: { tooltip: true },
      render: (row) => {
        const val = row.data?.[col.key]
        return val ?? '-'
      }
    }))
  }
  
  await loadSectionData()
}

const initSection = () => {
  const type = route.params.type || '齐套化领料异常'
  sectionType.value = type
  
  const config = sectionConfig[type]
  if (config) {
    sectionTitle.value = config.title
    sectionDescription.value = config.description
    sectionIcon.value = config.icon
  }
}

onMounted(async () => {
  initSection()
  await loadSectionTypes()
  await loadStatistics()
  
  const currentSection = sectionTypes.value.find(s => s.section_type === sectionType.value)
  if (currentSection && currentSection.columns) {
    sectionColumns.value = currentSection.columns.map(col => ({
      title: col.title,
      key: col.key,
      width: col.width || 150,
      ellipsis: { tooltip: true },
      render: (row) => {
        const val = row.data?.[col.key]
        return val ?? '-'
      }
    }))
  }
  
  await loadSectionData()
})

watch(() => route.params.type, (newType) => {
  if (newType) {
    initSection()
    loadSectionData()
  }
})
</script>

<template>
  <div class="shuangliu-section-container">
    <div class="page-header">
      <div class="header-icon-wrapper">
        <component :is="sectionIcon" class="header-icon" />
      </div>
      <div class="header-content">
        <h1 class="page-title">{{ sectionTitle }}</h1>
        <p class="page-subtitle">{{ sectionDescription }}</p>
      </div>
    </div>

    <div class="overview-section">
      <div class="section-title-row">
        <div class="section-title-wrapper">
          <component :is="AlertTriangleOutline" class="section-icon" />
          <h2 class="section-title">异常统计概览</h2>
        </div>
      </div>
      <div class="stats-grid">
        <NCard v-if="statsLoading" hoverable bordered class="stat-card">
          <NSkeleton />
        </NCard>
        <div v-else class="stat-card">
          <div class="stat-icon error-bg">
            <component :is="statIcons.total" />
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ statistics.total }}</div>
            <div class="stat-label">异常总数</div>
          </div>
          <div class="stat-trend">
            <component :is="statistics.total > 0 ? TrendCharts : Minus" class="trend-icon" />
            <span class="trend-text">全部</span>
          </div>
        </div>
        <div v-else class="stat-card">
          <div class="stat-icon warning-bg">
            <component :is="statIcons.pending" />
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ statistics.pending }}</div>
            <div class="stat-label">待处理</div>
          </div>
          <div class="stat-trend">
            <component :is="statistics.pending > 0 ? Warning : Minus" class="trend-icon" />
            <span class="trend-text">{{ getPendingPercentOverall.toFixed(1) }}%</span>
          </div>
        </div>
        <div v-else class="stat-card">
          <div class="stat-icon info-bg">
            <component :is="statIcons.processing" />
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ statistics.processing }}</div>
            <div class="stat-label">处理中</div>
          </div>
          <div class="stat-trend">
            <component :is="Refresh" class="trend-icon" />
            <span class="trend-text">{{ getProcessingPercentOverall.toFixed(1) }}%</span>
          </div>
        </div>
        <div v-else class="stat-card">
          <div class="stat-icon success-bg">
            <component :is="statIcons.closed" />
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ statistics.closed }}</div>
            <div class="stat-label">已闭环</div>
          </div>
          <div class="stat-trend">
            <component :is="CircleCheck" class="trend-icon" />
            <span class="trend-text">{{ getClosedPercentOverall.toFixed(1) }}%</span>
          </div>
        </div>
      </div>
    </div>

    <div class="section-detail-section">
      <div class="section-title-row">
        <div class="section-title-wrapper">
          <component :is="FileTextOutline" class="section-icon" />
          <h2 class="section-title">详细数据</h2>
        </div>
      </div>
      <NTabs
        v-model:value="sectionType"
        type="line"
        animated
        :tab-style="{ padding: '12px 20px', fontSize: '14px', fontWeight: 600 }"
        class="section-tabs"
        @update:value="handleSectionTabChange"
      >
        <NTabPane
          v-for="section in sectionTypes"
          :key="section.section_type"
          :name="section.section_type"
        >
          <template #tab>
            <span class="tab-label">{{ section.section_type }}</span>
            <NTag
              v-if="section.count > 0"
              :type="getTagTypeByIndex(getSectionIndex(section.section_type))"
              size="small"
              round
              style="margin-left: 6px;"
            >
              {{ section.count }}
            </NTag>
          </template>
        </NTabPane>
      </NTabs>
      <div class="section-detail-content">
        <div class="section-detail-toolbar">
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
          :row-key="(row) => row.detail_id"
          striped
          bordered
          :max-height="500"
          @update:page="handleSectionPageChange"
          @update:page-size="handleSectionPageSizeChange"
        />
      </div>
    </div>
  </div>
</template>

<style scoped>
.shuangliu-section-container {
  padding: 20px;
  min-height: calc(100vh - 100px);
}

.page-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
  padding: 20px 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  color: white;
}

.header-icon-wrapper {
  width: 64px;
  height: 64px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.header-icon {
  width: 36px;
  height: 36px;
  color: white;
}

.header-content {
  flex: 1;
}

.page-title {
  font-size: 24px;
  font-weight: 700;
  margin: 0 0 8px 0;
}

.page-subtitle {
  font-size: 14px;
  opacity: 0.9;
  margin: 0;
}

.overview-section {
  margin-bottom: 24px;
}

.section-title-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.section-title-wrapper {
  display: flex;
  align-items: center;
  gap: 8px;
}

.section-icon {
  width: 24px;
  height: 24px;
  color: #667eea;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
}

.stat-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  display: flex;
  align-items: center;
  gap: 16px;
  transition: transform 0.2s, box-shadow 0.2s;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
}

.error-bg {
  background: #fee2e2;
  color: #dc2626;
}

.warning-bg {
  background: #ffedd5;
  color: #ea580c;
}

.info-bg {
  background: #dbeafe;
  color: #2563eb;
}

.success-bg {
  background: #dcfce7;
  color: #16a34a;
}

.danger-bg {
  background: #fef2f2;
  color: #dc2626;
}

.primary-bg {
  background: #e0e7ff;
  color: #4338ca;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #1f2937;
}

.stat-label {
  font-size: 14px;
  color: #6b7280;
}

.stat-trend {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 4px;
}

.trend-icon {
  width: 20px;
  height: 20px;
  color: #6b7280;
}

.trend-text {
  font-size: 12px;
  color: #6b7280;
}

.section-detail-section {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.section-tabs {
  margin-bottom: 20px;
}

.tab-label {
  font-size: 14px;
}

.section-detail-content {
  margin-top: 16px;
}

.section-detail-toolbar {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 16px;
}

.section-detail-toolbar :deep(.n-button) {
  margin-left: 8px;
}
</style>