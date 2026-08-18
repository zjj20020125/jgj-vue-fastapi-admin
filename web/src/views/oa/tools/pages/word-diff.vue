<template>
  <CommonPage show-footer title="文档差异对比">
    <div class="tool-container">
      <!-- 功能说明 -->
      <div class="info-card">
        <p>🔍 使用 LCS（最长公共子序列）算法进行逐行差异对比，绿色高亮新增内容，红色高亮删除内容</p>
      </div>

      <!-- 输入区域 -->
      <div class="input-section">
        <div class="input-panel">
          <div class="panel-header">
            <h3>原文档</h3>
            <button class="btn btn-small" @click="clearText1">清空</button>
          </div>
          <textarea 
            v-model="text1" 
            class="text-input" 
            placeholder="粘贴原文档内容..."
            rows="12"
          ></textarea>
        </div>

        <div class="input-panel">
          <div class="panel-header">
            <h3>新文档</h3>
            <button class="btn btn-small" @click="clearText2">清空</button>
          </div>
          <textarea 
            v-model="text2" 
            class="text-input" 
            placeholder="粘贴新文档内容..."
            rows="12"
          ></textarea>
        </div>
      </div>

      <!-- 操作按钮 -->
      <div class="action-bar">
        <button class="btn btn-primary" @click="compareDocuments" :disabled="loading || !text1 || !text2">
          <span v-if="loading" class="spinner"></span>
          🔍 开始对比
        </button>
        <button class="btn btn-secondary" @click="loadSample">📝 加载示例</button>
      </div>

      <!-- 对比结果 -->
      <div v-if="diffResult" class="result-section">
        <div class="result-header">
          <h3>对比结果</h3>
          <div class="legend">
            <span class="legend-item">
              <span class="legend-color add"></span>
              新增
            </span>
            <span class="legend-item">
              <span class="legend-color remove"></span>
              删除
            </span>
            <span class="legend-item">
              <span class="legend-color same"></span>
              相同
            </span>
          </div>
        </div>

        <div class="comparison-result">
          <div 
            v-for="(line, index) in diffResult" 
            :key="index"
            class="diff-line"
            :class="line.type"
          >
            <span class="line-number">{{ line.lineNum }}</span>
            <span class="line-marker">{{ line.marker }}</span>
            <span class="line-content" v-html="line.content"></span>
          </div>
        </div>

        <!-- 统计信息 -->
        <div class="stats-card">
          <div class="stat-item">
            <div class="stat-value add">{{ stats.added }}</div>
            <div class="stat-label">新增行数</div>
          </div>
          <div class="stat-item">
            <div class="stat-value remove">{{ stats.removed }}</div>
            <div class="stat-label">删除行数</div>
          </div>
          <div class="stat-item">
            <div class="stat-value same">{{ stats.unchanged }}</div>
            <div class="stat-label">相同行数</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ stats.similarity }}%</div>
            <div class="stat-label">相似度</div>
          </div>
        </div>
      </div>
    </div>
  </CommonPage>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useMessage } from 'naive-ui'
import CommonPage from '@/components/page/CommonPage.vue'

const $message = useMessage()
const text1 = ref('')
const text2 = ref('')
const loading = ref(false)
const diffResult = ref(null)
const stats = reactive({
  added: 0,
  removed: 0,
  unchanged: 0,
  similarity: 0
})

// LCS 算法实现
const lcs = (arr1, arr2) => {
  const m = arr1.length
  const n = arr2.length
  const dp = Array(m + 1).fill(null).map(() => Array(n + 1).fill(0))

  // 构建 DP 表
  for (let i = 1; i <= m; i++) {
    for (let j = 1; j <= n; j++) {
      if (arr1[i - 1] === arr2[j - 1]) {
        dp[i][j] = dp[i - 1][j - 1] + 1
      } else {
        dp[i][j] = Math.max(dp[i - 1][j], dp[i][j - 1])
      }
    }
  }

  // 回溯获取 LCS
  const result = []
  let i = m, j = n
  while (i > 0 && j > 0) {
    if (arr1[i - 1] === arr2[j - 1]) {
      result.unshift({ type: 'same', value: arr1[i - 1] })
      i--
      j--
    } else if (dp[i - 1][j] > dp[i][j - 1]) {
      i--
    } else {
      j--
    }
  }

  return { dp, lcs: result }
}

// 生成差异结果
const generateDiff = (arr1, arr2) => {
  const { dp } = lcs(arr1, arr2)
  const result = []
  let i = arr1.length, j = arr2.length

  // 从后往前回溯生成完整差异
  const diffSteps = []
  while (i > 0 || j > 0) {
    if (i > 0 && j > 0 && arr1[i - 1] === arr2[j - 1]) {
      diffSteps.unshift({ type: 'same', value: arr1[i - 1] })
      i--
      j--
    } else if (j > 0 && (i === 0 || dp[i][j - 1] >= dp[i - 1][j])) {
      diffSteps.unshift({ type: 'add', value: arr2[j - 1] })
      j--
    } else if (i > 0 && (j === 0 || dp[i][j - 1] < dp[i - 1][j])) {
      diffSteps.unshift({ type: 'remove', value: arr1[i - 1] })
      i--
    }
  }

  return diffSteps
}

