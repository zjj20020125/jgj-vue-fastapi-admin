<script setup>
import { ref, onMounted, onUnmounted, computed, nextTick } from 'vue'
import * as echarts from 'echarts'
import { NDataTable, NSelect, NInput, NButton } from 'naive-ui'
import productionApi from '@/api/production'

const loading = ref(false)
const overview = ref(null)
const tableData = ref([])
const total = ref(0)

// 筛选
const filters = ref({
  material_category: null,
  warehouse: null,
  inventory_org: null,
  project: null,
  zero_only: false,
  keyword: '',
})
const page = ref(1)
const pageSize = ref(20)

// 下拉选项
const categoryOptions = ref([])
const warehouseOptions = ref([])
const orgOptions = ref([])
const projectOptions = ref([])

// 图表DOM引用
const categoryChartEl = ref(null)
const warehouseChartEl = ref(null)
const orgChartEl = ref(null)
const projectChartEl = ref(null)
// 图表实例
let chartInstances = []

// KPI数据
const kpi = computed(() => {
  if (!overview.value) return { total: 0, inStock: 0, zeroQty: 0, zeroRatio: 0 }
  return {
    total: overview.value.total_items,
    inStock: overview.value.in_stock_items,
    zeroQty: overview.value.zero_qty_items,
    zeroRatio: overview.value.zero_qty_ratio,
  }
})

// 表格列
const columns = [
  { title: '物料分类', key: 'material_category', width: 100, fixed: 'left' },
  { title: '物料编码', key: 'material_code', width: 130 },
  { title: '物料名称', key: 'material_name', width: 140 },
  { title: '物料简称', key: 'material_short', width: 130 },
  { title: '规格型号', key: 'spec_model', width: 100 },
  { title: '单位', key: 'unit', width: 60 },
  {
    title: '库存数量', key: 'quantity', width: 120, align: 'right',
    render: (row) => {
      const qty = row.quantity || 0
      const color = qty === 0 ? '#e88080' : qty < 1000 ? '#e6a23c' : '#67c23a'
      return qty.toLocaleString() + ' ' + (row.unit || '')
    },
  },
  { title: '仓库', key: 'warehouse', width: 170 },
  { title: '库存组织', key: 'inventory_org', width: 100 },
  { title: '项目', key: 'project', width: 100 },
]

const rowKey = (row) => row.id

function initCharts() {
  // 销毁旧实例
  chartInstances.forEach(c => c && c.dispose && c.dispose())
  chartInstances = []

  if (!overview.value) return

  // 1. 物料分类饼图
  if (categoryChartEl.value) {
    const chart = echarts.init(categoryChartEl.value)
    const data = (overview.value.category_stats || []).map(c => ({
      name: c.material_category || '未分类',
      value: c.item_count,
    }))
    chart.setOption({
      tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
      legend: { bottom: 0, type: 'scroll' },
      series: [{
        type: 'pie', radius: ['40%', '70%'],
        itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 },
        label: { show: false },
        emphasis: { label: { show: true, fontSize: 14, fontWeight: 'bold' } },
        data,
      }],
      color: ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452', '#9a60b4'],
    })
    chartInstances.push(chart)
  }

  // 2. 仓库库存柱状图
  if (warehouseChartEl.value) {
    const chart = echarts.init(warehouseChartEl.value)
    const sorted = [...(overview.value.warehouse_stats || [])].sort((a, b) => (b.total_qty || 0) - (a.total_qty || 0))
    const names = sorted.map(w => (w.warehouse || '').replace(/（.*）/, '').slice(0, 8))
    const qtyData = sorted.map(w => Math.round(w.total_qty || 0))
    const countData = sorted.map(w => w.item_count)
    chart.setOption({
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
      legend: { data: ['库存数量', '物料种类'], top: 0 },
      grid: { left: '3%', right: '4%', bottom: '15%', containLabel: true },
      xAxis: { type: 'category', data: names, axisLabel: { rotate: 30, fontSize: 11 } },
      yAxis: [
        { type: 'value', name: '库存数量' },
        { type: 'value', name: '种类数' },
      ],
      series: [
        { name: '库存数量', type: 'bar', data: qtyData, itemStyle: { color: '#5470c6' } },
        { name: '物料种类', type: 'bar', yAxisIndex: 1, data: countData, itemStyle: { color: '#91cc75' } },
      ],
    })
    chartInstances.push(chart)
  }

  // 3. 库存组织分布
  if (orgChartEl.value) {
    const chart = echarts.init(orgChartEl.value)
    const data = (overview.value.org_stats || []).map(o => ({
      name: o.inventory_org || '未指定',
      value: Math.round(o.total_qty || 0),
    }))
    chart.setOption({
      tooltip: { trigger: 'item', formatter: '{b}: {c} KG' },
      series: [{
        type: 'pie', radius: '65%',
        data,
        label: { formatter: '{b}\n{d}%' },
        color: ['#5470c6', '#fac858', '#91cc75'],
      }],
    })
    chartInstances.push(chart)
  }

  // 4. 项目物料分布
  if (projectChartEl.value) {
    const chart = echarts.init(projectChartEl.value)
    const data = (overview.value.project_stats || []).map(p => ({
      name: p.project || '未指定',
      value: p.item_count,
    }))
    chart.setOption({
      tooltip: { trigger: 'item', formatter: '{b}: {c} 种物料' },
      series: [{
        type: 'treemap',
        data,
        roam: false, nodeClick: false,
        breadcrumb: { show: false },
        label: { show: true, formatter: '{b}\n{c}种' },
        itemStyle: { borderColor: '#fff', borderWidth: 2, gapWidth: 2 },
        levels: [{ itemStyle: { borderColor: '#fff', borderWidth: 2, gapWidth: 2 } }],
      }],
    })
    chartInstances.push(chart)
  }
}

