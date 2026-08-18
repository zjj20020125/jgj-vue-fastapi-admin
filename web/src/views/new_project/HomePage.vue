<template>
  <CommonPage show-footer title="新产品项目总览">
    <!-- 项目分类统计卡片 -->
    <el-row :gutter="20" class="stat-cards">
      <el-col :span="6">
        <el-card 
          shadow="hover" 
          @click="goToProjectDetail('total')" 
          class="clickable-card stats-card"
          style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);"
        >
          <div class="card-title" style="color: white;">项目总数</div>
          <div class="card-value" style="color: white; text-shadow: 0 2px 4px rgba(0,0,0,0.3);">{{ projectCategoryStats.total_projects || 0 }}个</div>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card 
          shadow="hover" 
          @click="goToProjectDetail('not_started')" 
          class="clickable-card stats-card"
          style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);"
        >
          <div class="card-title" style="color: white;">未开始项目</div>
          <div class="card-value" style="color: white; text-shadow: 0 2px 4px rgba(0,0,0,0.3);">{{ projectCategoryStats.not_started_projects || 0 }}个</div>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card 
          shadow="hover" 
          @click="goToProjectDetail('ongoing')" 
          class="clickable-card stats-card"
          style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);"
        >
          <div class="card-title" style="color: white;">进行中项目</div>
          <div class="card-value" style="color: white; text-shadow: 0 2px 4px rgba(0,0,0,0.3);">{{ projectCategoryStats.ongoing_projects || 0 }}个</div>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card 
          shadow="hover" 
          @click="goToProjectDetail('completed')" 
          class="clickable-card stats-card"
          style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);"
        >
          <div class="card-title" style="color: white;">已结项项目</div>
          <div class="card-value" style="color: white; text-shadow: 0 2px 4px rgba(0,0,0,0.3);">{{ projectCategoryStats.completed_projects || 0 }}个</div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20" class="chart-row">
      <!-- 项目状态分布（饼图） -->
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>📊 项目状态分布</span>
            </div>
          </template>
          <div ref="typePieRef" class="chart-container"></div>
        </el-card>
      </el-col>

      <!-- 异常子任务负责人统计（表格） -->
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>👥 异常子任务负责人统计</span>
            </div>
          </template>
          <el-table
            :data="abnormalTaskOwnerStats"
            border
            style="width: 100%"
            height="260"
            :fit="true"
            v-loading="abnormalOwnerStatsLoading"
            :header-cell-style="{ textAlign: 'center', padding: '12px 0' }"
            :cell-style="{ textAlign: 'center', padding: '8px 0' }"
          >
            <el-table-column prop="owner_name" label="负责人姓名">
              <template #default="scope">
                <span
                  @click="goToOwnerTaskDetail(scope.row.owner_name)"
                  style="color: #409EFF; cursor: pointer; text-decoration: underline;"
                >
                  {{ scope.row.owner_name }}
                </span>
              </template>
            </el-table-column>
            <el-table-column prop="first_abnormal_count" label="异常节点">
              <template #default="scope">
                <el-tag type="danger">{{ scope.row.first_abnormal_count || 0 }} 项</el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <!-- 项目经理负载（柱状图） -->
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>📈 项目经理负载</span>
            </div>
          </template>
          <div ref="loadBarRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 任务进度统计 -->
    <el-row :gutter="20" class="task-stats">
      <el-col :span="6">
        <el-card shadow="hover" @click="goToMilestoneTaskDetail" class="clickable-card" style="background: linear-gradient(135deg, #74b9ff, #0984e3); color: white;">
          <div class="card-title" style="color: white;">里程碑任务数</div>
          <div class="card-value" style="color: white;">{{ taskStats.milestoneTasks }}个</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" @click="goToCompletedMilestoneTaskDetail" class="clickable-card" style="background: linear-gradient(135deg, #00b894, #00a085); color: white;">
          <div class="card-title" style="color: white;">已验收里程碑任务数</div>
          <div class="card-value" style="color: white;">{{ taskStats.completedMilestones }}个</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" @click="goToSubTaskDetail" class="clickable-card" style="background: linear-gradient(135deg, #fdcb6e, #e17055); color: white;">
          <div class="card-title" style="color: white;">子任务任务数</div>
          <div class="card-value" style="color: white;">{{ taskStats.subTasks }}个</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" @click="goToAcceptedTaskDetail" class="clickable-card" style="background: linear-gradient(135deg, #6c5ce7, #a29bfe); color: white;">
          <div class="card-title" style="color: white;">已验收任务数</div>
          <div class="card-value" style="color: white;">{{ taskStats.completedTasks }}个</div>
        </el-card>
      </el-col>
    </el-row>
  </CommonPage>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import CommonPage from '@/components/page/CommonPage.vue'
import * as echarts from 'echarts'

const router = useRouter()

// 数据状态
const projectCategoryStats = ref({
  total_projects: 0,
  not_started_projects: 0,
  ongoing_projects: 0,
  completed_projects: 0
})

const taskStats = ref({
  milestoneTasks: 0,
  completedMilestones: 0,
  subTasks: 0,
  completedTasks: 0
})

const abnormalTaskOwnerStats = ref([])
const abnormalOwnerStatsLoading = ref(false)

// 图表实例
const typePieRef = ref(null)
const loadBarRef = ref(null)
let pieChartInstance = null
let barChartInstance = null

// 跳转函数
const goToProjectDetail = (status) => {
  router.push(`/project-category-detail/${status}`)
}

const goToOwnerTaskDetail = (ownerName) => {
  router.push(`/abnormal-owner-detail/${ownerName}`)
}

const goToMilestoneTaskDetail = () => {
  console.log('跳转到里程碑任务详情')
}

const goToCompletedMilestoneTaskDetail = () => {
  console.log('跳转到已验收里程碑任务详情')
}

const goToSubTaskDetail = () => {
  console.log('跳转到子任务详情')
}

const goToAcceptedTaskDetail = () => {
  console.log('跳转到已验收任务详情')
}

// 初始化图表
const initCharts = () => {
  // 饼图
  if (typePieRef.value) {
    pieChartInstance = echarts.init(typePieRef.value)
    pieChartInstance.setOption({
      tooltip: { trigger: 'item' },
      series: [{
        type: 'pie',
        radius: '60%',
        data: [
          { value: 10, name: '未开始' },
          { value: 20, name: '进行中' },
          { value: 15, name: '已完成' }
        ]
      }]
    })
  }

  // 柱状图
  if (loadBarRef.value) {
    barChartInstance = echarts.init(loadBarRef.value)
    barChartInstance.setOption({
      xAxis: { type: 'category', data: ['经理 A', '经理 B', '经理 C'] },
      yAxis: { type: 'value' },
      series: [{
        data: [120, 200, 150],
        type: 'bar'
      }]
    })
  }
}

// 加载数据
const loadData = () => {
  // 模拟数据
  projectCategoryStats.value = {
    total_projects: 45,
    not_started_projects: 10,
    ongoing_projects: 20,
    completed_projects: 15
  }

  taskStats.value = {
    milestoneTasks: 120,
    completedMilestones: 80,
    subTasks: 350,
    completedTasks: 280
  }

  abnormalTaskOwnerStats.value = [
    { owner_name: '张三', first_abnormal_count: 5 },
    { owner_name: '李四', first_abnormal_count: 3 },
    { owner_name: '王五', first_abnormal_count: 7 }
  ]
}

onMounted(() => {
  loadData()
  initCharts()
  
  window.addEventListener('resize', () => {
    pieChartInstance?.resize()
    barChartInstance?.resize()
  })
})
</script>

<style scoped>
.stat-cards,
.task-stats {
  margin-bottom: 20px;
}

.clickable-card {
  cursor: pointer;
  transition: transform 0.3s;
}

.clickable-card:hover {
  transform: translateY(-5px);
}

.card-title {
  font-size: 16px;
  text-align: center;
  margin-bottom: 10px;
}

.card-value {
  font-size: 32px;
  font-weight: bold;
  text-align: center;
}

.chart-row {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.chart-container {
  height: 300px;
  width: 100%;
}
</style>
