<template>
  <CommonPage show-footer title="PDF 格式互转">
    <div class="tool-container">
      <div class="info-card">
        <p>🔄 PDF 与 Word/Excel/PPT/图片之间的相互转换</p>
      </div>

      <div class="card">
        <h3 class="section-title">选择转换方向</h3>
        <div class="conversion-tabs">
          <button 
            class="tab-btn" 
            :class="{ active: mode === 'pdf-to' }"
            @click="mode = 'pdf-to'"
          >
            📄 PDF 转其他格式
          </button>
          <button 
            class="tab-btn" 
            :class="{ active: mode === 'to-pdf' }"
            @click="mode = 'to-pdf'"
          >
            📥 其他格式转 PDF
          </button>
        </div>

        <div v-if="mode === 'pdf-to'" class="format-grid">
          <div class="format-option" @click="selectFormat('word')">
            <div class="format-icon">📝</div>
            <div class="format-name">Word (.docx)</div>
          </div>
          <div class="format-option" @click="selectFormat('excel')">
            <div class="format-icon">📊</div>
            <div class="format-name">Excel (.xlsx)</div>
          </div>
          <div class="format-option" @click="selectFormat('ppt')">
            <div class="format-icon">📽️</div>
            <div class="format-name">PPT (.pptx)</div>
          </div>
          <div class="format-option" @click="selectFormat('image')">
            <div class="format-icon">🖼️</div>
            <div class="format-name">图片 (JPG/PNG)</div>
          </div>
        </div>

        <div v-else class="format-grid">
          <div class="format-option" @click="selectFormat('word-to-pdf')">
            <div class="format-icon">📝</div>
            <div class="format-name">Word 转 PDF</div>
          </div>
          <div class="format-option" @click="selectFormat('image-to-pdf')">
            <div class="format-icon">🖼️</div>
            <div class="format-name">图片转 PDF</div>
          </div>
        </div>

        <div v-if="selectedFormat" class="upload-section">
          <div class="drop-zone" @click="triggerFileInput">
            <div class="drop-icon">📁</div>
            <p>点击选择文件</p>
            <input ref="fileInput" type="file" style="display:none" @change="handleFileSelect">
          </div>
          
          <div v-if="fileInfo" class="file-info">
            <p><strong>文件：</strong>{{ fileInfo.name }}</p>
            <p><strong>大小：</strong>{{ fileInfo.size }}</p>
            <p><strong>转换为：</strong>{{ getFormatName(selectedFormat) }}</p>
          </div>

          <button class="btn btn-primary mt-16" @click="convertPdf" :disabled="!fileInfo || loading">
            <span v-if="loading" class="spinner"></span>
            🚀 开始转换
          </button>
        </div>

        <div v-if="result" class="result-area">
          <h4>转换结果</h4>
          <pre>{{ result }}</pre>
        </div>

        <div class="recommendations">
          <h4>🔧 推荐工具</h4>
          <div class="tool-list">
            <div class="tool-item">
              <span class="tool-name">Adobe Acrobat Pro</span>
              <span class="rating">⭐⭐⭐⭐⭐</span>
            </div>
            <div class="tool-item">
              <span class="tool-name">iLovePDF</span>
              <span class="rating">⭐⭐⭐⭐</span>
            </div>
            <div class="tool-item">
              <span class="tool-name">Smallpdf</span>
              <span class="rating">⭐⭐⭐⭐</span>
            </div>
          </div>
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
const mode = ref('pdf-to')
const selectedFormat = ref('')
const fileInput = ref(null)
const selectedFile = ref(null)
const fileInfo = ref(null)
const loading = ref(false)
const result = ref('')

const triggerFileInput = () => fileInput.value?.click()

const handleFileSelect = (event) => {
  const file = event.target.files[0]
  if (file) {
    selectedFile.value = file
    fileInfo.value = { name: file.name, size: formatFileSize(file.size) }
    result.value = ''
    $message.success('文件已选择')
  }
}

const selectFormat = (format) => {
  selectedFormat.value = format
  fileInfo.value = null
  result.value = ''
  $message.success(`已选择：${getFormatName(format)}`)
}

const getFormatName = (format) => {
  const names = {
    'word': 'Word (.docx)',
    'excel': 'Excel (.xlsx)',
    'ppt': 'PPT (.pptx)',
    'image': '图片 (JPG/PNG)',
    'word-to-pdf': 'Word 转 PDF',
    'image-to-pdf': '图片转 PDF'
  }
  return names[format] || format
}

