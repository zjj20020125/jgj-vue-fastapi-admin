<template>
  <CommonPage show-footer title="PDF 元数据编辑">
    <div class="tool-container">
      <div class="info-card">
        <p>📝 查看/编辑 PDF 文档的元数据信息（标题、作者、主题等）</p>
      </div>

      <div class="card">
        <div class="drop-zone" @click="triggerFileInput">
          <div class="drop-icon">📝</div>
          <p>点击选择 PDF 文件</p>
          <input ref="fileInput" type="file" accept=".pdf" style="display:none" @change="handleFileSelect">
        </div>

        <div v-if="selectedFile" class="config-panel">
          <h4>文件信息</h4>
          <div class="info-grid mb-16">
            <div><strong>文件名：</strong>{{ selectedFile.name }}</div>
            <div><strong>大小：</strong>{{ formatSize(selectedFile.size) }}</div>
          </div>

          <button class="btn btn-secondary mb-16" @click="loadMetadata" :disabled="loading">
            <span v-if="loading" class="spinner"></span>
            📖 读取元数据
          </button>

          <div v-if="metadata" class="form-section">
            <h4>元数据编辑</h4>
            <div class="form-group">
              <label class="form-label">标题 (Title)</label>
              <input v-model="metadata.title" class="form-input" placeholder="文档标题">
            </div>
            <div class="form-group">
              <label class="form-label">作者 (Author)</label>
              <input v-model="metadata.author" class="form-input" placeholder="作者">
            </div>
            <div class="form-group">
              <label class="form-label">主题 (Subject)</label>
              <input v-model="metadata.subject" class="form-input" placeholder="主题">
            </div>
            <div class="form-group">
              <label class="form-label">关键词 (Keywords)</label>
              <input v-model="metadata.keywords" class="form-input" placeholder="多个关键词用逗号分隔">
            </div>
            <div class="form-group">
              <label class="form-label">创建者 (Creator)</label>
              <input v-model="metadata.creator" class="form-input" placeholder="创建程序">
            </div>

            <div class="readonly-info">
              <div><strong>页面数：</strong>{{ metadata.pageCount }}</div>
              <div><strong>生产工具：</strong>{{ metadata.producer || '-' }}</div>
              <div><strong>创建日期：</strong>{{ metadata.creationDate || '-' }}</div>
              <div><strong>修改日期：</strong>{{ metadata.modDate || '-' }}</div>
            </div>

            <button class="btn btn-primary mt-16" @click="saveMetadata" :disabled="loading">
              <span v-if="loading" class="spinner"></span>
              💾 保存并下载
            </button>
          </div>
        </div>

        <div class="tips-section">
          <h4>💡 使用说明</h4>
          <ul>
            <li>点击"读取元数据"获取当前 PDF 的元信息</li>
            <li>编辑后点击"保存并下载"生成新 PDF 文件</li>
            <li>页面数、生产工具等只读信息不可修改</li>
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
const metadata = ref(null)
const loading = ref(false)

const triggerFileInput = () => fileInput.value?.click()

const handleFileSelect = (e) => {
  const file = e.target.files[0]
  if (file && file.type === 'application/pdf') {
    selectedFile.value = file
    metadata.value = null
  } else {
    $message.warning('请选择 PDF 文件')
  }
}

const formatSize = (bytes) => {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB'
  return (bytes / 1024 / 1024).toFixed(2) + ' MB'
}

const loadMetadata = async () => {
  if (!selectedFile.value) return
  loading.value = true
  try {
    const res = await pdfToolsApi.getMetadata(selectedFile.value)
    metadata.value = res.data || res
    $message.success('元数据加载成功')
  } catch (error) {
    console.error('读取失败:', error)
    $message.error(error.response?.data?.detail || '读取失败')
  } finally {
    loading.value = false
  }
}

const saveMetadata = async () => {
  if (!selectedFile.value || !metadata.value) return
  loading.value = true
  try {
    const response = await pdfToolsApi.setMetadata(selectedFile.value, {
      title: metadata.value.title,
      author: metadata.value.author,
      subject: metadata.value.subject,
      keywords: metadata.value.keywords,
      creator: metadata.value.creator,
    })
    const blob = new Blob([response.data], { type: 'application/pdf' })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `${selectedFile.value.name.replace(/\.pdf$/i, '')}_meta.pdf`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
    $message.success('元数据已保存并下载')
  } catch (error) {
    console.error('保存失败:', error)
    $message.error(error.response?.data?.detail || '保存失败')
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
.info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; font-size: 14px; }
.form-section { margin-top: 20px; padding-top: 20px; border-top: 1px solid #e4e7ed; }
.form-group { margin-bottom: 16px; }
.form-label { display: block; margin-bottom: 8px; font-size: 14px; color: #606266; font-weight: 500; }
.form-input { width: 100%; padding: 10px 14px; border: 1px solid #dcdfe6; border-radius: 6px; font-size: 14px; }
.form-input:focus { outline: none; border-color: #7c3aed; }
.readonly-info { padding: 12px; background: white; border-radius: 6px; font-size: 13px; line-height: 1.8; border: 1px dashed #dcdfe6; }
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
.btn-secondary .spinner { border-color: rgba(124, 58, 237, 0.3); border-top-color: #7c3aed; }
@keyframes spin { to { transform: rotate(360deg); } }
</style>
