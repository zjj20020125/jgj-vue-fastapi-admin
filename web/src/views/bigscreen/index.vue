<template>
  <div class="bigscreen">
    <div v-if="loading" class="loading-mask">
      <div class="loading-spinner"></div>
      <p>数据加载中...</p>
    </div>

    <template v-else>
      <header class="bs-header">
        <div class="header-deco left"></div>
        <div class="header-title">
          <h1>智能管理系统 · 数据中心</h1>
          <p class="subtitle">Intelligent Management System · Data Center</p>
        </div>
        <div class="header-info">
          <span class="time-display">{{ currentTime }}</span>
          <span class="date-display">{{ currentDate }}</span>
          <span class="user-tag">{{ userStore.name }}</span>
        </div>
        <div class="header-deco right"></div>
      </header>

      <section class="bs-overview">
        <div
          v-for="item in overviewItems"
          :key="item.label"
          class="overview-card"
          :style="{ '--accent': item.color }"
        >
          <div class="oc-icon">
            <TheIcon :icon="item.icon" :size="28" />
          </div>
          <div class="oc-body">
            <div class="oc-value">{{ item.value }}</div>
            <div class="oc-label">{{ item.label }}</div>
          </div>
          <div class="oc-glow"></div>
        </div>
      </section>

      <section class="bs-modules">
        <div
          v-for="mod in modules"
          :key="mod.key"
          class="module-card"
          :class="mod.key"
          @click="navigateTo(mod.path)"
        >
          <div class="mc-border"></div>
          <div class="mc-header">
            <div class="mc-icon">
              <TheIcon :icon="mod.icon" :size="32" />
            </div>
            <div class="mc-title">{{ mod.name }}</div>
          </div>
          <div class="mc-desc">{{ mod.desc }}</div>
          <div class="mc-stats">
            <div
              v-for="(s, idx) in mod.stats"
              :key="idx"
              class="mc-stat"
            >
              <span class="mcs-value">{{ s.value }}</span>
              <span class="mcs-label">{{ s.label }}</span>
            </div>
          </div>
          <div class="mc-arrow">
            <TheIcon icon="carbon:arrow-right" :size="18" />
          </div>
        </div>
      </section>

      <footer class="bs-footer">
        <div class="footer-left">
          <span class="dot green"></span> 系统运行正常
        </div>
        <div class="footer-center">
          共 {{ modules.length }} 个功能模块 · {{ totalTools }}+ 实用工具 · 覆盖项目全生命周期
        </div>
        <div class="footer-right">
          <span class="update-time">数据更新: {{ updateTime }}</span>
        </div>
      </footer>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/store'
import { dashboardApi } from '@/api/dashboard'
import TheIcon from '@/components/icon/TheIcon.vue'

const router = useRouter()
const userStore = useUserStore()

const loading = ref(true)
const overview = ref({})
const modules = ref([])
const updateTime = ref('--')

const now = new Date()
const currentTime = ref(
  `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}:${String(now.getSeconds()).padStart(2, '0')}`
)
const currentDateRef = ref(
  `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`
)

let timer = null

const startTimer = () => {
  timer = setInterval(() => {
    const n = new Date()
    currentTime.value = `${String(n.getHours()).padStart(2, '0')}:${String(n.getMinutes()).padStart(2, '0')}:${String(n.getSeconds()).padStart(2, '0')}`
    currentDateRef.value = `${n.getFullYear()}-${String(n.getMonth() + 1).padStart(2, '0')}-${String(n.getDate()).padStart(2, '0')}`
  }, 1000)
}

const stopTimer = () => {
  if (timer) {
    clearInterval(timer)
    timer = null
  }
}

const currentDate = computed(() => currentDateRef.value)

