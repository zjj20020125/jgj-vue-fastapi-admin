<template>
  <div id="app">
    <div class="dashboard">
      <div class="header">
        <div>
          <h1>产品报价数据分析看板</h1>
          <div class="subtitle">财务成本 vs 营销报价 · 比例分析</div>
        </div>
        <div class="header-right">
          <div>数据更新时间</div>
          <div class="time">{{ currentTime }}</div>
        </div>
      </div>

      <div class="kpi-row">
        <div class="kpi-card">
          <div class="kpi-label">产品总数</div>
          <div class="kpi-value">{{ totalProducts }}</div>
          <div class="kpi-sub">覆盖 {{ uniqueMaterials.length }} 种材质</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">财务/营销比率</div>
          <div class="kpi-value">{{ financeMarketingRatio }}%</div>
          <div class="kpi-sub">成本占报价比例</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">平均差异率</div>
          <div class="kpi-value">{{ avgDiffRateDisplay }}%</div>
          <div class="kpi-sub">营销vs财务偏离</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">客户数量</div>
          <div class="kpi-value">{{ uniqueCustomers.length }}</div>
          <div class="kpi-sub">覆盖客户</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">产品分类数</div>
          <div class="kpi-value">{{ uniqueCategories.length }}</div>
          <div class="kpi-sub">覆盖{{ uniqueCategories.length }}类产品</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">平均占比率</div>
          <div class="kpi-value">{{ avgMarketRatio }}%</div>
          <div class="kpi-sub">财务 vs 营销</div>
        </div>
      </div>

      <div class="chart-grid-2">
        <div class="chart-section">
          <div class="chart-header">
            <div class="chart-title">财务成本占营销报价比例</div>
          </div>
          <div ref="chartCostCompare" class="chart-container"></div>
        </div>
        <div class="chart-section">
          <div class="chart-header">
            <div class="chart-title">成本差异率分析（营销 vs 财务）</div>
          </div>
          <div ref="chartCostDiff" class="chart-container"></div>
        </div>
      </div>

      <div class="chart-grid-2">
        <div class="chart-section">
          <div class="chart-header">
            <div class="chart-title">财务端成本结构占比分析</div>
          </div>
          <div ref="chartCostStructure" class="chart-container"></div>
        </div>
        <div class="chart-section">
          <div class="chart-header">
            <div class="chart-title">材质分布与成本占比</div>
          </div>
          <div ref="chartMaterial" class="chart-container"></div>
        </div>
      </div>

      <div class="chart-grid-3">
        <div class="chart-section">
          <div class="chart-header">
            <div class="chart-title">成本差异率趋势</div>
          </div>
          <div ref="chartDiffRate" class="chart-container-sm"></div>
        </div>
        <div class="chart-section">
          <div class="chart-header">
            <div class="chart-title">净重与财务/营销占比关系</div>
          </div>
          <div ref="chartWeightCost" class="chart-container-sm"></div>
        </div>
        <div class="chart-section">
          <div class="chart-header">
            <div class="chart-title">一次性费用占比分布</div>
          </div>
          <div ref="chartOneTime" class="chart-container-sm"></div>
        </div>
      </div>

      <div class="chart-section">
        <div class="chart-header">
          <div class="chart-title">财务端详细成本构成占比</div>
        </div>
        <div ref="chartDetailBreakdown" class="chart-container"></div>
      </div>

      <div class="chart-grid-2">
        <div class="chart-section">
          <div class="chart-header">
            <div class="chart-title">按客户分组的财务占营销比例</div>
          </div>
          <div ref="chartCustomerCompare" class="chart-container"></div>
        </div>
        <div class="chart-section">
          <div class="chart-header">
            <div class="chart-title">产品归类分布</div>
          </div>
          <div ref="chartCategoryDist" class="chart-container"></div>
        </div>
      </div>

      <div class="chart-grid-2">
        <div class="chart-section">
          <div class="chart-header">
            <div class="chart-title">占比率分布分析</div>
          </div>
          <div ref="chartRatioDist" class="chart-container"></div>
        </div>
        <div class="chart-section">
          <div class="chart-header">
            <div class="chart-title">客户报价占比排行</div>
          </div>
          <div ref="chartCustomerRank" class="chart-container"></div>
        </div>
      </div>

      <div class="table-section">
        <div class="chart-header">
          <div class="chart-title">产品报价明细数据</div>
        </div>
        <div class="table-toolbar">
          <div class="search-box">
            <input v-model="searchQuery" placeholder="搜索产品名称、客户、图号、归类、材质..." />
          </div>
          <div class="filter-tags">
            <span class="filter-tag filter-group" :class="{active: materialFilter === ''}" @click="materialFilter = ''">全部</span>
            <span v-for="m in uniqueMaterials" :key="m" class="filter-tag" :class="{active: materialFilter === m}" @click="materialFilter = m">{{ m }}</span>
          </div>
          <div class="filter-tags">
            <span class="filter-tag filter-group" :class="{active: customerFilter === ''}" @click="customerFilter = ''">全部客户</span>
            <span v-for="c in uniqueCustomers" :key="c" class="filter-tag" :class="{active: customerFilter === c}" @click="customerFilter = c">{{ c }}</span>
          </div>
          <div class="filter-tags">
            <span class="filter-tag filter-group" :class="{active: categoryFilter === ''}" @click="categoryFilter = ''">全部分类</span>
            <span v-for="cat in uniqueCategories" :key="cat" class="filter-tag" :class="{active: categoryFilter === cat}" @click="categoryFilter = cat">{{ cat }}</span>
          </div>
          <div class="toolbar-right">
            <el-upload
              class="import-upload"
              :show-file-list="false"
              :before-upload="beforeImportUpload"
              :http-request="handleImport"
              :disabled="importLoading"
              accept=".xls,.xlsx"
            >
              <button class="import-btn" :disabled="importLoading">
                <svg v-if="!importLoading" viewBox="0 0 1024 1024" width="16" height="16"><path d="M928 160H96c-17.7 0-32 14.3-32 32v640c0 17.7 14.3 32 32 32h832c17.7 0 32-14.3 32-32V192c0-17.7-14.3-32-32-32zm-40 632H136v-39.9l138.5-164.3 150.1 178L658.1 489 888 761.6V792zm0-129.8L664.2 396.8c-3.2-3.8-9-3.8-12.2 0L424.6 666.4l-144-170.7c-3.2-3.8-9-3.8-12.2 0L136 652.7V232h752v530zM304 456a88 88 0 1 0 0-176 88 88 0 0 0 0 176z" fill="currentColor"/></svg>
                <span v-if="!importLoading">导入Excel</span>
                <span v-else>导入中...</span>
              </button>
            </el-upload>
          </div>
        </div>
        <table>
          <thead>
            <tr>
              <th @click="sortBy('id')">序号<span class="sort-icon" :class="{active: sortKey==='id'}">{{ sortIcon }}</span></th>
              <th @click="sortBy('name')">产品名称<span class="sort-icon" :class="{active: sortKey==='name'}">{{ sortIcon }}</span></th>
              <th @click="sortBy('customerName')">客户名称<span class="sort-icon" :class="{active: sortKey==='customerName'}">{{ sortIcon }}</span></th>
              <th @click="sortBy('drawingNo')">客户图号<span class="sort-icon" :class="{active: sortKey==='drawingNo'}">{{ sortIcon }}</span></th>
              <th @click="sortBy('productCategory')">产品归类<span class="sort-icon" :class="{active: sortKey==='productCategory'}">{{ sortIcon }}</span></th>
              <th @click="sortBy('material')">材质<span class="sort-icon" :class="{active: sortKey==='material'}">{{ sortIcon }}</span></th>
              <th @click="sortBy('quantity')" class="text-right">需求数量<span class="sort-icon" :class="{active: sortKey==='quantity'}">{{ sortIcon }}</span></th>
              <th @click="sortBy('finance.directCost')" class="text-right">报价(直接成本)<span class="sort-icon" :class="{active: sortKey==='finance.directCost'}">{{ sortIcon }}</span></th>
              <th @click="sortBy('marketing.unitCost')" class="text-right">营销报价<span class="sort-icon" :class="{active: sortKey==='marketing.unitCost'}">{{ sortIcon }}</span></th>
              <th @click="sortBy('finance.marketRatio')" class="text-right">占比率<span class="sort-icon" :class="{active: sortKey==='finance.marketRatio'}">{{ sortIcon }}</span></th>
              <th @click="sortBy('finance.oneTimeFee')" class="text-right">一次性费用<span class="sort-icon" :class="{active: sortKey==='finance.oneTimeFee'}">{{ sortIcon }}</span></th>
              <th class="text-center">起订量</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loadingData">
              <td colspan="12" class="text-center" style="padding: 40px; color: #64748b;">加载中...</td>
            </tr>
            <tr v-else-if="filteredData.length === 0">
              <td colspan="12" class="text-center" style="padding: 40px; color: #64748b;">
                暂无数据，请点击"导入Excel"按钮导入报价数据
              </td>
            </tr>
            <tr v-for="item in paginatedData" :key="item.id">
              <td>{{ item.id }}</td>
              <td><span class="badge" :class="getBadgeClass(item.material)">{{ item.name }}</span></td>
              <td>{{ item.customerName || '-' }}</td>
              <td>{{ item.drawingNo || '-' }}</td>
              <td>{{ item.productCategory || '-' }}</td>
              <td>{{ item.material }}</td>
              <td class="text-right">{{ item.quantity }}</td>
              <td class="text-right">¥{{ formatNumber(item.finance.directCost) }}</td>
              <td class="text-right">¥{{ formatNumber(item.marketing.unitCost) }}</td>
              <td class="text-right">{{ item.finance.marketRatio ? (item.finance.marketRatio * 100).toFixed(2) + '%' : '-' }}</td>
              <td class="text-right">¥{{ formatNumber(item.finance.oneTimeFee) }}</td>
              <td class="text-center">
                <span class="badge" :class="item.hasMOQ === '无' ? 'badge-green' : 'badge-orange'">{{ item.hasMOQ === '无' ? '无限制' : '有要求' }}</span>
              </td>
            </tr>
          </tbody>
        </table>
        <div class="pagination">
          <button @click="page--" :disabled="page <= 1">上一页</button>
          <span class="page-info">第 {{ page }} 页 / 共 {{ totalPages }} 页（{{ filteredData.length }} 条）</span>
          <button @click="page++" :disabled="page >= totalPages">下一页</button>
        </div>
      </div>

      <div style="text-align:center; padding: 20px 0; color: #475569; font-size: 12px;">
        产品报价数据分析看板 · 数据来源：财务成本报价 & 营销报价 · 仅供内部决策参考
      </div>

      <el-dialog v-model="showImportResult" title="导入结果" width="500px" :close-on-click-modal="false">
        <div v-if="importResult" class="import-result">
          <div class="result-stats">
            <div class="result-stat result-success">
              <div class="result-num">{{ importResult.success_count }}</div>
              <div class="result-label">成功导入</div>
            </div>
            <div class="result-stat result-fail">
              <div class="result-num">{{ importResult.fail_count }}</div>
              <div class="result-label">失败记录</div>
            </div>
          </div>
          <div v-if="importResult.fail_messages && importResult.fail_messages.length > 0" class="fail-messages">
            <div class="fail-title">失败详情：</div>
            <div class="fail-list">
              <div v-for="(msg, idx) in importResult.fail_messages" :key="idx" class="fail-item">{{ msg }}</div>
            </div>
          </div>
        </div>
        <template #footer>
          <el-button type="primary" @click="showImportResult = false">确定</el-button>
        </template>
      </el-dialog>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import quotationApi from '@/api/quotation.js'

