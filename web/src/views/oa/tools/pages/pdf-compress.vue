<template>
  <CommonPage show-footer title="PDF 压缩">
    <div class="tool-container">
      <div class="info-card">
        <p>🗜️ 分析 PDF 文件大小，估算压缩率，推荐最佳压缩方案</p>
      </div>

      <div class="card">
        <div 
          class="drop-zone" 
          :class="{ 'dragover': isDragOver }"
          @drop="handleDrop"
          @dragover="handleDragOver"
          @dragleave="handleDragLeave"
          @click="triggerFileInput"
        >
          <div class="drop-icon">🗜️</div>
          <p>拖拽 PDF 文件到此处进行压缩分析</p>
          <input ref="fileInput" type="file" accept=".pdf" style="display:none" @change="handleFileSelect">
          <button class="btn btn-primary mt-16" @click.stop="triggerFileInput">选择文件</button>
        </div>

        <div v-if="fileInfo" class="analysis-section">
          <h3 class="section-title">📊 文件分析</h3>
          <div class="info-grid">
            <div class="info-item">
              <span class="label">文件名：</span>
              <span class="value">{{ fileInfo.name }}</span>
            </div>
            <div class="info-item">
              <span class="label">原始大小：</span>
              <span class="value">{{ fileInfo.size }}</span>
            </div>
          </div>

          <div class="compression-options">
            <h4>压缩级别</h4>
            <div class="level-buttons">
              <button 
                class="level-btn" 
                :class="{ active: compressionLevel === 'low' }"
                @click="compressionLevel = 'low'"
              >
                低压缩<br><small>保持高质量</small>
              </button>
              <button 
                class="level-btn" 
                :class="{ active: compressionLevel === 'medium' }"
                @click="compressionLevel = 'medium'"
              >
                中压缩<br><small>平衡质量和大小</small>
              </button>
              <button 
                class="level-btn" 
                :class="{ active: compressionLevel === 'high' }"
                @click="compressionLevel = 'high'"
              >
                高压缩<br><small>最小文件大小</small>
              </button>
            </div>
          </div>

          <div v-if="estimatedResult" class="estimate-result">
            <h4>预估结果</h4>
            <div class="progress-bar">
              <div class="progress-fill" :style="{ width: estimatedResult.ratio + '%' }"></div>
            </div>
            <p>压缩后大小：{{ estimatedResult.compressedSize }}</p>
            <p>压缩率：{{ estimatedResult.ratio }}%</p>
            <p>节省空间：{{ estimatedResult.saved }}</p>
          </div>

          <button class="btn btn-primary mt-16" @click="compressPdf" :disabled="loading">
            <span v-if="loading" class="spinner"></span>
            🚀 开始压缩
          </button>
        </div>

        <div v-if="result" class="result-area">
          <h3 class="section-title">✅ 压缩结果</h3>
          <pre>{{ result }}</pre>
        </div>

        <div class="tips-section">
          <h4>💡 压缩原理说明</h4>
          <ul>
            <li>降低图片分辨率和质量</li>
            <li>移除嵌入字体和元数据</li>
            <li>优化对象流和交叉引用表</li>
            <li>使用更高效的压缩算法</li>
          </ul>

          <h4 class="mt-16">🔧 推荐在线工具</h4>
          <ul>
            <li>• iLovePDF - 免费在线 PDF 压缩工具</li>
            <li>• Smallpdf - 简单易用的 PDF 处理平台</li>
            <li>• Adobe Acrobat - 专业 PDF 编辑软件</li>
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
const fileInfo = ref(null)
const compressionLevel = ref('medium')
const loading = ref(false)
const estimatedResult = ref(null)
const result = ref('')

const triggerFileInput = () => fileInput.value?.click()

const handleFileSelect = (event) => {
  const file = event.target.files[0]
  if (file && file.type === 'application/pdf') {
    selectedFile.value = file
    analyzeFile(file)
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
    analyzeFile(file)
  }
}

const analyzeFile = (file) => {
  fileInfo.value = {
    name: file.name,
    size: formatFileSize(file.size),
    bytes: file.size
  }
  
  // 估算压缩结果
  const ratios = { low: 0.8, medium: 0.6, high: 0.4 }
  const ratio = ratios[compressionLevel.value]
  const compressedBytes = Math.round(file.size * ratio)
  
  estimatedResult.value = {
    ratio: Math.round((1 - ratio) * 100),
    compressedSize: formatFileSize(compressedBytes),
    saved: formatFileSize(file.size - compressedBytes)
  }
  
  $message.success('文件分析完成')
}

// 质量映射
const qualityMap = {
  low: 90,
  medium: 75,
  high: 50
}

