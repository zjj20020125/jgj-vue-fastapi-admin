<template>
  <CommonPage show-footer title="PDF 文本提取">
    <div class="tool-container">
      <div class="info-card">
        <p>📄 提取 PDF 中的全部文本内容，导出为 TXT 文件</p>
      </div>

      <div class="card">
        <div
          class="drop-zone"
          :class="{ dragover: isDragOver }"
          @click="triggerFileInput"
          @drop="handleDrop"
          @dragover="handleDragOver"
          @dragleave="handleDragLeave"
        >
          <div class="drop-icon">📄</div>
          <p>点击或拖拽 PDF 文件到此处</p>
          <input ref="fileInput" type="file" accept=".pdf" style="display:none" @change="handleFileSelect">
        </div>

        <div v-if="selectedFile" class="file-info">
          <h4>已选择文件</h4>
          <div class="info-grid">
            <div><strong>文件名：</strong>{{ selectedFile.name }}</div>
            <div><strong>大小：</strong>{{ formatSize(selectedFile.size) }}</div>
          </div>

          <button class="btn btn-primary mt-16" @click="extractText" :disabled="loading">
            <span v-if="loading" class="spinner"></span>
            🚀 开始提取
          </button>
        </div>

        <div v-if="result" class="result-area">
          <h4>提取结果</h4>
          <div class="info-grid mb-12">
            <div><strong>提取字数：</strong>{{ result.length }}</div>
            <div><strong>文件大小：</strong>{{ formatSize(result.size) }}</div>
          </div>
          <pre class="text-preview">{{ result.text }}</pre>
          <button class="btn btn-primary mt-16" @click="downloadTxt">⬇️ 下载 TXT 文件</button>
        </div>

        <div class="tips-section">
          <h4>💡 使用说明</h4>
          <ul>
            <li>支持提取文字版 PDF 的全部文本内容</li>
            <li>扫描版 PDF（图片型）无法提取文本，请使用 OCR 工具</li>
            <li>提取后可在线预览或下载为 TXT 文件</li>
          </ul>
        </div>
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
const selectedFile = ref(null)
const isDragOver = ref(false)
const loading = ref(false)
const result = ref(null)
let resultBlob = null

const triggerFileInput = () => fileInput.value?.click()

const handleFileSelect = (e) => {
  const file = e.target.files[0]
  if (file && file.type === 'application/pdf') {
    selectedFile.value = file
    result.value = null
  } else {
    $message.warning('请选择 PDF 文件')
  }
}

const handleDragOver = (e) => { e.preventDefault(); isDragOver.value = true }
const handleDragLeave = () => { isDragOver.value = false }
const handleDrop = (e) => {
  e.preventDefault()
  isDragOver.value = false
  const file = e.dataTransfer.files[0]
  if (file && file.type === 'application/pdf') {
    selectedFile.value = file
    result.value = null
  }
}

const formatSize = (bytes) => {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB'
  return (bytes / 1024 / 1024).toFixed(2) + ' MB'
}

const extractText = async () => {
  if (!selectedFile.value) return
  loading.value = true
  result.value = null
  try {
    const response = await pdfToolsApi.extractText(selectedFile.value)
    resultBlob = new Blob([response.data], { type: 'text/plain;charset=utf-8' })
    const text = await resultBlob.text()
    result.value = {
      text,
      length: text.length,
      size: resultBlob.size,
    }
    $message.success('文本提取成功')
  } catch (error) {
    console.error('提取失败:', error)
    $message.error(error.response?.data?.detail || '提取失败')
  } finally {
    loading.value = false
  }
}

const downloadTxt = () => {
  if (!resultBlob) return
  const url = window.URL.createObjectURL(resultBlob)
  const link = document.createElement('a')
  link.href = url
  link.download = `${selectedFile.value.name.replace(/\.pdf$/i, '')}_文本.txt`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  window.URL.revokeObjectURL(url)
}
</script>

<style scoped>
.tool-container { max-width: 900px; margin: 0 auto; }
.info-card { background: #f0f9ff; border-left: 4px solid #7c3aed; padding: 16px; border-radius: 8px; margin-bottom: 24px; color: #303133; }
.card { background: white; border: 1px solid #e4e7ed; border-radius: 8px; padding: 24px; }
.drop-zone { border: 2px dashed #dcdfe6; border-radius: 8px; padding: 40px; text-align: center; cursor: pointer; transition: all 0.3s ease; background: #fafafa; }
.drop-zone:hover, .drop-zone.dragover { border-color: #7c3aed; background: #f5f3ff; }
.drop-icon { font-size: 48px; margin-bottom: 12px; }
.drop-zone p { color: #606266; }
.file-info { margin-top: 24px; padding: 20px; background: #f5f7fa; border-radius: 8px; }
.file-info h4 { font-size: 16px; font-weight: 600; margin-bottom: 12px; }
.info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; font-size: 14px; }
.result-area { background: #f5f7fa; border: 1px solid #e4e7ed; border-radius: 8px; padding: 20px; margin-top: 24px; }
.result-area h4 { font-size: 16px; font-weight: 600; margin-bottom: 12px; }
.text-preview { max-height: 400px; overflow-y: auto; background: white; padding: 16px; border-radius: 6px; font-family: 'Courier New', monospace; font-size: 13px; line-height: 1.7; white-space: pre-wrap; word-break: break-all; border: 1px solid #e4e7ed; }
.tips-section { margin-top: 24px; padding-top: 24px; border-top: 2px solid #f0f0f0; }
.tips-section h4 { font-size: 16px; font-weight: 600; margin-bottom: 12px; }
.tips-section ul { list-style: none; padding: 0; }
.tips-section li { padding: 6px 0; color: #606266; font-size: 14px; }
.btn { padding: 12px 24px; border: none; border-radius: 8px; cursor: pointer; font-size: 14px; font-weight: 500; }
.btn:disabled { opacity: 0.6; cursor: not-allowed; }
.btn-primary { background: #7c3aed; color: white; }
.btn-primary:hover:not(:disabled) { background: #6d28d9; }
.mt-16 { margin-top: 16px; }
.mb-12 { margin-bottom: 12px; }
.spinner { display: inline-block; width: 16px; height: 16px; border: 2px solid rgba(255,255,255,0.3); border-top-color: white; border-radius: 50%; animation: spin 0.6s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
</style>