const importLoading = ref(false)
const importResult = ref(null)
const showImportResult = ref(false)
const loadingData = ref(false)

const beforeImportUpload = (file) => {
  const isExcel = file.name.endsWith('.xls') || file.name.endsWith('.xlsx')
  if (!isExcel) {
    window.$message?.error('只能上传 Excel 文件（.xls 或 .xlsx）')
    return false
  }
  const isLt10M = file.size / 1024 / 1024 < 10
  if (!isLt10M) {
    window.$message?.error('文件大小不能超过 10MB')
    return false
  }
  return true
}

const transformApiData = (item) => {
  const financeUnitCost = item.finance_unit_cost || 0
  const marketingUnitCost = item.marketing_unit_cost || 0
  const costDiff = marketingUnitCost - financeUnitCost
  const costDiffRate = financeUnitCost > 0 ? parseFloat((costDiff / financeUnitCost * 100).toFixed(2)) : 0

  return {
    id: item.id,
    name: item.name,
    customerName: item.customer_name || '',
    drawingNo: item.drawing_no || '',
    productCategory: item.product_category || '',
    material: item.material || '',
    quantity: item.quantity || 1,
    netWeight: item.net_weight || 0,
    finance: {
      backlogPrice: item.finance_backlog_price || 0,
      outsourced: item.finance_outsourced || 0,
      profile: item.finance_profile || 0,
      plate: item.finance_plate || 0,
      materialTotal: item.finance_material_total || 0,
      processing: item.finance_processing || 0,
      surface: item.finance_surface || 0,
      directCost: item.finance_direct_cost || 0,
      manufacturing: item.finance_manufacturing || 0,
      packaging: item.finance_packaging || 0,
      transport: item.finance_transport || 0,
      unitCost: financeUnitCost,
      oneTimeFee: item.finance_one_time_fee || 0,
      marketRatio: item.finance_market_ratio || 0
    },
    marketing: {
      directCost: item.marketing_direct_cost || 0,
      manufacturing: item.marketing_manufacturing || 0,
      packaging: item.marketing_packaging || 0,
      transport: item.marketing_transport || 0,
      unitCost: marketingUnitCost
    },
    hasMOQ: item.has_moq || '无',
    packagingPlan: item.packaging_plan || '',
    remark: item.remark || '',
    costDiff: parseFloat(costDiff.toFixed(2)),
    costDiffRate
  }
}