// 调用后端 API 进行转换
const convertPdf = async () => {
  if (!selectedFile.value || !selectedFormat.value) {
    $message.warning('请选择文件和目标格式')
    return
  }
  
  loading.value = true
  result.value = ''
  
  try {
    let response
    let downloadName
    
    // 根据模式调用不同的 API
    if (mode.value === 'pdf-to') {
      if (selectedFormat.value === 'image') {
        // PDF 转图片
        response = await pdfToolsApi.pdfToImage(selectedFile.value, 1, 'png')
        downloadName = `converted_${selectedFile.value.name.replace(/\.pdf$/i, '.png')}`
      } else if (selectedFormat.value === 'word') {
        // PDF 转 Word
        response = await pdfToolsApi.pdfToWord(selectedFile.value)
        downloadName = selectedFile.value.name.replace(/\.pdf$/i, '.docx')
      } else if (selectedFormat.value === 'excel') {
        // PDF 转 Excel
        response = await pdfToolsApi.pdfToExcel(selectedFile.value)
        downloadName = selectedFile.value.name.replace(/\.pdf$/i, '.xlsx')
      } else if (selectedFormat.value === 'ppt') {
        // PDF 转 PPT
        response = await pdfToolsApi.pdfToPpt(selectedFile.value)
        downloadName = selectedFile.value.name.replace(/\.pdf$/i, '.pptx')
      } else {
        throw new Error(`PDF 转 ${getFormatName(selectedFormat.value)} 功能暂不支持`)
      }
    } else if (mode.value === 'to-pdf') {
      if (selectedFormat.value === 'word-to-pdf') {
        // Word 转 PDF
        response = await pdfToolsApi.wordToPdf(selectedFile.value)
        downloadName = selectedFile.value.name.replace(/\.docx?$/i, '.pdf')
      } else if (selectedFormat.value === 'image-to-pdf') {
        // 图片转 PDF 功能暂不支持
        throw new Error(`${getFormatName(selectedFormat.value)} 功能需要配置后端环境`)
      } else {
        throw new Error(`${getFormatName(selectedFormat.value)} 转 PDF 功能需要配置后端环境`)
      }
    }
    
    // 创建下载链接
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', downloadName)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
    
    result.value = `✅ 转换完成\n\n` +
      `源文件：${selectedFile.value.name}\n` +
      `目标格式：${getFormatName(selectedFormat.value)}\n` +
      `输出文件：${downloadName}\n\n` +
      `💡 提示：文件已自动下载`
    
    loading.value = false
    $message.success('转换完成并已下载')
  } catch (error) {
    loading.value = false
    console.error('转换失败:', error)
    
    // 如果后端未实现，显示友好提示
    if (error.response?.status === 501 || error.message.includes('需要配置')) {
      result.value = `⚠️ 功能配置中\n\n` +
        `${error.message || '此功能需要安装相应的转换库'}。\n\n` +
        `请联系管理员配置后端环境，或使用以下在线工具：\n` +
        `• iLovePDF - https://www.ilovepdf.com\n` +
        `• Smallpdf - https://smallpdf.com\n` +
        `• Adobe Acrobat - 专业 PDF 编辑软件`
      $message.warning('后端功能尚未配置，请查看替代方案')
    } else {
      result.value = `❌ 转换失败\n\n错误信息：${error.message || '未知错误'}`
      $message.error('转换失败')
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
.card { background: white; border: 1px solid #e4e7ed; border-radius: 8px; padding: 24px; }
.section-title { font-size: 18px; font-weight: 600; color: #303133; margin-bottom: 20px; }
.conversion-tabs { display: flex; gap: 12px; margin-bottom: 24px; }
.tab-btn { flex: 1; padding: 12px; border: 2px solid #e4e7ed; border-radius: 8px; background: white; cursor: pointer; font-size: 14px; font-weight: 600; transition: all 0.2s ease; }
.tab-btn.active { border-color: #7c3aed; background: #f5f3ff; color: #7c3aed; }
.format-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 16px; margin-bottom: 24px; }
.format-option { border: 2px solid #e4e7ed; border-radius: 8px; padding: 20px; text-align: center; cursor: pointer; transition: all 0.2s ease; }
.format-option:hover { border-color: #7c3aed; transform: translateY(-4px); box-shadow: 0 4px 12px rgba(124, 58, 237, 0.15); }
.format-icon { font-size: 40px; margin-bottom: 8px; }
.format-name { font-size: 14px; font-weight: 600; color: #303133; }
.upload-section { margin-top: 24px; padding-top: 24px; border-top: 2px solid #f0f0f0; }
.drop-zone { border: 2px dashed #dcdfe6; border-radius: 8px; padding: 40px; text-align: center; cursor: pointer; transition: all 0.3s ease; background: #fafafa; }
.drop-zone:hover { border-color: #7c3aed; background: #f5f3ff; }
.drop-icon { font-size: 48px; margin-bottom: 12px; }
.drop-zone p { color: #606266; }
.file-info { background: #f5f7fa; padding: 16px; border-radius: 8px; margin-top: 16px; }
.file-info p { margin: 8px 0; color: #606266; font-size: 14px; }
.mt-16 { margin-top: 16px; }
.btn { padding: 12px 24px; border: none; border-radius: 8px; cursor: pointer; font-size: 14px; font-weight: 500; transition: all 0.2s ease; }
.btn:disabled { opacity: 0.6; cursor: not-allowed; }
.btn-primary { background: #7c3aed; color: white; }
.btn-primary:hover:not(:disabled) { background: #6d28d9; transform: translateY(-2px); box-shadow: 0 4px 12px rgba(124, 58, 237, 0.3); }
.result-area { background: #f5f7fa; border: 1px solid #e4e7ed; border-radius: 8px; padding: 20px; margin-top: 24px; }
.result-area h4 { font-size: 16px; font-weight: 600; margin-bottom: 12px; color: #303133; }
.result-area pre { font-family: 'Courier New', monospace; font-size: 14px; line-height: 1.8; color: #303133; white-space: pre-wrap; }
.recommendations { margin-top: 24px; padding-top: 24px; border-top: 2px solid #f0f0f0; }
.recommendations h4 { font-size: 16px; font-weight: 600; margin-bottom: 12px; color: #303133; }
.tool-list { display: flex; flex-direction: column; gap: 8px; }
.tool-item { display: flex; justify-content: space-between; padding: 12px; background: #f5f7fa; border-radius: 6px; }
.tool-name { font-weight: 600; color: #303133; }
.rating { color: #f59e0b; }
.spinner { display: inline-block; width: 16px; height: 16px; border: 2px solid rgba(255, 255, 255, 0.3); border-top-color: white; border-radius: 50%; animation: spin 0.6s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
</style>