async function loadOverview() {
  try {
    const res = await productionApi.getWarehouseOverview()
    overview.value = res.data
    if (res.data.category_stats) {
      categoryOptions.value = res.data.category_stats
        .filter(c => c.material_category)
        .map(c => ({ label: c.material_category, value: c.material_category }))
    }
    if (res.data.warehouse_stats) {
      warehouseOptions.value = res.data.warehouse_stats
        .filter(w => w.warehouse)
        .map(w => ({ label: w.warehouse, value: w.warehouse }))
    }
    if (res.data.org_stats) {
      orgOptions.value = res.data.org_stats
        .filter(o => o.inventory_org)
        .map(o => ({ label: o.inventory_org, value: o.inventory_org }))
    }
    if (res.data.project_stats) {
      projectOptions.value = res.data.project_stats
        .filter(p => p.project)
        .map(p => ({ label: p.project, value: p.project }))
    }
    await nextTick()
    initCharts()
  } catch (e) {
    console.error('加载概览失败:', e)
  }
}

async function loadList() {
  loading.value = true
  try {
    const params = {
      page: page.value,
      page_size: pageSize.value,
    }
    if (filters.value.material_category) params.material_category = filters.value.material_category
    if (filters.value.warehouse) params.warehouse = filters.value.warehouse
    if (filters.value.inventory_org) params.inventory_org = filters.value.inventory_org
    if (filters.value.project) params.project = filters.value.project
    if (filters.value.zero_only) params.zero_only = true
    if (filters.value.keyword) params.keyword = filters.value.keyword

    const res = await productionApi.getWarehouseList(params)
    tableData.value = res.data || []
    total.value = res.total || 0
  } catch (e) {
    console.error('加载列表失败:', e)
  } finally {
    loading.value = false
  }
}

function handlePageChange(p) {
  page.value = p
  loadList()
}

function handlePageSizeChange(ps) {
  pageSize.value = ps
  page.value = 1
  loadList()
}

function handleFilter() {
  page.value = 1
  loadList()
}

function handleReset() {
  filters.value = { material_category: null, warehouse: null, inventory_org: null, project: null, zero_only: false, keyword: '' }
  page.value = 1
  loadList()
}

function handleResize() {
  chartInstances.forEach(c => c && c.resize && c.resize())
}

onMounted(() => {
  loadOverview()
  loadList()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  chartInstances.forEach(c => c && c.dispose && c.dispose())
})
</script>