const loadData = async () => {
  loadingData.value = true
  try {
    const res = await quotationApi.getList({ page: 1, page_size: 100 })
    if (res.data && res.data.data) {
      data.value = res.data.data.map(transformApiData)
    } else if (Array.isArray(res.data)) {
      data.value = res.data.map(transformApiData)
    }
  } catch (error) {
    console.error('加载数据失败:', error)
  } finally {
    loadingData.value = false
  }
}

const handleImport = async (options) => {
  const file = options.file
  if (!file) return
  importLoading.value = true
  try {
    const res = await quotationApi.importFile(file)
    importResult.value = res.data
    showImportResult.value = true
    if (res.data.fail_count === 0) {
      window.$message?.success(`导入成功，共导入 ${res.data.success_count} 条数据`)
    } else {
      window.$message?.warning(`导入完成：成功 ${res.data.success_count} 条，失败 ${res.data.fail_count} 条`)
    }
    await loadData()
  } catch (error) {
    console.error('导入失败:', error)
    window.$message?.error('导入失败，请检查文件格式是否正确')
  } finally {
    importLoading.value = false
  }
}

const currentTime = ref(new Date().toLocaleString('zh-CN'))
const data = ref([])
const searchQuery = ref('')
const materialFilter = ref('')
const customerFilter = ref('')
const categoryFilter = ref('')
const sortKey = ref('id')
const sortOrder = ref(1)
const page = ref(1)
const pageSize = ref(10)

const chartCostCompare = ref(null)
const chartCostDiff = ref(null)
const chartCostStructure = ref(null)
const chartMaterial = ref(null)
const chartDiffRate = ref(null)
const chartWeightCost = ref(null)
const chartOneTime = ref(null)
const chartDetailBreakdown = ref(null)
const chartCustomerCompare = ref(null)
const chartCategoryDist = ref(null)
const chartRatioDist = ref(null)
const chartCustomerRank = ref(null)
const charts = []

const totalProducts = computed(() => data.value.length)
const avgFinanceCost = computed(() => data.value.length > 0 ? data.value.reduce((s, d) => s + d.finance.unitCost, 0) / data.value.length : 0)
const avgMarketingCost = computed(() => data.value.length > 0 ? data.value.reduce((s, d) => s + d.marketing.unitCost, 0) / data.value.length : 0)
const financeMarketingRatio = computed(() => avgMarketingCost.value > 0 ? (avgFinanceCost.value / avgMarketingCost.value * 100).toFixed(2) : '0.00')
const avgDiffRateDisplay = computed(() => data.value.length > 0 ? (data.value.reduce((s, d) => s + d.costDiffRate, 0) / data.value.length).toFixed(2) : '0.00')
const uniqueMaterials = computed(() => [...new Set(data.value.map(d => d.material))])
const uniqueCustomers = computed(() => [...new Set(data.value.filter(d => d.customerName).map(d => d.customerName))])
const uniqueCategories = computed(() => [...new Set(data.value.filter(d => d.productCategory).map(d => d.productCategory))])
const avgMarketRatio = computed(() => {
  const valid = data.value.filter(d => d.finance.marketRatio > 0)
  if (valid.length === 0) return '0.00'
  return (valid.reduce((s, d) => s + d.finance.marketRatio, 0) / valid.length * 100).toFixed(2)
})

const filteredData = computed(() => {
  let result = data.value
  if (searchQuery.value) {
    const q = searchQuery.value.toLowerCase()
    result = result.filter(d => d.name.toLowerCase().includes(q) || d.customerName.toLowerCase().includes(q) || d.drawingNo.toLowerCase().includes(q) || d.productCategory.toLowerCase().includes(q) || d.material.toLowerCase().includes(q))
  }
  if (materialFilter.value) {
    result = result.filter(d => d.material === materialFilter.value)
  }
  if (customerFilter.value) {
    result = result.filter(d => d.customerName === customerFilter.value)
  }
  if (categoryFilter.value) {
    result = result.filter(d => d.productCategory === categoryFilter.value)
  }
  result = [...result].sort((a, b) => {
    let av = a, bv = b
    const keys = sortKey.value.split('.')
    for (const k of keys) { av = av[k]; bv = bv[k]; }
    if (typeof av === 'string') {
      return sortOrder.value * av.localeCompare(bv)
    }
    return sortOrder.value * (av - bv)
  })
  return result
})

const totalPages = computed(() => Math.max(1, Math.ceil(filteredData.value.length / pageSize.value)))

watch([searchQuery, materialFilter, customerFilter, categoryFilter], () => { page.value = 1; })

const paginatedData = computed(() => {
  const start = (page.value - 1) * pageSize.value
  return filteredData.value.slice(start, start + pageSize.value)
})

const sortIcon = computed(() => sortOrder.value === 1 ? '▲' : '▼')

