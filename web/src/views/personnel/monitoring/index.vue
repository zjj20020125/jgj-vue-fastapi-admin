<template>
  <div class="personnel-monitoring">
    <div class="header">
      <h1>🎯 智能人员进出统计系统</h1>
      <p>Real-time Personnel Counting System</p>
    </div>
    
    <div class="status-bar">
      <div class="connection-status">
        <div class="status-dot" :class="{ connected: isConnected }" id="statusDot"></div>
        <span id="statusText">{{ isConnected ? '已连接' : '未连接' }}</span>
      </div>
      <div>
        <span>{{ currentTime }}</span>
      </div>
    </div>
    
    <div class="error-message" v-if="errorMessage" :style="{ display: errorMessage ? 'block' : 'none' }">
      {{ errorMessage }}
    </div>
    
    <div class="card-box">
      <div class="card in">
        <div class="label">累计进场</div>
        <div class="value">{{ inCount }}</div>
      </div>
      <div class="card out">
        <div class="label">累计出场</div>
        <div class="value">{{ outCount }}</div>
      </div>
      <div class="card current">
        <div class="label">当前人数</div>
        <div class="value">{{ currentCount }}</div>
      </div>
    </div>
    
    <div class="content-grid">
      <div class="video-container">
        <h3>📹 实时监控画面</h3>
        <div class="video-wrapper">
          <div class="video-loading" v-if="!videoLoaded">正在加载视频流...</div>
          <img 
            :src="videoUrl" 
            alt="监控画面" 
            @load="onVideoLoad"
            @error="onVideoError"
            :style="{ display: videoLoaded ? 'block' : 'none' }"
          />
        </div>
      </div>
      
      <div class="info-panel">
        <h3>📊 系统信息</h3>
        <div class="info-item">
          <div class="info-label">跟踪人数</div>
          <div class="info-value">{{ trackingCount }}</div>
        </div>
        <div class="info-item">
          <div class="info-label">数据更新</div>
          <div class="info-value">{{ lastUpdateTime }}</div>
        </div>
        <div class="info-item">
          <div class="info-label">API状态</div>
          <div class="info-value" :style="{ color: apiStatusColor, fontSize: '16px' }">
            {{ apiStatusText }}
          </div>
        </div>
      </div>
    </div>
    
    <div class="chart-container">
      <h3>📈 实时人数趋势</h3>
      <div ref="chartRef" style="width: 100%; height: 400px;"></div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'

// ===================== 配置 =====================
const API_BASE_URL = '/monitoring-api'  // 使用代理转发到人员监控服务

// ===================== 响应式数据 =====================
const isConnected = ref(false)
const currentTime = ref('')
const errorMessage = ref('')
const inCount = ref(0)
const outCount = ref(0)
const currentCount = ref(0)
const trackingCount = ref(0)
const lastUpdateTime = ref('--:--:--')
const apiStatusText = ref('检测中...')
const apiStatusColor = ref('#f39c12')
const videoLoaded = ref(false)
const videoUrl = ref('')

const chartRef = ref(null)
let chart = null
let updateInterval = null
let timeInterval = null
let connectionWatchInterval = null

// ===================== 初始化图表 =====================
const initChart = () => {
  if (!chartRef.value) return
  
  chart = echarts.init(chartRef.value)
  chart.setOption({
    title: { text: '' },
    tooltip: { trigger: 'axis' },
    xAxis: { 
      type: 'category',
      data: [],
      axisLabel: { rotate: 45 }
    },
    yAxis: { 
      type: 'value',
      name: '人数'
    },
    series: [{
      name: '当前人数',
      type: 'line',
      smooth: true,
      data: [],
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(52, 152, 219, 0.5)' },
          { offset: 1, color: 'rgba(52, 152, 219, 0.1)' }
        ])
      },
      lineStyle: { color: '#3498db', width: 3 },
      itemStyle: { color: '#3498db' }
    }],
    grid: { left: '3%', right: '4%', bottom: '15%', containLabel: true }
  })
}

// ===================== 更新时间显示 =====================
const updateTime = () => {
  const now = new Date()
  currentTime.value = now.toLocaleString('zh-CN', { 
    year: 'numeric', 
    month: '2-digit', 
    day: '2-digit',
    hour: '2-digit', 
    minute: '2-digit', 
    second: '2-digit' 
  })
}

