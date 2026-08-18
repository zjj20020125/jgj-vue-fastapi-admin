<template>
  <CommonPage show-footer title="图片处理">
    <div class="tool-container">
      <!-- 功能说明 -->
      <div class="info-card">
        <p>🖼️ 上传图片后支持压缩、缩放、格式转换、Base64 编码，全部 Canvas 本地处理，实时预览</p>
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
        <div class="drop-icon">🖼️</div>
        <p>拖拽图片到此处，或点击选择文件</p>
        <p class="hint">支持 JPG、PNG、WebP 格式</p>
        <input 
          ref="fileInput" 
          type="file" 
          accept="image/*" 
          style="display:none" 
          @change="handleFileSelect"
        >
      </div>

      <!-- 图片预览和处理选项 -->
      <div v-if="originalImage" class="processing-section">
        <!-- 原始图片信息 -->
        <div class="card">
          <h3 class="section-title">📸 原始图片信息</h3>
          <div class="info-grid">
            <div class="info-item">
              <span class="info-label">文件名：</span>
              <span class="info-value">{{ originalImage.name }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">文件大小：</span>
              <span class="info-value">{{ formatFileSize(originalImage.size) }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">尺寸：</span>
              <span class="info-value">{{ imgWidth }} × {{ imgHeight }} px</span>
            </div>
            <div class="info-item">
              <span class="info-label">格式：</span>
              <span class="info-value">{{ originalImage.type.split('/')[1].toUpperCase() }}</span>
            </div>
          </div>
        </div>

        <!-- 处理选项 -->
        <div class="card">
          <h3 class="section-title">⚙️ 处理选项</h3>
          
          <!-- 压缩质量 -->
          <div class="option-group">
            <label class="option-label">压缩质量 (0-100)</label>
            <div class="slider-container">
              <input 
                v-model.number="quality" 
                type="range" 
                min="0" 
                max="100" 
                class="slider"
              >
              <span class="slider-value">{{ quality }}%</span>
            </div>
          </div>

          <!-- 缩放尺寸 -->
          <div class="option-group">
            <label class="option-label">缩放尺寸</label>
            <div class="dimension-inputs">
              <div class="input-with-label">
                <span>宽：</span>
                <input 
                  v-model.number="newWidth" 
                  type="number" 
                  class="dimension-input"
                  placeholder="宽度"
                >
              </div>
              <div class="input-with-label">
                <span>高：</span>
                <input 
                  v-model.number="newHeight" 
                  type="number" 
                  class="dimension-input"
                  placeholder="高度"
                >
              </div>
              <label class="checkbox-label">
                <input type="checkbox" v-model="maintainRatio" checked>
                保持比例
              </label>
            </div>
          </div>

          <!-- 格式转换 -->
          <div class="option-group">
            <label class="option-label">输出格式</label>
            <div class="format-buttons">
              <button 
                class="format-btn" 
                :class="{ active: outputFormat === 'image/jpeg' }"
                @click="outputFormat = 'image/jpeg'"
              >
                JPG
              </button>
              <button 
                class="format-btn" 
                :class="{ active: outputFormat === 'image/png' }"
                @click="outputFormat = 'image/png'"
              >
                PNG
              </button>
              <button 
                class="format-btn" 
                :class="{ active: outputFormat === 'image/webp' }"
                @click="outputFormat = 'image/webp'"
              >
                WebP
              </button>
            </div>
          </div>

          <!-- 操作按钮 -->
          <div class="action-buttons">
            <button class="btn btn-primary" @click="processImage" :disabled="loading">
              <span v-if="loading" class="spinner"></span>
              🚀 处理图片
            </button>
            <button class="btn btn-secondary" @click="resetOptions">🔄 重置选项</button>
          </div>
        </div>

        <!-- 处理结果 -->
        <div v-if="processedResult" class="result-section">
          <h3 class="section-title">✅ 处理结果</h3>
          
          <!-- 对比信息 -->
          <div class="comparison-info">
            <div class="compare-item">
              <div class="compare-label">原始大小</div>
              <div class="compare-value">{{ formatFileSize(originalImage.size) }}</div>
            </div>
            <div class="compare-arrow">→</div>
            <div class="compare-item">
              <div class="compare-label">处理后大小</div>
              <div class="compare-value">{{ formatFileSize(processedResult.size) }}</div>
            </div>
            <div class="compare-item highlight">
              <div class="compare-label">压缩率</div>
              <div class="compare-value">{{ processedResult.compression }}%</div>
            </div>
          </div>

          <!-- 预览图 -->
          <div class="preview-container">
            <img :src="processedResult.dataUrl" class="preview-image" alt="处理后的图片">
          </div>

          <!-- 操作按钮 -->
          <div class="result-actions">
            <button class="btn btn-success" @click="downloadImage">💾 下载图片</button>
            <button class="btn btn-secondary" @click="copyBase64">📋 复制 Base64</button>
            <button class="btn btn-secondary" @click="showBase64 = !showBase64">
              {{ showBase64 ? '隐藏' : '查看' }} Base64
            </button>
          </div>

          <!-- Base64 显示 -->
          <div v-if="showBase64" class="base64-container">
            <div class="base64-header">
              <h4>Base64 编码</h4>
              <button class="btn btn-small" @click="copyBase64">📋 复制</button>
            </div>
            <textarea 
              :value="processedResult.dataUrl" 
              readonly 
              class="base64-text"
              rows="8"
            ></textarea>
          </div>
        </div>
      </div>
    </div>
  </CommonPage>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useMessage } from 'naive-ui'
import CommonPage from '@/components/page/CommonPage.vue'

const $message = useMessage()
const fileInput = ref(null)
const originalImage = ref(null)
const imgWidth = ref(0)
const imgHeight = ref(0)
const isDragOver = ref(false)
const loading = ref(false)
const processedResult = ref(null)
const showBase64 = ref(false)

// 处理选项
const quality = ref(80)
const newWidth = ref(0)
const newHeight = ref(0)
const maintainRatio = ref(true)
const outputFormat = ref('image/jpeg')

// 触发文件选择
const triggerFileInput = () => {
  fileInput.value?.click()
}

// 处理文件选择
const handleFileSelect = (event) => {
  const file = event.target.files[0]
  if (file && file.type.startsWith('image/')) {
    loadImage(file)
  } else {
    $message.warning('请选择图片文件')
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
  if (file && file.type.startsWith('image/')) {
    loadImage(file)
  } else {
    $message.warning('请上传图片文件')
  }
}

// 加载图片
const loadImage = (file) => {
  const reader = new FileReader()
  reader.onload = (e) => {
    const img = new Image()
    img.onload = () => {
      originalImage.value = file
      imgWidth.value = img.width
      imgHeight.value = img.height
      newWidth.value = img.width
      newHeight.value = img.height
      processedResult.value = null
      $message.success('图片加载成功')
    }
    img.src = e.target.result
  }
  reader.readAsDataURL(file)
}

// 监听宽度变化，保持比例
watch(newWidth, (val) => {
  if (maintainRatio.value && originalImage.value && val > 0) {
    const ratio = imgHeight.value / imgWidth.value
    newHeight.value = Math.round(val * ratio)
  }
})

// 监听高度变化，保持比例
watch(newHeight, (val) => {
  if (maintainRatio.value && originalImage.value && val > 0) {
    const ratio = imgWidth.value / imgHeight.value
    newWidth.value = Math.round(val * ratio)
  }
})

// 处理图片
const processImage = async () => {
  if (!originalImage.value) return

  loading.value = true

  try {
    const img = new Image()
    img.src = URL.createObjectURL(originalImage.value)
    
    await new Promise((resolve, reject) => {
      img.onload = resolve
      img.onerror = reject
    })

    // 创建 Canvas
    const canvas = document.createElement('canvas')
    canvas.width = newWidth.value
    canvas.height = newHeight.value
    const ctx = canvas.getContext('2d')

    // 绘制图片（缩放）
    ctx.drawImage(img, 0, 0, newWidth.value, newHeight.value)

    // 转换为指定格式和质量
    const dataUrl = canvas.toDataURL(outputFormat.value, quality.value / 100)
    
    // 计算大小
    const base64Length = dataUrl.split(',')[1].length
    const sizeInBytes = Math.round(base64Length * 0.75)
    
    // 计算压缩率
    const compression = Math.round((1 - sizeInBytes / originalImage.value.size) * 100)

    processedResult.value = {
      dataUrl,
      size: sizeInBytes,
      compression
    }

    $message.success('图片处理完成')
  } catch (error) {
    $message.error('处理失败：' + error.message)
  } finally {
    loading.value = false
  }
}

// 下载图片
const downloadImage = () => {
  if (!processedResult.value) return

  const link = document.createElement('a')
  link.download = `processed_${Date.now()}.${outputFormat.value.split('/')[1]}`
  link.href = processedResult.value.dataUrl
  link.click()
  $message.success('开始下载')
}

// 复制 Base64
const copyBase64 = () => {
  if (!processedResult.value) return
  
  navigator.clipboard.writeText(processedResult.value.dataUrl)
  $message.success('已复制到剪贴板')
}

// 重置选项
const resetOptions = () => {
  quality.value = 80
  if (originalImage.value) {
    newWidth.value = imgWidth.value
    newHeight.value = imgHeight.value
  }
  outputFormat.value = 'image/jpeg'
  maintainRatio.value = true
  processedResult.value = null
  $message.success('已重置选项')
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
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 16px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  padding: 12px;
  background: #f5f7fa;
  border-radius: 6px;
}

.info-label {
  color: #909399;
  font-size: 14px;
}

.info-value {
  color: #303133;
  font-weight: 500;
  font-size: 14px;
}

.option-group {
  margin-bottom: 24px;
}

.option-label {
  display: block;
  margin-bottom: 12px;
  font-size: 14px;
  color: #606266;
  font-weight: 500;
}

.slider-container {
  display: flex;
  align-items: center;
  gap: 16px;
}

.slider {
  flex: 1;
  height: 6px;
  border-radius: 3px;
  background: #e4e7ed;
  outline: none;
  -webkit-appearance: none;
}

.slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: #7c3aed;
  cursor: pointer;
}

.slider-value {
  min-width: 60px;
  text-align: right;
  font-weight: 600;
  color: #7c3aed;
}

.dimension-inputs {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.input-with-label {
  display: flex;
  align-items: center;
  gap: 8px;
}

.input-with-label span {
  color: #606266;
  font-size: 14px;
}

.dimension-input {
  width: 100px;
  padding: 8px 12px;
  border: 1px solid #dcdfe6;
  border-radius: 6px;
  font-size: 14px;
}

.dimension-input:focus {
  outline: none;
  border-color: #7c3aed;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #606266;
  font-size: 14px;
  cursor: pointer;
}

.format-buttons {
  display: flex;
  gap: 12px;
}

.format-btn {
  padding: 10px 24px;
  background: white;
  border: 1px solid #dcdfe6;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.2s ease;
  color: #606266;
}

.format-btn:hover {
  border-color: #7c3aed;
  color: #7c3aed;
}

.format-btn.active {
  background: #7c3aed;
  border-color: #7c3aed;
  color: white;
}

.action-buttons {
  display: flex;
  gap: 12px;
  margin-top: 24px;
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

.btn-success {
  background: #10b981;
  color: white;
}

.btn-success:hover {
  background: #059669;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}

.btn-small {
  padding: 6px 12px;
  font-size: 12px;
}

.result-section {
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.comparison-info {
  display: flex;
  align-items: center;
  justify-content: space-around;
  padding: 20px;
  background: #f5f7fa;
  border-radius: 8px;
  margin-bottom: 24px;
}

.compare-item {
  text-align: center;
}

.compare-item.highlight {
  background: #f0f9ff;
  padding: 12px 24px;
  border-radius: 8px;
  border: 2px solid #7c3aed;
}

.compare-label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 8px;
}

.compare-value {
  font-size: 20px;
  font-weight: bold;
  color: #303133;
}

.compare-arrow {
  font-size: 24px;
  color: #7c3aed;
  font-weight: bold;
}

.preview-container {
  background: #f5f7fa;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 24px;
  text-align: center;
}

.preview-image {
  max-width: 100%;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.result-actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 24px;
}

.base64-container {
  background: #f5f7fa;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 20px;
}

.base64-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.base64-header h4 {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.base64-text {
  width: 100%;
  padding: 12px;
  border: 1px solid #dcdfe6;
  border-radius: 6px;
  font-family: 'Courier New', monospace;
  font-size: 12px;
  line-height: 1.6;
  resize: vertical;
  background: white;
  color: #303133;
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