const formatNumber = (n) => {
  if (n === undefined || n === null) return '-'
  return n.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const sortBy = (key) => {
  if (sortKey.value === key) {
    sortOrder.value *= -1
  } else {
    sortKey.value = key
    sortOrder.value = 1
  }
}

const getBadgeClass = (m) => {
  const map = {
    '碳钢': 'badge-blue',
    '不锈钢316L': 'badge-green',
    '不锈钢304': 'badge-green',
    '铝型材': 'badge-purple',
    '铜排': 'badge-orange',
    '碳钢+喷塑': 'badge-red',
    '碳钢+不锈钢+铝板': 'badge-blue'
  }
  return map[m] || 'badge-blue'
}

const commonOption = () => ({
  backgroundColor: 'transparent',
  textStyle: { fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif' },
  tooltip: {
    trigger: 'axis',
    backgroundColor: 'rgba(15, 23, 42, 0.95)',
    borderColor: '#334155',
    textStyle: { color: '#e2e8f0', fontSize: 12 },
    axisPointer: { type: 'shadow' }
  },
  legend: {
    textStyle: { color: '#94a3b8' },
    top: 0,
    right: 0
  },
  grid: { left: 60, right: 30, top: 50, bottom: 40 },
  xAxis: {
    type: 'category',
    axisLine: { lineStyle: { color: '#334155' } },
    axisLabel: { color: '#94a3b8', fontSize: 11, rotate: 20 },
    axisTick: { show: false }
  },
  yAxis: {
    type: 'value',
    axisLine: { show: false },
    axisLabel: { color: '#64748b', fontSize: 11 },
    splitLine: { lineStyle: { color: '#1e293b' } },
    axisTick: { show: false }
  }
})

const initCharts = () => {
  if (data.value.length === 0) return
  const names = data.value.map(d => d.name)
  const shortNames = data.value.map(d => d.name.replace(/(改进型|新型|标准型)/g, ''))

  const c1 = echarts.init(chartCostCompare.value)
  c1.setOption({
    ...commonOption(),
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, backgroundColor: 'rgba(15,23,42,0.95)', borderColor: '#334155', textStyle: { color: '#e2e8f0' }, formatter: params => {
      const d = data.value[params[0].dataIndex]
      const ratio = d.marketing.unitCost > 0 ? (d.finance.unitCost / d.marketing.unitCost * 100).toFixed(2) : '0.00'
      return `${params[0].name}<br/>财务单件: ¥${d.finance.unitCost.toFixed(2)}<br/>营销单件: ¥${d.marketing.unitCost.toFixed(2)}<br/>财务占比: ${ratio}%`
    }},
    legend: { data: ['财务成本占比'], textStyle: { color: '#94a3b8' } },
    grid: { left: 70, right: 20, top: 40, bottom: 60 },
    xAxis: { type: 'category', data: shortNames, axisLine: { lineStyle: { color: '#334155' } }, axisLabel: { color: '#94a3b8', rotate: 25, fontSize: 10 } },
    yAxis: { type: 'value', max: 100, axisLabel: { color: '#64748b', formatter: v => v + '%' }, splitLine: { lineStyle: { color: '#1e293b' } } },
    series: [
      { name: '财务成本占比', type: 'bar', barWidth: '50%',
        data: data.value.map(d => d.marketing.unitCost > 0 ? parseFloat((d.finance.unitCost / d.marketing.unitCost * 100).toFixed(2)) : 0),
        itemStyle: { color: (p) => { const v = p.value; if (v > 100) return '#ef4444'; if (v > 80) return '#f59e0b'; return '#10b981'; }, borderRadius: [4,4,0,0] },
        label: { show: true, position: 'top', color: '#94a3b8', fontSize: 10, formatter: p => p.value + '%' }
      }
    ]
  })
  charts.push(c1)

  const c2 = echarts.init(chartCostDiff.value)
  c2.setOption({
    ...commonOption(),
    tooltip: { trigger: 'axis', backgroundColor: 'rgba(15,23,42,0.95)', borderColor: '#334155', textStyle: { color: '#e2e8f0' }, formatter: p => `${p[0].name}<br/>差异率: ${p[0].value}%` },
    grid: { left: 70, right: 20, top: 30, bottom: 60 },
    xAxis: { type: 'category', data: shortNames, axisLine: { lineStyle: { color: '#334155' } }, axisLabel: { color: '#94a3b8', rotate: 25, fontSize: 10 } },
    yAxis: { type: 'value', axisLabel: { color: '#64748b', formatter: v => v + '%' }, splitLine: { lineStyle: { color: '#1e293b' } } },
    series: [{
      type: 'bar',
      data: data.value.map(d => ({ value: d.costDiffRate, itemStyle: { color: d.costDiffRate > 0 ? '#ef4444' : '#10b981', borderRadius: [4,4,0,0] } })),
      barWidth: '45%',
      label: { show: true, position: 'top', color: '#94a3b8', fontSize: 10, formatter: p => p.value + '%' }
    }]
  })
  charts.push(c2)

  const c3 = echarts.init(chartCostStructure.value)
  c3.setOption({
    ...commonOption(),
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, backgroundColor: 'rgba(15,23,42,0.95)', borderColor: '#334155', textStyle: { color: '#e2e8f0' }, formatter: params => {
      const d = data.value[params[0].dataIndex]
      const total = d.finance.directCost + d.finance.manufacturing + d.finance.packaging + d.finance.transport || 1
      return params.map(p => `${p.marker}${p.seriesName}: ${((p.value/total)*100).toFixed(1)}%`).join('<br/>')
    }},
    legend: { data: ['直接成本', '制造管理', '包装', '运输'], textStyle: { color: '#94a3b8' }, top: 0 },
    grid: { left: 70, right: 20, top: 50, bottom: 60 },
    xAxis: { type: 'category', data: shortNames, axisLine: { lineStyle: { color: '#334155' } }, axisLabel: { color: '#94a3b8', rotate: 25, fontSize: 10 } },
    yAxis: { type: 'value', max: 100, axisLabel: { color: '#64748b', formatter: v => v + '%' }, splitLine: { lineStyle: { color: '#1e293b' } } },
    series: [
      { name: '直接成本', type: 'bar', stack: 'total', barWidth: '50%',
        data: data.value.map(d => { const t = d.finance.directCost + d.finance.manufacturing + d.finance.packaging + d.finance.transport || 1; return parseFloat((d.finance.directCost/t*100).toFixed(2)); }),
        itemStyle: { color: '#3b82f6' } },
      { name: '制造管理', type: 'bar', stack: 'total',
        data: data.value.map(d => { const t = d.finance.directCost + d.finance.manufacturing + d.finance.packaging + d.finance.transport || 1; return parseFloat((d.finance.manufacturing/t*100).toFixed(2)); }),
        itemStyle: { color: '#8b5cf6' } },
      { name: '包装', type: 'bar', stack: 'total',
        data: data.value.map(d => { const t = d.finance.directCost + d.finance.manufacturing + d.finance.packaging + d.finance.transport || 1; return parseFloat((d.finance.packaging/t*100).toFixed(2)); }),
        itemStyle: { color: '#f59e0b' } },
      { name: '运输', type: 'bar', stack: 'total',
        data: data.value.map(d => { const t = d.finance.directCost + d.finance.manufacturing + d.finance.packaging + d.finance.transport || 1; return parseFloat((d.finance.transport/t*100).toFixed(2)); }),
        itemStyle: { color: '#10b981' } }
    ]
  })
  charts.push(c3)

  const c4 = echarts.init(chartMaterial.value)
  const matData = {}
  data.value.forEach(d => {
    if (!matData[d.material]) matData[d.material] = { count: 0, costRatio: 0 }
    matData[d.material].count++
  })
  const matNames = Object.keys(matData)
  const totalCost = data.value.reduce((s, d) => s + (d.finance.unitCost || 0), 0) || 1
  matNames.forEach(m => {
    const items = data.value.filter(d => d.material === m)
    const matTotalCost = items.reduce((s, d) => s + (d.finance.unitCost || 0), 0)
    matData[m].costRatio = parseFloat((matTotalCost / totalCost * 100).toFixed(2))
  })
  const matCounts = matNames.map(m => matData[m].count)
  const matCostRatios = matNames.map(m => matData[m].costRatio)
  c4.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis', backgroundColor: 'rgba(15,23,42,0.95)', borderColor: '#334155', textStyle: { color: '#e2e8f0' } },
    legend: { data: ['产品数量', '成本占比'], textStyle: { color: '#94a3b8' } },
    grid: { left: 60, right: 60, top: 40, bottom: 40 },
    xAxis: { type: 'category', data: matNames, axisLine: { lineStyle: { color: '#334155' } }, axisLabel: { color: '#94a3b8', fontSize: 11 } },
    yAxis: [
      { type: 'value', name: '数量', position: 'left', axisLabel: { color: '#64748b' }, splitLine: { lineStyle: { color: '#1e293b' } }, axisLine: { show: false } },
      { type: 'value', name: '成本占比', position: 'right', max: 100, axisLabel: { color: '#64748b', formatter: v => v + '%' }, splitLine: { show: false }, axisLine: { show: false } }
    ],
    series: [
      { name: '产品数量', type: 'bar', data: matCounts, itemStyle: { color: '#3b82f6', borderRadius: [4,4,0,0] }, barWidth: '35%' },
      { name: '成本占比', type: 'line', yAxisIndex: 1, data: matCostRatios, itemStyle: { color: '#f59e0b' }, lineStyle: { width: 3 }, symbol: 'circle', symbolSize: 8, label: { show: true, color: '#f59e0b', fontSize: 10, formatter: p => p.value + '%' } }
    ]
  })
  charts.push(c4)

  const avgDiff = data.value.length > 0 ? parseFloat((data.value.reduce((s, d) => s + d.costDiffRate, 0) / data.value.length).toFixed(2)) : 0
  const c5 = echarts.init(chartDiffRate.value)
  c5.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis', backgroundColor: 'rgba(15,23,42,0.95)', borderColor: '#334155', textStyle: { color: '#e2e8f0' }, formatter: p => `${p[0].name}<br/>差异率: ${p[0].value}%` },
    grid: { left: 50, right: 20, top: 20, bottom: 50 },
    xAxis: { type: 'category', data: shortNames, axisLine: { lineStyle: { color: '#334155' } }, axisLabel: { color: '#94a3b8', rotate: 25, fontSize: 10 } },
    yAxis: { type: 'value', axisLabel: { color: '#64748b', formatter: v => v + '%' }, splitLine: { lineStyle: { color: '#1e293b' } } },
    series: [{
      type: 'line', data: data.value.map(d => d.costDiffRate),
      itemStyle: { color: '#ef4444' },
      lineStyle: { width: 3 },
      areaStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: 'rgba(239,68,68,0.3)' }, { offset: 1, color: 'rgba(239,68,68,0.02)' }] } },
      symbol: 'circle', symbolSize: 8,
      markLine: { silent: true, data: [{ yAxis: avgDiff, lineStyle: { color: '#f59e0b', type: 'dashed' }, label: { formatter: '平均 ' + avgDiff + '%', color: '#f59e0b' } }] }
    }]
  })
  charts.push(c5)

  const c6 = echarts.init(chartWeightCost.value)
  c6.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'item', backgroundColor: 'rgba(15,23,42,0.95)', borderColor: '#334155', textStyle: { color: '#e2e8f0' }, formatter: p => `${p.data[2]}<br/>净重: ${p.data[0]}kg<br/>财务占营销: ${p.data[1].toFixed(1)}%` },
    grid: { left: 60, right: 30, top: 20, bottom: 40 },
    xAxis: { type: 'value', name: '净重(kg)', nameTextStyle: { color: '#64748b' }, axisLabel: { color: '#64748b' }, splitLine: { lineStyle: { color: '#1e293b' } }, axisLine: { lineStyle: { color: '#334155' } } },
    yAxis: { type: 'value', name: '财务/营销占比', nameTextStyle: { color: '#64748b' }, max: 150, axisLabel: { color: '#64748b', formatter: v => v + '%' }, splitLine: { lineStyle: { color: '#1e293b' } }, axisLine: { lineStyle: { color: '#334155' } } },
    series: [{
      type: 'scatter',
      data: data.value.map(d => [d.netWeight, d.marketing.unitCost > 0 ? parseFloat((d.finance.unitCost/d.marketing.unitCost*100).toFixed(2)) : 0, d.name]),
      symbolSize: 18,
      itemStyle: { color: '#8b5cf6', shadowBlur: 10, shadowColor: 'rgba(139,92,246,0.5)' },
      label: { show: true, formatter: p => p.data[2].replace(/(改进型|新型|标准型)/g, ''), position: 'top', color: '#94a3b8', fontSize: 9 }
    }]
  })
  charts.push(c6)

  const c7 = echarts.init(chartOneTime.value)
  const totalOneTime = data.value.reduce((s, d) => s + (d.finance.oneTimeFee || 0), 0) || 1
  c7.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis', backgroundColor: 'rgba(15,23,42,0.95)', borderColor: '#334155', textStyle: { color: '#e2e8f0' }, formatter: params => {
      const d = data.value[params[0].dataIndex]
      const pct = totalOneTime > 0 ? ((d.finance.oneTimeFee || 0) / totalOneTime * 100).toFixed(2) : '0.00'
      return `${params[0].name}<br/>占总一次性费用: ${pct}%`
    }},
    grid: { left: 70, right: 20, top: 20, bottom: 50 },
    xAxis: { type: 'category', data: shortNames, axisLine: { lineStyle: { color: '#334155' } }, axisLabel: { color: '#94a3b8', rotate: 25, fontSize: 10 } },
    yAxis: { type: 'value', max: 100, axisLabel: { color: '#64748b', formatter: v => v + '%' }, splitLine: { lineStyle: { color: '#1e293b' } } },
    series: [{
      type: 'bar',
      data: data.value.map(d => totalOneTime > 0 ? parseFloat(((d.finance.oneTimeFee || 0) / totalOneTime * 100).toFixed(2)) : 0),
      itemStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: '#06b6d4' }, { offset: 1, color: '#0891b2' }] }, borderRadius: [4,4,0,0] },
      barWidth: '50%',
      label: { show: true, position: 'top', color: '#94a3b8', fontSize: 10, formatter: p => p.value + '%' }
    }]
  })
  charts.push(c7)

  const c8 = echarts.init(chartDetailBreakdown.value)
  c8.setOption({
    ...commonOption(),
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, backgroundColor: 'rgba(15,23,42,0.95)', borderColor: '#334155', textStyle: { color: '#e2e8f0' }, formatter: params => {
      const d = data.value[params[0].dataIndex]
      const total = d.finance.outsourced + d.finance.profile + d.finance.plate + d.finance.materialTotal + d.finance.processing + d.finance.surface || 1
      return params.map(p => `${p.marker}${p.seriesName}: ${((p.value/total)*100).toFixed(1)}%`).join('<br/>')
    }},
    legend: { data: ['外购件', '型材', '板材', '单件材料', '加工费', '表处费'], textStyle: { color: '#94a3b8' }, top: 0 },
    grid: { left: 70, right: 20, top: 50, bottom: 60 },
    xAxis: { type: 'category', data: shortNames, axisLine: { lineStyle: { color: '#334155' } }, axisLabel: { color: '#94a3b8', rotate: 25, fontSize: 10 } },
    yAxis: { type: 'value', max: 100, axisLabel: { color: '#64748b', formatter: v => v + '%' }, splitLine: { lineStyle: { color: '#1e293b' } } },
    series: [
      { name: '外购件', type: 'bar', stack: 'detail', barWidth: '55%',
        data: data.value.map(d => { const t = d.finance.outsourced + d.finance.profile + d.finance.plate + d.finance.materialTotal + d.finance.processing + d.finance.surface || 1; return parseFloat((d.finance.outsourced/t*100).toFixed(2)); }),
        itemStyle: { color: '#3b82f6' } },
      { name: '型材', type: 'bar', stack: 'detail',
        data: data.value.map(d => { const t = d.finance.outsourced + d.finance.profile + d.finance.plate + d.finance.materialTotal + d.finance.processing + d.finance.surface || 1; return parseFloat((d.finance.profile/t*100).toFixed(2)); }),
        itemStyle: { color: '#06b6d4' } },
      { name: '板材', type: 'bar', stack: 'detail',
        data: data.value.map(d => { const t = d.finance.outsourced + d.finance.profile + d.finance.plate + d.finance.materialTotal + d.finance.processing + d.finance.surface || 1; return parseFloat((d.finance.plate/t*100).toFixed(2)); }),
        itemStyle: { color: '#8b5cf6' } },
      { name: '单件材料', type: 'bar', stack: 'detail',
        data: data.value.map(d => { const t = d.finance.outsourced + d.finance.profile + d.finance.plate + d.finance.materialTotal + d.finance.processing + d.finance.surface || 1; return parseFloat((d.finance.materialTotal/t*100).toFixed(2)); }),
        itemStyle: { color: '#f59e0b' } },
      { name: '加工费', type: 'bar', stack: 'detail',
        data: data.value.map(d => { const t = d.finance.outsourced + d.finance.profile + d.finance.plate + d.finance.materialTotal + d.finance.processing + d.finance.surface || 1; return parseFloat((d.finance.processing/t*100).toFixed(2)); }),
        itemStyle: { color: '#ef4444' } },
      { name: '表处费', type: 'bar', stack: 'detail',
        data: data.value.map(d => { const t = d.finance.outsourced + d.finance.profile + d.finance.plate + d.finance.materialTotal + d.finance.processing + d.finance.surface || 1; return parseFloat((d.finance.surface/t*100).toFixed(2)); }),
        itemStyle: { color: '#10b981' } }
    ]
  })
  charts.push(c8)

  const c9Data = {}
  data.value.forEach(d => {
    const key = d.customerName || '未分配'
    if (!c9Data[key]) c9Data[key] = { finance: 0, marketing: 0, count: 0 }
    c9Data[key].finance += d.finance.directCost || 0
    c9Data[key].marketing += d.marketing.unitCost || 0
    c9Data[key].count++
  })
  const c9CustNames = Object.keys(c9Data)
  const c9 = echarts.init(chartCustomerCompare.value)
  c9.setOption({
    ...commonOption(),
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, backgroundColor: 'rgba(15,23,42,0.95)', borderColor: '#334155', textStyle: { color: '#e2e8f0' }, formatter: params => {
      const d = c9Data[params[0].name]
      const ratio = d.marketing > 0 ? (d.finance / d.marketing * 100).toFixed(2) : '0.00'
      return `${params[0].name}<br/>财务占营销: ${ratio}%<br/>产品数: ${d.count}`
    }},
    legend: { data: ['财务成本占比'], textStyle: { color: '#94a3b8' } },
    grid: { left: 70, right: 20, top: 40, bottom: 60 },
    xAxis: { type: 'category', data: c9CustNames, axisLine: { lineStyle: { color: '#334155' } }, axisLabel: { color: '#94a3b8', fontSize: 11 } },
    yAxis: { type: 'value', max: 100, axisLabel: { color: '#64748b', formatter: v => v + '%' }, splitLine: { lineStyle: { color: '#1e293b' } } },
    series: [{
      name: '财务成本占比', type: 'bar', barWidth: '45%',
      data: c9CustNames.map(c => c9Data[c].marketing > 0 ? parseFloat((c9Data[c].finance / c9Data[c].marketing * 100).toFixed(2)) : 0),
      itemStyle: { color: (p) => { const v = p.value; if (v > 100) return '#ef4444'; if (v > 80) return '#f59e0b'; return '#10b981'; }, borderRadius: [4,4,0,0] },
      label: { show: true, position: 'top', color: '#94a3b8', fontSize: 10, formatter: p => p.value + '%' }
    }]
  })
  charts.push(c9)

  const c10Data = {}
  data.value.forEach(d => {
    const key = d.productCategory || '未分类'
    if (!c10Data[key]) c10Data[key] = 0
    c10Data[key]++
  })
  const c10 = echarts.init(chartCategoryDist.value)
  c10.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'item', backgroundColor: 'rgba(15,23,42,0.95)', borderColor: '#334155', textStyle: { color: '#e2e8f0' }, formatter: p => `${p.name}<br/>数量: ${p.value}<br/>占比: ${p.percent}%` },
    legend: { orient: 'vertical', right: 10, top: 'center', textStyle: { color: '#94a3b8' } },
    series: [{
      type: 'pie',
      radius: ['45%', '70%'],
      center: ['35%', '50%'],
      avoidLabelOverlap: true,
      itemStyle: { borderColor: '#1e293b', borderWidth: 2, borderRadius: 4 },
      label: { color: '#e2e8f0' },
      data: Object.entries(c10Data).map(([name, value]) => ({ name, value }))
    }]
  })
  charts.push(c10)

  const c11 = echarts.init(chartRatioDist.value)
  const hasRatioData = data.value.filter(d => d.finance.marketRatio > 0)
  c11.setOption({
    ...commonOption(),
    tooltip: { trigger: 'axis', backgroundColor: 'rgba(15,23,42,0.95)', borderColor: '#334155', textStyle: { color: '#e2e8f0' }, formatter: p => `${p[0].name}<br/>占比率: ${(p[0].value * 100).toFixed(2)}%` },
    grid: { left: 70, right: 20, top: 40, bottom: 60 },
    xAxis: { type: 'category', data: data.value.map(d => d.name).map(n => n.replace(/(改进型|新型|标准型)/g, '')), axisLine: { lineStyle: { color: '#334155' } }, axisLabel: { color: '#94a3b8', rotate: 25, fontSize: 10 } },
    yAxis: { type: 'value', max: 150, axisLabel: { color: '#64748b', formatter: v => (v * 100).toFixed(0) + '%' }, splitLine: { lineStyle: { color: '#1e293b' } } },
    series: [{
      type: 'bar',
      data: data.value.map(d => d.finance.marketRatio || 0),
      itemStyle: { color: '#8b5cf6', borderRadius: [4,4,0,0] },
      barWidth: '45%',
      markLine: hasRatioData.length > 0 ? { silent: true, data: [{ yAxis: parseFloat(avgMarketRatio.value) / 100, lineStyle: { color: '#f59e0b', type: 'dashed' }, label: { formatter: '平均 ' + avgMarketRatio.value + '%', color: '#f59e0b' } }] } : {}
    }]
  })
  charts.push(c11)

  const c12Data = {}
  data.value.forEach(d => {
    const key = d.customerName || '未分配'
    if (!c12Data[key]) c12Data[key] = 0
    c12Data[key] += d.marketing.unitCost || 0
  })
  const c12Total = Object.values(c12Data).reduce((s, v) => s + v, 0) || 1
  const c12Entries = Object.entries(c12Data).map(([name, v]) => ({ name, ratio: parseFloat((v / c12Total * 100).toFixed(2)) })).sort((a, b) => b.ratio - a.ratio)
  const c12 = echarts.init(chartCustomerRank.value)
  c12.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis', backgroundColor: 'rgba(15,23,42,0.95)', borderColor: '#334155', textStyle: { color: '#e2e8f0' }, formatter: p => `${p[0].name}<br/>占总报价: ${p[0].value}%` },
    grid: { left: 80, right: 50, top: 20, bottom: 30 },
    xAxis: { type: 'value', max: 100, axisLabel: { color: '#64748b', formatter: v => v + '%' }, splitLine: { lineStyle: { color: '#1e293b' } } },
    yAxis: { type: 'category', data: c12Entries.map(e => e.name).reverse(), axisLine: { lineStyle: { color: '#334155' } }, axisLabel: { color: '#94a3b8', fontSize: 11 } },
    series: [{
      type: 'bar',
      data: c12Entries.map(e => e.ratio).reverse(),
      itemStyle: {
        color: (p) => {
          const colors = ['#3b82f6', '#06b6d4', '#8b5cf6', '#f59e0b', '#10b981', '#ef4444', '#ec4899']
          return colors[p.dataIndex % colors.length]
        },
        borderRadius: [0,4,4,0]
      },
      barWidth: '55%',
      label: { show: true, position: 'right', color: '#94a3b8', fontSize: 10, formatter: p => p.value + '%' }
    }]
  })
  charts.push(c12)
}

