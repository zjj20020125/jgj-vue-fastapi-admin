<template>
  <div class="page-container">
    <div class="page-header">
      <div class="header-icon-wrapper" style="background: rgba(6, 182, 212, 0.1);">
        <NIcon size="32" color="#06b6d4"><SettingsOutline /></NIcon>
      </div>
      <div class="header-content">
        <h1 class="page-title">工艺参数</h1>
        <p class="page-subtitle">关键工艺参数监控，SPC过程控制，参数偏离预警，工艺稳定性分析</p>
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

    <NCard title="工艺参数监控" size="small" :segmented="true" rounded-10 mt-15>
      <template #header-extra>
        <NSpace>
          <NInput v-model:value="searchKeyword" placeholder="搜索工序/参数名" clearable style="width: 240px;">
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
  SettingsOutline,
  SearchOutline,
  Refresh,
  PulseOutline,
  CheckmarkCircleOutline,
  WarningOutline,
  CloseCircleOutline,
} from '@vicons/ionicons5'

const loading = ref(false)
const searchKeyword = ref('')

const statsCards = ref([
  { label: '监控参数', value: 0, icon: PulseOutline, bg: '#06b6d4' },
  { label: '正常', value: 0, icon: CheckmarkCircleOutline, bg: '#10b981' },
  { label: '偏离预警', value: 0, icon: WarningOutline, bg: '#f59e0b' },
  { label: '超差', value: 0, icon: CloseCircleOutline, bg: '#ef4444' },
])

const pagination = ref({ page: 1, pageSize: 10, showSizePicker: true, pageSizes: [10, 20, 50] })

const columns = [
  { title: '工序', key: 'process', width: 120, fixed: 'left' },
  { title: '参数名称', key: 'param_name', width: 160 },
  { title: '标准值', key: 'standard_value', width: 100 },
  { title: '上限', key: 'upper_limit', width: 100 },
  { title: '下限', key: 'lower_limit', width: 100 },
  { title: '实测值', key: 'actual_value', width: 100 },
  { title: 'CPK', key: 'cpk', width: 80 },
  {
    title: '状态',
    key: 'status',
    width: 100,
    render: (row) => {
      const typeMap = { 正常: 'success', 偏离: 'warning', 超差: 'error' }
      return h(NTag, { type: typeMap[row.status] || 'default', size: 'small' }, { default: () => row.status })
    },
  },
  { title: '采集时间', key: 'collect_time', width: 160 },
  { title: '设备', key: 'equipment', width: 120 },
]

const tableData = ref([])

const filteredData = computed(() => {
  if (!searchKeyword.value) return tableData.value
  const kw = searchKeyword.value.toLowerCase()
  return tableData.value.filter(
    (r) => r.process?.toLowerCase().includes(kw) || r.param_name?.toLowerCase().includes(kw)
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
