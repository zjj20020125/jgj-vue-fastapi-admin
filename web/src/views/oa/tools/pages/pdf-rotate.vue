<template>
  <CommonPage show-footer title="PDF 页面旋转">
    <div class="tool-container">
      <div class="info-card">
        <p>🔄 旋转 PDF 文件的指定页面，支持 90/180/270 度旋转</p>
      </div>

      <div class="card">
        <div class="drop-zone" @click="triggerFileInput">
          <div class="drop-icon">🔄</div>
          <p>点击选择 PDF 文件</p>
          <input ref="fileInput" type="file" accept=".pdf" style="display:none" @change="handleFileSelect">
        </div>

        <div v-if="selectedFile" class="config-panel">
          <h4>旋转设置</h4>
          <div class="info-grid mb-16">
            <div><strong>文件名：</strong>{{ selectedFile.name }}</div>
            <div><strong>大小：</strong>{{ formatSize(selectedFile.size) }}</div>
          </div>

          <div class="form-group">
            <label class="form-label">页码（多个用逗号分隔，留空或 all 表示全部）</label>
            <input v-model="pageNumbers" class="form-input" placeholder="例如：1,3,5 或 all">
            <span class="form-hint">例如：1,3,5 表示旋转第1、3、5页；all 表示所有页面</span>
          </div>

          <div class="form-group">
            <label class="form-label">旋转角度</label>
            <div class="angle-buttons">
              <button class="angle-btn" :class="{ active: angle === 90 }" @click="angle = 90">
                90° <small>顺时针</small>
              </button>
              <button class="angle-btn" :class="{ active: angle === 180 }" @click="angle = 180">
                180° <small>翻转</small>
              </button>
              <button class="angle-btn" :class="{ active: angle === 270 }" @click="angle = 270">
                270° <small>逆时针</small>
              </button>
            </div>
          </div>

          <button class="btn btn-primary" @click="rotatePdf" :disabled="loading">
            <span v-if="loading" class="spinner"></span>
            🔄 开始旋转
          </button>
        </div>

        <div v-if="result" class="result-area">
          <h4>旋转结果</h4>
          <pre>{{ result }}</pre>
        </div>

        <div class="tips-section">
          <h4>💡 使用说明</h4>
          <ul>
            <li>支持指定页码旋转或全部页面旋转</li>
            <li>90° = 顺时针旋转 90 度，270° = 逆时针旋转 90 度</li>
            <li>旋转后会生成新的 PDF 文件下载</li>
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
const pageNumbers = ref('all')
const angle = ref(90)
const loading = ref(false)
const result = ref('')

const triggerFileInput = () => fileInput.value?.click()

const handleFileSelect = (e) => {
  const file = e.target.files[0]
  if (file && file.type === 'application/pdf') {
    selectedFile.value = file
    result.value = ''
  } else {
    $message.warning('请选择 PDF 文件')
  }
}

const formatSize = (bytes) => {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB'
  return (bytes / 1024 / 1024).toFixed(2) + ' MB'
}

const rotatePdf = async () => {
  if (!selectedFile.value) return
  loading.value = true
  result.value = ''
  try {
    const pages = pageNumbers.value.trim() || 'all'
    const response = await pdfToolsApi.rotatePdf(selectedFile.value, pages, angle.value)
    const blob = new Blob([response.data], { type: 'application/pdf' })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `${selectedFile.value.name.replace(/\.pdf$/i, '')}_rotated.pdf`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)

    const rotatedCount = response.headers?.['x-rotated-pages'] || '?'
    result.value = `✅ 旋转完成\n\n` +
      `文件：${selectedFile.value.name}\n` +
      `旋转页码：${pages}\n` +
      `旋转角度：${angle.value}°\n` +
      `旋转页数：${rotatedCount}\n\n` +
      `💡 文件已自动下载`
    $message.success('PDF 旋转完成')
  } catch (error) {
    console.error('旋转失败:', error)
    $message.error(error.response?.data?.detail || '旋转失败')
  } finally {
    loading.value = false
  }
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
.form-group { margin-bottom: 16px; }
.form-label { display: block; margin-bottom: 8px; font-size: 14px; color: #606266; font-weight: 500; }
.form-input { width: 100%; padding: 10px 14px; border: 1px solid #dcdfe6; border-radius: 6px; font-size: 14px; }
.form-input:focus { outline: none; border-color: #7c3aed; }
.form-hint { display: block; margin-top: 6px; font-size: 12px; color: #909399; }
.angle-buttons { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 12px; }
.angle-btn { padding: 14px; border: 2px solid #e4e7ed; border-radius: 8px; background: white; cursor: pointer; font-size: 15px; font-weight: 600; transition: all 0.2s ease; }
.angle-btn small { display: block; font-size: 12px; color: #909399; margin-top: 4px; font-weight: normal; }
.angle-btn.active { border-color: #7c3aed; background: #f5f3ff; color: #7c3aed; }
.info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; font-size: 14px; }
.result-area { background: #f5f7fa; border: 1px solid #e4e7ed; border-radius: 8px; padding: 20px; margin-top: 24px; }
.result-area h4 { font-size: 16px; font-weight: 600; margin-bottom: 12px; }
.result-area pre { font-family: 'Courier New', monospace; font-size: 14px; line-height: 1.8; white-space: pre-wrap; }
.tips-section { margin-top: 24px; padding-top: 24px; border-top: 2px solid #f0f0f0; }
.tips-section h4 { font-size: 16px; font-weight: 600; margin-bottom: 12px; }
.tips-section ul { list-style: none; padding: 0; }
.tips-section li { padding: 6px 0; color: #606266; font-size: 14px; }
.btn { padding: 12px 24px; border: none; border-radius: 8px; cursor: pointer; font-size: 14px; font-weight: 500; }
.btn:disabled { opacity: 0.6; cursor: not-allowed; }
.btn-primary { background: #7c3aed; color: white; }
.btn-primary:hover:not(:disabled) { background: #6d28d9; }
.mb-16 { margin-bottom: 16px; }
.spinner { display: inline-block; width: 16px; height: 16px; border: 2px solid rgba(255,255,255,0.3); border-top-color: white; border-radius: 50%; animation: spin 0.6s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
</style>
