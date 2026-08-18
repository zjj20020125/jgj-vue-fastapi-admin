<template>
  <CommonPage show-footer title="PDF 图片提取">
    <div class="tool-container">
      <div class="info-card">
        <p>🖼️ 提取 PDF 文件中的所有图片，打包为 ZIP 下载</p>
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
          <div class="drop-icon">🖼️</div>
          <p>点击或拖拽 PDF 文件到此处</p>
          <input ref="fileInput" type="file" accept=".pdf" style="display:none" @change="handleFileSelect">
        </div>

        <div v-if="selectedFile" class="file-info">
          <h4>已选择文件</h4>
          <div class="info-grid">
            <div><strong>文件名：</strong>{{ selectedFile.name }}</div>
            <div><strong>大小：</strong>{{ formatSize(selectedFile.size) }}</div>
          </div>
          <button class="btn btn-primary mt-16" @click="extractImages" :disabled="loading">
            <span v-if="loading" class="spinner"></span>
            🚀 开始提取图片
          </button>
        </div>

        <div v-if="result" class="result-area">
          <h4>提取结果</h4>
          <p>共提取 <strong>{{ result.count }}</strong> 张图片，压缩包大小：{{ formatSize(result.size) }}</p>
          <button class="btn btn-primary mt-16" @click="downloadZip">⬇️ 下载 ZIP 压缩包</button>
        </div>

        <div class="tips-section">
          <h4>💡 使用说明</h4>
          <ul>
            <li>自动遍历 PDF 每一页，提取所有嵌入图片</li>
            <li>保留原始图片格式（PNG/JPEG）</li>
            <li>图片按"页码_序号"命名，打包为 ZIP 下载</li>
            <li>纯文字 PDF 无图片可提取</li>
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

const extractImages = async () => {
  if (!selectedFile.value) return
  loading.value = true
  result.value = null
  try {
    const response = await pdfToolsApi.extractImages(selectedFile.value)
    resultBlob = new Blob([response.data], { type: 'application/zip' })
    const count = response.headers?.['x-image-count'] || 0
    result.value = {
      count,
      size: resultBlob.size,
    }
    $message.success(`成功提取 ${count} 张图片`)
  } catch (error) {
    console.error('提取失败:', error)
    const msg = error.response?.data?.detail || error.response?.data?.message || '提取失败'
    $message.error(msg)
  } finally {
    loading.value = false
  }
}

const downloadZip = () => {
  if (!resultBlob) return
  const url = window.URL.createObjectURL(resultBlob)
  const link = document.createElement('a')
  link.href = url
  link.download = `${selectedFile.value.name.replace(/\.pdf$/i, '')}_images.zip`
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
.tips-section { margin-top: 24px; padding-top: 24px; border-top: 2px solid #f0f0f0; }
.tips-section h4 { font-size: 16px; font-weight: 600; margin-bottom: 12px; }
.tips-section ul { list-style: none; padding: 0; }
.tips-section li { padding: 6px 0; color: #606266; font-size: 14px; }
.btn { padding: 12px 24px; border: none; border-radius: 8px; cursor: pointer; font-size: 14px; font-weight: 500; }
.btn:disabled { opacity: 0.6; cursor: not-allowed; }
.btn-primary { background: #7c3aed; color: white; }
.btn-primary:hover:not(:disabled) { background: #6d28d9; }
.mt-16 { margin-top: 16px; }
.spinner { display: inline-block; width: 16px; height: 16px; border: 2px solid rgba(255,255,255,0.3); border-top-color: white; border-radius: 50%; animation: spin 0.6s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
</style>
