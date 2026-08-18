<template>
  <div class="honor-container">
    <!-- 页面头部 -->
    <div class="page-header">
      <h1 class="page-title">荣誉管理</h1>
      <p class="page-subtitle">个人与集体荣誉统计分析平台</p>
    </div>

    <!-- 总览统计卡片 -->
    <div class="stats-grid" v-loading="loading">
      <div class="stat-card" v-for="item in statCards" :key="item.label">
        <div class="stat-icon" :style="{ background: item.color }">
          <span>{{ item.icon }}</span>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ item.value }}</div>
          <div class="stat-label">{{ item.label }}</div>
        </div>
      </div>
    </div>

    <!-- 图表区域 -->
    <div class="chart-row">
      <div class="chart-card">
        <div class="chart-title">年度荣誉趋势</div>
        <div ref="yearChartRef" class="chart-body"></div>
      </div>
      <div class="chart-card">
        <div class="chart-title">荣誉级别分布</div>
        <div ref="levelChartRef" class="chart-body"></div>
      </div>
    </div>

    <div class="chart-card full-width">
      <div class="chart-title">部门荣誉统计</div>
      <div ref="deptChartRef" class="chart-body"></div>
    </div>

    <!-- 排名区域 -->
    <div class="ranking-row">
      <div class="ranking-card">
        <div class="chart-title">个人荣誉 TOP 10</div>
        <n-data-table
          :columns="personalRankColumns"
          :data="personalRanking"
          :bordered="false"
          size="small"
          :pagination="false"
        />
      </div>
      <div class="ranking-card">
        <div class="chart-title">集体荣誉 TOP 10</div>
        <n-data-table
          :columns="collectiveRankColumns"
          :data="collectiveRanking"
          :bordered="false"
          size="small"
          :pagination="false"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick, computed } from 'vue'
import * as echarts from 'echarts'
import { NDataTable } from 'naive-ui'
import honorApi from '@/api/honor'

const loading = ref(false)
const overview = ref({})
const yearStats = ref([])
const deptStats = ref([])
const personalRanking = ref([])
const collectiveRanking = ref([])

// 统计卡片
const statCards = computed(() => [
  { label: '个人荣誉总数', value: overview.value.total_personal_honors ?? 0, icon: '🏆', color: 'linear-gradient(135deg, #667eea, #764ba2)' },
  { label: '集体荣誉总数', value: overview.value.total_collective_honors ?? 0, icon: '🥇', color: 'linear-gradient(135deg, #f093fb, #f5576c)' },
  { label: '员工总数', value: overview.value.total_employees ?? 0, icon: '👤', color: 'linear-gradient(135deg, #4facfe, #00f2fe)' },
  { label: '部门总数', value: overview.value.total_departments ?? 0, icon: '🏢', color: 'linear-gradient(135deg, #43e97b, #38f9d7)' },
  { label: '国家级荣誉', value: overview.value.national_count ?? 0, icon: '⭐', color: 'linear-gradient(135deg, #fa709a, #fee140)' },
  { label: '省级荣誉', value: overview.value.provincial_count ?? 0, icon: '🌟', color: 'linear-gradient(135deg, #30cfd0, #330867)' },
  { label: '市级荣誉', value: overview.value.city_count ?? 0, icon: '✨', color: 'linear-gradient(135deg, #a8edea, #fed6e3)' },
  { label: '集团公司级', value: overview.value.group_count ?? 0, icon: '🎖️', color: 'linear-gradient(135deg, #d299c2, #fef9d7)' },
  { label: '内部级荣誉', value: overview.value.internal_count ?? 0, icon: '📌', color: 'linear-gradient(135deg, #89f7fe, #66a6ff)' },
])

// 排名表格列
const personalRankColumns = [
  { title: '排名', key: 'rank', width: 60, align: 'center' },
  { title: '姓名', key: 'name' },
  { title: '荣誉数量', key: 'honor_count', align: 'center' },
]
const collectiveRankColumns = [
  { title: '排名', key: 'rank', width: 60, align: 'center' },
  { title: '集体名称', key: 'name' },
  { title: '荣誉数量', key: 'honor_count', align: 'center' },
]

// 图表
const yearChartRef = ref(null)
const levelChartRef = ref(null)
const deptChartRef = ref(null)
let yearChart = null
let levelChart = null
let deptChart = null