const overviewItems = computed(() => [
  {
    label: '项目总数',
    value: overview.value.total_projects ?? '--',
    icon: 'material-symbols:construction',
    color: '#3b82f6',
  },
  {
    label: '任务总数',
    value: overview.value.total_tasks ?? '--',
    icon: 'material-symbols:task-alt',
    color: '#10b981',
  },
  {
    label: 'NCR总数',
    value: overview.value.total_ncr ?? '--',
    icon: 'carbon:quality-standards',
    color: '#f59e0b',
  },
  {
    label: '用户总数',
    value: overview.value.total_users ?? '--',
    icon: 'carbon:user-avatar',
    color: '#8b5cf6',
  },
  {
    label: '设备总数',
    value: overview.value.total_equipment ?? '--',
    icon: 'material-symbols:factory',
    color: '#ef4444',
  },
  {
    label: '工具数量',
    value: overview.value.total_tools ?? '--',
    icon: 'carbon:document',
    color: '#06b6d4',
  },
])

const totalTools = computed(() => {
  return modules.value.reduce((sum, m) => {
    return sum + (m.stats ? m.stats.reduce((s, st) => s + (st.value || 0), 0) : 0)
  }, 0)
})

const navigateTo = (path) => {
  if (!path) return
  if (path.startsWith('http')) {
    window.open(path, '_blank')
  } else {
    router.push(path)
  }
}

