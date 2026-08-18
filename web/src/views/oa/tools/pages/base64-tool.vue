<template>
  <CommonPage show-footer title="Base64 编解码">
    <div class="tool-container">
      <el-card class="tool-card">
        <template #header>
          <div class="card-header">
            <span>🔐 Base64 编解码</span>
            <el-tag type="primary" size="small">支持文本编解码</el-tag>
          </div>
        </template>
        <div class="tool-content">
          <div class="mode-switch">
            <el-radio-group v-model="mode">
              <el-radio-button value="encode">编码 (文本 → Base64)</el-radio-button>
              <el-radio-button value="decode">解码 (Base64 → 文本)</el-radio-button>
            </el-radio-group>
          </div>

          <div class="form-group">
            <label class="form-label">{{ mode === 'encode' ? '输入文本' : '输入 Base64 字符串' }}</label>
            <el-input
              v-model="inputText"
              type="textarea"
              :rows="6"
              :placeholder="mode === 'encode' ? '输入要编码的文本...' : '输入要解码的 Base64 字符串...'"
            />
          </div>

          <div class="action-buttons">
            <el-button type="primary" @click="process" :disabled="!inputText.trim()">
              {{ mode === 'encode' ? '编码' : '解码' }}
            </el-button>
            <el-button @click="swap" :disabled="!outputText">结果 ↔ 输入</el-button>
            <el-button @click="clearAll">清空</el-button>
          </div>

          <div v-if="errorMsg" class="error-msg">
            <el-alert type="error" :closable="false">{{ errorMsg }}</el-alert>
          </div>
        </div>
      </el-card>

      <el-card v-if="outputText" class="result-card">
        <template #header>
          <div class="card-header">
            <span>📋 处理结果</span>
            <el-button size="small" @click="copyOutput">复制结果</el-button>
          </div>
        </template>
        <div class="output-area">
          <pre class="output-content">{{ outputText }}</pre>
          <div class="output-meta">
            <span>长度：{{ outputText.length }}</span>
            <span v-if="mode === 'encode'">原始：{{ inputText.length }} 字符</span>
          </div>
        </div>
      </el-card>
    </div>
  </CommonPage>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import CommonPage from '@/components/page/CommonPage.vue'

const mode = ref('encode')
const inputText = ref('')
const outputText = ref('')
const errorMsg = ref('')

const process = () => {
  errorMsg.value = ''
  if (!inputText.value.trim()) {
    ElMessage.warning('请输入内容')
    return
  }

  try {
    if (mode.value === 'encode') {
      // 编码：文本 → Base64（支持中文）
      outputText.value = btoa(unescape(encodeURIComponent(inputText.value)))
    } else {
      // 解码：Base64 → 文本
      const decoded = decodeURIComponent(escape(atob(inputText.value.trim())))
      outputText.value = decoded
    }
    ElMessage.success(mode.value === 'encode' ? '编码成功' : '解码成功')
  } catch (e) {
    errorMsg.value = mode.value === 'decode'
      ? '无效的 Base64 字符串，请检查输入格式'
      : '编码失败：' + e.message
    ElMessage.error('处理失败')
  }
}

const swap = () => {
  inputText.value = outputText.value
  outputText.value = ''
  errorMsg.value = ''
}

const clearAll = () => {
  inputText.value = ''
  outputText.value = ''
  errorMsg.value = ''
}

const copyOutput = () => {
  if (!outputText.value) return
  navigator.clipboard.writeText(outputText.value)
  ElMessage.success('已复制结果到剪贴板')
}
</script>

<style scoped>
.tool-container {
  max-width: 900px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.tool-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.mode-switch {
  display: flex;
  justify-content: center;
  margin-bottom: 8px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-label {
  font-size: 14px;
  font-weight: 500;
  color: #606266;
}

.action-buttons {
  display: flex;
  gap: 8px;
}

.error-msg {
  margin-top: 8px;
}

.result-card {
  margin-top: 20px;
}

.output-area {
  background: #f5f7fa;
  border-radius: 8px;
  padding: 16px;
}

.output-content {
  white-space: pre-wrap;
  word-break: break-all;
  font-family: 'Courier New', monospace;
  font-size: 14px;
  line-height: 1.6;
  color: #303133;
  margin: 0;
  max-height: 300px;
  overflow-y: auto;
}

.output-meta {
  margin-top: 8px;
  display: flex;
  gap: 16px;
  color: #909399;
  font-size: 12px;
}
</style>
