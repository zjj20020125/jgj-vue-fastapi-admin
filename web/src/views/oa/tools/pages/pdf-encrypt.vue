<template>
  <CommonPage show-footer title="PDF 加密水印">
    <div class="tool-container">
      <div class="info-card">
        <p>🔒 PDF 密码加密/解密，添加自定义文字水印</p>
      </div>

      <div class="card">
        <div class="function-tabs">
          <button 
            class="tab-btn" 
            :class="{ active: activeTab === 'encrypt' }"
            @click="activeTab = 'encrypt'"
          >
            🔐 加密 PDF
          </button>
          <button 
            class="tab-btn" 
            :class="{ active: activeTab === 'decrypt' }"
            @click="activeTab = 'decrypt'"
          >
            🔓 解密 PDF
          </button>
          <button 
            class="tab-btn" 
            :class="{ active: activeTab === 'watermark' }"
            @click="activeTab = 'watermark'"
          >
            💧 添加水印
          </button>
        </div>

        <!-- 加密功能 -->
        <div v-if="activeTab === 'encrypt'" class="function-panel">
          <div class="drop-zone" @click="triggerFileInput('encrypt')">
            <div class="drop-icon">🔐</div>
            <p>选择要加密的 PDF 文件</p>
            <input ref="encryptFileInput" type="file" accept=".pdf" style="display:none" @change="(e) => handleFileSelect(e, 'encrypt')">
          </div>

          <div v-if="encryptFile" class="config-panel">
            <h4>加密设置</h4>
            <div class="form-group">
              <label class="form-label">设置密码</label>
              <input v-model="encryptPassword" type="password" class="form-input" placeholder="输入密码" minlength="4" required>
              <span class="form-hint">密码长度不能少于 4 位</span>
            </div>
            <div class="form-group">
              <label class="form-label">确认密码</label>
              <input v-model="confirmPassword" type="password" class="form-input" placeholder="再次输入密码" minlength="4" required>
              <span class="form-hint">请再次输入相同的密码</span>
            </div>
            <button class="btn btn-primary" @click="encryptPdf" :disabled="!canEncrypt || loading">
              <span v-if="loading" class="spinner"></span>
              🔐 开始加密
            </button>
          </div>
        </div>

        <!-- 解密功能 -->
        <div v-if="activeTab === 'decrypt'" class="function-panel">
          <div class="drop-zone" @click="triggerFileInput('decrypt')">
            <div class="drop-icon">🔓</div>
            <p>选择要解密的 PDF 文件</p>
            <input ref="decryptFileInput" type="file" accept=".pdf" style="display:none" @change="(e) => handleFileSelect(e, 'decrypt')">
          </div>

          <div v-if="decryptFile" class="config-panel">
            <h4>解密设置</h4>
            <div class="form-group">
              <label class="form-label">输入密码</label>
              <input v-model="decryptPassword" type="password" class="form-input" placeholder="输入文件密码">
            </div>
            <button class="btn btn-primary" @click="simulateDecrypt" :disabled="!decryptPassword || loading">
              <span v-if="loading" class="spinner"></span>
              🔓 开始解密
            </button>
          </div>
        </div>

        <!-- 水印功能 -->
        <div v-if="activeTab === 'watermark'" class="function-panel">
          <div class="drop-zone" @click="triggerFileInput('watermark')">
            <div class="drop-icon">💧</div>
            <p>选择要添加水印的 PDF 文件</p>
            <input ref="watermarkFileInput" type="file" accept=".pdf" style="display:none" @change="(e) => handleFileSelect(e, 'watermark')">
          </div>

          <div v-if="watermarkFile" class="config-panel">
            <h4>水印设置</h4>
            <div class="form-group">
              <label class="form-label">水印文字</label>
              <input v-model="watermarkText" link class="form-input" placeholder="例如：机密文档">
            </div>
            <div class="form-row">
              <div class="form-group">
                <label class="form-label">透明度 (0-100)</label>
                <input v-model.number="watermarkOpacity" type="range" min="0" max="100" class="slider">
                <span>{{ watermarkOpacity }}%</span>
              </div>
              <div class="form-group">
                <label class="form-label">旋转角度</label>
                <input v-model.number="watermarkRotation" type="number" class="form-input" placeholder="45">
              </div>
            </div>
            <button class="btn btn-primary" @click="addWatermark" :disabled="!watermarkText || loading">
              <span v-if="loading" class="spinner"></span>
              💧 添加水印
            </button>
          </div>
        </div>

        <!-- 结果展示 -->
        <div v-if="result" class="result-area">
          <h4>处理结果</h4>
          <pre>{{ result }}</pre>
        </div>

        <div class="tips-section">
          <h4>💡 使用说明</h4>
          <ul>
            <li><strong>加密：</strong>为 PDF 文件设置密码保护，防止未授权访问</li>
            <li><strong>解密：</strong>移除 PDF 文件的密码保护（需要知道原密码）</li>
            <li><strong>水印：</strong>在 PDF 页面上添加半透明文字水印，用于版权保护</li>
          </ul>
          <p class="note">🔒 所有处理均在服务器端完成，文件不会被永久存储，请放心使用</p>
        </div>
      </div>
    </div>
  </CommonPage>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useMessage } from 'naive-ui'