const fetchData = async () => {
  try {
    const res = await dashboardApi.getOverview()
    if (res && res.code === 200 && res.data) {
      overview.value = res.data.overview || {}
      modules.value = res.data.modules || []
      const now = new Date()
      updateTime.value = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}:${String(now.getSeconds()).padStart(2, '0')}`
    }
  } catch (err) {
    console.error('获取大屏数据失败:', err)
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  startTimer()
  await fetchData()
})

onUnmounted(() => {
  stopTimer()
})
</script>

<style scoped>
.bigscreen {
  min-height: 100vh;
  background:
    radial-gradient(ellipse at top, #1a2744 0%, #0d1526 50%, #060b16 100%);
  color: #e2e8f0;
  padding: 20px 30px;
  position: relative;
  overflow: hidden;
}

.bigscreen::before {
  content: '';
  position: absolute;
  inset: 0;
  background:
    linear-gradient(90deg, transparent 49.5%, rgba(59, 130, 246, 0.03) 50%, transparent 50.5%),
    linear-gradient(0deg, transparent 49.5%, rgba(59, 130, 246, 0.03) 50%, transparent 50.5%);
  background-size: 60px 60px;
  pointer-events: none;
}

.loading-mask {
  position: fixed;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: rgba(6, 11, 22, 0.9);
  z-index: 100;
}

.loading-spinner {
  width: 50px;
  height: 50px;
  border: 3px solid rgba(59, 130, 246, 0.2);
  border-top-color: #3b82f6;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
  margin-bottom: 16px;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Header */
.bs-header {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 20px;
  padding: 10px 0 20px;
  position: relative;
}

.header-deco {
  flex: 1;
  max-width: 200px;
  height: 2px;
  background: linear-gradient(90deg, transparent, #3b82f6, transparent);
  position: relative;
}

.header-deco::before {
  content: '';
  position: absolute;
  top: -3px;
  left: 50%;
  transform: translateX(-50%);
  width: 8px;
  height: 8px;
  background: #3b82f6;
  border-radius: 50%;
  box-shadow: 0 0 10px #3b82f6;
}

.header-deco.left {
  background: linear-gradient(90deg, transparent, #3b82f6);
}

.header-deco.right {
  background: linear-gradient(90deg, #3b82f6, transparent);
}

.header-title {
  text-align: center;
}

.header-title h1 {
  font-size: 32px;
  font-weight: 700;
  background: linear-gradient(135deg, #60a5fa, #a78bfa, #f472b6);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: 4px;
  margin: 0;
  text-shadow: 0 0 30px rgba(59, 130, 246, 0.3);
}

.header-title .subtitle {
  font-size: 12px;
  color: #64748b;
  letter-spacing: 2px;
  margin: 4px 0 0;
}

.header-info {
  display: flex;
  align-items: center;
  gap: 16px;
  font-size: 14px;
}

.time-display {
  font-family: 'Consolas', 'Monaco', monospace;
  color: #60a5fa;
  font-weight: 600;
  font-size: 18px;
  letter-spacing: 1px;
}

.date-display {
  color: #94a3b8;
}

.user-tag {
  padding: 4px 12px;
  background: rgba(59, 130, 246, 0.15);
  border: 1px solid rgba(59, 130, 246, 0.3);
  border-radius: 20px;
  color: #60a5fa;
  font-size: 12px;
}

/* Overview */
.bs-overview {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.overview-card {
  background: linear-gradient(135deg, rgba(30, 41, 59, 0.8), rgba(15, 23, 42, 0.9));
  border: 1px solid rgba(59, 130, 246, 0.2);
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 14px;
  position: relative;
  overflow: hidden;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.overview-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 8px 30px rgba(59, 130, 246, 0.2);
}

.overview-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: var(--accent);
  opacity: 0.6;
}

.oc-icon {
  width: 52px;
  height: 52px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--accent);
  color: #fff;
  flex-shrink: 0;
}

.oc-body {
  flex: 1;
}

.oc-value {
  font-size: 28px;
  font-weight: 700;
  color: #fff;
  font-family: 'Consolas', 'Monaco', monospace;
  line-height: 1.2;
}

.oc-label {
  font-size: 13px;
  color: #94a3b8;
  margin-top: 4px;
}

.oc-glow {
  position: absolute;
  top: -50%;
  right: -20%;
  width: 120px;
  height: 120px;
  background: var(--accent);
  opacity: 0.08;
  border-radius: 50%;
  filter: blur(40px);
  pointer-events: none;
}

/* Modules */
.bs-modules {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  flex: 1;
}

.module-card {
  background: linear-gradient(145deg, rgba(30, 41, 59, 0.6), rgba(15, 23, 42, 0.8));
  border: 1px solid rgba(71, 85, 105, 0.3);
  border-radius: 12px;
  padding: 18px;
  position: relative;
  cursor: pointer;
  transition: all 0.3s ease;
  overflow: hidden;
}

.module-card:hover {
  border-color: rgba(59, 130, 246, 0.5);
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.3);
}

.mc-border {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: linear-gradient(90deg, transparent, var(--mc-color, #3b82f6), transparent);
  opacity: 0.5;
}

.module-card.system .mc-border { background: linear-gradient(90deg, transparent, #3b82f6, transparent); }
.module-card.project .mc-border { background: linear-gradient(90deg, transparent, #10b981, transparent); }
.module-card.quality .mc-border { background: linear-gradient(90deg, transparent, #8b5cf6, transparent); }
.module-card.oa .mc-border { background: linear-gradient(90deg, transparent, #06b6d4, transparent); }
.module-card.equipment .mc-border { background: linear-gradient(90deg, transparent, #f97316, transparent); }
.module-card.production .mc-border { background: linear-gradient(90deg, transparent, #f59e0b, transparent); }
.module-card.basedata .mc-border { background: linear-gradient(90deg, transparent, #6366f1, transparent); }
.module-card.honor .mc-border { background: linear-gradient(90deg, transparent, #f43f5e, transparent); }
.module-card.marketing .mc-border { background: linear-gradient(90deg, transparent, #ec4899, transparent); }
.module-card.tools .mc-border { background: linear-gradient(90deg, transparent, #a78bfa, transparent); }
.module-card.lcoa .mc-border { background: linear-gradient(90deg, transparent, #14b8a6, transparent); }
.module-card.asset .mc-border { background: linear-gradient(90deg, transparent, #0ea5e9, transparent); }

.mc-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.mc-icon {
  width: 44px;
  height: 44px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(59, 130, 246, 0.12);
  color: #60a5fa;
  flex-shrink: 0;
}

.module-card.project .mc-icon { background: rgba(16, 185, 129, 0.12); color: #34d399; }
.module-card.quality .mc-icon { background: rgba(139, 92, 246, 0.12); color: #a78bfa; }
.module-card.oa .mc-icon { background: rgba(6, 182, 212, 0.12); color: #22d3ee; }
.module-card.equipment .mc-icon { background: rgba(249, 115, 22, 0.12); color: #fb923c; }
.module-card.production .mc-icon { background: rgba(245, 158, 11, 0.12); color: #fbbf24; }
.module-card.basedata .mc-icon { background: rgba(99, 102, 241, 0.12); color: #818cf8; }
.module-card.honor .mc-icon { background: rgba(244, 63, 94, 0.12); color: #fb7185; }
.module-card.marketing .mc-icon { background: rgba(236, 72, 153, 0.12); color: #f472b6; }
.module-card.tools .mc-icon { background: rgba(167, 139, 250, 0.12); color: #c4b5fd; }
.module-card.lcoa .mc-icon { background: rgba(20, 184, 166, 0.12); color: #2dd4bf; }
.module-card.asset .mc-icon { background: rgba(14, 165, 233, 0.12); color: #38bdf8; }

.mc-title {
  font-size: 17px;
  font-weight: 600;
  color: #f1f5f9;
  letter-spacing: 1px;
}

.mc-desc {
  font-size: 12px;
  color: #94a3b8;
  margin-bottom: 14px;
  line-height: 1.5;
  min-height: 32px;
}

.mc-stats {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.mc-stat {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 6px 12px;
  background: rgba(59, 130, 246, 0.08);
  border: 1px solid rgba(59, 130, 246, 0.15);
  border-radius: 8px;
  min-width: 65px;
}

.module-card.project .mc-stat { background: rgba(16, 185, 129, 0.08); border-color: rgba(16, 185, 129, 0.15); }
.module-card.quality .mc-stat { background: rgba(139, 92, 246, 0.08); border-color: rgba(139, 92, 246, 0.15); }
.module-card.oa .mc-stat { background: rgba(6, 182, 212, 0.08); border-color: rgba(6, 182, 212, 0.15); }
.module-card.equipment .mc-stat { background: rgba(249, 115, 22, 0.08); border-color: rgba(249, 115, 22, 0.15); }
.module-card.production .mc-stat { background: rgba(245, 158, 11, 0.08); border-color: rgba(245, 158, 11, 0.15); }
.module-card.basedata .mc-stat { background: rgba(99, 102, 241, 0.08); border-color: rgba(99, 102, 241, 0.15); }
.module-card.honor .mc-stat { background: rgba(244, 63, 94, 0.08); border-color: rgba(244, 63, 94, 0.15); }
.module-card.marketing .mc-stat { background: rgba(236, 72, 153, 0.08); border-color: rgba(236, 72, 153, 0.15); }
.module-card.tools .mc-stat { background: rgba(167, 139, 250, 0.08); border-color: rgba(167, 139, 250, 0.15); }
.module-card.lcoa .mc-stat { background: rgba(20, 184, 166, 0.08); border-color: rgba(20, 184, 166, 0.15); }
.module-card.asset .mc-stat { background: rgba(14, 165, 233, 0.08); border-color: rgba(14, 165, 233, 0.15); }

.mcs-value {
  font-size: 18px;
  font-weight: 700;
  font-family: 'Consolas', 'Monaco', monospace;
  color: #f1f5f9;
  line-height: 1;
}

.mcs-label {
  font-size: 11px;
  color: #94a3b8;
  margin-top: 3px;
}

.mc-arrow {
  position: absolute;
  top: 14px;
  right: 14px;
  color: #475569;
  transition: all 0.3s ease;
}

.module-card:hover .mc-arrow {
  color: #60a5fa;
  transform: translateX(4px);
}

/* Footer */
.bs-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 20px;
  margin-top: 20px;
  border-top: 1px solid rgba(59, 130, 246, 0.15);
  font-size: 12px;
  color: #64748b;
}

.footer-left {
  display: flex;
  align-items: center;
  gap: 8px;
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: inline-block;
}

.dot.green {
  background: #10b981;
  box-shadow: 0 0 8px #10b981;
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

.footer-center {
  color: #94a3b8;
  letter-spacing: 1px;
}

.update-time {
  font-family: 'Consolas', 'Monaco', monospace;
  color: #60a5fa;
}

@media (max-width: 1400px) {
  .bs-overview {
    grid-template-columns: repeat(3, 1fr);
  }
  .bs-modules {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (max-width: 1100px) {
  .bs-modules {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 700px) {
  .bs-overview {
    grid-template-columns: repeat(2, 1fr);
  }
  .bs-modules {
    grid-template-columns: 1fr;
  }
  .header-title h1 {
    font-size: 22px;
    letter-spacing: 2px;
  }
}
</style>
