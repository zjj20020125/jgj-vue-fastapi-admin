<template>
  <CommonPage show-footer title="二维码生成器">
    <div class="tool-container">
      <el-card class="tool-card">
        <template #header>
          <div class="card-header">
            <span>📱 二维码生成器</span>
            <el-tag type="primary" size="small">支持 PNG/SVG</el-tag>
          </div>
        </template>
        <div class="tool-content">
          <div class="form-group">
            <label class="form-label">二维码内容</label>
            <el-input
              v-model="qrText"
              type="textarea"
              :rows="4"
              placeholder="请输入要生成二维码的文本内容、网址等..."
              maxlength="2000"
              show-word-limit
            />
          </div>
          <div class="options-row">
            <div class="form-group">
              <label class="form-label">图片格式</label>
              <el-select v-model="qrFormat">
                <el-option label="PNG (位图)" value="png" />
                <el-option label="SVG (矢量图)" value="svg" />
              </el-select>
            </div>
            <div class="form-group" v-if="qrFormat === 'png'">
              <label class="form-label">图片大小</label>
              <el-select v-model="qrSize">
                <el-option label="200 x 200" :value="200" />
                <el-option label="300 x 300" :value="300" />
                <el-option label="500 x 500" :value="500" />
                <el-option label="800 x 800" :value="800" />
              </el-select>
            </div>
            <div class="form-group">
              <label class="form-label">容错级别</label>
              <el-select v-model="qrLevel">
                <el-option label="L - 低 (7%)" value="L" />
                <el-option label="M - 中 (15%)" value="M" />
                <el-option label="Q - 高 (25%)" value="Q" />
                <el-option label="H - 最高 (30%)" value="H" />
              </el-select>
            </div>
          </div>
          <div class="action-buttons">
            <el-button type="primary" @click="generateQR" :loading="loading" :disabled="!qrText.trim()">
              生成二维码
            </el-button>
            <el-button @click="clearAll">清空</el-button>
          </div>
        </div>
      </el-card>

      <el-card v-if="qrImageUrl" class="result-card">
        <template #header>
          <span>🎨 生成结果</span>
        </template>
        <div class="qr-result">
          <div class="qr-image-wrapper">
            <img v-if="qrFormat === 'png'" :src="qrImageUrl" :width="qrSize" :height="qrSize" alt="QR Code" />
            <div v-else class="svg-wrapper" v-html="qrSvgContent"></div>
          </div>
          <div class="qr-info">
            <p><strong>内容：</strong>{{ qrText }}</p>
            <p><strong>格式：</strong>{{ qrFormat.toUpperCase() }}</p>
            <p><strong>容错：</strong>{{ qrLevel }}</p>
            <div class="qr-actions">
              <el-button type="primary" @click="downloadQR">下载二维码</el-button>
              <el-button @click="copyImageUrl">复制图片</el-button>
            </div>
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
import { request } from '@/utils'

const qrText = ref('https://github.com')
const qrFormat = ref('png')
const qrSize = ref(300)
const qrLevel = ref('M')
const qrImageUrl = ref('')
const qrSvgContent = ref('')
const loading = ref(false)

const generateQR = async () => {
  if (!qrText.value.trim()) {
    ElMessage.warning('请输入二维码内容')
    return
  }

  loading.value = true
  qrImageUrl.value = ''
  qrSvgContent.value = ''

  try {
    const response = await request.get('/tools/common/qrcode', {
      params: {
        text: qrText.value,
        size: qrSize.value,
        error_correction: qrLevel.value,
        format: qrFormat.value
      },
      responseType: 'blob',
      timeout: 30000
    })

    if (qrFormat.value === 'svg') {
      const text = await response.data.text()
      qrSvgContent.value = text
      qrImageUrl.value = 'data:image/svg+xml;base64,' + btoa(unescape(encodeURIComponent(text)))
    } else {
      const blob = new Blob([response.data], { type: 'image/png' })
      qrImageUrl.value = URL.createObjectURL(blob)
    }

    ElMessage.success('二维码生成成功')
  } catch (error) {
    console.error('生成失败:', error)
    const msg = error.response?.data?.detail || error.message || '未知错误'
    ElMessage.error('生成失败: ' + msg)
  } finally {
    loading.value = false
  }
}

const downloadQR = () => {
  if (!qrImageUrl.value) return
  const link = document.createElement('a')
  link.href = qrImageUrl.value
  link.download = `qrcode_${Date.now()}.${qrFormat.value}`
  link.click()
  ElMessage.success('开始下载')
}

const copyImageUrl = () => {
  if (!qrImageUrl.value) return
  navigator.clipboard.writeText(qrImageUrl.value)
  ElMessage.success('图片链接已复制')
}

const clearAll = () => {
  qrText.value = ''
  qrImageUrl.value = ''
  qrSvgContent.value = ''
}
</script>

<style scoped>
.tool-container {
  max-width: 900px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
}

.tool-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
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

.options-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 16px;
}

.action-buttons {
  display: flex;
  gap: 8px;
}

.result-card {
  margin-top: 20px;
}

.qr-result {
  display: flex;
  gap: 24px;
  align-items: flex-start;
}

.qr-image-wrapper {
  display: flex;
  justify-content: center;
  align-items: center;
  background: #f5f7fa;
  border-radius: 8px;
  padding: 16px;
  min-width: 200px;
}

.qr-image-wrapper img {
  border: 1px solid #e4e7ed;
  border-radius: 4px;
}

.svg-wrapper svg {
  max-width: 300px;
  height: auto;
}

.qr-info {
  flex: 1;
  line-height: 1.8;
  color: #606266;
}

.qr-info p {
  margin: 4px 0;
  word-break: break-all;
}

.qr-actions {
  margin-top: 12px;
  display: flex;
  gap: 8px;
}
</style>
