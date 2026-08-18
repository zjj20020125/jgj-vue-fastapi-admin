<script setup>
import { ref, computed, onMounted, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/api'
import * as echarts from 'echarts'

const router = useRouter()
const loading = ref(false)

// 用户数据
const users = ref([])
const stats = ref({
  total: 0,
  active: 0,
  inactive: 0,
  managers: 0
})
const deptDistribution = ref([])
const positionDistribution = ref([])

// 部门详情弹窗
const showDeptModal = ref(false)
const selectedDept = ref(null)
const deptUsers = ref([])
const searchKeyword = ref('')

// 用户列表分页
const currentPage = ref(1)
const pageSize = ref(10)

// 分页后的用户列表
const paginatedUsers = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return users.value.slice(start, end)
})

// 总页数
const totalPages = computed(() => {
  return Math.ceil(users.value.length / pageSize.value)
})

// 分页方法
const prevPage = () => {
  if (currentPage.value > 1) {
    currentPage.value--
  }
}

const nextPage = () => {
  if (currentPage.value < totalPages.value) {
    currentPage.value++
  }
}

// 用户输入的页码
const inputPage = ref('')

const goToPage = (page) => {
  if (page >= 1 && page <= totalPages.value) {
    currentPage.value = page
    inputPage.value = ''
  }
}

// 处理页码输入（按回车跳转）
const handlePageInput = (event) => {
  if (event.key === 'Enter') {
    const page = parseInt(inputPage.value)
    if (!isNaN(page)) {
      goToPage(page)
    } else {
      inputPage.value = ''
    }
  }
}

// 点击跳转按钮
const handleGoButton = () => {
  const page = parseInt(inputPage.value)
  if (!isNaN(page)) {
    goToPage(page)
  } else {
    inputPage.value = ''
  }
}

// 搜索后的用户列表
const filteredDeptUsers = computed(() => {
  if (!searchKeyword.value.trim()) {
    return deptUsers.value
  }
  const keyword = searchKeyword.value.toLowerCase()
  return deptUsers.value.filter(user => 
    user.name.toLowerCase().includes(keyword) ||
    user.position.toLowerCase().includes(keyword) ||
    user.emp_number.toLowerCase().includes(keyword) ||
    user.email.toLowerCase().includes(keyword)
  )
})

// 饼图引用
const pieChartRef = ref(null)
let pieChart = null

// 获取用户看板数据
const fetchKanbanData = async () => {
  loading.value = true
  try {
    const result = await api.getUserKanban()
    if (result.code === 200) {
      const data = result.data
      users.value = data.users || []
      stats.value = data.stats || { total: 0, active: 0, inactive: 0, managers: 0 }
      deptDistribution.value = data.dept_distribution || []
      positionDistribution.value = data.position_distribution || []
      
      // 数据加载完成后初始化饼图
      await nextTick()
      initPieChart()
    }
  } catch (error) {
    console.error('获取看板数据失败:', error)
  } finally {
    loading.value = false
  }
}

// 初始化饼图
const initPieChart = () => {
  if (!pieChartRef.value || deptDistribution.value.length === 0) return
  
  if (pieChart) {
    pieChart.dispose()
  }
  
  pieChart = echarts.init(pieChartRef.value)
  
  const chartData = deptDistribution.value.map(item => ({
    name: item.name,
    value: item.count
  }))
  
  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c}人 ({d}%)'
    },
    legend: {
      type: 'scroll',
      orient: 'vertical',
      right: 10,
      top: 20,
      bottom: 20,
      textStyle: {
        fontSize: 12
      }
    },
    series: [
      {
        name: '部门分布',
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['40%', '50%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: false,
          position: 'center'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 16,
            fontWeight: 'bold',
            formatter: '{b}\n{c}人'
          },
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.3)'
          }
        },
        labelLine: {
          show: false
        },
        data: chartData
      }
    ],
    color: [
      '#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de',
      '#3ba272', '#fc8452', '#9a60b4', '#ea7ccc', '#48b8d0'
    ]
  }
  
  pieChart.setOption(option)
  
  // 点击事件
  pieChart.on('click', (params) => {
    showDeptDetail(params.name)
  })
}

