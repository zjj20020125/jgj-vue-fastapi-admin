<template>
  <div class="page-container">
    <div class="page-header">
      <div class="header-icon-wrapper" style="background: rgba(99, 102, 241, 0.1);">
        <NIcon size="32" color="#6366f1"><CubeOutline /></NIcon>
      </div>
      <div class="header-content">
        <h1 class="page-title">物料损耗</h1>
        <p class="page-subtitle">物料消耗统计分析，损耗率监控，废料追踪，成本控制</p>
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

    <NCard title="物料损耗明细" size="small" :segmented="true" rounded-10 mt-15>
      <template #header-extra>
        <NSpace>
          <NInput v-model:value="searchKeyword" placeholder="搜索物料编码/名称" clearable style="width: 240px;">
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
  CubeOutline,
  SearchOutline,
  Refresh,
  LayersOutline,
  TrashOutline,
  TrendingDownOutline,
  CashOutline,
} from '@vicons/ionicons5'

const loading = ref(false)
const searchKeyword = ref('')

const statsCards = ref([
  { label: '领料总量', value: 0, icon: LayersOutline, bg: '#3b82f6' },
  { label: '损耗量', value: 0, icon: TrashOutline, bg: '#ef4444' },
  { label: '损耗率', value: '0%', icon: TrendingDownOutline, bg: '#f59e0b' },
  { label: '损耗成本(元)', value: 0, icon: CashOutline, bg: '#8b5cf6' },
])

const pagination = ref({ page: 1, pageSize: 10, showSizePicker: true, pageSizes: [10, 20, 50] })

const columns = [
  { title: '物料编码', key: 'material_no', width: 140, fixed: 'left' },
  { title: '物料名称', key: 'material_name', width: 180 },
  { title: '规格型号', key: 'spec', width: 140 },
  { title: '单位', key: 'unit', width: 80 },
  { title: '领料数量', key: 'issued_qty', width: 100 },
  { title: '实际用量', key: 'actual_qty', width: 100 },
  { title: '损耗数量', key: 'loss_qty', width: 100 },
  {
    title: '损耗率',
    key: 'loss_rate',
    width: 100,
    render: (row) => {
      const rate = row.issued_qty ? ((row.loss_qty / row.issued_qty) * 100).toFixed(1) : 0
      return h(NTag, { type: rate > 3 ? 'error' : 'success', size: 'small' }, { default: () => `${rate}%` })
    },
  },
  { title: '损耗原因', key: 'loss_reason', width: 160 },
  { title: '关联订单', key: 'order_no', width: 140 },
]

const tableData = ref([])

const filteredData = computed(() => {
  if (!searchKeyword.value) return tableData.value
  const kw = searchKeyword.value.toLowerCase()
  return tableData.value.filter(
    (r) => r.material_no?.toLowerCase().includes(kw) || r.material_name?.toLowerCase().includes(kw)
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
