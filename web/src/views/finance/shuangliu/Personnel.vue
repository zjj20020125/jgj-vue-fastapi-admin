<template>
  <div class="page-container">
    <div class="page-header">
      <div class="header-icon-wrapper" style="background: rgba(236, 72, 153, 0.1);">
        <NIcon size="32" color="#ec4899"><PeopleOutline /></NIcon>
      </div>
      <div class="header-content">
        <h1 class="page-title">人员效能</h1>
        <p class="page-subtitle">人员工时统计，效率分析，产出绩效，人力成本评估</p>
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

    <NCard title="人员效能明细" size="small" :segmented="true" rounded-10 mt-15>
      <template #header-extra>
        <NSpace>
          <NInput v-model:value="searchKeyword" placeholder="搜索工号/姓名" clearable style="width: 240px;">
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
  PeopleOutline,
  SearchOutline,
  Refresh,
  PersonOutline,
  TimeOutline,
  StatsChartOutline,
  CashOutline,
} from '@vicons/ionicons5'

const loading = ref(false)
const searchKeyword = ref('')

const statsCards = ref([
  { label: '在岗人数', value: 0, icon: PersonOutline, bg: '#3b82f6' },
  { label: '总工时(h)', value: 0, icon: TimeOutline, bg: '#10b981' },
  { label: '平均效率', value: '0%', icon: StatsChartOutline, bg: '#f59e0b' },
  { label: '人力成本(元)', value: 0, icon: CashOutline, bg: '#ec4899' },
])

const pagination = ref({ page: 1, pageSize: 10, showSizePicker: true, pageSizes: [10, 20, 50] })

const columns = [
  { title: '工号', key: 'employee_no', width: 100, fixed: 'left' },
  { title: '姓名', key: 'employee_name', width: 100, fixed: 'left' },
  { title: '所属车间', key: 'workshop', width: 120 },
  { title: '岗位', key: 'position', width: 120 },
  { title: '出勤天数', key: 'attendance_days', width: 100 },
  { title: '工时(h)', key: 'work_hours', width: 100 },
  { title: '产出数量', key: 'output_qty', width: 100 },
  { title: '合格数', key: 'qualified_qty', width: 100 },
  {
    title: '效率',
    key: 'efficiency',
    width: 160,
    render: (row) =>
      h(NProgress, {
        type: 'line',
        percentage: row.efficiency || 0,
        indicatorPlacement: 'inside',
        status: row.efficiency >= 90 ? 'success' : row.efficiency >= 70 ? 'default' : 'error',
      }),
  },
  {
    title: '绩效等级',
    key: 'grade',
    width: 100,
    render: (row) => {
      const typeMap = { A: 'success', B: 'info', C: 'warning', D: 'error' }
      return h(NTag, { type: typeMap[row.grade] || 'default', size: 'small' }, { default: () => row.grade || '-' })
    },
  },
]

const tableData = ref([])

const filteredData = computed(() => {
  if (!searchKeyword.value) return tableData.value
  const kw = searchKeyword.value.toLowerCase()
  return tableData.value.filter(
    (r) => r.employee_no?.toLowerCase().includes(kw) || r.employee_name?.toLowerCase().includes(kw)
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