// ===================== 获取统计数据 =====================
const fetchStatus = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/status`, { 
      method: 'GET',
      // 设置超时时间
      signal: AbortSignal.timeout(5000)
    })
    if (!response.ok) throw new Error('API请求失败')
    
    const result = await response.json()
    if (result.success) {
      const data = result.data
      
      // 更新卡片数据
      inCount.value = data.in
      outCount.value = data.out
      currentCount.value = data.current
      trackingCount.value = data.tracking_count
      lastUpdateTime.value = new Date().toLocaleTimeString('zh-CN')
      
      isConnected.value = true
      apiStatusText.value = '正常'
      apiStatusColor.value = '#27ae60'
      errorMessage.value = '' // 清除错误信息
    }
  } catch (error) {
    console.error('获取状态失败:', error)
    isConnected.value = false
    apiStatusText.value = '异常'
    apiStatusColor.value = '#e74c3c'
    
    // 显示错误提示（但不频繁显示）
    if (!errorMessage.value) {
      errorMessage.value = '无法连接到后端服务，正在重试...'
      setTimeout(() => {
        if (!isConnected.value) {
          errorMessage.value = ''
        }
      }, 3000)
    }
  }
}

// ===================== 获取图表数据 =====================
const fetchChartData = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/chart`, {
      method: 'GET',
      signal: AbortSignal.timeout(5000)
    })
    if (!response.ok) throw new Error('图表数据请求失败')
    
    const result = await response.json()
    if (result.success && chart) {
      const data = result.data
      chart.setOption({
        xAxis: { data: data.time },
        series: [{ data: data.num }]
      })
    }
  } catch (error) {
    console.error('获取图表数据失败:', error)
    // 图表数据失败不影响连接状态，静默处理
  }
}

// ===================== 启动视频流 =====================
const startVideoStream = () => {
  // 添加时间戳避免缓存
  videoUrl.value = `${API_BASE_URL}/video_feed?t=${Date.now()}`
}

// ===================== 重启视频流（后端重连时调用） =====================
const restartVideoStream = () => {
  console.log('🔄 重新启动视频流...')
  videoLoaded.value = false
  // 强制重新加载图片
  setTimeout(() => {
    videoUrl.value = `${API_BASE_URL}/video_feed?t=${Date.now()}`
  }, 1000)
}

// ===================== 视频加载成功 =====================
const onVideoLoad = () => {
  videoLoaded.value = true
  console.log('✅ 视频流加载成功')
}

// ===================== 视频加载失败 =====================
const onVideoError = () => {
  console.error('❌ 视频流加载失败')
  errorMessage.value = '视频流加载失败，请检查后端服务是否运行'
  setTimeout(() => {
    errorMessage.value = ''
  }, 5000)
}

// ===================== 定时更新 =====================
const startUpdates = () => {
  // 立即执行一次
  fetchStatus()
  fetchChartData()
  
  // 每秒更新状态
  updateInterval = setInterval(() => {
    fetchStatus()
    fetchChartData()
  }, 1000)
  
  // 每秒更新时间
  timeInterval = setInterval(updateTime, 1000)
}

// ===================== 监听连接状态，自动重连 =====================
let wasConnected = false
const watchConnection = () => {
  // 每2秒检查一次连接状态变化
  const checkInterval = setInterval(() => {
    // 如果之前是连接的，现在断开了，说明后端可能重启了
    if (wasConnected && !isConnected.value) {
      console.log('⚠️ 检测到连接断开，等待后端恢复...')
      // 重新启动视频流
      setTimeout(() => {
        if (isConnected.value) {
          restartVideoStream()
          console.log('✅ 后端已恢复，重新连接成功')
        }
      }, 2000)
    }
    
    // 更新之前的状态
    wasConnected = isConnected.value
  }, 2000)
  
  return checkInterval
}

// ===================== 生命周期 =====================
onMounted(() => {
  console.log('🚀 人员监测系统启动...')
  updateTime()
  initChart()
  startVideoStream()
  startUpdates()
  
  // 启动连接状态监听
  connectionWatchInterval = watchConnection()
  
  // 窗口大小改变时重新调整图表
  window.addEventListener('resize', () => {
    chart && chart.resize()
  })
})

