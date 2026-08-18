<template>
  <div class="page-container">
    <div class="page-header">
      <div class="header-icon-wrapper" style="background: rgba(139, 92, 246, 0.1);">
        <NIcon size="32" color="#8b5cf6"><ShieldCheckmarkOutline /></NIcon>
      </div>
      <div class="header-content">
        <h1 class="page-title">产品质量</h1>
        <p class="page-subtitle">质量检验数据分析，NCR追踪，不良率监控，品质趋势预警</p>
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

    <NCard title="质量检验记录" size="small" :segmented="true" rounded-10 mt-15>
      <template #header-extra>
        <NSpace>
          <NInput v-model:value="searchKeyword" placeholder="搜索检验单号/产品" clearable style="width: 240px;">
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
  ShieldCheckmarkOutline,
  SearchOutline,
  Refresh,
  CheckboxOutline,
  CloseCircleOutline,
  WarningOutline,
  DocumentTextOutline,
} from '@vicons/ionicons5'

const loading = ref(false)
const searchKeyword = ref('')

const statsCards = ref([
  { label: '检验总数', value: 0, icon: DocumentTextOutline, bg: '#3b82f6' },
  { label: '合格', value: 0, icon: CheckboxOutline, bg: '#10b981' },
  { label: '不合格', value: 0, icon: CloseCircleOutline, bg: '#ef4444' },
  { label: '待处理NCR', value: 0, icon: WarningOutline, bg: '#f59e0b' },
])

const pagination = ref({ page: 1, pageSize: 10, showSizePicker: true, pageSizes: [10, 20, 50] })

const columns = [
  { title: '检验单号', key: 'inspect_no', width: 140, fixed: 'left' },
  { title: '产品名称', key: 'product_name', width: 180 },
  { title: '检验类型', key: 'inspect_type', width: 120 },
  { title: '检验数量', key: 'quantity', width: 100 },
  { title: '合格数', key: 'qualified', width: 100 },
  { title: '不良数', key: 'defective', width: 100 },
  {
    title: '不良率',
    key: 'defect_rate',
    width: 100,
    render: (row) => {
      const rate = row.quantity ? ((row.defective / row.quantity) * 100).toFixed(1) : 0
      return h(NTag, { type: rate > 5 ? 'error' : 'success', size: 'small' }, { default: () => `${rate}%` })
    },
  },
  {
    title: '检验结果',
    key: 'result',
    width: 100,
    render: (row) => {
      const typeMap = { 合格: 'success', 不合格: 'error', 让步接收: 'warning' }
      return h(NTag, { type: typeMap[row.result] || 'default', size: 'small' }, { default: () => row.result })
    },
  },
  { title: '检验日期', key: 'inspect_date', width: 120 },
  { title: '检验员', key: 'inspector', width: 100 },
]

const tableData = ref([])

const filteredData = computed(() => {
  if (!searchKeyword.value) return tableData.value
  const kw = searchKeyword.value.toLowerCase()
  return tableData.value.filter(
    (r) => r.inspect_no?.toLowerCase().includes(kw) || r.product_name?.toLowerCase().includes(kw)
  )
})

const handleRefresh = () => {
  loading.value = true
  setTimeout(() => { loading.value = false }, 500)
}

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
