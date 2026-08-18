<template>
  <div class="page-container">
    <div class="page-header">
      <div class="header-icon-wrapper">
        <NIcon size="32" color="#3b82f6"><TrendingUpOutline /></NIcon>
      </div>
      <div class="header-content">
        <h1 class="page-title">生产进度</h1>
        <p class="page-subtitle">实时监控生产订单进度，追踪工序完成情况，保障交付周期</p>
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

    <NCard title="生产订单进度明细" size="small" :segmented="true" rounded-10 mt-15>
      <template #header-extra>
        <NSpace>
          <NInput v-model:value="searchKeyword" placeholder="搜索订单号/产品名称" clearable style="width: 240px;">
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
  TrendingUpOutline,
  SearchOutline,
  Refresh,
  CubeOutline,
  CheckmarkCircleOutline,
  TimeOutline,
  AlertCircleOutline,
} from '@vicons/ionicons5'

const loading = ref(false)
const searchKeyword = ref('')

const statsCards = ref([
  { label: '在产订单', value: 0, icon: CubeOutline, bg: '#3b82f6' },
  { label: '已完工', value: 0, icon: CheckmarkCircleOutline, bg: '#10b981' },
  { label: '进行中', value: 0, icon: TimeOutline, bg: '#f59e0b' },
  { label: '延期预警', value: 0, icon: AlertCircleOutline, bg: '#ef4444' },
])

const pagination = ref({
  page: 1,
  pageSize: 10,
  showSizePicker: true,
  pageSizes: [10, 20, 50],
})

const columns = [
  { title: '订单编号', key: 'order_no', width: 140, fixed: 'left' },
  { title: '产品名称', key: 'product_name', width: 180 },
  { title: '工序', key: 'process', width: 120 },
  {
    title: '进度',
    key: 'progress',
    width: 180,
    render: (row) =>
      h(NProgress, {
        type: 'line',
        percentage: row.progress || 0,
        indicatorPlacement: 'inside',
        status: row.progress >= 100 ? 'success' : 'default',
      }),
  },
  {
    title: '状态',
    key: 'status',
    width: 100,
    render: (row) => {
      const typeMap = { 已完工: 'success', 进行中: 'info', 未开始: 'default', 延期: 'error' }
      return h(NTag, { type: typeMap[row.status] || 'default', size: 'small' }, { default: () => row.status })
    },
  },
  { title: '计划开工', key: 'plan_start', width: 120 },
  { title: '计划完工', key: 'plan_end', width: 120 },
  { title: '实际完工', key: 'actual_end', width: 120 },
  { title: '负责人', key: 'owner', width: 100 },
]

const tableData = ref([])

const filteredData = computed(() => {
  if (!searchKeyword.value) return tableData.value
  const kw = searchKeyword.value.toLowerCase()
  return tableData.value.filter(
    (r) => r.order_no?.toLowerCase().includes(kw) || r.product_name?.toLowerCase().includes(kw)
  )
})

const handleRefresh = () => {
  loading.value = true
  setTimeout(() => {
    loading.value = false
  }, 500)
}

onMounted(() => {
  // 初始化加载
})
</script>

<style scoped>
.page-container {
  padding: 16px;
}
.page-header {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-bottom: 20px;
}
.header-icon-wrapper {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  background: rgba(59, 130, 246, 0.1);
  display: flex;
  align-items: center;
  justify-content: center;
}
.page-title {
  font-size: 22px;
  font-weight: 700;
  margin: 0;
  color: #1f2937;
}
.page-subtitle {
  font-size: 13px;
  color: #6b7280;
  margin: 4px 0 0;
}
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}
.stat-card {
  background: #fff;
  border-radius: 10px;
  padding: 18px;
  display: flex;
  align-items: center;
  gap: 14px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
}
.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.stat-value {
  font-size: 26px;
  font-weight: 700;
  color: #1f2937;
  line-height: 1.2;
}
.stat-label {
  font-size: 13px;
  color: #6b7280;
  margin-top: 2px;
}
</style>
