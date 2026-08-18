<template>
  <div class="page-container">
    <div class="page-header">
      <div class="header-icon-wrapper" style="background: rgba(249, 115, 22, 0.1);">
        <NIcon size="32" color="#f97316"><ConstructOutline /></NIcon>
      </div>
      <div class="header-content">
        <h1 class="page-title">设备运维</h1>
        <p class="page-subtitle">设备运行状态监控，维修保养管理，设备综合效率(OEE)分析</p>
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

    <NCard title="设备运维记录" size="small" :segmented="true" rounded-10 mt-15>
      <template #header-extra>
        <NSpace>
          <NInput v-model:value="searchKeyword" placeholder="搜索设备编号/名称" clearable style="width: 240px;">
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
  ConstructOutline,
  SearchOutline,
  Refresh,
  HardwareChipOutline,
  BuildOutline,
  WarningOutline,
  CheckmarkCircleOutline,
} from '@vicons/ionicons5'

const loading = ref(false)
const searchKeyword = ref('')

const statsCards = ref([
  { label: '设备总数', value: 0, icon: HardwareChipOutline, bg: '#3b82f6' },
  { label: '运行中', value: 0, icon: CheckmarkCircleOutline, bg: '#10b981' },
  { label: '维修中', value: 0, icon: BuildOutline, bg: '#f59e0b' },
  { label: '故障预警', value: 0, icon: WarningOutline, bg: '#ef4444' },
])

const pagination = ref({ page: 1, pageSize: 10, showSizePicker: true, pageSizes: [10, 20, 50] })

const columns = [
  { title: '设备编号', key: 'equipment_no', width: 140, fixed: 'left' },
  { title: '设备名称', key: 'equipment_name', width: 180 },
  { title: '设备类型', key: 'equipment_type', width: 120 },
  { title: '所在车间', key: 'workshop', width: 120 },
  {
    title: '运行状态',
    key: 'status',
    width: 100,
    render: (row) => {
      const typeMap = { 运行中: 'success', 维修中: 'warning', 停机: 'error', 待机: 'default' }
      return h(NTag, { type: typeMap[row.status] || 'default', size: 'small' }, { default: () => row.status })
    },
  },
  {
    title: 'OEE',
    key: 'oee',
    width: 160,
    render: (row) =>
      h(NProgress, {
        type: 'line',
        percentage: row.oee || 0,
        indicatorPlacement: 'inside',
        status: row.oee >= 85 ? 'success' : row.oee >= 60 ? 'default' : 'error',
      }),
  },
  { title: '上次保养', key: 'last_maintenance', width: 120 },
  { title: '下次保养', key: 'next_maintenance', width: 120 },
  { title: '负责人', key: 'owner', width: 100 },
]

const tableData = ref([])

const filteredData = computed(() => {
  if (!searchKeyword.value) return tableData.value
  const kw = searchKeyword.value.toLowerCase()
  return tableData.value.filter(
    (r) => r.equipment_no?.toLowerCase().includes(kw) || r.equipment_name?.toLowerCase().includes(kw)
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
