<template>
  <CommonPage show-footer title="CSV/Excel 处理">
    <div class="tool-container">
      <!-- 功能说明 -->
      <div class="info-card">
        <p>📊 粘贴 CSV 文本或上传文件，解析后展示为 HTML 表格预览，支持导出为 JSON/HTML/Markdown 格式</p>
      </div>

      <!-- 输入方式选择 -->
      <div class="card">
        <div class="input-tabs">
          <button 
            class="tab-btn" 
            :class="{ active: inputMode === 'paste' }"
            @click="inputMode = 'paste'"
          >
            📋 粘贴文本
          </button>
          <button 
            class="tab-btn" 
            :class="{ active: inputMode === 'upload' }"
            @click="inputMode = 'upload'"
          >
            📁 上传文件
          </button>
        </div>

        <!-- 粘贴文本模式 -->
        <div v-if="inputMode === 'paste'" class="input-section">
          <div class="form-group">
            <label class="form-label">粘贴 CSV 数据</label>
            <textarea 
              v-model="csvText" 
              class="text-input" 
              placeholder="姓名,年龄,城市&#10;张三,25,北京&#10;李四,30,上海&#10;王五,28,广州"
              rows="10"
            ></textarea>
          </div>
          <div class="options-row">
            <label class="checkbox-label">
              <input type="checkbox" v-model="hasHeader" checked>
              第一行是表头
            </label>
            <label class="checkbox-label">
              <input type="checkbox" v-model="useComma" checked>
              使用逗号分隔
            </label>
          </div>
        </div>

        <!-- 上传文件模式 -->
        <div v-else class="upload-section">
          <div 
            class="drop-zone" 
            :class="{ 'dragover': isDragOver }"
            @drop="handleDrop"
            @dragover="handleDragOver"
            @dragleave="handleDragLeave"
            @click="triggerFileInput"
          >
            <div class="drop-icon">📊</div>
            <p>拖拽 CSV 文件到此处，或点击选择文件</p>
            <input 
              ref="fileInput" 
              type="file" 
              accept=".csv,.txt" 
              style="display:none" 
              @change="handleFileSelect"
            >
          </div>
          <div v-if="uploadedFile" class="file-info">
            <span class="file-name">📄 {{ uploadedFile.name }}</span>
            <span class="file-size">{{ formatFileSize(uploadedFile.size) }}</span>
          </div>
        </div>

        <button class="btn btn-primary" @click="parseData" :disabled="loading || !canParse">
          <span v-if="loading" class="spinner"></span>
          🔍 解析数据
        </button>
      </div>

      <!-- 数据预览 -->
      <div v-if="parsedData.length > 0" class="preview-section">
        <div class="section-header">
          <h3 class="section-title">📊 数据预览 ({{ parsedData.length }} 行)</h3>
          <div class="export-buttons">
            <button class="btn btn-small" @click="exportAs('json')">📥 导出 JSON</button>
            <button class="btn btn-small" @click="exportAs('html')">📥 导出 HTML</button>
            <button class="btn btn-small" @click="exportAs('markdown')">📥 导出 Markdown</button>
            <button class="btn btn-small btn-secondary" @click="copyTable">📋 复制表格</button>
          </div>
        </div>

        <div class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th v-for="(header, index) in headers" :key="index">
                  {{ header }}
                </th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(row, rowIndex) in parsedData" :key="rowIndex">
                <td v-for="(cell, cellIndex) in row" :key="cellIndex">
                  {{ cell }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- 数据统计 -->
        <div class="stats-bar">
          <span>行数: {{ parsedData.length }}</span>
          <span>列数: {{ headers.length }}</span>
          <span>单元格总数: {{ parsedData.length * headers.length }}</span>
        </div>
      </div>

      <!-- 导出结果 -->
      <div v-if="exportResult" class="export-result">
        <div class="result-header">
          <h3 class="section-title">📄 导出结果</h3>
          <button class="btn btn-small" @click="copyExportResult">📋 复制</button>
        </div>
        <pre class="result-content">{{ exportResult }}</pre>
      </div>
    </div>
  </CommonPage>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useMessage } from 'naive-ui'
import CommonPage from '@/components/page/CommonPage.vue'

const $message = useMessage()
const inputMode = ref('paste')
const csvText = ref('')
const hasHeader = ref(true)
const useComma = ref(true)
const uploadedFile = ref(null)
const fileInput = ref(null)
const isDragOver = ref(false)
const loading = ref(false)
const parsedData = ref([])
const headers = ref([])
const exportResult = ref('')

// 是否可以解析
const canParse = computed(() => {
  if (inputMode.value === 'paste') {
    return csvText.value.trim().length > 0
  }
  return uploadedFile.value !== null
})

// 触发文件选择
const triggerFileInput = () => {
  fileInput.value?.click()
}

// 处理文件选择
const handleFileSelect = (event) => {
  const file = event.target.files[0]
  if (file) {
    uploadedFile.value = file
    readFile(file)
  }
}

// 处理拖拽
const handleDragOver = (event) => {
  event.preventDefault()
  isDragOver.value = true
}

const handleDragLeave = () => {
  isDragOver.value = false
}

const handleDrop = (event) => {
  event.preventDefault()
  isDragOver.value = false
  const file = event.dataTransfer.files[0]
  if (file && (file.name.endsWith('.csv') || file.name.endsWith('.txt'))) {
    uploadedFile.value = file
    readFile(file)
  } else {
    $message.warning('请上传 CSV 或 TXT 文件')
  }
}

// 读取文件
const readFile = (file) => {
  const reader = new FileReader()
  reader.onload = (e) => {
    csvText.value = e.target.result
    $message.success('文件读取成功')
  }
  reader.onerror = () => {
    $message.error('文件读取失败')
  }
  reader.readAsText(file)
}