import CommonPage from '@/components/page/CommonPage.vue'
import pdfToolsApi from '@/api/pdfTools'

const $message = useMessage()
const activeTab = ref('encrypt')

// 加密相关
const encryptFileInput = ref(null)
const encryptFile = ref(null)
const encryptPassword = ref('')
const confirmPassword = ref('')

// 解密相关
const decryptFileInput = ref(null)
const decryptFile = ref(null)
const decryptPassword = ref('')

// 水印相关
const watermarkFileInput = ref(null)
const watermarkFile = ref(null)
const watermarkText = ref('')
const watermarkOpacity = ref(30)
const watermarkRotation = ref(45)

const loading = ref(false)
const result = ref('')

const canEncrypt = computed(() => {
  return encryptFile.value && encryptPassword.value && confirmPassword.value && 
         encryptPassword.value === confirmPassword.value
})

const triggerFileInput = (type) => {
  const inputs = { encrypt: encryptFileInput, decrypt: decryptFileInput, watermark: watermarkFileInput }
  inputs[type]?.value?.click()
}

const handleFileSelect = (event, type) => {
  const file = event.target.files[0]
  if (file && file.type === 'application/pdf') {
    if (type === 'encrypt') encryptFile.value = file
    else if (type === 'decrypt') decryptFile.value = file
    else if (type === 'watermark') watermarkFile.value = file
    result.value = ''
    $message.success('文件已选择')
  } else {
    $message.warning('请选择 PDF 文件')
  }
}

// 调用后端 API 进行 PDF 加密
const encryptPdf = async () => {
  if (encryptPassword.value !== confirmPassword.value) {
    return $message.error('两次输入的密码不一致')
  }
  
  if (!encryptFile.value) {
    return $message.warning('请先选择 PDF 文件')
  }
  
  loading.value = true
  result.value = ''
  
  try {
    const response = await pdfToolsApi.encryptPdf(encryptFile.value, encryptPassword.value)
    
    // 创建下载链接
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `encrypted_${encryptFile.value.name}`)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
    
    result.value = `✅ 加密完成\n\n` +
      `文件：${encryptFile.value.name}\n` +
      `密码：${'*'.repeat(encryptPassword.value.length)}\n\n` +
      `💡 提示：文件已自动下载，请妥善保管密码`
    
    loading.value = false
    $message.success('PDF 加密完成并已下载')
  } catch (error) {
    loading.value = false
    console.error('加密失败:', error)
    
    if (error.response?.status === 501) {
      result.value = `⚠️ 功能配置中\n\n` +
        `此功能需要安装 PyPDF2 库。\n\n` +
        `请联系管理员配置后端环境，或使用以下工具：\n` +
        `• Adobe Acrobat Pro - 专业 PDF 编辑软件\n` +
        `• iLovePDF - https://www.ilovepdf.com/protect-pdf\n` +
        `• Smallpdf - https://smallpdf.com/protect-pdf`
      $message.warning('后端功能尚未配置，请查看替代方案')
    } else {
      result.value = `❌ 加密失败\n\n错误信息：${error.message || '未知错误'}`
      $message.error('加密失败')
    }
  }
}

