<template>
  <CommonPage show-footer title="文本批量处理">
    <div class="tool-container">
      <!-- 功能说明 -->
      <div class="info-card">
        <p>✏️ 支持 20+ 文本操作，包括去重、排序、大小写转换、去空行、编码转换(Base64/URL)、查找替换等</p>
      </div>

      <!-- 输入区域 -->
      <div class="card">
        <div class="form-group">
          <label class="form-label">输入文本</label>
          <textarea 
            v-model="inputText" 
            class="text-input" 
            placeholder="粘贴或输入要处理的文本..."
            rows="8"
          ></textarea>
        </div>
        <div class="input-stats">
          <span>字符数: {{ inputText.length }}</span>
          <span>行数: {{ lineCount }}</span>
          <span>单词数: {{ wordCount }}</span>
        </div>
      </div>

      <!-- 操作按钮网格 -->
      <div class="operations-section">
        <h3 class="section-title">🛠️ 文本操作</h3>
        
        <div class="operations-grid">
          <!-- 基础转换 -->
          <div class="operation-group">
            <h4 class="group-title">📝 基础转换</h4>
            <div class="button-grid">
              <button class="op-btn" @click="toUpperCase">转大写</button>
              <button class="op-btn" @click="toLowerCase">转小写</button>
              <button class="op-btn" @click="toTitleCase">首字母大写</button>
              <button class="op-btn" @click="reverseText">反转文本</button>
            </div>
          </div>

          <!-- 行操作 -->
          <div class="operation-group">
            <h4 class="group-title">📋 行操作</h4>
            <div class="button-grid">
              <button class="op-btn" @click="removeEmptyLines">去除空行</button>
              <button class="op-btn" @click="removeDuplicates">去除重复行</button>
              <button class="op-btn" @click="sortLines">行排序 (A-Z)</button>
              <button class="op-btn" @click="sortLinesDesc">行排序 (Z-A)</button>
              <button class="op-btn" @click="trimLines">去除行首尾空格</button>
              <button class="op-btn" @click="addLineNumbers">添加行号</button>
            </div>
          </div>

          <!-- 编码转换 -->
          <div class="operation-group">
            <h4 class="group-title">🔐 编码转换</h4>
            <div class="button-grid">
              <button class="op-btn" @click="toBase64">Base64 编码</button>
              <button class="op-btn" @click="fromBase64">Base64 解码</button>
              <button class="op-btn" @click="urlEncode">URL 编码</button>
              <button class="op-btn" @click="urlDecode">URL 解码</button>
              <button class="op-btn" @click="htmlEncode">HTML 实体编码</button>
              <button class="op-btn" @click="htmlDecode">HTML 实体解码</button>
            </div>
          </div>

          <!-- 清理操作 -->
          <div class="operation-group">
            <h4 class="group-title">🧹 清理操作</h4>
            <div class="button-grid">
              <button class="op-btn" @click="removeSpaces">删除所有空格</button>
              <button class="op-btn" @click="normalizeSpaces">规范化空格</button>
              <button class="op-btn" @click="removeSpecialChars">删除特殊字符</button>
              <button class="op-btn" @click="removeNumbers">删除数字</button>
              <button class="op-btn" @click="keepOnlyNumbers">只保留数字</button>
              <button class="op-btn" @click="keepOnlyLetters">只保留字母</button>
            </div>
          </div>

          <!-- 格式转换 -->
          <div class="operation-group">
            <h4 class="group-title">🔄 格式转换</h4>
            <div class="button-grid">
              <button class="op-btn" @click="toCamelCase">驼峰命名</button>
              <button class="op-btn" @click="toSnakeCase">下划线命名</button>
              <button class="op-btn" @click="toKebabCase">中划线命名</button>
              <button class="op-btn" @click="toJsonArray">转为 JSON 数组</button>
              <button class="op-btn" @click="toCsvRow">转为 CSV 行</button>
            </div>
          </div>

          <!-- 统计信息 -->
          <div class="operation-group">
            <h4 class="group-title">📊 统计信息</h4>
            <div class="button-grid">
              <button class="op-btn" @click="countWords">词频统计</button>
              <button class="op-btn" @click="countChars">字符统计</button>
              <button class="op-btn" @click="showAscii">ASCII 值</button>
            </div>
          </div>
        </div>
      </div>

      <!-- 查找替换 -->
      <div class="card">
        <h3 class="section-title">🔍 查找和替换</h3>
        <div class="search-replace-form">
          <div class="form-row">
            <div class="form-field">
              <label class="field-label">查找内容</label>
              <input 
                v-model="searchText" 
                link 
                class="form-input" 
                placeholder="输入要查找的文本"
              >
            </div>
            <div class="form-field">
              <label class="field-label">替换为</label>
              <input 
                v-model="replaceText" 
                link 
                class="form-input" 
                placeholder="输入替换文本"
              >
            </div>
          </div>
          <div class="form-options">
            <label class="checkbox-label">
              <input type="checkbox" v-model="caseSensitive">
              区分大小写
            </label>
            <label class="checkbox-label">
              <input type="checkbox" v-model="useRegex">
              使用正则表达式
            </label>
          </div>
          <div class="form-actions">
            <button class="btn btn-primary" @click="replaceAll">全部替换</button>
            <button class="btn btn-secondary" @click="countMatches">统计匹配数</button>
          </div>
        </div>
      </div>

      <!-- 输出区域 -->
      <div class="card">
        <div class="output-header">
          <h3 class="section-title">📄 处理结果</h3>
          <div class="output-actions">
            <button class="btn btn-small" @click="copyResult" :disabled="!outputText">
              📋 复制结果
            </button>
            <button class="btn btn-small btn-secondary" @click="clearAll">
              🗑️ 清空
            </button>
          </div>
        </div>
        <textarea 
          v-model="outputText" 
          class="text-input output-text" 
          placeholder="处理结果将显示在这里..."
          rows="10"
          readonly
        ></textarea>
        <div v-if="outputText" class="output-stats">
          <span>字符数: {{ outputText.length }}</span>
          <span>行数: {{ outputLineCount }}</span>
        </div>
      </div>
    </div>
  </CommonPage>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useMessage } from 'naive-ui'
