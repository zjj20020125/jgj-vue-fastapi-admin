<template>
  <CommonPage show-footer title="文件信息查看">
    <div class="tool-container">
      <!-- 功能说明 -->
      <div class="info-card">
        <p>ℹ️ 拖拽上传任意文件，显示文件名、类型、MIME 类型、大小、最后修改时间、MD5 哈希等信息</p>
      </div>

      <!-- 文件上传 -->
      <div 
        class="drop-zone" 
        :class="{ 'dragover': isDragOver }"
        @drop="handleDrop"
        @dragover="handleDragOver"
        @dragleave="handleDragLeave"
        @click="triggerFileInput"
      >
        <div class="drop-icon">📁</div>
        <p>拖拽任意文件到此处，或点击选择文件</p>
        <p class="hint">支持所有文件格式</p>
        <input 
          ref="fileInput" 
          type="file" 
          style="display:none" 
          @change="handleFileSelect"
        >
      </div>

      <!-- 文件信息展示 -->
      <div v-if="fileInfo" class="info-section">
        <!-- 基本信息 -->
        <div class="card">
          <h3 class="section-title">📋 基本信息</h3>
          <div class="info-grid">
            <div class="info-item">
              <span class="info-label">📄 文件名</span>
              <span class="info-value">{{ fileInfo.name }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">📂 文件类型</span>
              <span class="info-value">{{ fileInfo.type || '未知' }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">🏷️ MIME 类型</span>
              <span class="info-value">{{ fileInfo.mime }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">💾 文件大小</span>
              <span class="info-value">{{ fileInfo.size }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">📅 最后修改时间</span>
              <span class="info-value">{{ fileInfo.lastModified }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">📐 文件扩展名</span>
              <span class="info-value">{{ fileInfo.extension }}</span>
            </div>
          </div>
        </div>

        <!-- 哈希值 -->
        <div class="card">
          <h3 class="section-title">🔐 哈希值</h3>
          <div class="hash-section">
            <div v-if="loading" class="loading-hint">
              <span class="spinner"></span>
              <span>正在计算哈希值...</span>
            </div>
            <div v-else class="hash-grid">
              <div class="hash-item">
                <div class="hash-label">MD5</div>
                <div class="hash-value">{{ fileInfo.md5 || '计算中...' }}</div>
                <button class="copy-btn" @click="copyText(fileInfo.md5)" :disabled="!fileInfo.md5">
                  📋 复制
                </button>
              </div>
              <div class="hash-item">
                <div class="hash-label">SHA-1</div>
                <div class="hash-value">{{ fileInfo.sha1 || '计算中...' }}</div>
                <button class="copy-btn" @click="copyText(fileInfo.sha1)" :disabled="!fileInfo.sha1">
                  📋 复制
                </button>
              </div>
              <div class="hash-item">
                <div class="hash-label">SHA-256</div>
                <div class="hash-value">{{ fileInfo.sha256 || '计算中...' }}</div>
                <button class="copy-btn" @click="copyText(fileInfo.sha256)" :disabled="!fileInfo.sha256">
                  📋 复制
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- 文件预览（如果是图片或文本） -->
        <div v-if="canPreview" class="card">
          <h3 class="section-title">👁️ 文件预览</h3>
          
          <!-- 图片预览 -->
          <div v-if="isImage" class="image-preview">
            <img :src="previewUrl" :alt="fileInfo.name" class="preview-img">
          </div>

          <!-- 文本预览 -->
          <div v-else-if="isText" class="text-preview">
            <pre class="preview-text">{{ textContent }}</pre>
          </div>
        </div>

        <!-- 操作按钮 -->
        <div class="action-bar">
          <button class="btn btn-primary" @click="downloadFile">💾 下载文件</button>
          <button class="btn btn-secondary" @click="analyzeAnother">🔄 分析另一个文件</button>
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
const fileInput = ref(null)
const isDragOver = ref(false)
const fileInfo = ref(null)
const loading = ref(false)
const previewUrl = ref('')
const textContent = ref('')

// 判断是否可以预览
const canPreview = computed(() => {
  return isImage.value || isText.value
})

// 判断是否为图片
const isImage = computed(() => {
  return fileInfo.value && fileInfo.value.mime.startsWith('image/')
})

// 判断是否为文本
const isText = computed(() => {
  if (!fileInfo.value) return false
  const textTypes = ['text/', 'application/json', 'application/xml']
  return textTypes.some(type => fileInfo.value.mime.startsWith(type))
})

// 触发文件选择
const triggerFileInput = () => {
  fileInput.value?.click()
}

// 处理文件选择
const handleFileSelect = (event) => {
  const file = event.target.files[0]
  if (file) {
    analyzeFile(file)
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
  if (file) {
    analyzeFile(file)
  }
}

// 分析文件
const analyzeFile = async (file) => {
  loading.value = true
  previewUrl.value = ''
  textContent.value = ''

  // 获取文件扩展名
  const extension = file.name.split('.').pop()?.toLowerCase() || '无'

  // 格式化文件大小
  const size = formatFileSize(file.size)

  // 格式化修改时间
  const lastModified = new Date(file.lastModified).toLocaleString('zh-CN')

  // 初始化文件信息
  fileInfo.value = {
    name: file.name,
    type: getFileTypeDescription(file.type),
    mime: file.type || 'application/octet-stream',
    size: size,
    lastModified: lastModified,
    extension: `.${extension}`,
    md5: '',
    sha1: '',
    sha256: ''
  }

  // 计算哈希值
  try {
    const arrayBuffer = await file.arrayBuffer()
    const hashData = await calculateHashes(arrayBuffer)
    fileInfo.value.md5 = hashData.md5
    fileInfo.value.sha1 = hashData.sha1
    fileInfo.value.sha256 = hashData.sha256
  } catch (error) {
    console.error('哈希计算失败:', error)
    fileInfo.value.md5 = '计算失败'
    fileInfo.value.sha1 = '计算失败'
    fileInfo.value.sha256 = '计算失败'
  }

  // 生成预览
  if (isImage.value) {
    previewUrl.value = URL.createObjectURL(file)
  } else if (isText.value && file.size < 1024 * 1024) { // 小于 1MB 的文本文件
    try {
      const reader = new FileReader()
      reader.onload = (e) => {
        textContent.value = e.target.result.substring(0, 5000) // 限制显示 5000 字符
      }
      reader.readAsText(file)
    } catch (error) {
      textContent.value = '无法读取文本内容'
    }
  }

  loading.value = false
  $message.success('文件分析完成')
}

// 计算哈希值（使用浏览器原生 Web Crypto API）
const calculateHashes = async (arrayBuffer) => {
  // Web Crypto API 支持 SHA-1 和 SHA-256，但不支持 MD5
  const [sha1Buffer, sha256Buffer] = await Promise.all([
    crypto.subtle.digest('SHA-1', arrayBuffer),
    crypto.subtle.digest('SHA-256', arrayBuffer)
  ])

  return {
    md5: 'Web Crypto API 不支持 MD5，请使用 MD5 工具',
    sha1: bufferToHex(sha1Buffer),
    sha256: bufferToHex(sha256Buffer)
  }
}

// ArrayBuffer 转十六进制字符串
const bufferToHex = (buffer) => {
  const bytes = new Uint8Array(buffer)
  return Array.from(bytes)
    .map(b => b.toString(16).padStart(2, '0'))
    .join('')
}

// 获取文件类型描述
const getFileTypeDescription = (mimeType) => {
  if (!mimeType) return '未知类型'
  
  const types = {
    'image/jpeg': 'JPEG 图片',
    'image/png': 'PNG 图片',
    'image/gif': 'GIF 图片',
    'image/webp': 'WebP 图片',
    'image/svg+xml': 'SVG 矢量图',
    'application/pdf': 'PDF 文档',
    'application/msword': 'Word 文档',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document': 'Word 文档 (.docx)',
    'application/vnd.ms-excel': 'Excel 表格',
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': 'Excel 表格 (.xlsx)',
    'text/plain': '纯文本文件',
    'text/html': 'HTML 文件',
    'text/css': 'CSS 样式表',
    'application/javascript': 'JavaScript 文件',
    'application/json': 'JSON 文件',
    'application/zip': 'ZIP 压缩包',
    'application/x-rar-compressed': 'RAR 压缩包',
  }
  
  return types[mimeType] || mimeType
}

// 格式化文件大小
const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB', 'TB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i]
}

// 复制文本
const copyText = (text) => {
  if (!text) return
  navigator.clipboard.writeText(text)
  $message.success('已复制到剪贴板')
}

// 下载文件
const downloadFile = () => {
  if (!fileInput.value?.files[0]) return
  
  const url = URL.createObjectURL(fileInput.value.files[0])
  const a = document.createElement('a')
  a.href = url
  a.download = fileInfo.value.name
  a.click()
  URL.revokeObjectURL(url)
  $message.success('开始下载')
}

// 分析另一个文件
const analyzeAnother = () => {
  fileInfo.value = null
  previewUrl.value = ''
  textContent.value = ''
  if (fileInput.value) {
    fileInput.value.value = ''
  }
  triggerFileInput()
}
</script>

<style scoped>
.tool-container {
  max-width: 1000px;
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
  margin: 8px 0;
}

.hint {
  font-size: 13px !important;
  color: #909399 !important;
}

.card {
  background: white;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 24px;
  margin-bottom: 24px;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 20px;
}

.info-grid {
  display: grid;
  gap: 12px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: #f5f7fa;
  border-radius: 6px;
  transition: all 0.2s ease;
}

.info-item:hover {
  background: #f0f9ff;
  border-left: 3px solid #7c3aed;
}

.info-label {
  color: #606266;
  font-size: 14px;
  font-weight: 500;
}

.info-value {
  color: #303133;
  font-size: 14px;
  font-weight: 600;
  word-break: break-all;
  text-align: right;
  max-width: 60%;
}

.hash-section {
  margin-top: 16px;
}

.loading-hint {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 40px;
  color: #909399;
}

.hash-grid {
  display: grid;
  gap: 16px;
}

.hash-item {
  background: #f5f7fa;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 16px;
  position: relative;
}

.hash-label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 8px;
  font-weight: 600;
}

.hash-value {
  font-family: 'Courier New', monospace;
  font-size: 13px;
  color: #303133;
  word-break: break-all;
  padding-right: 80px;
}

.copy-btn {
  position: absolute;
  top: 16px;
  right: 16px;
  padding: 6px 12px;
  background: #7c3aed;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 12px;
  transition: all 0.2s ease;
}

.copy-btn:hover:not(:disabled) {
  background: #6d28d9;
  transform: translateY(-2px);
}

.copy-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.image-preview {
  text-align: center;
  background: #f5f7fa;
  border-radius: 8px;
  padding: 20px;
}

.preview-img {
  max-width: 100%;
  max-height: 500px;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.text-preview {
  background: #f5f7fa;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 16px;
  max-height: 400px;
  overflow-y: auto;
}

.preview-text {
  font-family: 'Courier New', monospace;
  font-size: 13px;
  line-height: 1.6;
  color: #303133;
  white-space: pre-wrap;
  word-wrap: break-word;
  margin: 0;
}

.action-bar {
  display: flex;
  gap: 12px;
  justify-content: center;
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

.btn-primary {
  background: #7c3aed;
  color: white;
}

.btn-primary:hover {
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

.spinner {
  display: inline-block;
  width: 20px;
  height: 20px;
  border: 3px solid rgba(124, 58, 237, 0.2);
  border-top-color: #7c3aed;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