// 调用后端 API 添加水印
const addWatermark = async () => {
  if (!watermarkFile.value || !watermarkText.value) {
    return $message.warning('请选择文件和输入水印文字')
  }
  
  loading.value = true
  result.value = ''
  
  try {
    const opacity = watermarkOpacity.value / 100
    const response = await pdfToolsApi.addWatermark(
      watermarkFile.value,
      watermarkText.value,
      opacity,
      'center'
    )
    
    // 创建下载链接
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `watermarked_${watermarkFile.value.name}`)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
    
    result.value = `✅ 水印添加完成\n\n` +
      `文件：${watermarkFile.value.name}\n` +
      `水印文字：${watermarkText.value}\n` +
      `透明度：${watermarkOpacity.value}%\n` +
      `旋转角度：${watermarkRotation.value}°\n\n` +
      `💡 提示：文件已自动下载`
    
    loading.value = false
    $message.success('水印添加完成并已下载')
  } catch (error) {
    loading.value = false
    console.error('添加水印失败:', error)
    
    if (error.response?.status === 501) {
      result.value = `⚠️ 功能配置中\n\n` +
        `此功能需要安装 reportlab 和 PyPDF2 库。\n\n` +
        `请联系管理员配置后端环境，或使用以下工具：\n` +
        `• Adobe Acrobat Pro - 专业 PDF 编辑软件\n` +
        `• iLovePDF - https://www.ilovepdf.com/watermark\n` +
        `• Smallpdf - https://smallpdf.com/edit-pdf`
      $message.warning('后端功能尚未配置，请查看替代方案')
    } else {
      result.value = `❌ 添加水印失败\n\n错误信息：${error.message || '未知错误'}`
      $message.error('添加水印失败')
    }
  }
}
</script>

<style scoped>
.tool-container { max-width: 900px; margin: 0 auto; }
.info-card { background: #f0f9ff; border-left: 4px solid #7c3aed; padding: 16px; border-radius: 8px; margin-bottom: 24px; color: #303133; }
.card { background: white; border: 1px solid #e4e7ed; border-radius: 8px; padding: 24px; }
.function-tabs { display: flex; gap: 12px; margin-bottom: 24px; }
.tab-btn { flex: 1; padding: 12px; border: 2px solid #e4e7ed; border-radius: 8px; background: white; cursor: pointer; font-size: 14px; font-weight: 600; transition: all 0.2s ease; }
.tab-btn.active { border-color: #7c3aed; background: #f5f3ff; color: #7c3aed; }
.drop-zone { border: 2px dashed #dcdfe6; border-radius: 8px; padding: 40px; text-align: center; cursor: pointer; transition: all 0.3s ease; background: #fafafa; }
.drop-zone:hover { border-color: #7c3aed; background: #f5f3ff; }
.drop-icon { font-size: 48px; margin-bottom: 12px; }
.drop-zone p { color: #606266; }
.config-panel { margin-top: 24px; padding: 20px; background: #f5f7fa; border-radius: 8px; }
.config-panel h4 { font-size: 16px; font-weight: 600; margin-bottom: 16px; color: #303133; }
.form-group { margin-bottom: 16px; }
.form-label { display: block; margin-bottom: 8px; font-size: 14px; color: #606266; font-weight: 500; }
.form-input { width: 100%; padding: 10px 14px; border: 1px solid #dcdfe6; border-radius: 6px; font-size: 14px; }
.form-input:focus { outline: none; border-color: #7c3aed; }
.form-hint { display: block; margin-top: 6px; font-size: 12px; color: #909399; }
.form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.slider { width: 100%; margin-right: 12px; }
.btn { padding: 12px 24px; border: none; border-radius: 8px; cursor: pointer; font-size: 14px; font-weight: 500; transition: all 0.2s ease; }
.btn:disabled { opacity: 0.6; cursor: not-allowed; }
.btn-primary { background: #7c3aed; color: white; }
.btn-primary:hover:not(:disabled) { background: #6d28d9; transform: translateY(-2px); box-shadow: 0 4px 12px rgba(124, 58, 237, 0.3); }
.result-area { background: #f5f7fa; border: 1px solid #e4e7ed; border-radius: 8px; padding: 20px; margin-top: 24px; }
.result-area h4 { font-size: 16px; font-weight: 600; margin-bottom: 12px; color: #303133; }
.result-area pre { font-family: 'Courier New', monospace; font-size: 14px; line-height: 1.8; color: #303133; white-space: pre-wrap; }
.tips-section { margin-top: 24px; padding-top: 24px; border-top: 2px solid #f0f0f0; }
.tips-section h4 { font-size: 16px; font-weight: 600; margin-bottom: 12px; color: #303133; }
.tips-section ul { list-style: none; padding: 0; }
.tips-section li { padding: 8px 0; color: #606266; font-size: 14px; line-height: 1.6; }
.tips-section strong { color: #303133; }
.note { margin-top: 16px; padding: 12px; background: #fef3c7; border-left: 4px solid #f59e0b; border-radius: 4px; color: #92400e; font-size: 13px; }
.spinner { display: inline-block; width: 16px; height: 16px; border: 2px solid rgba(255, 255, 255, 0.3); border-top-color: white; border-radius: 50%; animation: spin 0.6s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
</style>