// 显示部门详情
const showDeptDetail = (deptName) => {
  selectedDept.value = deptName
  // 筛选该部门的用户
  deptUsers.value = users.value.filter(user => {
    if (!user.department) return deptName === '未分配'
    // 提取用户部门的第二级
    let userDept = user.department
    if (userDept.includes('-')) {
      const parts = userDept.split('-')
      if (parts.length >= 2) {
        userDept = parts[1].trim()
      }
    }
    return userDept === deptName
  })
  showDeptModal.value = true
}

// 关闭部门详情弹窗
const closeDeptModal = () => {
  showDeptModal.value = false
  selectedDept.value = null
  deptUsers.value = []
  searchKeyword.value = ''
}

// 部门分布数据
const deptData = computed(() => {
  return deptDistribution.value
})

const getStatusBadge = (status) => {
  return status ? { text: '活跃', class: 'status-active' } : { text: '禁用', class: 'status-inactive' }
}

const getRoleBadge = (role) => {
  const roleMap = {
    '项目经理': { text: '项目经理', class: 'role-manager' },
    '普通员工': { text: '普通员工', class: 'role-employee' }
  }
  return roleMap[role] || { text: role, class: 'role-default' }
}

// 职位条形图颜色映射
const getPositionBarClass = (position) => {
  const positionColors = {
    '主管': 'bar-supervisor',
    '主办': 'bar-host',
    '车间生产人员': 'bar-fitter',
    '工程师': 'bar-engineer',
    '技术员': 'bar-technician',
    '管理员': 'bar-admin',
    '经理': 'bar-manager',
    '主任': 'bar-director',
    '助理': 'bar-assistant',
    '专员': 'bar-specialist',
    '总监': 'bar-director-general',
    '未分配': 'bar-unassigned'
  }
  return positionColors[position] || 'bar-default'
}

const goToUserList = () => {
  router.push('/system/user')
}

// 窗口大小变化时重新渲染图表
const handleResize = () => {
  if (pieChart) {
    pieChart.resize()
  }
}

onMounted(() => {
  fetchKanbanData()
  window.addEventListener('resize', handleResize)
})

// 监听数据变化重新渲染图表
watch(deptDistribution, () => {
  nextTick(() => {
    initPieChart()
  })
})
</script>