import CommonPage from '@/components/page/CommonPage.vue'

const $message = useMessage()
const inputText = ref('')
const outputText = ref('')
const searchText = ref('')
const replaceText = ref('')
const caseSensitive = ref(false)
const useRegex = ref(false)

// 统计信息
const lineCount = computed(() => {
  return inputText.value ? inputText.value.split('\n').length : 0
})

const wordCount = computed(() => {
  return inputText.value ? inputText.value.trim().split(/\s+/).filter(w => w).length : 0
})

const outputLineCount = computed(() => {
  return outputText.value ? outputText.value.split('\n').length : 0
})

// 更新输出
const updateOutput = (text, message = '处理完成') => {
  outputText.value = text
  $message.success(message)
}

// ===== 基础转换 =====
const toUpperCase = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  updateOutput(inputText.value.toUpperCase(), '已转换为大写')
}

const toLowerCase = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  updateOutput(inputText.value.toLowerCase(), '已转换为小写')
}

const toTitleCase = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  const result = inputText.value.replace(/\w\S*/g, txt => 
    txt.charAt(0).toUpperCase() + txt.substr(1).toLowerCase()
  )
  updateOutput(result, '已转换为首字母大写')
}

const reverseText = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  updateOutput(inputText.value.split('').reverse().join(''), '已反转文本')
}

// ===== 行操作 =====
const removeEmptyLines = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  const result = inputText.value.split('\n').filter(line => line.trim()).join('\n')
  updateOutput(result, '已去除空行')
}

const removeDuplicates = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  const lines = inputText.value.split('\n')
  const unique = [...new Set(lines)]
  updateOutput(unique.join('\n'), `已去重：${lines.length} → ${unique.length} 行`)
}

const sortLines = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  const result = inputText.value.split('\n').sort().join('\n')
  updateOutput(result, '已按 A-Z 排序')
}

const sortLinesDesc = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  const result = inputText.value.split('\n').sort().reverse().join('\n')
  updateOutput(result, '已按 Z-A 排序')
}

const trimLines = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  const result = inputText.value.split('\n').map(line => line.trim()).join('\n')
  updateOutput(result, '已去除行首尾空格')
}

const addLineNumbers = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  const result = inputText.value.split('\n')
    .map((line, i) => `${i + 1}. ${line}`)
    .join('\n')
  updateOutput(result, '已添加行号')
}

// ===== 编码转换 =====
const toBase64 = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  try {
    const result = btoa(unescape(encodeURIComponent(inputText.value)))
    updateOutput(result, '已完成 Base64 编码')
  } catch (e) {
    $message.error('Base64 编码失败')
  }
}

const fromBase64 = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  try {
    const result = decodeURIComponent(escape(atob(inputText.value)))
    updateOutput(result, '已完成 Base64 解码')
  } catch (e) {
    $message.error('Base64 解码失败：无效的 Base64 字符串')
  }
}

