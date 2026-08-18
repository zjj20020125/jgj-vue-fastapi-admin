<template>
  <CommonPage show-footer title="时间戳转换">
    <div class="tool-container">
      <el-card class="tool-card">
        <template #header>
          <div class="card-header">
            <span>⏰ 时间戳转换</span>
            <el-tag type="primary" size="small">支持秒/毫秒</el-tag>
          </div>
        </template>
        <div class="tool-content">
          <div class="current-time">
            <span>当前时间：{{ currentTime }}</span>
            <el-button size="small" @click="refresh">刷新</el-button>
          </div>

          <el-tabs v-model="activeTab">
            <el-tab-pane label="时间戳 → 日期" name="toDate">
              <div class="form-group">
                <label class="form-label">时间戳</label>
                <el-input v-model="tsInput" placeholder="输入时间戳（支持秒或毫秒）" />
                <div class="unit-switch">
                  <el-radio-group v-model="tsUnit">
                    <el-radio-button :value="'second'">秒</el-radio-button>
                    <el-radio-button :value="'ms'">毫秒</el-radio-button>
                  </el-radio-group>
                </div>
              </div>
              <div class="action-buttons">
                <el-button type="primary" @click="tsToDate">转换</el-button>
                <el-button @click="tsInput = currentTs(tsUnit)">使用当前时间戳</el-button>
              </div>
            </el-tab-pane>

            <el-tab-pane label="日期 → 时间戳" name="toTs">
              <div class="form-group">
                <label class="form-label">日期时间</label>
                <el-date-picker
                  v-model="dateInput"
                  type="datetime"
                  placeholder="选择日期时间"
                  format="YYYY-MM-DD HH:mm:ss"
                  value-format="YYYY-MM-DD HH:mm:ss"
                />
              </div>
              <div class="unit-switch">
                <el-radio-group v-model="dateUnit">
                  <el-radio-button :value="'second'">秒</el-radio-button>
                  <el-radio-button :value="'ms'">毫秒</el-radio-button>
                </el-radio-group>
              </div>
              <div class="action-buttons">
                <el-button type="primary" @click="dateToTs">转换</el-button>
                <el-button @click="dateInput = formatDate(new Date())">使用当前时间</el-button>
              </div>
            </el-tab-pane>
          </el-tabs>

          <div v-if="result" class="result-section">
            <el-alert type="success" :closable="false" show-icon>
              <div class="result-content">
                <div v-for="(value, key) in result" :key="key" class="result-row">
                  <span class="result-label">{{ key }}</span>
                  <span class="result-value">{{ value }}</span>
                  <el-button size="small" link @click="copy(value)">复制</el-button>
                </div>
              </div>
            </el-alert>
          </div>
        </div>
      </el-card>
    </div>
  </CommonPage>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import CommonPage from '@/components/page/CommonPage.vue'

const currentTime = ref('')
const activeTab = ref('toDate')
const tsInput = ref('')
const tsUnit = ref('second')
const dateInput = ref('')
const dateUnit = ref('second')
const result = ref(null)

let timer = null

const pad = (n) => String(n).padStart(2, '0')

const formatDate = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`

const currentTs = (unit) => {
  const now = Date.now()
  return unit === 'second' ? Math.floor(now / 1000).toString() : now.toString()
}

const refresh = () => {
  const now = new Date()
  currentTime.value = formatDate(now) + '.' + String(now.getMilliseconds()).padStart(3, '0')
}

const tsToDate = () => {
  const ts = Number(tsInput.value.trim())
  if (!tsInput.value.trim() || isNaN(ts)) {
    ElMessage.warning('请输入有效的时间戳')
    return
  }
  const ms = tsUnit.value === 'second' ? ts * 1000 : ts
  if (ms < 0) {
    ElMessage.warning('时间戳不能为负数')
    return
  }
  const d = new Date(ms)
  if (isNaN(d.getTime())) {
    ElMessage.error('无效的时间戳')
    return
  }
  result.value = {
    '日期时间': formatDate(d),
    'ISO 格式': d.toISOString(),
    'UTC 时间': d.toUTCString(),
    '本地时间': d.toLocaleString(),
    '秒级时间戳': Math.floor(ms / 1000).toString(),
    '毫秒时间戳': ms.toString(),
    '相对时间': relativeTime(d)
  }
}

const dateToTs = () => {
  if (!dateInput.value) {
    ElMessage.warning('请选择日期')
    return
  }
  const d = new Date(dateInput.value.replace(/-/g, '/'))
  if (isNaN(d.getTime())) {
    ElMessage.error('无效的日期')
    return
  }
  const ms = d.getTime()
  result.value = {
    '毫秒时间戳': ms.toString(),
    '秒级时间戳': Math.floor(ms / 1000).toString(),
    'ISO 格式': d.toISOString()
  }
}

const relativeTime = (d) => {
  const diff = Date.now() - d.getTime()
  const abs = Math.abs(diff)
  const sec = Math.floor(abs / 1000)
  if (sec < 60) return diff >= 0 ? `${sec} 秒前` : `${sec} 秒后`
  const min = Math.floor(sec / 60)
  if (min < 60) return diff >= 0 ? `${min} 分钟前` : `${min} 分钟后`
  const hour = Math.floor(min / 60)
  if (hour < 24) return diff >= 0 ? `${hour} 小时前` : `${hour} 小时后`
  const day = Math.floor(hour / 24)
  if (day < 30) return diff >= 0 ? `${day} 天前` : `${day} 天后`
  const month = Math.floor(day / 30)
  if (month < 12) return diff >= 0 ? `${month} 个月前` : `${month} 个月后`
  const year = Math.floor(month / 12)
  return diff >= 0 ? `${year} 年前` : `${year} 年后`
}

const copy = (text) => {
  navigator.clipboard.writeText(text)
  ElMessage.success('已复制')
}

onMounted(() => {
  refresh()
  timer = setInterval(refresh, 1000)
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
})
</script>

<style scoped>
.tool-container {
  max-width: 800px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.tool-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.current-time {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #f5f7fa;
  padding: 12px 16px;
  border-radius: 6px;
  font-family: 'Courier New', monospace;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-label {
  font-size: 14px;
  font-weight: 500;
  color: #606266;
}

.unit-switch {
  display: flex;
  justify-content: flex-end;
}

.action-buttons {
  display: flex;
  gap: 8px;
}

.result-section {
  margin-top: 16px;
}

.result-content {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.result-row {
  display: flex;
  gap: 12px;
  align-items: center;
  font-size: 14px;
}

.result-label {
  min-width: 100px;
  color: #909399;
  font-weight: 500;
}

.result-value {
  flex: 1;
  font-family: 'Courier New', monospace;
  color: #303133;
  word-break: break-all;
}

:deep(.el-tabs__item) {
  font-size: 14px;
}
</style>