onUnmounted(() => {
  // 清理定时器
  if (updateInterval) clearInterval(updateInterval)
  if (timeInterval) clearInterval(timeInterval)
  if (connectionWatchInterval) clearInterval(connectionWatchInterval)
  
  // 销毁图表
  if (chart) {
    chart.dispose()
  }
})
</script>

<style scoped>
.personnel-monitoring {
  padding: 20px;
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  min-height: 100%;
  font-family: 'Microsoft YaHei', Arial, sans-serif;
  overflow-y: auto;
  overflow-x: hidden;
  height: 100%;
}

.personnel-monitoring::-webkit-scrollbar {
  width: 8px;
}

.personnel-monitoring::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 4px;
}

.personnel-monitoring::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.3);
  border-radius: 4px;
}

.personnel-monitoring::-webkit-scrollbar-thumb:hover {
  background: rgba(255, 255, 255, 0.5);
}

.header {
  text-align: center;
  color: white;
  margin-bottom: 30px;
}

.header h1 {
  font-size: 36px;
  margin-bottom: 10px;
  text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
}

.header p {
  font-size: 16px;
  opacity: 0.9;
}

.status-bar {
  background: rgba(255,255,255,0.95);
  padding: 15px 25px;
  border-radius: 10px;
  margin-bottom: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 4px 6px rgba(0,0,0,0.1);
}

.connection-status {
  display: flex;
  align-items: center;
  gap: 10px;
}

.status-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #e74c3c;
  animation: pulse 2s infinite;
}

.status-dot.connected {
  background: #27ae60;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.card-box {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-bottom: 25px;
}

.card {
  background: white;
  padding: 35px 25px;
  border-radius: 15px;
  text-align: center;
  box-shadow: 0 8px 16px rgba(0,0,0,0.15);
  transition: transform 0.3s, box-shadow 0.3s;
}

.card:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 24px rgba(0,0,0,0.2);
}

.card .label {
  font-size: 18px;
  color: #7f8c8d;
  margin-bottom: 15px;
  font-weight: 500;
}

.card .value {
  font-size: 56px;
  font-weight: bold;
  line-height: 1;
}

.card.in .value {
  color: #27ae60;
}

.card.out .value {
  color: #e74c3c;
}

.card.current .value {
  color: #3498db;
}

.content-grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 20px;
  margin-bottom: 20px;
}

.video-container {
  background: white;
  padding: 20px;
  border-radius: 15px;
  box-shadow: 0 8px 16px rgba(0,0,0,0.15);
}

.video-container h3 {
  margin-bottom: 15px;
  color: #2c3e50;
  font-size: 20px;
}

.video-wrapper {
  position: relative;
  width: 100%;
  height: 500px;
  background: #000;
  border-radius: 10px;
  overflow: hidden;
}

.video-wrapper img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.video-loading {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  color: white;
  font-size: 18px;
}

.info-panel {
  background: white;
  padding: 20px;
  border-radius: 15px;
  box-shadow: 0 8px 16px rgba(0,0,0,0.15);
}

.info-panel h3 {
  margin-bottom: 15px;
  color: #2c3e50;
  font-size: 20px;
}

.info-item {
  padding: 15px;
  margin-bottom: 10px;
  background: #f8f9fa;
  border-radius: 8px;
  border-left: 4px solid #3498db;
}

.info-item .info-label {
  font-size: 14px;
  color: #7f8c8d;
  margin-bottom: 5px;
}

.info-item .info-value {
  font-size: 24px;
  font-weight: bold;
  color: #2c3e50;
}

.chart-container {
  background: white;
  padding: 20px;
  border-radius: 15px;
  box-shadow: 0 8px 16px rgba(0,0,0,0.15);
}

.chart-container h3 {
  margin-bottom: 15px;
  color: #2c3e50;
  font-size: 20px;
}

.error-message {
  background: #fee;
  color: #c33;
  padding: 15px;
  border-radius: 8px;
  margin-bottom: 20px;
}

@media (max-width: 1024px) {
  .content-grid {
    grid-template-columns: 1fr;
  }
  
  .card-box {
    grid-template-columns: 1fr;
  }
}
</style>
