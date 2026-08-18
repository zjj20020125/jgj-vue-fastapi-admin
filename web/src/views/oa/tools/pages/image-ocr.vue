<template>
  <CommonPage show-footer title="图片 OCR 文字识别">
    <div class="tool-container">
      <div class="info-card">
        <p>🔍 识别图片中的文字内容，支持中文、英文等多种语言</p>
      </div>

      <div class="card">
        <div class="drop-zone" @click="triggerFileInput">
          <div class="drop-icon">🔍</div>
          <p>点击或拖拽图片文件到此处</p>
          <input ref="fileInput" type="file" accept="image/*" style="display:none" @change="handleFileSelect">
        </div>

        <div v-if="selectedFile" class="config-panel">
          <h4>已选择文件</h4>
          <div class="info-grid mb-16">
            <div><strong>文件名：</strong>{{ selectedFile.name }}</div>
            <div><strong>大小：</strong>{{ formatSize(selectedFile.size) }}</div>
          </div>

          <div class="form-group">
            <label class="form-label">识别语言</label>
            <select v-model="lang" class="form-input">
              <option value="chi_sim+eng">简体中文 + 英文（默认）</option>
              <option value="chi_sim">仅简体中文</option>
              <option value="eng">仅英文</option>
              <option value="chi_tra">繁体中文</option>
              <option value="jpn">日文</option>
              <option value="kor">韩文</option>
              <option value="fra">法文</option>
              <option value="deu">德文</option>
            </select>
            <span class="form-hint">如需其他语言请联系管理员安装对应语言包</span>
          </div>

          <button class="btn btn-primary" @click="doOcr" :disabled="loading">
            <span v-if="loading" class="spinner"></span>
            🚀 开始识别
          </button>
        </div>

        <div v-if="result" class="result-area">
          <h4>识别结果（共 {{ result.length }} 字）</h4>
          <pre class="text-preview">{{ result.text }}</pre>
          <div class="action-buttons mt-16">
            <button class="btn btn-secondary" @click="copyText">📋 复制文本</button>
            <button class="btn btn-primary" @click="downloadTxt">⬇️ 下载 TXT</button>
          </div>
        </div>

        <div class="tips-section">
          <h4>💡 使用说明</h4>
          <ul>
            <li>支持 PNG、JPG、JPEG、BMP、TIFF 等常见图片格式</li>
            <li>图片越清晰、文字越规整，识别准确率越高</li>
            <li>需要系统已安装 Tesseract OCR 引擎及对应语言包</li>
            <li>扫描版 PDF 请先转换为图片再进行 OCR 识别</li>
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
const lang = ref('chi_sim+eng')
const loading = ref(false)
const result = ref(null)

const triggerFileInput = () => fileInput.value?.click()

const handleFileSelect = (e) => {
  const file = e.target.files[0]
  if (file && file.type.startsWith('image/')) {
    selectedFile.value = file
    result.value = null
  } else {
    $message.warning('请选择图片文件')
  }
}

const formatSize = (bytes) => {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB'
  return (bytes / 1024 / 1024).toFixed(2) + ' MB'
}

const doOcr = async () => {
  if (!selectedFile.value) return
  loading.value = true
  result.value = null
  try {
    const res = await pdfToolsApi.ocrImage(selectedFile.value, lang.value)
    const data = res.data || res
    result.value = {
      text: data.text || '',
      length: data.length || 0,
    }
    $message.success(`识别完成，共 ${result.value.length} 字`)
  } catch (error) {
    console.error('OCR 失败:', error)
    $message.error(error.response?.data?.detail || 'OCR 识别失败')
  } finally {
    loading.value = false
  }
}

const copyText = () => {
  if (!result.value?.text) return
  navigator.clipboard.writeText(result.value.text).then(() => {
    $message.success('已复制到剪贴板')
  }).catch(() => {
    $message.error('复制失败')
  })
}

const downloadTxt = () => {
  if (!result.value?.text) return
  const blob = new Blob([result.value.text], { type: 'text/plain;charset=utf-8' })
  const url = window.URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `${selectedFile.value.name.replace(/\.[^.]+$/, '')}_OCR.txt`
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
.drop-zone:hover { border-color: #7c3aed; background: #f5f3ff; }
.drop-icon { font-size: 48px; margin-bottom: 12px; }
.drop-zone p { color: #606266; }
.config-panel { margin-top: 24px; padding: 20px; background: #f5f7fa; border-radius: 8px; }
.config-panel h4 { font-size: 16px; font-weight: 600; margin-bottom: 16px; }
.info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; font-size: 14px; }
.form-group { margin-bottom: 16px; }
.form-label { display: block; margin-bottom: 8px; font-size: 14px; color: #606266; font-weight: 500; }
.form-input { width: 100%; padding: 10px 14px; border: 1px solid #dcdfe6; border-radius: 6px; font-size: 14px; background: white; }
.form-input:focus { outline: none; border-color: #7c3aed; }
.form-hint { display: block; margin-top: 6px; font-size: 12px; color: #909399; }
.result-area { background: #f5f7fa; border: 1px solid #e4e7ed; border-radius: 8px; padding: 20px; margin-top: 24px; }
.result-area h4 { font-size: 16px; font-weight: 600; margin-bottom: 12px; }
.text-preview { max-height: 400px; overflow-y: auto; background: white; padding: 16px; border-radius: 6px; font-family: 'Courier New', monospace; font-size: 13px; line-height: 1.7; white-space: pre-wrap; word-break: break-all; border: 1px solid #e4e7ed; }
.action-buttons { display: flex; gap: 12px; }
.tips-section { margin-top: 24px; padding-top: 24px; border-top: 2px solid #f0f0f0; }
.tips-section h4 { font-size: 16px; font-weight: 600; margin-bottom: 12px; }
.tips-section ul { list-style: none; padding: 0; }
.tips-section li { padding: 6px 0; color: #606266; font-size: 14px; }
.btn { padding: 12px 24px; border: none; border-radius: 8px; cursor: pointer; font-size: 14px; font-weight: 500; }
.btn:disabled { opacity: 0.6; cursor: not-allowed; }
.btn-primary { background: #7c3aed; color: white; }
.btn-primary:hover:not(:disabled) { background: #6d28d9; }
.btn-secondary { background: white; color: #7c3aed; border: 1px solid #7c3aed; }
.btn-secondary:hover:not(:disabled) { background: #f5f3ff; }
.mt-16 { margin-top: 16px; }
.mb-16 { margin-bottom: 16px; }
.spinner { display: inline-block; width: 16px; height: 16px; border: 2px solid rgba(255,255,255,0.3); border-top-color: white; border-radius: 50%; animation: spin 0.6s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
</style>