const handleResize = () => charts.forEach(c => c && c.resize())

const refreshCharts = () => {
  charts.forEach(c => c && c.dispose())
  charts.length = 0
  nextTick(() => {
    if (data.value.length > 0) {
      initCharts()
    }
  })
}

watch(data, () => {
  refreshCharts()
}, { deep: true })

onMounted(async () => {
  window.addEventListener('resize', handleResize)
  setInterval(() => { currentTime.value = new Date().toLocaleString('zh-CN'); }, 1000)
  await loadData()
  nextTick(() => {
    if (data.value.length > 0) {
      initCharts()
    }
  })
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  charts.forEach(c => c && c.dispose())
})
</script>

<style scoped>
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
  background: #0f172a;
  color: #e2e8f0;
  min-height: 100vh;
}
.dashboard {
  max-width: 1600px;
  margin: 0 auto;
  padding: 20px;
}
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #1e293b;
}
.header h1 {
  font-size: 26px;
  font-weight: 700;
  background: linear-gradient(90deg, #60a5fa, #34d399);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}
.header .subtitle {
  font-size: 13px;
  color: #64748b;
  margin-top: 4px;
}
.header-right {
  text-align: right;
  font-size: 12px;
  color: #64748b;
}
.header-right .time {
  color: #94a3b8;
  font-family: monospace;
}

.kpi-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}
.kpi-card {
  background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
  border: 1px solid #334155;
  border-radius: 12px;
  padding: 20px;
  position: relative;
  overflow: hidden;
  transition: transform 0.2s, box-shadow 0.2s;
}
.kpi-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 32px rgba(0,0,0,0.3);
  border-color: #475569;
}
.kpi-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: linear-gradient(90deg, #3b82f6, #8b5cf6);
}
.kpi-card:nth-child(2)::before { background: linear-gradient(90deg, #10b981, #34d399); }
.kpi-card:nth-child(3)::before { background: linear-gradient(90deg, #f59e0b, #fbbf24); }
.kpi-card:nth-child(4)::before { background: linear-gradient(90deg, #ec4899, #f472b6); }
.kpi-card:nth-child(5)::before { background: linear-gradient(90deg, #f97316, #fb923c); }
.kpi-card:nth-child(6)::before { background: linear-gradient(90deg, #14b8a6, #2dd4bf); }
.kpi-label {
  font-size: 12px;
  color: #94a3b8;
  margin-bottom: 8px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.kpi-value {
  font-size: 24px;
  font-weight: 700;
  color: #f1f5f9;
  margin-bottom: 4px;
}
.kpi-sub {
  font-size: 12px;
  color: #64748b;
}

.chart-section {
  background: #1e293b;
  border: 1px solid #334155;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 20px;
}
.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}
.chart-title {
  font-size: 16px;
  font-weight: 600;
  color: #f1f5f9;
  display: flex;
  align-items: center;
  gap: 8px;
}
.chart-title::before {
  content: '';
  width: 4px;
  height: 18px;
  background: #3b82f6;
  border-radius: 2px;
}
.chart-grid-2 {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
  gap: 20px;
}
.chart-grid-3 {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(380px, 1fr));
  gap: 20px;
}
.chart-container {
  width: 100%;
  height: 360px;
}
.chart-container-sm {
  width: 100%;
  height: 300px;
}

.table-section {
  background: #1e293b;
  border: 1px solid #334155;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 20px;
  overflow-x: auto;
}
.table-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  flex-wrap: wrap;
  gap: 12px;
}
.search-box {
  display: flex;
  align-items: center;
  gap: 8px;
}
.search-box input {
  background: #0f172a;
  border: 1px solid #475569;
  border-radius: 8px;
  padding: 8px 14px;
  color: #e2e8f0;
  font-size: 13px;
  width: 240px;
  outline: none;
  transition: border-color 0.2s;
}
.search-box input:focus {
  border-color: #3b82f6;
}
.search-box input::placeholder {
  color: #64748b;
}
.filter-tags {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
.filter-tag {
  padding: 5px 12px;
  border-radius: 20px;
  font-size: 12px;
  cursor: pointer;
  border: 1px solid #475569;
  background: #0f172a;
  color: #94a3b8;
  transition: all 0.2s;
}
.filter-tag:hover, .filter-tag.active {
  background: #3b82f6;
  border-color: #3b82f6;
  color: #fff;
}
.filter-tag.filter-group {
  font-weight: 600;
  background: rgba(59,130,246,0.15);
  border-color: #3b82f6;
  color: #60a5fa;
}
.filter-tag.filter-group:hover, .filter-tag.filter-group.active {
  background: #3b82f6;
  color: #fff;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}
thead th {
  background: #0f172a;
  color: #94a3b8;
  font-weight: 500;
  padding: 12px 10px;
  text-align: left;
  border-bottom: 1px solid #334155;
  white-space: nowrap;
  cursor: pointer;
  user-select: none;
  position: relative;
}
thead th:hover {
  color: #e2e8f0;
}
thead th .sort-icon {
  margin-left: 4px;
  opacity: 0.5;
  font-size: 10px;
}
thead th .sort-icon.active {
  opacity: 1;
  color: #3b82f6;
}
tbody td {
  padding: 10px;
  border-bottom: 1px solid #1e293b;
  color: #cbd5e1;
  white-space: nowrap;
}
tbody tr:hover {
  background: #252f47;
}
.text-right { text-align: right !important; }
.text-center { text-align: center !important; }
.badge {
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 500;
}
.badge-blue { background: rgba(59,130,246,0.15); color: #60a5fa; }
.badge-green { background: rgba(16,185,129,0.15); color: #34d399; }
.badge-orange { background: rgba(245,158,11,0.15); color: #fbbf24; }
.badge-red { background: rgba(239,68,68,0.15); color: #f87171; }
.badge-purple { background: rgba(139,92,246,0.15); color: #a78bfa; }

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 8px;
  margin-top: 16px;
  padding-top: 12px;
  border-top: 1px solid #334155;
}
.pagination button {
  background: #0f172a;
  border: 1px solid #475569;
  color: #94a3b8;
  padding: 6px 12px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 13px;
  transition: all 0.2s;
}
.pagination button:hover:not(:disabled) {
  background: #3b82f6;
  border-color: #3b82f6;
  color: #fff;
}
.pagination button:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}
.pagination .page-info {
  font-size: 13px;
  color: #64748b;
}

@media (max-width: 768px) {
  .chart-grid-2, .chart-grid-3 { grid-template-columns: 1fr; }
  .chart-container, .chart-container-sm { height: 280px; }
  .kpi-row { grid-template-columns: repeat(2, 1fr); }
  .header { flex-direction: column; gap: 12px; text-align: center; }
  .header-right { text-align: center; }
}

.toolbar-right {
  margin-left: auto;
}
.import-upload :deep(.el-upload) {
  display: inline-block;
}
.import-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  background: linear-gradient(90deg, #3b82f6, #2563eb);
  color: #fff;
  border: none;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}
.import-btn:hover {
  background: linear-gradient(90deg, #2563eb, #1d4ed8);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
}
.import-btn svg {
  flex-shrink: 0;
}
.import-result {
  padding: 10px 0;
}
.result-stats {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
}
.result-stat {
  flex: 1;
  text-align: center;
  padding: 20px;
  border-radius: 8px;
}
.result-stat.result-success {
  background: #ecfdf5;
  border: 1px solid #a7f3d0;
}
.result-stat.result-fail {
  background: #fef2f2;
  border: 1px solid #fecaca;
}
.result-num {
  font-size: 32px;
  font-weight: 700;
}
.result-success .result-num {
  color: #059669;
}
.result-fail .result-num {
  color: #dc2626;
}
.result-label {
  font-size: 13px;
  color: #6b7280;
  margin-top: 4px;
}
.fail-messages {
  margin-top: 16px;
  border-top: 1px solid #e5e7eb;
  padding-top: 12px;
}
.fail-title {
  font-size: 13px;
  font-weight: 600;
  color: #374151;
  margin-bottom: 8px;
}
.fail-list {
  max-height: 150px;
  overflow-y: auto;
}
.fail-item {
  font-size: 12px;
  color: #dc2626;
  padding: 4px 0;
  border-bottom: 1px dashed #fecaca;
}
.import-upload :deep(.el-upload-dragger) {
  display: none;
}
</style>