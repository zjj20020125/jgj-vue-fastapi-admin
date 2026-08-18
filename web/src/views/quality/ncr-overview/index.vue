<template>
  <el-container style="height: 100vh; overflow: hidden;">
    <el-main style="padding: 20px; overflow-y: auto; height: calc(100vh - 60px);">
    <!-- 统计概览卡片 - 增强版 -->
    <el-row :gutter="20" class="enhanced-stats-overview">
      <el-col :span="6">
        <el-card class="stat-card enhanced" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon" :style="{ backgroundColor: '#409EFF' }">
              <i class="el-icon-document"></i>
            </div>
            <div class="stat-info">
              <div class="stat-number">{{ totalNcrCount }}</div>
              <div class="stat-label">NCR 总数</div>
              <div class="stat-trend positive">↑ 12%</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card enhanced" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon" :style="{ backgroundColor: '#67C23A' }">
              <i class="el-icon-check"></i>
            </div>
            <div class="stat-info">
              <div class="stat-number">{{ completedCount }}</div>
              <div class="stat-label">已完成</div>
              <div class="stat-trend positive">↑ 8%</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card enhanced" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon" :style="{ backgroundColor: '#E6A23C' }">
              <i class="el-icon-warning"></i>
            </div>
            <div class="stat-info">
              <div class="stat-number">{{ pendingCount }}</div>
              <div class="stat-label">待处理</div>
              <div class="stat-trend negative">↓ 5%</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card enhanced" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon" :style="{ backgroundColor: '#F56C6C' }">
              <i class="el-icon-user"></i>
            </div>
            <div class="stat-info">
              <div class="stat-number">{{ activeResponsibleCount }}</div>
              <div class="stat-label">活跃责任人</div>
              <div class="stat-trend neutral">→ 0%</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 多样化图表展示区域 -->
    <div class="charts-grid-container">
      <!-- 第一行图表 -->
      <el-row :gutter="15" class="chart-row">
        <!-- 发生阶段玫瑰图 -->
        <el-col :span="8">
          <el-card shadow="hover" class="enhanced-chart-card">
            <template #header>
              <div class="card-header">
                <span>🔥 NCR 发生阶段玫瑰图</span>
                <el-tag type="primary" size="small">热点分析</el-tag>
              </div>
            </template>
            <div ref="typeRoseRef" class="enhanced-chart-container" style="cursor: pointer;"></div>
          </el-card>
        </el-col>

        <!-- 阶段分布雷达图 -->
        <el-col :span="8">
          <el-card shadow="hover" class="enhanced-chart-card">
            <template #header>
              <div class="card-header">
                <span>📡 发生阶段雷达图</span>
                <el-tag type="success" size="small">全方位视角</el-tag>
              </div>
            </template>
            <div ref="stageRadarRef" class="enhanced-chart-container" style="cursor: pointer;"></div>
          </el-card>
        </el-col>

        <!-- 优先级分布旭日图 -->
        <el-col :span="8">
          <el-card shadow="hover" class="enhanced-chart-card">
            <template #header>
              <div class="card-header">
                <span>☀️ 问题层级分布旭日图</span>
                <el-tag type="danger" size="small">多层级分析</el-tag>
              </div>
            </template>
            <div ref="prioritySunburstRef" class="enhanced-chart-container"></div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 第二行图表 -->
      <el-row :gutter="15" class="chart-row">
        <!-- 当前节点分布瀑布图 -->
        <el-col :span="12">
          <el-card shadow="hover" class="enhanced-chart-card">
            <template #header>
              <div class="card-header">
                <span> 当前节点分布瀑布图</span>
                <el-tag type="warning" size="small">累积效应</el-tag>
              </div>
            </template>
            <div ref="dqjdWaterfallRef" class="enhanced-chart-container"></div>
          </el-card>
        </el-col>

        <!-- 责任人员分析横向柱状图 -->
        <el-col :span="12">
          <el-card shadow="hover" class="enhanced-chart-card">
            <template #header>
              <div class="card-header">
                <span>📊 责任人员分布</span>
                <el-tag type="danger" size="small">横向柱状图</el-tag>
              </div>
            </template>
            <div ref="responsibilityTreeRef" class="enhanced-chart-container"></div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- SSCX 核心统计图表区域 -->
    <div class="charts-grid-container">
      <el-row :gutter="20" class="chart-row">
        <!-- SSCX 项目分类滚动表格 -->
        <el-col :span="12">
          <el-card shadow="hover" class="enhanced-chart-card">
            <template #header>
              <div class="card-header">
                <span>📊 SSCX 项目分类统计</span>
                <el-tag type="primary" size="small">Top 15 排名</el-tag>
              </div>
            </template>
            <div class="sscx-table-container">
              <el-table
                :data="sscxTableData"
                height="320"
                stripe
                style="width: 100%"
                :default-sort="{prop: 'value', order: 'descending'}"
              >
                <el-table-column prop="rank" label="排名" width="60" sortable>
                  <template #default="scope">
                    <el-tag
                      :type="getRankTagType(scope.row.rank)"
                      size="small"
                      effect="dark"
                    >
                      {{ scope.row.rank }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="name" label="项目名称" min-width="200" show-overflow-tooltip>
                  <template #default="scope">
                    <span class="project-name">{{ scope.row.name }}</span>
                  </template>
                </el-table-column>
                <el-table-column prop="value" label="项目数量" width="100" sortable>
                  <template #default="scope">
                    <span class="count-number">{{ scope.row.value }}</span>
                  </template>
                </el-table-column>
                <el-table-column prop="percentage" label="占比" width="80" sortable>
                  <template #default="scope">
                    <el-progress
                      :percentage="scope.row.percentage"
                      :stroke-width="8"
                      :show-text="false"
                      :color="getProgressColor(scope.row.percentage)"
                    />
                    <span class="percentage-text">{{ scope.row.percentage }}%</span>
                  </template>
                </el-table-column>
              </el-table>
            </div>
          </el-card>
        </el-col>

        <!-- SSCX 月度趋势折线图 -->
        <el-col :span="12">
          <el-card shadow="hover" class="enhanced-chart-card">
            <template #header>
              <div class="card-header">
                <span>📈 SSCX 月度趋势分析</span>
                <el-tag type="success" size="small">时间序列</el-tag>
              </div>
            </template>
            <div ref="sscxTrendRef" class="enhanced-chart-container"></div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 增强版 NCR 列表 -->
    <el-card class="enhanced-list-card" shadow="hover">
      <template #header>
        <div class="card-header">
          <span>📋 NCR 详细列表</span>
          <div class="header-controls">
            <el-select
              v-model="filterStatus"
              placeholder="状态筛选"
              style="width: 120px; margin-right: 10px;"
              clearable
              @change="applyFilters"
            >
              <el-option label="待处理" value="待处理"></el-option>
              <el-option label="处理中" value="处理中"></el-option>
              <el-option label="已完成" value="已完成"></el-option>
              <el-option label="待审核" value="待审核"></el-option>
            </el-select>
            <el-select
              v-model="filterPriority"
              placeholder="优先级筛选"
              style="width: 120px; margin-right: 10px;"
              clearable
              @change="applyFilters"
            >
              <el-option label="高" value="高"></el-option>
              <el-option label="中" value="中"></el-option>
              <el-option label="低" value="低"></el-option>
            </el-select>
            <el-input
              v-model="searchKeyword"
              placeholder="搜索 NCR 编号、产品名称、责任人..."
              style="width: 300px; margin-right: 10px;"
              clearable
              @keyup.enter="handleSearch"
            >
              <template #prefix>
                <i class="el-icon-search"></i>
              </template>
            </el-input>
            <el-button-group>
              <el-button type="primary" @click="handleSearch" icon="Search">搜索</el-button>
              <el-button @click="resetFilters" icon="RefreshLeft">重置</el-button>
            </el-button-group>
          </div>
        </div>
      </template>

      <el-table
        :data="paginatedNcrDetails"
        border
        style="width: 100%"
        v-loading="ncrDetailsLoading"
        height="500"
        @row-click="goToNcrDetail"
        highlight-current-row
        :default-sort="{prop: 'create_date', order: 'descending'}"
      >
        <el-table-column prop="process_no" label="📄 NCR 编号" width="120" fixed sortable>
          <template #default="scope">
            <el-tag type="primary">{{ scope.row.process_no }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="defective_product_name" label="📦 缺陷产品名称" min-width="180" show-overflow-tooltip>
          <template #default="scope">
            <span class="clickable-text">{{ scope.row.defective_product_name }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="fsjd" label="🏭 发生阶段" width="120" sortable>
          <template #default="scope">
            <el-tag :type="getStageTagType(scope.row.fsjd)">
              {{ scope.row.fsjd }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="dqjd" label="📊 当前阶段" width="120" sortable>
          <template #default="scope">
            <el-tag
              :type="getCurrentStageTagType(scope.row.dqjd)"
              style="cursor: pointer;"
              @click.stop="goToStageDetail(scope.row.dqjd)"
            >
              {{ scope.row.dqjd }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="wczz" label="👤 责任人" width="120" show-overflow-tooltip />
        <el-table-column prop="problem_category" label="🏷️ 问题分类" width="120" show-overflow-tooltip />
        <el-table-column prop="review_level" label="⭐ 评审级别" width="100" sortable>
          <template #default="scope">
            <el-tag :type="getPriorityTagType(scope.row.review_level)">
              {{ scope.row.review_level }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="🔄 状态" width="100" sortable>
          <template #default="scope">
            <el-tag :type="getStatusTagType(scope.row.status)">
              {{ scope.row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_date" label="📅 创建日期" width="120" sortable />
        <el-table-column prop="update_time" label="⏰ 更新时间" width="120" sortable />
        <el-table-column label="⚙️ 操作" width="120" fixed="right">
          <template #default="scope">
            <el-button-group>
              <el-button
                type="primary"
                size="small"
                @click.stop="goToNcrDetail(scope.row.process_no)"
                icon="View"
              >
                详情
              </el-button>
              <el-button
                type="success"
                size="small"
                @click.stop="quickEdit(scope.row)"
                icon="Edit"
              >
                编辑
              </el-button>
            </el-button-group>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页控件 -->
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="totalItems"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handlePageSizeChange"
          @current-change="handlePageChange"
        />
      </div>
    </el-card>
    </el-main>
  </el-container>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed, watch } from 'vue'
import * as echarts from 'echarts'
import {
  ElCard,
  ElRow,
  ElCol,
  ElButton,
  ElTable,
  ElTableColumn,
  ElTag,
  ElInput,
  ElSelect,
  ElOption,
  ElPagination,
  ElMessage,
  ElButtonGroup
} from 'element-plus'
import { useRouter } from 'vue-router'

const router = useRouter()

// 响应式数据
const ncrDetailsLoading = ref(false)

// 图表引用
const typeRoseRef = ref(null)
const stageRadarRef = ref(null)
const prioritySunburstRef = ref(null)
const dqjdWaterfallRef = ref(null)
const responsibilityTreeRef = ref(null)
const sscxTrendRef = ref(null)

// 数据状态
const ncrDetails = ref([])
const filteredNcrDetails = ref([])
const paginatedNcrDetails = ref([])
const typeDistributionData = ref([])
const stageDistributionData = ref([])
const priorityDistributionData = ref([])
const dqjdData = ref([])
const responsibilityData = ref([])
const trendData = ref([])
const sscxData = ref([])
const sscxTrendData = ref([])

// 筛选条件
const filterStatus = ref('')
const filterPriority = ref('')
const searchKeyword = ref('')

// 分页
const currentPage = ref(1)
const pageSize = ref(20)
const totalItems = ref(0)

// 图表实例
let typeRoseChart = null
let stageRadarChart = null
let priorityLiquidChart = null
let dqjdWaterfallChart = null
let responsibilityTreeChart = null
let trendLineChart = null
let sscxTrendChart = null

// SSCX 表格数据
const sscxTableData = ref([])

// 计算属性
const totalNcrCount = computed(() => ncrDetails.value.length)
const completedCount = computed(() =>
  ncrDetails.value.filter(item => {
    const dqjd = item.dqjd || ''
    return dqjd.includes('完成') || dqjd.includes('关闭')
  }).length
)
const pendingCount = computed(() =>
  ncrDetails.value.filter(item => {
    const dqjd = item.dqjd || ''
    return dqjd.includes('未评审') || dqjd.includes('待处理') || !dqjd.includes('完成')
  }).length
)
const activeResponsibleCount = computed(() => {
  const uniqueResponsible = new Set(
    ncrDetails.value
      .map(item => item.wczz)
      .filter(wczz => wczz && String(wczz).trim() !== '')
  )
  return uniqueResponsible.size
})
const highPriorityCount = computed(() =>
  ncrDetails.value.filter(item => {
    const level = item.review_level || item.priority || ''
    return level === '高' || level === 'High' || level === 'H'
  }).length
)

// 模拟数据加载
const fetchData = () => {
  ncrDetailsLoading.value = true

  // 模拟延迟
  setTimeout(() => {
    // 模拟 NCR 列表数据
    const mockNcrList = [
      {
        process_no: 'NCR2024001',
        defective_product_name: '牵引变压器风机',
        fsjd: '生产中',
        dqjd: '3-评审',
        wczz: '张三',
        problem_category: '质量问题',
        review_level: '高',
        status: '处理中',
        create_date: '2024-01-15',
        update_time: '2024-01-20'
      },
      {
        process_no: 'NCR2024002',
        defective_product_name: '控制系统模块',
        fsjd: '检验时',
        dqjd: '4-处理',
        wczz: '李四',
        problem_category: '工艺问题',
        review_level: '中',
        status: '待处理',
        create_date: '2024-01-16',
        update_time: '2024-01-21'
      },
      {
        process_no: 'NCR2024003',
        defective_product_name: '齿轮箱组件',
        fsjd: '安装后',
        dqjd: '9-完成',
        wczz: '王五',
        problem_category: '材料问题',
        review_level: '低',
        status: '已完成',
        create_date: '2024-01-10',
        update_time: '2024-01-25'
      }
    ]

    ncrDetails.value = mockNcrList
    totalItems.value = mockNcrList.length
    applyFilters()

    // 初始化图表
    initCharts()

    ncrDetailsLoading.value = false
    ElMessage.success('数据加载成功 (模拟数据)')
  }, 500)
}

// 初始化所有图表
const initCharts = () => {
  initTypeRoseChart()
  initStageRadarChart()
  initPrioritySunburstChart()
  initDqjdWaterfallChart()
  initResponsibilityTreeChart()
  initSscxTrendChart()
}

// 初始化类型玫瑰图
const initTypeRoseChart = () => {
  if (!typeRoseRef.value) return

  if (typeRoseChart) typeRoseChart.dispose()
  typeRoseChart = echarts.init(typeRoseRef.value)

  const data = [
    { name: '产品质量', value: 25 },
    { name: '工艺问题', value: 18 },
    { name: '材料问题', value: 15 },
    { name: '设备问题', value: 12 },
    { name: '人员问题', value: 8 }
  ]

  const option = {
    title: {
      text: 'NCR 类型分布',
      left: 'center',
      top: 10,
      textStyle: { fontSize: 14, fontWeight: 'bold' }
    },
    tooltip: {
      trigger: 'item',
      formatter: '{a} <br/>{b}: {c} ({d}%)'
    },
    legend: { bottom: 10, type: 'scroll' },
    series: [{
      name: 'NCR 类型',
      type: 'pie',
      roseType: 'radius',
      radius: ['30%', '70%'],
      center: ['50%', '50%'],
      data: data,
      emphasis: {
        itemStyle: {
          shadowBlur: 10,
          shadowOffsetX: 0,
          shadowColor: 'rgba(0, 0, 0, 0.5)'
        }
      },
      label: { show: true, formatter: '{b}: {d}%' }
    }]
  }

  typeRoseChart.setOption(option)
}

// 初始化阶段雷达图
const initStageRadarChart = () => {
  if (!stageRadarRef.value) return

  if (stageRadarChart) stageRadarChart.dispose()
  stageRadarChart = echarts.init(stageRadarRef.value)

  const data = [
    { name: '生产中', value: 30 },
    { name: '检验时', value: 25 },
    { name: '安装后', value: 20 },
    { name: '使用中', value: 15 },
    { name: '运输中', value: 10 }
  ]

  const indicator = data.map(item => ({
    name: item.name,
    max: Math.max(...data.map(d => d.value)) * 1.2
  }))

  const option = {
    title: {
      text: '发生阶段分布',
      left: 'center',
      top: 10,
      textStyle: { fontSize: 14, fontWeight: 'bold' }
    },
    tooltip: {},
    radar: {
      indicator: indicator,
      shape: 'circle',
      splitNumber: 5,
      axisName: { color: '#333' },
      splitLine: { lineStyle: { color: '#ddd' } },
      splitArea: { show: false },
      axisLine: { lineStyle: { color: '#999' } }
    },
    series: [{
      name: '阶段分布',
      type: 'radar',
      data: [{
        value: data.map(item => item.value),
        name: '数量',
        itemStyle: { color: '#5470c6' },
        areaStyle: { opacity: 0.3 }
      }]
    }]
  }

  stageRadarChart.setOption(option)
}

// 初始化优先级旭日图
const initPrioritySunburstChart = () => {
  if (!prioritySunburstRef.value) return

  if (priorityLiquidChart) priorityLiquidChart.dispose()
  priorityLiquidChart = echarts.init(prioritySunburstRef.value)

  const data = [
    {
      name: '设计问题',
      value: 50,
      children: [
        {
          name: '结构设计',
          value: 30,
          children: [
            { name: '强度不足', value: 18 },
            { name: '尺寸错误', value: 12 }
          ]
        },
        {
          name: '电气设计',
          value: 20,
          children: [
            { name: '线路布局', value: 12 },
            { name: '元件选型', value: 8 }
          ]
        }
      ]
    },
    {
      name: '制造问题',
      value: 40,
      children: [
        {
          name: '加工工艺',
          value: 25,
          children: [
            { name: '焊接缺陷', value: 15 },
            { name: '表面处理', value: 10 }
          ]
        }
      ]
    }
  ]

  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c}'
    },
    series: {
      type: 'sunburst',
      data: data,
      radius: [0, '90%'],
      label: {
        rotate: 'radial',
        fontSize: 10,
        color: '#fff'
      },
      emphasis: {
        focus: 'ancestor'
      },
      levels: [
        {},
        {
          r0: '0%',
          r: '40%',
          label: { rotate: 'tangential' }
        },
        {
          r0: '40%',
          r: '70%',
          label: { align: 'right' }
        },
        {
          r0: '70%',
          r: '90%',
          label: { align: 'right' }
        }
      ]
    }
  }

  priorityLiquidChart.setOption(option)
}

// 初始化 DQJD 瀑布图
const initDqjdWaterfallChart = () => {
  if (!dqjdWaterfallRef.value) return

  if (dqjdWaterfallChart) dqjdWaterfallChart.dispose()
  dqjdWaterfallChart = echarts.init(dqjdWaterfallRef.value)

  const data = [
    { name: '3-评审', value: 25 },
    { name: '4-处理', value: 20 },
    { name: '5-验证', value: 18 },
    { name: '9-完成', value: 15 },
    { name: '其他', value: 12 }
  ]

  const option = {
    title: {
      text: '当前节点分布',
      left: 'center',
      top: 10,
      textStyle: { fontSize: 14, fontWeight: 'bold' }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: '{b}: {c}'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      top: '20%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: data.map(item => item.name),
      axisLabel: { rotate: 45 }
    },
    yAxis: { type: 'value' },
    series: [{
      name: '数量',
      type: 'bar',
      data: data.map(item => item.value),
      itemStyle: {
        color: (params) => {
          const colors = ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de']
          return colors[params.dataIndex % colors.length]
        }
      }
    }]
  }

  dqjdWaterfallChart.setOption(option)
}

// 初始化责任人员树图
const initResponsibilityTreeChart = () => {
  if (!responsibilityTreeRef.value) return

  if (responsibilityTreeChart) responsibilityTreeChart.dispose()
  responsibilityTreeChart = echarts.init(responsibilityTreeRef.value)

  const data = [
    { name: '张三', value: 15 },
    { name: '李四', value: 12 },
    { name: '王五', value: 10 },
    { name: '赵六', value: 8 },
    { name: '孙七', value: 6 }
  ].sort((a, b) => b.value - a.value)

  const option = {
    title: {
      text: '责任人员分布',
      left: 'center',
      top: 10,
      textStyle: { fontSize: 14, fontWeight: 'bold' }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: (params) => {
        const item = params[0]
        return `${item.name}<br/>Total: ${item.value}`
      }
    },
    grid: {
      left: '15%',
      right: '10%',
      top: '20%',
      bottom: '15%'
    },
    xAxis: {
      type: 'value',
      name: '数量',
      nameLocation: 'middle',
      nameGap: 25,
      axisLabel: {
        formatter: '{value}项'
      }
    },
    yAxis: {
      type: 'category',
      data: data.map(item => item.name),
      axisLabel: {
        interval: 0,
        rotate: 0
      }
    },
    series: [{
      type: 'bar',
      data: data.map((item, index) => ({
        value: item.value,
        itemStyle: {
          color: echarts.graphic.LinearGradient(0, 0, 1, 0, [
            { offset: 0, color: '#5470c6' },
            { offset: 1, color: '#91cc75' }
          ])
        }
      })),
      barWidth: '60%',
      label: {
        show: true,
        position: 'right',
        formatter: '{c}项'
      }
    }]
  }

  responsibilityTreeChart.setOption(option)
}

// 初始化 SSCX 趋势图
const initSscxTrendChart = () => {
  if (!sscxTrendRef.value) return

  if (sscxTrendChart) sscxTrendChart.dispose()
  sscxTrendChart = echarts.init(sscxTrendRef.value)

  const months = ['2023 年 9 月', '2023 年 10 月', '2023 年 11 月', '2023 年 12 月', '2024 年 1 月', '2024 年 2 月']
  const values = [120, 132, 101, 134, 90, 230]

  const option = {
    title: {
      text: 'SSCX 月度趋势',
      left: 'center',
      top: 10,
      textStyle: { fontSize: 14, fontWeight: 'bold' }
    },
    tooltip: {
      trigger: 'axis'
    },
    grid: {
      left: '10%',
      right: '10%',
      bottom: '15%',
      top: '20%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: months
    },
    yAxis: {
      type: 'value',
      name: '问题数量',
      axisLabel: {
        formatter: '{value}项'
      }
    },
    series: [{
      name: '总计',
      type: 'line',
      smooth: true,
      data: values,
      itemStyle: { color: '#5470c6' },
      areaStyle: { opacity: 0.3 }
    }]
  }

  sscxTrendChart.setOption(option)
}

// 筛选和分页方法
const applyFilters = () => {
  let filtered = [...ncrDetails.value]

  if (searchKeyword.value) {
    const keyword = searchKeyword.value.toLowerCase()
    filtered = filtered.filter(item =>
      (item.process_no && item.process_no.toLowerCase().includes(keyword)) ||
      (item.defective_product_name && item.defective_product_name.toLowerCase().includes(keyword)) ||
      (item.wczz && item.wczz.toLowerCase().includes(keyword)) ||
      (item.problem_category && item.problem_category.toLowerCase().includes(keyword))
    )
  }

  if (filterStatus.value) {
    filtered = filtered.filter(item => item.status === filterStatus.value)
  }

  if (filterPriority.value) {
    filtered = filtered.filter(item => item.review_level === filterPriority.value)
  }

  filteredNcrDetails.value = filtered
  totalItems.value = filtered.length
  currentPage.value = 1
  updatePaginatedData()
}

const updatePaginatedData = () => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  paginatedNcrDetails.value = filteredNcrDetails.value.slice(start, end)
}

const handlePageSizeChange = (val) => {
  pageSize.value = val
  updatePaginatedData()
}

const handlePageChange = (val) => {
  currentPage.value = val
  updatePaginatedData()
}

const handleSearch = () => {
  applyFilters()
}

const resetFilters = () => {
  searchKeyword.value = ''
  filterStatus.value = ''
  filterPriority.value = ''
  applyFilters()
}

// 路由跳转方法
const goToNcrDetail = (processNo) => {
  ElMessage.info(`查看详情：${processNo}`)
  // router.push({
  //   name: 'NcrItemDetail',
  //   params: { processNo: processNo }
  // })
}

const goToStageDetail = (stage) => {
  if (!stage) {
    ElMessage.warning('阶段信息为空')
    return
  }
  ElMessage.success(`正在跳转到【${stage}】阶段详情...`)
  // router.push({
  //   name: 'NcrStageDetail',
  //   params: { stage: stage }
  // })
}

const quickEdit = (row) => {
  ElMessage.info(`编辑功能开发中：${row.process_no}`)
}

// 标签类型方法
const getStageTagType = (stage) => {
  const stageMap = {
    '生产中': 'primary',
    '检验时': 'success',
    '安装后': 'warning',
    '使用中': 'danger',
    '运输中': 'info'
  }
  return stageMap[stage] || 'info'
}

const getCurrentStageTagType = (stage) => {
  const stageMap = {
    '3-评审': 'primary',
    '4-处理': 'warning',
    '9-完成': 'success'
  }
  return stageMap[stage] || 'info'
}

const getPriorityTagType = (priority) => {
  const priorityMap = {
    '高': 'danger',
    '中': 'warning',
    '低': 'success'
  }
  return priorityMap[priority] || 'info'
}

const getStatusTagType = (status) => {
  const statusMap = {
    '已完成': 'success',
    '待处理': 'warning',
    '处理中': 'primary',
    '待审核': 'danger'
  }
  return statusMap[status] || 'info'
}

// 表格辅助方法
const getRankTagType = (rank) => {
  if (rank <= 3) return 'danger'
  if (rank <= 5) return 'warning'
  if (rank <= 10) return 'primary'
  return 'info'
}

const getProgressColor = (percentage) => {
  if (percentage >= 20) return '#52c41a'
  if (percentage >= 10) return '#1890ff'
  if (percentage >= 5) return '#faad14'
  return '#ff4d4f'
}

// 生命周期钩子
onMounted(() => {
  fetchData()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  const charts = [typeRoseChart, stageRadarChart, priorityLiquidChart,
   dqjdWaterfallChart, responsibilityTreeChart, sscxTrendChart]
  charts.forEach(chart => {
    if (chart && typeof chart.dispose === 'function') {
      chart.dispose()
    }
  })
})

const handleResize = () => {
  const charts = [typeRoseChart, stageRadarChart, priorityLiquidChart,
   dqjdWaterfallChart, responsibilityTreeChart, sscxTrendChart]
  charts.forEach(chart => {
    if (chart && typeof chart.resize === 'function') {
      chart.resize()
    }
  })
}

// 监听分页变化
watch([currentPage, filteredNcrDetails], () => {
  updatePaginatedData()
})
</script>

<style scoped>
.enhanced-stats-overview {
  margin-bottom: 30px;
}

.stat-card.enhanced {
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.3s ease;
  height: 140px;
}

.stat-card.enhanced:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 30px rgba(0, 0, 0, 0.15);
}

.stat-content {
  display: flex;
  align-items: center;
  height: 100%;
  padding: 20px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 20px;
  color: white;
  font-size: 24px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
}

.stat-info {
  flex: 1;
}

.stat-number {
  font-size: 28px;
  font-weight: 700;
  color: #303133;
  margin-bottom: 5px;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 8px;
}

.stat-trend {
  font-size: 12px;
  font-weight: 600;
}

.stat-trend.positive {
  color: #67c23a;
}

.stat-trend.negative {
  color: #f56c6c;
}

.stat-trend.neutral {
  color: #909399;
}

.stat-trend.warning {
  color: #e6a23c;
}

.charts-grid-container {
  margin-bottom: 30px;
}

.chart-row {
  margin-bottom: 20px;
}

.enhanced-chart-card {
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.3s ease;
  background: linear-gradient(135deg, #f5f7fa 0%, #e8ecf1 100%);
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
}

.enhanced-chart-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
  background: linear-gradient(135deg, #e8ecf1 0%, #d9e0e8 100%);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
  color: #303133;
}

.enhanced-chart-container {
  width: 100%;
  height: 320px;
}

.sscx-table-container {
  padding: 10px;
  height: 320px;
  display: flex;
  flex-direction: column;
}

.project-name {
  font-weight: 500;
  color: #303133;
}

.count-number {
  font-weight: 600;
  color: #409EFF;
  font-size: 14px;
}

.percentage-text {
  font-size: 12px;
  color: #606266;
  margin-left: 5px;
}

:deep(.el-table__row) {
  cursor: pointer;
  transition: background-color 0.2s;
}

:deep(.el-table__row:hover) {
  background-color: #f5f7fa;
}

:deep(.el-table .cell) {
  padding: 8px 0;
}

:deep(.el-table__header th) {
  background-color: #f8f9fa;
  font-weight: 600;
}

.enhanced-list-card {
  border-radius: 12px;
  overflow: hidden;
}

.header-controls {
  display: flex;
  align-items: center;
  gap: 10px;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}

.clickable-text {
  cursor: pointer;
  color: #409eff;
  transition: color 0.3s;
}

.clickable-text:hover {
  color: #66b1ff;
  text-decoration: underline;
}

:deep(.el-table__row) {
  cursor: pointer;
}

:deep(.el-table__row:hover) {
  background-color: #f5f7fa;
}
</style>
