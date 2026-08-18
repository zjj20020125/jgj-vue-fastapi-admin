<template>
  <div class="page-container">
    <div class="page-header">
      <div class="header-icon-wrapper" style="background: rgba(20, 184, 166, 0.1);">
        <NIcon size="32" color="#14b8a6"><CashOutline /></NIcon>
      </div>
      <div class="header-content">
        <h1 class="page-title">生产成本</h1>
        <p class="page-subtitle">生产成本核算分析，料工费分摊，成本趋势对比，利润率监控</p>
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

    <NCard title="生产成本明细" size="small" :segmented="true" rounded-10 mt-15>
      <template #header-extra>
        <NSpace>
          <NInput v-model:value="searchKeyword" placeholder="搜索订单号/产品" clearable style="width: 240px;">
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
  CashOutline,
  SearchOutline,
  Refresh,
  CubeOutline,
  PeopleOutline,
  ConstructOutline,
  TrendingUpOutline,
} from '@vicons/ionicons5'

const loading = ref(false)
const searchKeyword = ref('')

const statsCards = ref([
  { label: '总成本(元)', value: 0, icon: CashOutline, bg: '#14b8a6' },
  { label: '材料成本(元)', value: 0, icon: CubeOutline, bg: '#3b82f6' },
  { label: '人工成本(元)', value: 0, icon: PeopleOutline, bg: '#f59e0b' },
  { label: '制造费用(元)', value: 0, icon: ConstructOutline, bg: '#8b5cf6' },
])

const pagination = ref({ page: 1, pageSize: 10, showSizePicker: true, pageSizes: [10, 20, 50] })

const columns = [
  { title: '订单编号', key: 'order_no', width: 140, fixed: 'left' },
  { title: '产品名称', key: 'product_name', width: 180 },
  { title: '生产数量', key: 'quantity', width: 100 },
  { title: '材料成本', key: 'material_cost', width: 120, render: (r) => formatMoney(r.material_cost) },
  { title: '人工成本', key: 'labor_cost', width: 120, render: (r) => formatMoney(r.labor_cost) },
  { title: '制造费用', key: 'overhead_cost', width: 120, render: (r) => formatMoney(r.overhead_cost) },
  { title: '总成本', key: 'total_cost', width: 120, render: (r) => formatMoney(r.total_cost) },
  { title: '单位成本', key: 'unit_cost', width: 120, render: (r) => formatMoney(r.unit_cost) },
  {
    title: '利润率',
    key: 'profit_rate',
    width: 100,
    render: (row) => {
      const rate = row.profit_rate || 0
      return h(NTag, { type: rate >= 20 ? 'success' : rate >= 10 ? 'warning' : 'error', size: 'small' }, { default: () => `${rate}%` })
    },
  },
]

const formatMoney = (val) => {
  if (val == null) return '-'
  return Number(val).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const tableData = ref([])

const filteredData = computed(() => {
  if (!searchKeyword.value) return tableData.value
  const kw = searchKeyword.value.toLowerCase()
  return tableData.value.filter(
    (r) => r.order_no?.toLowerCase().includes(kw) || r.product_name?.toLowerCase().includes(kw)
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
