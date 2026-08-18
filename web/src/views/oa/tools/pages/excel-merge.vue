<template>
  <CommonPage show-footer title="Excel 文件合并">
    <div class="tool-container">
      <div class="info-card">
        <p>📊 合并多个 Excel 文件，支持多工作表模式或数据行合并模式</p>
      </div>

      <div class="card">
        <div class="drop-zone" @click="triggerFileInput">
          <div class="drop-icon">📊</div>
          <p>点击选择多个 Excel 文件（.xlsx）</p>
          <input ref="fileInput" type="file" accept=".xlsx" multiple style="display:none" @change="handleFileSelect">
        </div>

        <div v-if="files.length > 0" class="config-panel">
          <h4>已选择 {{ files.length }} 个文件</h4>
          <div v-for="(file, idx) in files" :key="idx" class="file-item">
            <span class="file-index">{{ idx + 1 }}</span>
            <span class="file-name">{{ file.name }}</span>
            <span class="file-size">{{ formatSize(file.size) }}</span>
            <button class="remove-btn" @click="removeFile(idx)">✕</button>
          </div>

          <div class="form-group mt-16">
            <label class="form-label">合并模式</label>
            <div class="mode-buttons">
              <button class="mode-btn" :class="{ active: mode === 'sheets' }" @click="mode = 'sheets'">
                📑 多工作表模式<br><small>每个文件作为独立工作表</small>
              </button>
              <button class="mode-btn" :class="{ active: mode === 'rows' }" @click="mode = 'rows'">
                📊 数据行合并模式<br><small>所有数据合并到同一表</small>
              </button>
            </div>
          </div>

          <div class="action-buttons">
            <button class="btn btn-secondary" @click="clearFiles">清空列表</button>
            <button class="btn btn-primary" @click="mergeFiles" :disabled="files.length < 2 || loading">
              <span v-if="loading" class="spinner"></span>
              🚀 开始合并
            </button>
          </div>
        </div>

        <div v-if="result" class="result-area">
          <h4>合并结果</h4>
          <pre>{{ result }}</pre>
        </div>

        <div class="tips-section">
          <h4>💡 使用说明</h4>
          <ul>
            <li><strong>多工作表模式：</strong>每个文件作为独立工作表，按文件名命名</li>
            <li><strong>数据行合并模式：</strong>所有文件首张表数据合并到同一工作表</li>
            <li>数据行合并模式会自动去除重复表头</li>
            <li>仅支持 .xlsx 格式</li>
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
const files = ref([])
const mode = ref('sheets')
const loading = ref(false)
const result = ref('')

const triggerFileInput = () => fileInput.value?.click()

const handleFileSelect = (e) => {
  const selected = Array.from(e.target.files)
  for (const file of selected) {
    if (!file.name.toLowerCase().endsWith('.xlsx')) {
      $message.warning(`${file.name} 不是 .xlsx 格式，已跳过`)
      continue
    }
    files.value.push(file)
  }
  result.value = ''
  e.target.value = ''
}

const removeFile = (idx) => {
  files.value.splice(idx, 1)
}

const clearFiles = () => {
  files.value = []
  result.value = ''
}

const formatSize = (bytes) => {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB'
  return (bytes / 1024 / 1024).toFixed(2) + ' MB'
}

const mergeFiles = async () => {
  if (files.value.length < 2) {
    return $message.warning('至少需要 2 个 Excel 文件')
  }
  loading.value = true
  result.value = ''
  try {
    const response = await pdfToolsApi.mergeExcelFiles(files.value, mode.value)
    const blob = new Blob([response.data], {
      type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = 'merged.xlsx'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)

    const modeText = mode.value === 'sheets' ? '多工作表' : '数据行合并'
    result.value = `✅ 合并完成\n\n` +
      `合并文件数：${files.value.length}\n` +
      `合并模式：${modeText}\n` +
      `输出文件：merged.xlsx\n` +
      `文件大小：${formatSize(blob.size)}\n\n` +
      `💡 文件已自动下载`
    $message.success('Excel 合并完成')
  } catch (error) {
    console.error('合并失败:', error)
    $message.error(error.response?.data?.detail || '合并失败')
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
.file-item { display: flex; align-items: center; padding: 12px; background: white; border: 1px solid #e4e7ed; border-radius: 6px; margin-bottom: 8px; font-size: 14px; }
.file-index { display: inline-flex; align-items: center; justify-content: center; width: 28px; height: 28px; background: #7c3aed; color: white; border-radius: 50%; font-weight: 600; margin-right: 12px; }
.file-name { flex: 1; color: #303133; }
.file-size { color: #909399; margin-right: 12px; }
.remove-btn { width: 28px; height: 28px; border: none; background: transparent; color: #f56c6c; cursor: pointer; font-size: 16px; border-radius: 4px; }
.remove-btn:hover { background: #fef0f0; }
.form-group { margin-bottom: 16px; }
.form-label { display: block; margin-bottom: 8px; font-size: 14px; color: #606266; font-weight: 500; }
.mode-buttons { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.mode-btn { padding: 14px; border: 2px solid #e4e7ed; border-radius: 8px; background: white; cursor: pointer; font-size: 14px; font-weight: 600; transition: all 0.2s ease; text-align: center; line-height: 1.6; }
.mode-btn small { display: block; font-size: 12px; color: #909399; margin-top: 4px; font-weight: normal; }
.mode-btn.active { border-color: #7c3aed; background: #f5f3ff; color: #7c3aed; }
.action-buttons { display: flex; gap: 12px; margin-top: 16px; }
.result-area { background: #f5f7fa; border: 1px solid #e4e7ed; border-radius: 8px; padding: 20px; margin-top: 24px; }
.result-area h4 { font-size: 16px; font-weight: 600; margin-bottom: 12px; }
.result-area pre { font-family: 'Courier New', monospace; font-size: 14px; line-height: 1.8; white-space: pre-wrap; }
.tips-section { margin-top: 24px; padding-top: 24px; border-top: 2px solid #f0f0f0; }
.tips-section h4 { font-size: 16px; font-weight: 600; margin-bottom: 12px; }
.tips-section ul { list-style: none; padding: 0; }
.tips-section li { padding: 6px 0; color: #606266; font-size: 14px; }
.tips-section strong { color: #303133; }
.btn { padding: 12px 24px; border: none; border-radius: 8px; cursor: pointer; font-size: 14px; font-weight: 500; }
.btn:disabled { opacity: 0.6; cursor: not-allowed; }
.btn-primary { background: #7c3aed; color: white; }
.btn-primary:hover:not(:disabled) { background: #6d28d9; }
.btn-secondary { background: white; color: #606266; border: 1px solid #dcdfe6; }
.btn-secondary:hover:not(:disabled) { background: #f5f7fa; }
.mt-16 { margin-top: 16px; }
.spinner { display: inline-block; width: 16px; height: 16px; border: 2px solid rgba(255,255,255,0.3); border-top-color: white; border-radius: 50%; animation: spin 0.6s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
</style>