const urlEncode = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  updateOutput(encodeURIComponent(inputText.value), '已完成 URL 编码')
}

const urlDecode = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  try {
    updateOutput(decodeURIComponent(inputText.value), '已完成 URL 解码')
  } catch (e) {
    $message.error('URL 解码失败')
  }
}

const htmlEncode = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  const div = document.createElement('div')
  div.textContent = inputText.value
  updateOutput(div.innerHTML, '已完成 HTML 实体编码')
}

const htmlDecode = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  const div = document.createElement('div')
  div.innerHTML = inputText.value
  updateOutput(div.textContent || '', '已完成 HTML 实体解码')
}

// ===== 清理操作 =====
const removeSpaces = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  updateOutput(inputText.value.replace(/\s/g, ''), '已删除所有空格')
}

const normalizeSpaces = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  updateOutput(inputText.value.replace(/\s+/g, ' ').trim(), '已规范化空格')
}

const removeSpecialChars = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  updateOutput(inputText.value.replace(/[^\w\s\u4e00-\u9fa5]/g, ''), '已删除特殊字符')
}

const removeNumbers = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  updateOutput(inputText.value.replace(/\d/g, ''), '已删除数字')
}

const keepOnlyNumbers = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  updateOutput(inputText.value.replace(/\D/g, ''), '已只保留数字')
}

const keepOnlyLetters = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  updateOutput(inputText.value.replace(/[^a-zA-Z\u4e00-\u9fa5]/g, ''), '已只保留字母')
}

// ===== 格式转换 =====
const toCamelCase = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  const result = inputText.value.toLowerCase()
    .replace(/[-_\s]+(.)?/g, (_, c) => c ? c.toUpperCase() : '')
  updateOutput(result, '已转换为驼峰命名')
}

const toSnakeCase = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  const result = inputText.value
    .replace(/([a-z])([A-Z])/g, '$1_$2')
    .replace(/[-\s]+/g, '_')
    .toLowerCase()
  updateOutput(result, '已转换为下划线命名')
}

const toKebabCase = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  const result = inputText.value
    .replace(/([a-z])([A-Z])/g, '$1-$2')
    .replace(/[_\s]+/g, '-')
    .toLowerCase()
  updateOutput(result, '已转换为中划线命名')
}

const toJsonArray = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  const arr = inputText.value.split('\n').filter(line => line.trim())
  updateOutput(JSON.stringify(arr, null, 2), '已转换为 JSON 数组')
}

const toCsvRow = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  const arr = inputText.value.split('\n').filter(line => line.trim())
  updateOutput(arr.map(item => `"${item.replace(/"/g, '""')}"`).join(','), '已转换为 CSV 行')
}

// ===== 统计信息 =====
const countWords = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  const words = inputText.value.toLowerCase().match(/\b\w+\b/g) || []
  const freq = {}
  words.forEach(word => {
    freq[word] = (freq[word] || 0) + 1
  })
  const sorted = Object.entries(freq).sort((a, b) => b[1] - a[1])
  const result = sorted.map(([word, count]) => `${word}: ${count}`).join('\n')
  updateOutput(result || '无有效单词', `共 ${words.length} 个单词，${Object.keys(freq).length} 个唯一单词`)
}

const countChars = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  const chars = {}
  for (const char of inputText.value) {
    if (char !== '\n' && char !== '\r') {
      chars[char] = (chars[char] || 0) + 1
    }
  }
  const sorted = Object.entries(chars).sort((a, b) => b[1] - a[1])
  const result = sorted.map(([char, count]) => `"${char}": ${count}`).join('\n')
  updateOutput(result, `共 ${Object.keys(chars).length} 种字符`)
}

const showAscii = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  const result = inputText.value.split('').map(char => {
    return `${char}: ${char.charCodeAt(0)}`
  }).join('\n')
  updateOutput(result, '已显示 ASCII 值')
}

