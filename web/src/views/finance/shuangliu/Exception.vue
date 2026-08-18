<template>
  <div class="page-container">
    <div class="page-header">
      <div class="header-icon-wrapper" style="background: rgba(245, 158, 11, 0.1);">
        <NIcon size="32" color="#f59e0b"><AlertCircleOutline /></NIcon>
      </div>
      <div class="header-content">
        <h1 class="page-title">异常闭环</h1>
        <p class="page-subtitle">生产异常全流程追踪，闭环管理，时效分析，根因追溯</p>
      </div>
    </div>

    <div class="stats-grid">
      <div v-for="item in statsCards" :key="item.label" class="stat-card">
        <div class="stat-icon" :style="{ background: item.bg }">
          <NIcon size="24" color="#fff"><component :is="item.icon" /></NIcon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ item.value }}</div>
          <div class="stat-label">{{ item.label }}</div>
        </div>
      </div>
    </div>

    <NCard title="异常闭环明细" size="small" :segmented="true" rounded-10 mt-15>
      <template #header-extra>
        <NSpace>
          <NInput v-model:value="searchKeyword" placeholder="搜索异常编号/描述" clearable style="width: 240px;">
            <template #prefix><NIcon><SearchOutline /></NIcon></template>
          </NInput>
          <NButton type="primary" size="small" @click="handleRefresh">
            <template #icon><NIcon><Refresh /></NIcon></template>
            刷新
          </NButton>
        </NSpace>
      </template>
      <NDataTable
        :columns="columns"
        :data="filteredData"
        :loading="loading"
        :pagination="pagination"
        :bordered="false"
        size="small"
        striped
      />
    </NCard>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, h } from 'vue'
import { NCard, NDataTable, NButton, NInput, NIcon, NSpace, NTag } from 'naive-ui'
import {
  AlertCircleOutline,
  SearchOutline,
  Refresh,
  WarningOutline,
  HourglassOutline,
  CheckmarkCircleOutline,
  PulseOutline,
} from '@vicons/ionicons5'

const loading = ref(false)
const searchKeyword = ref('')

const statsCards = ref([
  { label: '异常总数', value: 0, icon: AlertCircleOutline, bg: '#f59e0b' },
  { label: '待处理', value: 0, icon: HourglassOutline, bg: '#ef4444' },
  { label: '处理中', value: 0, icon: PulseOutline, bg: '#3b82f6' },
  { label: '已闭环', value: 0, icon: CheckmarkCircleOutline, bg: '#10b981' },
])

const pagination = ref({ page: 1, pageSize: 10, showSizePicker: true, pageSizes: [10, 20, 50] })

const columns = [
  { title: '异常编号', key: 'exception_no', width: 140, fixed: 'left' },
  { title: '异常类型', key: 'exception_type', width: 120 },
  { title: '异常描述', key: 'description', width: 200 },
  { title: '关联订单', key: 'order_no', width: 140 },
  { title: '发现工序', key: 'process', width: 120 },
  {
    title: '紧急程度',
    key: 'urgency',
    width: 100,
    render: (row) => {
      const typeMap = { 紧急: 'error', 重要: 'warning', 一般: 'info', 低: 'default' }
      return h(NTag, { type: typeMap[row.urgency] || 'default', size: 'small' }, { default: () => row.urgency || '-' })
    },
  },
  {
    title: '状态',
    key: 'status',
    width: 100,
    render: (row) => {
      const typeMap = { 待处理: 'error', 处理中: 'warning', 已闭环: 'success' }
      return h(NTag, { type: typeMap[row.status] || 'default', size: 'small' }, { default: () => row.status })
    },
  },
  { title: '发现时间', key: 'found_time', width: 160 },
  { title: '闭环时间', key: 'closed_time', width: 160 },
  { title: '处理时长(h)', key: 'duration', width: 110 },
  { title: '责任人', key: 'owner', width: 100 },
]

const tableData = ref([])

const filteredData = computed(() => {
  if (!searchKeyword.value) return tableData.value
  const kw = searchKeyword.value.toLowerCase()
  return tableData.value.filter(
    (r) => r.exception_no?.toLowerCase().includes(kw) || r.description?.toLowerCase().includes(kw)
  )
})

const handleRefresh = () => { loading.value = true; setTimeout(() => { loading.value = false }, 500) }
onMounted(() => {})
</script>

<style scoped>
.page-container { padding: 16px; }
.page-header { display: flex; align-items: center; gap: 14px; margin-bottom: 20px; }
.header-icon-wrapper { width: 56px; height: 56px; border-radius: 12px; display: flex; align-items: center; justify-content: center; }
.page-title { font-size: 22px; font-weight: 700; margin: 0; color: #1f2937; }
.page-subtitle { font-size: 13px; color: #6b7280; margin: 4px 0 0; }
.stats-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.stat-card { background: #fff; border-radius: 10px; padding: 18px; display: flex; align-items: center; gap: 14px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.stat-icon { width: 48px; height: 48px; border-radius: 10px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.stat-value { font-size: 26px; font-weight: 700; color: #1f2937; line-height: 1.2; }
.stat-label { font-size: 13px; color: #6b7280; margin-top: 2px; }
</style>
