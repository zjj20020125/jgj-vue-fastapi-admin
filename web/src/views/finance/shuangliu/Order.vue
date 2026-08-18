<template>
  <div class="page-container">
    <div class="page-header">
      <div class="header-icon-wrapper" style="background: rgba(34, 197, 94, 0.1);">
        <NIcon size="32" color="#22c55e"><CubeOutline /></NIcon>
      </div>
      <div class="header-content">
        <h1 class="page-title">订单交付</h1>
        <p class="page-subtitle">订单交付进度追踪，准交率统计，延期预警，客户满意度</p>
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

    <NCard title="订单交付明细" size="small" :segmented="true" rounded-10 mt-15>
      <template #header-extra>
        <NSpace>
          <NInput v-model:value="searchKeyword" placeholder="搜索订单号/客户" clearable style="width: 240px;">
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
import { NCard, NDataTable, NButton, NInput, NIcon, NSpace, NTag, NProgress } from 'naive-ui'
import {
  CubeOutline,
  SearchOutline,
  Refresh,
  CheckmarkCircleOutline,
  TimeOutline,
  AlertCircleOutline,
  CalendarOutline,
} from '@vicons/ionicons5'

const loading = ref(false)
const searchKeyword = ref('')

const statsCards = ref([
  { label: '订单总数', value: 0, icon: CubeOutline, bg: '#3b82f6' },
  { label: '已交付', value: 0, icon: CheckmarkCircleOutline, bg: '#10b981' },
  { label: '准交率', value: '0%', icon: CalendarOutline, bg: '#22c55e' },
  { label: '延期预警', value: 0, icon: AlertCircleOutline, bg: '#ef4444' },
])

const pagination = ref({ page: 1, pageSize: 10, showSizePicker: true, pageSizes: [10, 20, 50] })

const columns = [
  { title: '订单编号', key: 'order_no', width: 140, fixed: 'left' },
  { title: '客户名称', key: 'customer', width: 160 },
  { title: '产品名称', key: 'product_name', width: 180 },
  { title: '订单数量', key: 'quantity', width: 100 },
  { title: '已交数量', key: 'delivered_qty', width: 100 },
  {
    title: '交付进度',
    key: 'progress',
    width: 160,
    render: (row) =>
      h(NProgress, {
        type: 'line',
        percentage: row.quantity ? Math.round((row.delivered_qty / row.quantity) * 100) : 0,
        indicatorPlacement: 'inside',
        status: row.delivered_qty >= row.quantity ? 'success' : 'default',
      }),
  },
  { title: '要求交期', key: 'required_date', width: 120 },
  { title: '承诺交期', key: 'promised_date', width: 120 },
  { title: '实际交期', key: 'actual_date', width: 120 },
  {
    title: '状态',
    key: 'status',
    width: 100,
    render: (row) => {
      const typeMap = { 已交付: 'success', 生产中: 'info', 待排产: 'default', 延期: 'error' }
      return h(NTag, { type: typeMap[row.status] || 'default', size: 'small' }, { default: () => row.status })
    },
  },
]

const tableData = ref([])

const filteredData = computed(() => {
  if (!searchKeyword.value) return tableData.value
  const kw = searchKeyword.value.toLowerCase()
  return tableData.value.filter(
    (r) => r.order_no?.toLowerCase().includes(kw) || r.customer?.toLowerCase().includes(kw)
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