<template>
  <div class="kanban-container" :class="{ loading }">
    <!-- 页面标题 -->
    <div class="page-header">
      <div class="header-left">
        <h1 class="page-title">用户管理看板</h1>
        <p class="page-subtitle">实时监控用户数据和状态</p>
      </div>
      <button class="btn-primary" @click="goToUserList">
        <span class="btn-icon">管理用户</span>
      </button>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon total">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path>
            <circle cx="9" cy="7" r="4"></circle>
            <path d="M23 21v-2a4 4 0 0 0-3-3.87"></path>
            <path d="M16 3.13a4 4 0 0 1 0 7.75"></path>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.total }}</div>
          <div class="stat-label">总用户数</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon active">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
            <polyline points="22 4 12 14.01 9 11.01"></polyline>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.active }}</div>
          <div class="stat-label">活跃用户</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon inactive">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.inactive }}</div>
          <div class="stat-label">禁用用户</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon manager">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
            <circle cx="12" cy="7" r="4"></circle>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.managers }}</div>
          <div class="stat-label">项目经理</div>
        </div>
      </div>
    </div>

    <div class="content-grid">
      <!-- 部门分布饼图 -->
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">部门分布</h3>
          <span class="card-hint">点击扇形查看详情</span>
        </div>
        <div class="card-body">
          <div ref="pieChartRef" class="pie-chart-container"></div>
        </div>
      </div>

      <!-- 职位分布 -->
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">职位分布</h3>
          <span class="card-subtitle">各类职位人数统计</span>
        </div>
        <div class="card-body">
          <div class="position-list">
            <div v-for="item in positionDistribution" :key="item.name" class="position-item">
              <div class="position-info">
                <div class="position-name">{{ item.name }}</div>
                <div class="position-percentage">{{ item.percentage }}%</div>
              </div>
              <div class="position-bar-container">
                <div 
                  class="position-bar" 
                  :style="{ width: item.percentage + '%' }"
                  :class="getPositionBarClass(item.name)"
                ></div>
              </div>
              <div class="position-count">{{ item.count }}人</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 用户列表 -->
    <div class="card">
      <div class="card-header">
        <h3 class="card-title">用户列表</h3>
        <span class="card-subtitle">共 {{ stats.total }} 位用户</span>
      </div>
      <div class="card-body">
        <table class="data-table">
          <thead>
            <tr>
              <th>姓名</th>
              <th>部门</th>
              <th>职位</th>
              <th>角色</th>
              <th>状态</th>
              <th>最后登录</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="user in paginatedUsers" :key="user.id">
              <td class="user-name-cell">
                <div class="user-avatar-small">{{ user.name.charAt(0) }}</div>
                <span>{{ user.name }}</span>
              </td>
              <td>{{ user.department }}</td>
              <td>{{ user.position }}</td>
              <td>
                <span :class="getRoleBadge(user.role).class" class="role-badge">
                  {{ getRoleBadge(user.role).text }}
                </span>
              </td>
              <td>
                <span :class="getStatusBadge(user.is_active).class" class="status-badge">
                  {{ getStatusBadge(user.is_active).text }}
                </span>
              </td>
              <td>{{ user.last_login }}</td>
            </tr>
          </tbody>
        </table>
        
        <!-- 分页组件 -->
        <div class="pagination-container">
          <div class="pagination-info">
            显示第 {{ (currentPage - 1) * pageSize + 1 }} - {{ Math.min(currentPage * pageSize, users.length) }} 条，共 {{ users.length }} 条
          </div>
          <div class="pagination">
            <button class="pagination-btn" :disabled="currentPage === 1" @click="prevPage">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M15 19l-7-7 7-7"/>
              </svg>
            </button>
            <span class="pagination-current">{{ currentPage }} / {{ totalPages }}</span>
            <button class="pagination-btn" :disabled="currentPage === totalPages" @click="nextPage">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M9 5l7 7-7 7"/>
              </svg>
            </button>
            
            <!-- 页码输入跳转 -->
            <div class="pagination-jump">
              <input 
                type="number" 
                v-model="inputPage" 
                class="page-input" 
                placeholder="页码"
                min="1"
                :max="totalPages"
                @keydown="handlePageInput"
              />
              <button class="page-go-btn" @click="handleGoButton">跳转</button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 部门详情弹窗 -->
    <div v-if="showDeptModal" class="modal-overlay" @click.self="closeDeptModal">
      <div class="modal-content">
        <div class="modal-header">
          <h3 class="modal-title">{{ selectedDept }} - 人员详情</h3>
          <button class="modal-close" @click="closeDeptModal">&times;</button>
        </div>
        <div class="modal-body">
          <!-- 搜索框 -->
          <div class="search-container">
            <div class="search-box">
              <svg class="search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="11" cy="11" r="8"></circle>
                <path d="m21 21-4.35-4.35"></path>
              </svg>
              <input 
                link 
                v-model="searchKeyword" 
                placeholder="搜索姓名、职位、工号或邮箱..." 
                class="search-input"
              />
              <button v-if="searchKeyword" class="search-clear" @click="searchKeyword = ''">×</button>
            </div>
          </div>
          
          <div class="dept-stats">
            <span class="dept-stat-item">总人数: <strong>{{ deptUsers.length }}</strong> 人</span>
            <span v-if="searchKeyword" class="dept-stat-item">搜索结果: <strong>{{ filteredDeptUsers.length }}</strong> 人</span>
          </div>
          <table class="data-table">
            <thead>
              <tr>
                <th>姓名</th>
                <th>职位</th>
                <th>状态</th>
                <th>最后登录</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="user in filteredDeptUsers" :key="user.id">
                <td class="user-name-cell">
                  <div class="user-avatar-small">{{ user.name.charAt(0) }}</div>
                  <span>{{ user.name }}</span>
                </td>
                <td>{{ user.position }}</td>
                <td>
                  <span :class="getStatusBadge(user.is_active).class" class="status-badge">
                    {{ getStatusBadge(user.is_active).text }}
                  </span>
                </td>
                <td>{{ user.last_login }}</td>
              </tr>
              <tr v-if="filteredDeptUsers.length === 0">
                <td colspan="4" class="no-data">暂无匹配数据</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.kanban-container {
  padding: 20px;
  min-height: calc(100vh - 100px);
  background: #f5f7fa;
}

