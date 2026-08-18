<template>
  <CommonPage show-footer title="PDF 合并/拆分">
    <div class="tool-container">
      <!-- 功能说明 -->
      <div class="info-card">
        <p>📄 支持多文件拖拽上传，可合并多个 PDF 或按页范围拆分单个 PDF</p>
      </div>

      <!-- 文件上传区域 -->
      <div 
        class="drop-zone" 
        :class="{ 'dragover': isDragOver }"
        @drop="handleDrop"
        @dragover="handleDragOver"
        @dragleave="handleDragLeave"
        @click="triggerFileInput"
      >
        <div class="drop-icon">📁</div>
        <p>拖拽 PDF 文件到此处，或点击选择文件</p>
        <input 
          ref="fileInput" 
          type="file" 
          multiple 
          accept=".pdf" 
          style="display:none" 
          @change="handleFileSelect"
        >
      </div>

      <!-- 文件列表 -->
      <div v-if="fileList.length > 0" class="file-list">
        <h3 class="section-title">已选文件 ({{ fileList.length }})</h3>
        <div 
          v-for="(file, index) in fileList" 
          :key="index"
          class="file-item"
        >
          <div class="file-info">
            <span class="file-icon">📄</span>
            <div>
              <div class="file-name">{{ file.name }}</div>
              <div class="file-size">{{ formatFileSize(file.size) }}</div>
            </div>
          </div>
          <div class="file-actions">
            <button class="btn-icon" @click="moveFile(index, -1)" :disabled="index === 0" title="上移">↑</button>
            <button class="btn-icon" @click="moveFile(index, 1)" :disabled="index === fileList.length - 1" title="下移">↓</button>
            <button class="btn-icon danger" @click="removeFile(index)" title="删除">✕</button>
          </div>
        </div>
      </div>

      <!-- 操作按钮 -->
      <div v-if="fileList.length > 0" class="action-buttons">
        <button class="btn btn-primary" @click="mergePDFs" :disabled="loading">
          <span v-if="loading" class="spinner"></span>
          🔗 合并全部
        </button>
        <button class="btn btn-secondary" @click="showSplitOptions = !showSplitOptions">
          ✂️ 按页范围拆分
        </button>
      </div>

      <!-- 拆分选项 -->
      <div v-if="showSplitOptions" class="split-options card">
        <h3 class="section-title">拆分设置</h3>
        <div class="form-group">
          <label class="form-label">选择要拆分的文件</label>
          <select v-model="selectedFileIndex" class="form-select">
            <option v-for="(file, index) in fileList" :key="index" :value="index">
              {{ file.name }}
            </option>
          </select>
        </div>
        <div class="form-group">
          <label class="form-label">页范围（例如：1-3,5,7-9）</label>
          <input 
            v-model="pageRange" 
            class="form-input" 
            placeholder="输入页码范围"
          >
        </div>
        <button class="btn btn-primary" @click="splitPDF" :disabled="loading">
          <span v-if="loading" class="spinner"></span>
          执行拆分
        </button>
      </div>

      <!-- 结果展示 -->
      <div v-if="result" class="result-area">
        <div class="result-header">
          <h3 class="section-title">处理结果</h3>
          <button class="btn btn-small" @click="copyResult">📋 复制结果</button>
        </div>
        <pre class="result-content">{{ result }}</pre>
      </div>
    </div>
  </CommonPage>
</template>

<script setup>
import { ref } from 'vue'
import { useMessage } from 'naive-ui'
import CommonPage from '@/components/page/CommonPage.vue'
import pdfToolsApi from '@/api/pdfTools'

const $message = useMessage()
const fileInput = ref(null)
const fileList = ref([])
const isDragOver = ref(false)
const loading = ref(false)
const showSplitOptions = ref(false)
const selectedFileIndex = ref(0)
const pageRange = ref('')
const result = ref('')

const triggerFileInput = () => {
  fileInput.value?.click()
}

const handleFileSelect = (event) => {
  const files = Array.from(event.target.files)
  addFiles(files)
}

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
  const files = Array.from(event.dataTransfer.files).filter(f => f.type === 'application/pdf')
  if (files.length === 0) {
    $message.warning('请上传 PDF 文件')
    return
  }
  addFiles(files)
}

const addFiles = (files) => {
  fileList.value.push(...files)
  $message.success(`已添加 ${files.length} 个文件`)
}

const removeFile = (index) => {
  fileList.value.splice(index, 1)
  $message.success('已删除文件')
}

const moveFile = (index, direction) => {
  const newIndex = index + direction
  if (newIndex < 0 || newIndex >= fileList.value.length) return
  const temp = fileList.value[index]
  fileList.value[index] = fileList.value[newIndex]
  fileList.value[newIndex] = temp
}

const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i]
}