function initYearChart() {
  if (!yearChartRef.value) return
  yearChart = echarts.init(yearChartRef.value)
  const years = yearStats.value.map(s => s.year)
  const personal = yearStats.value.map(s => s.personal_count)
  const collective = yearStats.value.map(s => s.collective_count)
  yearChart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['个人荣誉', '集体荣誉'], bottom: 0 },
    grid: { top: 20, left: 40, right: 20, bottom: 40 },
    xAxis: { type: 'category', data: years },
    yAxis: { type: 'value' },
    series: [
      { name: '个人荣誉', type: 'bar', data: personal, itemStyle: { color: '#667eea' } },
      { name: '集体荣誉', type: 'bar', data: collective, itemStyle: { color: '#f5576c' } },
    ],
  })
}

function initLevelChart() {
  if (!levelChartRef.value) return
  levelChart = echarts.init(levelChartRef.value)
  const data = [
    { name: '国家级', value: overview.value.national_count ?? 0 },
    { name: '省级', value: overview.value.provincial_count ?? 0 },
    { name: '市级', value: overview.value.city_count ?? 0 },
    { name: '集团公司级', value: overview.value.group_count ?? 0 },
    { name: '内部级', value: overview.value.internal_count ?? 0 },
  ].filter(d => d.value > 0)
  levelChart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    legend: { bottom: 0, type: 'scroll' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['50%', '45%'],
      data,
      label: { formatter: '{b}\n{c}' },
    }],
  })
}

function initDeptChart() {
  if (!deptChartRef.value) return
  deptChart = echarts.init(deptChartRef.value)
  const sorted = [...deptStats.value].sort((a, b) => (b.personal_count + b.collective_count) - (a.personal_count + a.collective_count))
  deptChart.setOption({
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: { data: ['个人荣誉', '集体荣誉'], bottom: 0 },
    grid: { top: 20, left: 100, right: 20, bottom: 40 },
    xAxis: { type: 'value' },
    yAxis: { type: 'category', data: sorted.map(s => s.dept_name), inverse: true },
    series: [
      { name: '个人荣誉', type: 'bar', data: sorted.map(s => s.personal_count), itemStyle: { color: '#667eea' } },
      { name: '集体荣誉', type: 'bar', data: sorted.map(s => s.collective_count), itemStyle: { color: '#f5576c' } },
    ],
  })
}

function handleResize() {
  yearChart?.resize()
  levelChart?.resize()
  deptChart?.resize()
}

async function loadData() {
  loading.value = true
  try {
    const [overviewRes, yearRes, deptRes, personalRes, collectiveRes] = await Promise.all([
      honorApi.getOverview(),
      honorApi.getYearStats({ start_year: 2018, end_year: 2025 }),
      honorApi.getDeptStats(),
      honorApi.getPersonalRanking({ limit: 10 }),
      honorApi.getCollectiveRanking({ limit: 10 }),
    ])
    overview.value = overviewRes.data || {}
    yearStats.value = yearRes.data || []
    deptStats.value = deptRes.data || []
    personalRanking.value = personalRes.data || []
    collectiveRanking.value = collectiveRes.data || []
    await nextTick()
    initYearChart()
    initLevelChart()
    initDeptChart()
  } catch (e) {
    console.error('加载荣誉数据失败:', e)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadData()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  yearChart?.dispose()
  levelChart?.dispose()
  deptChart?.dispose()
})
</script>

<style lang="scss" scoped>
.honor-container {
  padding: 16px 24px;
}

.page-header {
  margin-bottom: 20px;

  .page-title {
    font-size: 22px;
    font-weight: 700;
    color: #333;
    margin: 0 0 4px 0;
  }

  .page-subtitle {
    font-size: 14px;
    color: #999;
    margin: 0;
  }
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 16px;
  margin-bottom: 20px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  background: #fff;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  transition: transform 0.2s;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  }

  .stat-icon {
    width: 48px;
    height: 48px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
    flex-shrink: 0;
  }

  .stat-info {
    flex: 1;
    min-width: 0;
  }

  .stat-value {
    font-size: 24px;
    font-weight: 700;
    color: #333;
    line-height: 1.2;
  }

  .stat-label {
    font-size: 13px;
    color: #999;
    margin-top: 2px;
  }
}

.chart-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 16px;
}

.chart-card {
  background: #fff;
  border-radius: 10px;
  padding: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);

  &.full-width {
    margin-bottom: 16px;
  }

  .chart-title {
    font-size: 16px;
    font-weight: 600;
    color: #333;
    margin-bottom: 12px;
  }

  .chart-body {
    height: 300px;
  }
}

.ranking-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.ranking-card {
  background: #fff;
  border-radius: 10px;
  padding: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);

  .chart-title {
    font-size: 16px;
    font-weight: 600;
    color: #333;
    margin-bottom: 12px;
  }
}

@media (max-width: 768px) {
  .chart-row, .ranking-row {
    grid-template-columns: 1fr;
  }
}
</style>