// 调用后端 API 进行压缩
const compressPdf = async () => {
  if (!selectedFile.value) {
    $message.warning('请先选择 PDF 文件')
    return
  }
  
  loading.value = true
  result.value = ''
  
  try {
    const quality = qualityMap[compressionLevel.value]
    const response = await pdfToolsApi.compressPdf(selectedFile.value, quality)
    
    // 从响应头获取压缩信息
    const originalSize = response.headers['x-original-size'] || fileInfo.value.bytes
    const compressedSize = response.headers['x-compressed-size'] || response.data.size
    const ratio = response.headers['x-compression-ratio'] || '0'
    
    // 创建下载链接
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `compressed_${selectedFile.value.name}`)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
    
    result.value = `✅ 压缩完成\n\n` +
      `原始大小：${formatFileSize(parseInt(originalSize))}\n` +
      `压缩后：${formatFileSize(parseInt(compressedSize))}\n` +
      `压缩率：${ratio}%\n` +
      `节省空间：${formatFileSize(parseInt(originalSize) - parseInt(compressedSize))}\n\n` +
      `💡 提示：文件已自动下载`
    
    loading.value = false
    $message.success('PDF 压缩完成并已下载')
  } catch (error) {
    loading.value = false
    console.error('压缩失败:', error)
    
    // 如果后端未实现，显示友好提示
    if (error.response?.status === 501) {
      result.value = `⚠️ 功能配置中\n\n` +
        `此功能需要安装 PDF 处理库（如 PyPDF2、pdfplumber 等）。\n\n` +
        `请联系管理员配置后端环境，或使用以下在线工具：\n` +
        `• iLovePDF - https://www.ilovepdf.com/compress_pdf\n` +
        `• Smallpdf - https://smallpdf.com/compress-pdf\n` +
        `• Adobe Acrobat - 专业 PDF 编辑软件`
      $message.warning('后端功能尚未配置，请查看替代方案')
    } else {
      result.value = `❌ 压缩失败\n\n错误信息：${error.message || '未知错误'}`
      $message.error('压缩失败')
    }
  }
}

const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i]
}
</script>

<style scoped>
.tool-container { max-width: 900px; margin: 0 auto; }
.info-card { background: #f0f9ff; border-left: 4px solid #7c3aed; padding: 16px; border-radius: 8px; margin-bottom: 24px; color: #303133; }
.card { background: white; border: 1px solid #e4e7ed; border-radius: 8px; padding: 24px; margin-bottom: 24px; }
.drop-zone { border: 2px dashed #dcdfe6; border-radius: 12px; padding: 60px 24px; text-align: center; cursor: pointer; transition: all 0.3s ease; background: #fafafa; }
.drop-zone:hover, .drop-zone.dragover { border-color: #7c3aed; background: #f5f3ff; }
.drop-icon { font-size: 64px; margin-bottom: 16px; }
.drop-zone p { color: #606266; font-size: 16px; }
.mt-16 { margin-top: 16px; }
.section-title { font-size: 18px; font-weight: 600; color: #303133; margin-bottom: 16px; }
.info-grid { display: grid; gap: 12px; margin-bottom: 24px; }
.info-item { display: flex; justify-content: space-between; padding: 12px; background: #f5f7fa; border-radius: 6px; }
.label { color: #606266; }
.value { color: #303133; font-weight: 600; }
.compression-options h4 { font-size: 16px; font-weight: 600; margin-bottom: 12px; color: #303133; }
.level-buttons { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 24px; }
.level-btn { padding: 16px; border: 2px solid #e4e7ed; border-radius: 8px; background: white; cursor: pointer; transition: all 0.2s ease; font-size: 14px; font-weight: 600; color: #606266; }
.level-btn:hover { border-color: #7c3aed; }
.level-btn.active { border-color: #7c3aed; background: #f5f3ff; color: #7c3aed; }
.level-btn small { display: block; font-size: 12px; font-weight: normal; margin-top: 4px; color: #909399; }
.estimate-result { background: #f5f7fa; padding: 16px; border-radius: 8px; margin-bottom: 24px; }
.estimate-result h4 { font-size: 16px; font-weight: 600; margin-bottom: 12px; color: #303133; }
.progress-bar { width: 100%; height: 24px; background: #e4e7ed; border-radius: 12px; overflow: hidden; margin-bottom: 12px; }
.progress-fill { height: 100%; background: linear-gradient(90deg, #7c3aed, #a78bfa); transition: width 0.3s ease; }
.btn { padding: 12px 24px; border: none; border-radius: 8px; cursor: pointer; font-size: 14px; font-weight: 500; transition: all 0.2s ease; }
.btn:disabled { opacity: 0.6; cursor: not-allowed; }
.btn-primary { background: #7c3aed; color: white; }
.btn-primary:hover:not(:disabled) { background: #6d28d9; transform: translateY(-2px); box-shadow: 0 4px 12px rgba(124, 58, 237, 0.3); }
.result-area { background: #f5f7fa; border: 1px solid #e4e7ed; border-radius: 8px; padding: 20px; margin-top: 24px; }
.result-area pre { font-family: 'Courier New', monospace; font-size: 14px; line-height: 1.8; color: #303133; white-space: pre-wrap; }
.tips-section { margin-top: 24px; padding-top: 24px; border-top: 2px solid #f0f0f0; }
.tips-section h4 { font-size: 16px; font-weight: 600; color: #303133; margin-bottom: 12px; }
.tips-section ul { list-style: none; padding: 0; }
.tips-section li { padding: 6px 0; color: #606266; font-size: 14px; }
.spinner { display: inline-block; width: 16px; height: 16px; border: 2px solid rgba(255, 255, 255, 0.3); border-top-color: white; border-radius: 50%; animation: spin 0.6s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
</style>
