<template>
  <CommonPage show-footer title="JSON 格式化工具">
    <div class="tool-container">
      <div class="info-card">
        <p>🔧 JSON 格式化、压缩、校验工具</p>
      </div>

      <div class="card">
        <div class="form-group">
          <label class="form-label">输入 JSON 文本</label>
          <textarea v-model="inputText" class="form-textarea" placeholder='{"name":"JSON 格式化工具","version":"1.0","features":["格式化","压缩","校验"]}'></textarea>
        </div>

        <div class="options-row">
          <div class="form-group">
            <label class="form-label">操作</label>
            <div class="action-buttons">
              <button class="action-btn" :class="{ active: action === 'format' }" @click="action = 'format'">美化</button>
              <button class="action-btn" :class="{ active: action === 'minify' }" @click="action = 'minify'">压缩</button>
              <button class="action-btn" :class="{ active: action === 'validate' }" @click="action = 'validate'">校验</button>
            </div>
          </div>
          <div v-if="action !== 'minify'" class="form-group">
            <label class="form-label">缩进</label>
            <select v-model.number="indent" class="form-select">
              <option :value="2">2 空格</option>
              <option :value="4">4 空格</option>
              <option :value="0">无缩进（压缩）</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">排序</label>
            <label class="checkbox-label">
              <input type="checkbox" v-model="sortKeys"> 按 key 排序
            </label>
          </div>
        </div>

        <div class="action-buttons mt-16">
          <button class="btn btn-primary" @click="processJson" :disabled="loading || !inputText">
            <span v-if="loading" class="spinner"></span>
            🚀 执行
          </button>
          <button class="btn btn-secondary" @click="clearAll">清空</button>
          <button class="btn btn-secondary" @click="loadSample">载入示例</button>
        </div>

        <div v-if="result" class="result-area" :class="{ 'error': !result.valid }">
          <h4>
            <span v-if="result.valid">✅ 处理结果</span>
            <span v-else>❌ 错误信息</span>
          </h4>
          <div v-if="result.valid" class="info-grid mb-12">
            <div><strong>字符数：</strong>{{ result.length }}</div>
            <div><strong>原字符数：</strong>{{ result.originalLength }}</div>
          </div>
          <pre class="text-preview">{{ result.valid ? result.result : result.error }}</pre>
          <div v-if="result.valid" class="action-buttons mt-16">
            <button class="btn btn-secondary" @click="copyResult">📋 复制结果</button>
            <button class="btn btn-secondary" @click="useAsInput">⬆️ 用作输入</button>
          </div>
        </div>

        <div class="tips-section">
          <h4>💡 使用说明</h4>
          <ul>
            <li><strong>美化：</strong>将 JSON 文本格式化为易读的多行结构</li>
            <li><strong>压缩：</strong>移除所有空白字符，最小化 JSON 体积</li>
            <li><strong>校验：</strong>仅检查 JSON 是否合法，不输出结果</li>
            <li>支持中文字符，不会转为 \uXXXX 转义</li>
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
const inputText = ref('')
const action = ref('format')
const indent = ref(2)
const sortKeys = ref(false)
const loading = ref(false)
const result = ref(null)

const processJson = async () => {
  if (!inputText.value.trim()) {
    return $message.warning('请输入 JSON 文本')
  }
  loading.value = true
  try {
    const res = await pdfToolsApi.formatJson(
      inputText.value,
      action.value,
      indent.value,
      sortKeys.value
    )
    const data = res.data || res
    if (data.code === 200) {
      if (action.value === 'validate') {
        result.value = {
          valid: true,
          result: '✅ JSON 格式合法',
          length: 0,
          originalLength: inputText.value.length,
        }
      } else {
        result.value = {
          valid: true,
          result: data.data.result,
          length: data.data.length,
          originalLength: data.data.originalLength,
        }
      }
      $message.success('处理完成')
    } else {
      result.value = {
        valid: false,
        error: data.msg || data.data?.error || '处理失败',
      }
      $message.warning('JSON 解析失败')
    }
  } catch (error) {
    console.error('处理失败:', error)
    $message.error(error.response?.data?.detail || '处理失败')
  } finally {
    loading.value = false
  }
}

const clearAll = () => {
  inputText.value = ''
  result.value = null
}

const loadSample = () => {
  inputText.value = JSON.stringify({
    name: "办公文档处理工具",
    version: "1.0.0",
    features: ["PDF工具", "Word工具", "Excel工具", "通用工具"],
    config: {
      maxFileSize: "50MB",
      supportedFormats: ["pdf", "docx", "xlsx", "csv", "txt"]
    },
    statistics: {
      totalTools: 20,
      activeUsers: 156,
      lastUpdate: "2026-08-07"
    }
  })
  result.value = null
}

const copyResult = () => {
  if (!result.value?.result) return
  navigator.clipboard.writeText(result.value.result).then(() => {
    $message.success('已复制到剪贴板')
  }).catch(() => {
    $message.error('复制失败')
  })
}

const useAsInput = () => {
  if (!result.value?.result) return
  inputText.value = result.value.result
  result.value = null
}
</script>

<style scoped>
.tool-container { max-width: 1000px; margin: 0 auto; }
.info-card { background: #f0f9ff; border-left: 4px solid #7c3aed; padding: 16px; border-radius: 8px; margin-bottom: 24px; color: #303133; }
.card { background: white; border: 1px solid #e4e7ed; border-radius: 8px; padding: 24px; }
.form-group { margin-bottom: 16px; }
.form-label { display: block; margin-bottom: 8px; font-size: 14px; color: #606266; font-weight: 500; }
.form-textarea { width: 100%; min-height: 200px; padding: 12px; border: 1px solid #dcdfe6; border-radius: 6px; font-family: 'Courier New', monospace; font-size: 13px; line-height: 1.6; resize: vertical; }
.form-textarea:focus { outline: none; border-color: #7c3aed; }
.form-select { padding: 8px 12px; border: 1px solid #dcdfe6; border-radius: 6px; font-size: 14px; background: white; }
.options-row { display: grid; grid-template-columns: 2fr 1fr 1fr; gap: 16px; align-items: end; }
.action-buttons { display: flex; gap: 12px; flex-wrap: wrap; }
.action-btn { padding: 8px 16px; border: 1px solid #dcdfe6; border-radius: 6px; background: white; cursor: pointer; font-size: 14px; }
.action-btn.active { border-color: #7c3aed; background: #f5f3ff; color: #7c3aed; font-weight: 600; }
.checkbox-label { display: flex; align-items: center; gap: 6px; font-size: 14px; color: #606266; cursor: pointer; }
.result-area { background: #f5f7fa; border: 1px solid #e4e7ed; border-radius: 8px; padding: 20px; margin-top: 24px; }
.result-area.error { background: #fef0f0; border-color: #f56c6c; }
.result-area h4 { font-size: 16px; font-weight: 600; margin-bottom: 12px; }
.info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; font-size: 14px; }
.text-preview { max-height: 400px; overflow-y: auto; background: white; padding: 16px; border-radius: 6px; font-family: 'Courier New', monospace; font-size: 13px; line-height: 1.7; white-space: pre-wrap; word-break: break-all; border: 1px solid #e4e7ed; }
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
.mb-12 { margin-bottom: 12px; }
.spinner { display: inline-block; width: 16px; height: 16px; border: 2px solid rgba(255,255,255,0.3); border-top-color: white; border-radius: 50%; animation: spin 0.6s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
</style>