// 解析数据
const parseData = async () => {
  if (!canParse.value) return

  loading.value = true
  parsedData.value = []
  headers.value = []
  exportResult.value = ''

  try {
    const lines = csvText.value.trim().split('\n')
    if (lines.length === 0) {
      $message.warning('没有可解析的数据')
      loading.value = false
      return
    }

    const separator = useComma.value ? ',' : '\t'
    
    // 解析表头
    if (hasHeader.value && lines.length > 0) {
      headers.value = lines[0].split(separator).map(h => h.trim())
    } else {
      // 自动生成表头
      const firstLine = lines[0].split(separator)
      headers.value = firstLine.map((_, i) => `列${i + 1}`)
    }

    // 解析数据行
    const startIndex = hasHeader.value ? 1 : 0
    parsedData.value = lines.slice(startIndex).map(line => {
      return line.split(separator).map(cell => cell.trim())
    })

    loading.value = false
    $message.success(`解析成功：${parsedData.value.length} 行数据`)
  } catch (error) {
    loading.value = false
    $message.error('解析失败：' + error.message)
  }
}

// 导出为不同格式
const exportAs = (format) => {
  if (parsedData.value.length === 0) return

  switch (format) {
    case 'json':
      exportAsJSON()
      break
    case 'html':
      exportAsHTML()
      break
    case 'markdown':
      exportAsMarkdown()
      break
  }
}

// 导出为 JSON
const exportAsJSON = () => {
  const jsonData = parsedData.value.map(row => {
    const obj = {}
    headers.value.forEach((header, index) => {
      obj[header] = row[index] || ''
    })
    return obj
  })
  exportResult.value = JSON.stringify(jsonData, null, 2)
  $message.success('已转换为 JSON 格式')
}

// 导出为 HTML
const exportAsHTML = () => {
  let html = '<table border="1">\n  <thead>\n    <tr>\n'
  headers.value.forEach(header => {
    html += `      <th>${header}</th>\n`
  })
  html += '    </tr>\n  </thead>\n  <tbody>\n'
  
  parsedData.value.forEach(row => {
    html += '    <tr>\n'
    row.forEach(cell => {
      html += `      <td>${cell}</td>\n`
    })
    html += '    </tr>\n'
  })
  
  html += '  </tbody>\n</table>'
  exportResult.value = html
  $message.success('已转换为 HTML 格式')
}

// 导出为 Markdown
const exportAsMarkdown = () => {
  let markdown = '| ' + headers.value.join(' | ') + ' |\n'
  markdown += '| ' + headers.value.map(() => '---').join(' | ') + ' |\n'
  
  parsedData.value.forEach(row => {
    markdown += '| ' + row.join(' | ') + ' |\n'
  })
  
  exportResult.value = markdown
  $message.success('已转换为 Markdown 格式')
}

// 复制表格
const copyTable = () => {
  if (parsedData.value.length === 0) return
  
  let text = headers.value.join('\t') + '\n'
  parsedData.value.forEach(row => {
    text += row.join('\t') + '\n'
  })
  
  navigator.clipboard.writeText(text)
  $message.success('已复制表格数据')
}

// 复制导出结果
const copyExportResult = () => {
  if (!exportResult.value) return
  navigator.clipboard.writeText(exportResult.value)
  $message.success('已复制到剪贴板')
}

// 格式化文件大小
const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i]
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

.input-tabs {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.tab-btn {
  padding: 10px 20px;
  background: #f5f7fa;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s ease;
  color: #606266;
}

.tab-btn:hover {
  border-color: #7c3aed;
  color: #7c3aed;
}

.tab-btn.active {
  background: #7c3aed;
  border-color: #7c3aed;
  color: white;
}

.form-group {
  margin-bottom: 16px;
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
}

.options-row {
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

.drop-zone {
  border: 2px dashed #dcdfe6;
  border-radius: 8px;
  padding: 40px 24px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  background: #fafafa;
  margin-bottom: 16px;
}

.drop-zone:hover,
.drop-zone.dragover {
  border-color: #7c3aed;
  background: #f5f3ff;
}

.drop-icon {
  font-size: 48px;
  margin-bottom: 12px;
}

.drop-zone p {
  color: #606266;
  font-size: 14px;
}

.file-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: #f5f7fa;
  border-radius: 6px;
  margin-top: 12px;
}

.file-name {
  font-weight: 500;
  color: #303133;
}

.file-size {
  color: #909399;
  font-size: 13px;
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
  padding: 8px 16px;
  font-size: 13px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  flex-wrap: wrap;
  gap: 12px;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.export-buttons {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.table-container {
  overflow-x: auto;
  background: white;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  margin-bottom: 16px;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}

.data-table th,
.data-table td {
  padding: 12px 16px;
  text-align: left;
  border: 1px solid #e4e7ed;
}

.data-table th {
  background: #f5f7fa;
  font-weight: 600;
  color: #303133;
  position: sticky;
  top: 0;
  z-index: 1;
}

.data-table tbody tr:hover {
  background: #f5f3ff;
}

.stats-bar {
  display: flex;
  gap: 24px;
  padding: 12px 16px;
  background: #f5f7fa;
  border-radius: 6px;
  font-size: 14px;
  color: #606266;
}

.export-result {
  background: white;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 24px;
  margin-top: 24px;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.result-header .section-title {
  margin: 0;
}

.result-content {
  background: #f5f7fa;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  padding: 16px;
  font-family: 'Courier New', monospace;
  font-size: 13px;
  line-height: 1.6;
  color: #303133;
  white-space: pre-wrap;
  word-wrap: break-word;
  max-height: 400px;
  overflow-y: auto;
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