.kanban-container.loading {
  opacity: 0.5;
  pointer-events: none;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.header-left {
  flex: 1;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 8px 0;
}

.page-subtitle {
  font-size: 14px;
  color: #6b7280;
  margin: 0;
}

.btn-primary {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: #4f46e5;
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-primary:hover {
  background: #4338ca;
}

.btn-icon {
  display: flex;
  align-items: center;
  gap: 6px;
}

/* 统计卡片 */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.stat-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.stat-icon {
  width: 50px;
  height: 50px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.stat-icon.total {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.stat-icon.active {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
}

.stat-icon.inactive {
  background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%);
}

.stat-icon.manager {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.stat-icon svg {
  width: 24px;
  height: 24px;
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #1f2937;
  line-height: 1;
}

.stat-label {
  font-size: 14px;
  color: #6b7280;
  margin-top: 4px;
}

/* 内容网格 */
.content-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  margin-bottom: 24px;
}

.card {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  overflow: hidden;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #f3f4f6;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.card-subtitle {
  font-size: 12px;
  color: #9ca3af;
}

.card-hint {
  font-size: 12px;
  color: #6b7280;
  background: #f3f4f6;
  padding: 4px 8px;
  border-radius: 4px;
}

.card-body {
  padding: 20px;
}

/* 饼图容器 */
.pie-chart-container {
  width: 100%;
  height: 350px;
}

/* 职位分布列表 */
.position-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.position-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.position-info {
  min-width: 100px;
  display: flex;
  flex-direction: column;
}

.position-name {
  font-size: 14px;
  font-weight: 600;
  color: #374151;
}

.position-percentage {
  font-size: 12px;
  color: #9ca3af;
}

.position-bar-container {
  flex: 1;
  height: 12px;
  background: #f3f4f6;
  border-radius: 6px;
  overflow: hidden;
}

.position-bar {
  height: 100%;
  border-radius: 6px;
  transition: width 0.5s ease;
}

/* 职位条形图颜色 */
.bar-supervisor {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.bar-host {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.bar-fitter {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.bar-welder {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.bar-engineer {
  background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
}

.bar-technician {
  background: linear-gradient(135deg, #a18cd1 0%, #fbc2eb 100%);
}

.bar-admin {
  background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%);
}

.bar-manager {
  background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
}

.bar-director {
  background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);
}

.bar-assistant {
  background: linear-gradient(135deg, #d299c2 0%, #fef9d7 100%);
}

.bar-specialist {
  background: linear-gradient(135deg, #89f7fe 0%, #66a6ff 100%);
}

.bar-director-general {
  background: linear-gradient(135deg, #fddb92 0%, #d1fdff 100%);
}

.bar-cnc-operator {
  background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%);
}

.bar-unassigned {
  background: linear-gradient(135deg, #e0e0e0 0%, #f5f5f5 100%);
}

.bar-default {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.position-count {
  min-width: 50px;
  text-align: right;
  font-size: 14px;
  font-weight: 600;
  color: #4f46e5;
}

.user-avatar-small {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 600;
  margin-right: 10px;
}

.user-info {
  flex: 1;
}

.user-name {
  font-size: 14px;
  font-weight: 600;
  color: #1f2937;
}

.user-position {
  font-size: 12px;
  color: #6b7280;
  margin-top: 2px;
}

.user-meta {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 4px;
}

.login-time {
  font-size: 11px;
  color: #9ca3af;
}

/* 数据表格 */
.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}

.data-table thead {
  background: #f9fafb;
}

.data-table th {
  padding: 12px 16px;
  text-align: left;
  font-weight: 600;
  color: #4b5563;
  border-bottom: 2px solid #e5e7eb;
}

.data-table td {
  padding: 12px 16px;
  color: #374151;
  border-bottom: 1px solid #f3f4f6;
}

.data-table tbody tr:hover {
  background: #f9fafb;
}

.user-name-cell {
  display: flex;
  align-items: center;
}

/* 标签样式 */
.status-badge {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.status-active {
  background: #d1fae5;
  color: #065f46;
}

.status-inactive {
  background: #fee2e2;
  color: #991b1b;
}

.role-badge {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.role-manager {
  background: #dbeafe;
  color: #1e40af;
}

.role-employee {
  background: #fef3c7;
  color: #d97706;
}

.role-default {
  background: #f3f4f6;
  color: #4b5563;
}

/* 弹窗样式 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: #fff;
  border-radius: 12px;
  width: 90%;
  max-width: 700px;
  max-height: 80vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #f3f4f6;
}

.modal-title {
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.modal-close {
  background: none;
  border: none;
  font-size: 24px;
  color: #6b7280;
  cursor: pointer;
  padding: 0;
  line-height: 1;
}

.modal-close:hover {
  color: #1f2937;
}

.modal-body {
  padding: 20px;
  overflow-y: auto;
}

.dept-stats {
  margin-bottom: 16px;
  padding: 12px;
  background: #f9fafb;
  border-radius: 8px;
}

.dept-stat-item {
  font-size: 14px;
  color: #374151;
}

.dept-stat-item strong {
  color: #4f46e5;
  font-size: 16px;
}

.dept-stat-item:not(:last-child) {
  margin-right: 24px;
}

/* 搜索框样式 */
.search-container {
  margin-bottom: 16px;
}

.search-box {
  display: flex;
  align-items: center;
  background: #f9fafb;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 8px 12px;
  transition: border-color 0.2s, box-shadow 0.2s;
}

.search-box:focus-within {
  border-color: #4f46e5;
  box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1);
}

.search-icon {
  width: 18px;
  height: 18px;
  color: #9ca3af;
  margin-right: 10px;
}

.search-input {
  flex: 1;
  border: none;
  background: transparent;
  font-size: 14px;
  color: #374151;
  outline: none;
}

.search-input::placeholder {
  color: #9ca3af;
}

.search-clear {
  background: #e5e7eb;
  border: none;
  border-radius: 50%;
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  color: #6b7280;
  cursor: pointer;
  transition: background 0.2s;
}

.search-clear:hover {
  background: #d1d5db;
}

/* 空数据提示 */
.no-data {
  text-align: center;
  color: #9ca3af;
  padding: 20px;
}

/* 分页组件样式 */
.pagination-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #f3f4f6;
}

.pagination-info {
  font-size: 13px;
  color: #6b7280;
}

.pagination {
  display: flex;
  align-items: center;
  gap: 12px;
}

.pagination-btn {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  color: #374151;
  cursor: pointer;
  transition: all 0.2s;
}

.pagination-btn:hover:not(:disabled) {
  background: #f3f4f6;
  border-color: #d1d5db;
}

.pagination-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.pagination-btn svg {
  width: 16px;
  height: 16px;
}

.pagination-current {
  font-size: 14px;
  font-weight: 500;
  color: #374151;
  min-width: 60px;
  text-align: center;
}

/* 页码输入跳转样式 */
.pagination-jump {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-left: 16px;
  padding-left: 16px;
  border-left: 1px solid #e5e7eb;
}

.page-input {
  width: 56px;
  height: 32px;
  padding: 0 8px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 13px;
  text-align: center;
  outline: none;
  transition: border-color 0.2s, box-shadow 0.2s;
}

.page-input:focus {
  border-color: #4f46e5;
  box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1);
}

.page-input::placeholder {
  color: #9ca3af;
}

.page-go-btn {
  height: 32px;
  padding: 0 12px;
  background: #4f46e5;
  color: #fff;
  border: none;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s;
}

.page-go-btn:hover {
  background: #4338ca;
}

/* 响应式 */
@media (max-width: 1200px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .content-grid {
    grid-template-columns: 1fr;
  }
  
  .pie-chart-container {
    height: 300px;
  }
}
</style>