<template>
  <div class="warehouse-dashboard">
    <div class="page-header">
      <h1 class="page-title">A类物料仓储预警</h1>
      <p class="page-subtitle">实时监控A类物料库存状态，及时识别零库存与低库存风险</p>
    </div>

    <!-- KPI 卡片 -->
    <div class="kpi-row" v-if="overview">
      <div class="kpi-card total">
        <div class="kpi-icon">
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4"/>
          </svg>
        </div>
        <div class="kpi-content">
          <div class="kpi-value">{{ kpi.total }}</div>
          <div class="kpi-label">物料总种类</div>
        </div>
      </div>
      <div class="kpi-card in-stock">
        <div class="kpi-icon">
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>
            <polyline points="22 4 12 14.01 9 11.01"/>
          </svg>
        </div>
        <div class="kpi-content">
          <div class="kpi-value">{{ kpi.inStock }}</div>
          <div class="kpi-label">有库存种类</div>
        </div>
      </div>
      <div class="kpi-card zero">
        <div class="kpi-icon">
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10"/>
            <line x1="15" y1="9" x2="9" y2="15"/>
            <line x1="9" y1="9" x2="15" y2="15"/>
          </svg>
        </div>
        <div class="kpi-content">
          <div class="kpi-value">{{ kpi.zeroQty }}</div>
          <div class="kpi-label">零库存种类</div>
        </div>
      </div>
      <div class="kpi-card ratio">
        <div class="kpi-icon">
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M3 3v18h18"/>
            <path d="M18 17V9M13 17V5M8 17v-3"/>
          </svg>
        </div>
        <div class="kpi-content">
          <div class="kpi-value">{{ kpi.zeroRatio }}%</div>
          <div class="kpi-label">零库存占比</div>
        </div>
      </div>
    </div>

    <!-- 图表区域 -->
    <div class="chart-grid" v-if="overview">
      <div class="chart-card">
        <div class="chart-card-title">物料分类分布</div>
        <div ref="categoryChartEl" class="chart"></div>
      </div>
      <div class="chart-card">
        <div class="chart-card-title">各仓库库存分布</div>
        <div ref="warehouseChartEl" class="chart"></div>
      </div>
      <div class="chart-card">
        <div class="chart-card-title">库存组织分布</div>
        <div ref="orgChartEl" class="chart"></div>
      </div>
      <div class="chart-card">
        <div class="chart-card-title">项目物料分布</div>
        <div ref="projectChartEl" class="chart"></div>
      </div>
    </div>

    <!-- 筛选 + 数据表 -->
    <div class="table-section">
      <div class="filter-bar">
        <n-select
          v-model:value="filters.material_category"
          :options="categoryOptions"
          placeholder="物料分类"
          clearable
          size="small"
          style="width: 140px"
        />
        <n-select
          v-model:value="filters.warehouse"
          :options="warehouseOptions"
          placeholder="仓库"
          clearable
          size="small"
          style="width: 180px"
        />
        <n-select
          v-model:value="filters.inventory_org"
          :options="orgOptions"
          placeholder="库存组织"
          clearable
          size="small"
          style="width: 130px"
        />
        <n-select
          v-model:value="filters.project"
          :options="projectOptions"
          placeholder="项目"
          clearable
          size="small"
          style="width: 120px"
        />
        <n-input
          v-model:value="filters.keyword"
          placeholder="搜索物料名称/简称/规格"
          clearable
          size="small"
          style="width: 220px"
          @keyup.enter="handleFilter"
        />
        <n-button size="small" type="primary" @click="handleFilter">查询</n-button>
        <n-button size="small" @click="handleReset">重置</n-button>
        <n-button
          size="small"
          :type="filters.zero_only ? 'warning' : 'default'"
          @click="filters.zero_only = !filters.zero_only; handleFilter()"
        >
          {{ filters.zero_only ? '显示全部' : '仅看零库存' }}
        </n-button>
      </div>

      <n-data-table
        :columns="columns"
        :data="tableData"
        :loading="loading"
        :row-key="rowKey"
        :bordered="true"
        :single-line="false"
        size="small"
        :max-height="500"
        remote
        :pagination="{
          page: page,
          pageSize: pageSize,
          itemCount: total,
          showSizePicker: true,
          pageSizes: [20, 50, 100, 200],
          onChange: handlePageChange,
          onUpdatePageSize: handlePageSizeChange,
        }"
      />
    </div>
  </div>
</template>

<style scoped>
.warehouse-dashboard {
  padding: 20px;
  background: #f5f6fb;
  min-height: 100vh;
}
.page-header {
  margin-bottom: 20px;
}
.page-title {
  font-size: 22px;
  font-weight: 700;
  margin: 0 0 4px 0;
  color: #1a1a2e;
}
.page-subtitle {
  font-size: 13px;
  color: #888;
  margin: 0;
}

.kpi-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}
.kpi-card {
  background: #fff;
  border-radius: 10px;
  padding: 18px 20px;
  display: flex;
  align-items: center;
  gap: 14px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
  border-top: 3px solid;
  transition: transform 0.2s;
}
.kpi-card:hover {
  transform: translateY(-2px);
}
.kpi-card.total { border-top-color: #5470c6; }
.kpi-card.in-stock { border-top-color: #91cc75; }
.kpi-card.zero { border-top-color: #ee6666; }
.kpi-card.ratio { border-top-color: #fac858; }
.kpi-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.kpi-card.total .kpi-icon { background: #eef2ff; color: #5470c6; }
.kpi-card.in-stock .kpi-icon { background: #f0f9eb; color: #91cc75; }
.kpi-card.zero .kpi-icon { background: #fef0f0; color: #ee6666; }
.kpi-card.ratio .kpi-icon { background: #fdf6ec; color: #fac858; }
.kpi-value {
  font-size: 28px;
  font-weight: 800;
  line-height: 1;
  color: #1a1a2e;
}
.kpi-label {
  font-size: 13px;
  color: #909399;
  margin-top: 4px;
}

.chart-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 20px;
}
.chart-card {
  background: #fff;
  border-radius: 10px;
  padding: 16px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}
.chart-card-title {
  font-size: 15px;
  font-weight: 600;
  margin-bottom: 10px;
  color: #1a1a2e;
  padding-left: 8px;
  border-left: 3px solid #5470c6;
}
.chart {
  height: 280px;
}

.table-section {
  background: #fff;
  border-radius: 10px;
  padding: 16px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}
.filter-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 12px;
  align-items: center;
}
</style>