// ===== 查找替换 =====
const replaceAll = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  if (!searchText.value) return $message.warning('请输入查找内容')

  let result
  if (useRegex.value) {
    try {
      const flags = caseSensitive.value ? 'g' : 'gi'
      const regex = new RegExp(searchText.value, flags)
      result = inputText.value.replace(regex, replaceText.value)
    } catch (e) {
      return $message.error('正则表达式语法错误')
    }
  } else {
    const search = caseSensitive.value ? searchText.value : searchText.value.toLowerCase()
    const text = caseSensitive.value ? inputText.value : inputText.value.toLowerCase()
    const indices = []
    let idx = text.indexOf(search)
    while (idx !== -1) {
      indices.push(idx)
      idx = text.indexOf(search, idx + search.length)
    }
    
    if (indices.length === 0) {
      return $message.warning('未找到匹配项')
    }

    result = inputText.value
    let offset = 0
    indices.forEach(start => {
      const actualStart = start + offset
      result = result.substring(0, actualStart) + 
               replaceText.value + 
               result.substring(actualStart + searchText.value.length)
      offset += replaceText.value.length - searchText.value.length
    })
  }

  outputText.value = result
  $message.success('替换完成')
}

const countMatches = () => {
  if (!inputText.value) return $message.warning('请输入文本')
  if (!searchText.value) return $message.warning('请输入查找内容')

  let count = 0
  if (useRegex.value) {
    try {
      const flags = caseSensitive.value ? 'g' : 'gi'
      const regex = new RegExp(searchText.value, flags)
      const matches = inputText.value.match(regex)
      count = matches ? matches.length : 0
    } catch (e) {
      return $message.error('正则表达式语法错误')
    }
  } else {
    const search = caseSensitive.value ? searchText.value : searchText.value.toLowerCase()
    const text = caseSensitive.value ? inputText.value : inputText.value.toLowerCase()
    let idx = text.indexOf(search)
    while (idx !== -1) {
      count++
      idx = text.indexOf(search, idx + search.length)
    }
  }

  $message.info(`找到 ${count} 个匹配项`)
}

// ===== 其他操作 =====
const copyResult = () => {
  if (!outputText.value) return
  navigator.clipboard.writeText(outputText.value)
  $message.success('已复制到剪贴板')
}

const clearAll = () => {
  inputText.value = ''
  outputText.value = ''
  searchText.value = ''
  replaceText.value = ''
  $message.success('已清空所有内容')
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

.card {
  background: white;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 24px;
  margin-bottom: 24px;
}

.form-group {
  margin-bottom: 12px;
}

.form-label {
  display: block;
  margin-bottom: 8px;
  font-size: 14px;
  color: #606266;
  font-weight: 500;
}

.text-input {
  width: 100%;
  padding: 12px 16px;
  border: 1px solid #dcdfe6;
  border-radius: 6px;
  font-size: 14px;
  line-height: 1.6;
  resize: vertical;
  font-family: 'Courier New', monospace;
  color: #303133;
}

.text-input:focus {
  outline: none;
  border-color: #7c3aed;
  box-shadow: 0 0 0 2px rgba(124, 58, 237, 0.1);
}

.output-text {
  background: #f5f7fa;
}

.input-stats,
.output-stats {
  display: flex;
  gap: 20px;
  font-size: 13px;
  color: #909399;
  margin-top: 8px;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 20px;
}

.operations-section {
  margin-bottom: 24px;
}

.operations-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
}

.operation-group {
  background: white;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 16px;
}

.group-title {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 2px solid #f0f0f0;
}

.button-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}

.op-btn {
  padding: 10px 12px;
  background: #f5f7fa;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  cursor: pointer;
  font-size: 13px;
  color: #606266;
  transition: all 0.2s ease;
  text-align: center;
}

.op-btn:hover {
  background: #7c3aed;
  border-color: #7c3aed;
  color: white;
  transform: translateY(-2px);
  box-shadow: 0 2px 8px rgba(124, 58, 237, 0.2);
}

.search-replace-form {
  margin-top: 16px;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 16px;
}

@media (max-width: 768px) {
  .form-row {
    grid-template-columns: 1fr;
  }
}

.form-field {
  display: flex;
  flex-direction: column;
}

.field-label {
  font-size: 13px;
  color: #606266;
  margin-bottom: 6px;
}

.form-input {
  padding: 10px 14px;
  border: 1px solid #dcdfe6;
  border-radius: 6px;
  font-size: 14px;
  color: #303133;
}

.form-input:focus {
  outline: none;
  border-color: #7c3aed;
}

.form-options {
  display: flex;
  gap: 20px;
  margin-bottom: 16px;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  color: #606266;
  cursor: pointer;
}

.form-actions {
  display: flex;
  gap: 12px;
}

.btn {
  padding: 10px 20px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.2s ease;
  display: inline-flex;
  align-items: center;
  gap: 6px;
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

.output-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.output-header .section-title {
  margin-bottom: 0;
}

.output-actions {
  display: flex;
  gap: 8px;
}
</style>