// 对比文档
const compareDocuments = async () => {
  if (!text1.value.trim() || !text2.value.trim()) {
    $message.warning('请输入两个文档的内容')
    return
  }

  loading.value = true
  diffResult.value = null

  const lines1 = text1.value.split('\n')
  const lines2 = text2.value.split('\n')

  const diff = generateDiff(lines1, lines2)

  // 格式化结果
  let lineNum = 0
  diffResult.value = diff.map(item => {
    lineNum++
    let marker = ' '
    let content = escapeHtml(item.value)

    if (item.type === 'add') {
      marker = '+'
      content = `<span class="diff-add">${content}</span>`
      stats.added++
    } else if (item.type === 'remove') {
      marker = '-'
      content = `<span class="diff-remove">${content}</span>`
      stats.removed++
    } else {
      stats.unchanged++
    }

    return {
      type: item.type,
      lineNum: lineNum,
      marker: marker,
      content: content
    }
  })

  // 计算相似度
  const totalLines = stats.added + stats.removed + stats.unchanged
  stats.similarity = totalLines > 0 
    ? Math.round((stats.unchanged / totalLines) * 100) 
    : 100

  loading.value = false
  $message.success('对比完成')
}

// HTML 转义
const escapeHtml = (text) => {
  const div = document.createElement('div')
  div.textContent = text
  return div.innerHTML
}

// 清空文本
const clearText1 = () => {
  text1.value = ''
  diffResult.value = null
}

const clearText2 = () => {
  text2.value = ''
  diffResult.value = null
}

// 加载示例
const loadSample = () => {
  text1.value = `function hello(name) {
  console.log("Hello, " + name);
  return true;
}

const x = 10;
const y = 20;
console.log(x + y);`

  text2.value = `function hello(name, greeting) {
  console.log(greeting + ", " + name);
  return true;
}

const x = 15;
const y = 25;
const z = 30;
console.log(x + y + z);`

  $message.success('已加载示例文本')
}
</script>

<style scoped>
.tool-container {
  max-width: 1200px;
  margin: 0 auto;
}

.info-card {
  background: #f0f9ff;
  border-left: 4px solid #7c3aed;
  padding: 16px;
  border-radius: 8px;
  margin-bottom: 24px;
  color: #303133;
}

.input-section {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  margin-bottom: 24px;
}

@media (max-width: 768px) {
  .input-section {
    grid-template-columns: 1fr;
  }
}

.input-panel {
  background: white;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  overflow: hidden;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: #f5f7fa;
  border-bottom: 1px solid #e4e7ed;
}

.panel-header h3 {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.text-input {
  width: 100%;
  padding: 16px;
  border: none;
  font-family: 'Courier New', monospace;
  font-size: 14px;
  line-height: 1.6;
  resize: vertical;
  color: #303133;
}

.text-input:focus {
  outline: none;
}

.action-bar {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
}

.btn {
  padding: 12px 24px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.2s ease;
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-primary {
  background: #7c3aed;
  color: white;
}

.btn-primary:hover:not(:disabled) {
  background: #6d28d9;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(124, 58, 237, 0.3);
}

.btn-secondary {
  background: white;
  color: #606266;
  border: 1px solid #dcdfe6;
}

.btn-secondary:hover {
  background: #f5f7fa;
  border-color: #7c3aed;
  color: #7c3aed;
}

.btn-small {
  padding: 6px 12px;
  font-size: 12px;
}

.result-section {
  background: white;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 24px;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 2px solid #f0f0f0;
}

.result-header h3 {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.legend {
  display: flex;
  gap: 16px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #606266;
}

.legend-color {
  width: 16px;
  height: 16px;
  border-radius: 3px;
}

.legend-color.add {
  background: rgba(16, 185, 129, 0.2);
  border: 1px solid #10b981;
}

.legend-color.remove {
  background: rgba(239, 68, 68, 0.2);
  border: 1px solid #ef4444;
}

.legend-color.same {
  background: #f5f7fa;
  border: 1px solid #dcdfe6;
}

.comparison-result {
  background: #fafafa;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  padding: 16px;
  max-height: 500px;
  overflow-y: auto;
  font-family: 'Courier New', monospace;
  font-size: 14px;
  line-height: 1.8;
}

.diff-line {
  display: flex;
  padding: 4px 8px;
  border-radius: 3px;
  margin-bottom: 2px;
}

.diff-line.add {
  background: rgba(16, 185, 129, 0.1);
}

.diff-line.remove {
  background: rgba(239, 68, 68, 0.1);
}

.line-number {
  min-width: 40px;
  color: #909399;
  text-align: right;
  padding-right: 12px;
  user-select: none;
}

.line-marker {
  min-width: 20px;
  font-weight: bold;
  user-select: none;
}

.diff-line.add .line-marker {
  color: #10b981;
}

.diff-line.remove .line-marker {
  color: #ef4444;
}

.line-content {
  flex: 1;
  white-space: pre-wrap;
  word-break: break-word;
}

.diff-add {
  background: rgba(16, 185, 129, 0.3);
  color: #065f46;
  padding: 2px 4px;
  border-radius: 3px;
  font-weight: 500;
}

.diff-remove {
  background: rgba(239, 68, 68, 0.3);
  color: #991b1b;
  text-decoration: line-through;
  padding: 2px 4px;
  border-radius: 3px;
  font-weight: 500;
}

.stats-card {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-top: 24px;
  padding-top: 24px;
  border-top: 2px solid #f0f0f0;
}

@media (max-width: 768px) {
  .stats-card {
    grid-template-columns: repeat(2, 1fr);
  }
}

.stat-item {
  text-align: center;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 8px;
}

.stat-value.add {
  color: #10b981;
}

.stat-value.remove {
  color: #ef4444;
}

.stat-value.same {
  color: #606266;
}

.stat-label {
  font-size: 13px;
  color: #909399;
}

.spinner {
  display: inline-block;
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