// 合并 PDF（调用后端 API）
const mergePDFs = async () => {
  if (fileList.value.length < 2) {
    $message.warning('至少需要 2 个文件才能合并')
    return
  }

  loading.value = true
  result.value = ''

  try {
    const response = await pdfToolsApi.mergePdfs(fileList.value)

    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.download = `merged_${Date.now()}.pdf`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)

    const totalSize = fileList.value.reduce((sum, f) => sum + f.size, 0)
    result.value = `✅ 合并成功！\n\n` +
      `合并文件数：${fileList.value.length}\n` +
      `总大小：${formatFileSize(totalSize)}\n` +
      `输出大小：${formatFileSize(response.data.size)}\n\n` +
      `文件列表：\n` +
      fileList.value.map((f, i) => `${i + 1}. ${f.name}`).join('\n')

    loading.value = false
    $message.success('PDF 合并完成并已下载')
  } catch (error) {
    loading.value = false
    console.error('合并失败:', error)
    const msg = error.response?.data?.detail || error.message || '未知错误'
    $message.error('合并失败: ' + msg)
    result.value = `❌ 合并失败\n\n错误信息：${msg}`
  }
}

// 拆分 PDF（调用后端 API）
const splitPDF = async () => {
  if (!pageRange.value.trim()) {
    $message.warning('请输入页码范围')
    return
  }

  if (fileList.value.length === 0) {
    $message.warning('请先上传 PDF 文件')
    return
  }

  loading.value = true
  result.value = ''

  try {
    const selectedFile = fileList.value[selectedFileIndex.value]
    const response = await pdfToolsApi.splitPdf(selectedFile, pageRange.value)

    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.download = `split_${selectedFile.name.replace('.pdf', '')}_${Date.now()}.pdf`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)

    const totalPages = response.headers['x-total-pages'] || '?'
    const extractedPages = response.headers['x-extracted-pages'] || '?'

    result.value = `✅ 拆分成功！\n\n` +
      `源文件：${selectedFile.name}\n` +
      `源文件总页数：${totalPages}\n` +
      `提取页数：${extractedPages}\n` +
      `页范围：${pageRange.value}\n` +
      `输出大小：${formatFileSize(response.data.size)}\n\n` +
      `💡 提示：文件已自动下载`

    loading.value = false
    $message.success('PDF 拆分完成并已下载')
  } catch (error) {
    loading.value = false
    console.error('拆分失败:', error)
    const msg = error.response?.data?.detail || error.message || '未知错误'
    $message.error('拆分失败: ' + msg)
    result.value = `❌ 拆分失败\n\n错误信息：${msg}`
  }
}

const copyResult = () => {
  navigator.clipboard.writeText(result.value)
  $message.success('已复制结果到剪贴板')
}
</script>

<style scoped>
.tool-container {
  max-width: 900px;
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

.drop-zone {
  border: 2px dashed #dcdfe6;
  border-radius: 12px;
  padding: 60px 24px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  background: #fafafa;
  margin-bottom: 24px;
}

.drop-zone:hover,
.drop-zone.dragover {
  border-color: #7c3aed;
  background: #f5f3ff;
}

.drop-icon {
  font-size: 64px;
  margin-bottom: 16px;
}

.drop-zone p {
  color: #606266;
  font-size: 16px;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 16px;
}

.file-list {
  margin-bottom: 24px;
}

.file-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  background: white;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  margin-bottom: 12px;
  transition: all 0.2s ease;
}

.file-item:hover {
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  border-color: #7c3aed;
}

.file-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.file-icon {
  font-size: 32px;
}

.file-name {
  font-weight: 500;
  color: #303133;
  margin-bottom: 4px;
}

.file-size {
  font-size: 12px;
  color: #909399;
}

.file-actions {
  display: flex;
  gap: 8px;
}

.btn-icon {
  padding: 6px 12px;
  background: #f5f7fa;
  border: 1px solid #dcdfe6;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s ease;
  font-size: 14px;
}

.btn-icon:hover:not(:disabled) {
  background: #7c3aed;
  color: white;
  border-color: #7c3aed;
}

.btn-icon:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.btn-icon.danger:hover {
  background: #f56c6c;
  border-color: #f56c6c;
}

.action-buttons {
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

.card {
  background: white;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 24px;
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

.form-input,
.form-select {
  width: 100%;
  padding: 10px 14px;
  border: 1px solid #dcdfe6;
  border-radius: 6px;
  font-size: 14px;
  transition: all 0.2s ease;
}

.form-input:focus,
.form-select:focus {
  outline: none;
  border-color: #7c3aed;
  box-shadow: 0 0 0 2px rgba(124, 58, 237, 0.1);
}

.result-area {
  background: #f5f7fa;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 20px;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.result-content {
  background: white;
  padding: 16px;
  border-radius: 6px;
  font-family: 'Courier New', monospace;
  font-size: 14px;
  line-height: 1.8;
  color: #303133;
  white-space: pre-wrap;
  word-wrap: break-word;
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
