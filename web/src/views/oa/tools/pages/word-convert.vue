<template>
  <CommonPage show-footer title="Word 格式转换">
    <div class="tool-container">
      <!-- 功能说明 -->
      <div class="info-card">
        <p>📝 将文本内容转换为 PDF/HTML/TXT/Markdown 格式，支持实时预览和导出</p>
      </div>

      <!-- 输入区域 -->
      <div class="card">
        <div class="form-group">
          <label class="form-label">输入文本内容</label>
          <textarea 
            v-model="inputText" 
            class="text-input" 
            placeholder="在此输入或粘贴文本内容...&#10;&#10;支持 Markdown 语法：&#10;# 标题&#10;**粗体**&#10;*斜体*&#10;- 列表项"
            rows="12"
          ></textarea>
        </div>
        <div class="input-stats">
          <span>字符数: {{ inputText.length }}</span>
          <span>行数: {{ lineCount }}</span>
          <span>单词数: {{ wordCount }}</span>
        </div>
      </div>

      <!-- 格式选择 -->
      <div class="card">
        <h3 class="section-title">🎯 选择输出格式</h3>
        <div class="format-grid">
          <div 
            class="format-card" 
            :class="{ selected: outputFormat === 'pdf' }"
            @click="outputFormat = 'pdf'"
          >
            <div class="format-icon">📄</div>
            <div class="format-name">PDF</div>
            <div class="format-desc">便携式文档格式</div>
          </div>

          <div 
            class="format-card" 
            :class="{ selected: outputFormat === 'html' }"
            @click="outputFormat = 'html'"
          >
            <div class="format-icon">🌐</div>
            <div class="format-name">HTML</div>
            <div class="format-desc">网页格式</div>
          </div>

          <div 
            class="format-card" 
            :class="{ selected: outputFormat === 'txt' }"
            @click="outputFormat = 'txt'"
          >
            <div class="format-icon">📃</div>
            <div class="format-name">TXT</div>
            <div class="format-desc">纯文本格式</div>
          </div>

          <div 
            class="format-card" 
            :class="{ selected: outputFormat === 'markdown' }"
            @click="outputFormat = 'markdown'"
          >
            <div class="format-icon">📝</div>
            <div class="format-name">Markdown</div>
            <div class="format-desc">标记语言格式</div>
          </div>
        </div>

        <div class="action-bar">
          <button class="btn btn-primary" @click="convertFormat" :disabled="!inputText.trim()">
            🚀 开始转换
          </button>
          <button class="btn btn-secondary" @click="loadSample">📝 加载示例</button>
          <button class="btn btn-secondary" @click="clearAll">🗑️ 清空</button>
        </div>
      </div>

      <!-- 转换结果 -->
      <div v-if="convertedContent" class="result-section">
        <div class="result-header">
          <h3 class="section-title">✅ 转换结果</h3>
          <div class="result-actions">
            <button class="btn btn-small" @click="copyResult">📋 复制</button>
            <button class="btn btn-small btn-success" @click="downloadFile">💾 下载文件</button>
          </div>
        </div>

        <!-- HTML 预览 -->
        <div v-if="outputFormat === 'html'" class="html-preview">
          <iframe 
            :srcdoc="convertedContent" 
            class="preview-frame"
            sandbox="allow-same-origin"
          ></iframe>
        </div>

        <!-- 其他格式预览 -->
        <div v-else class="text-preview">
          <pre class="preview-content">{{ convertedContent }}</pre>
        </div>

        <!-- 文件信息 -->
        <div class="file-info-bar">
          <span>格式: {{ outputFormat.toUpperCase() }}</span>
          <span>大小: {{ formatFileSize(estimatedSize) }}</span>
          <span>编码: UTF-8</span>
        </div>
      </div>

      <!-- 转换提示 -->
      <div class="tips-card">
        <h4>💡 转换说明</h4>
        <ul class="tips-list">
          <li><strong>PDF：</strong>通过浏览器打印功能生成 PDF，无需第三方库</li>
          <li><strong>HTML：</strong>自动将文本转换为带样式的 HTML 文档，可在浏览器中查看</li>
          <li><strong>TXT：</strong>纯文本格式，保留原始内容和换行</li>
          <li><strong>Markdown：</strong>保持 Markdown 语法，适合技术文档</li>
        </ul>
      </div>
    </div>
  </CommonPage>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useMessage } from 'naive-ui'
import CommonPage from '@/components/page/CommonPage.vue'

const $message = useMessage()
const inputText = ref('')
const outputFormat = ref('html')
const convertedContent = ref('')

// 统计信息
const lineCount = computed(() => {
  return inputText.value ? inputText.value.split('\n').length : 0
})

const wordCount = computed(() => {
  return inputText.value ? inputText.value.trim().split(/\s+/).filter(w => w).length : 0
})

// 估算文件大小
const estimatedSize = computed(() => {
  return convertedContent.value ? new Blob([convertedContent.value]).size : 0
})

// 转换格式
const convertFormat = () => {
  if (!inputText.value.trim()) {
    $message.warning('请输入文本内容')
    return
  }

  switch (outputFormat.value) {
    case 'html':
      convertToHTML()
      break
    case 'txt':
      convertToTXT()
      break
    case 'markdown':
      convertToMarkdown()
      break
    case 'pdf':
      convertToPDF()
      break
  }

  $message.success(`已转换为 ${outputFormat.value.toUpperCase()} 格式`)
}

// 转换为 HTML
const convertToHTML = () => {
  const lines = inputText.value.split('\n')
  let html = `<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>转换文档</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 800px;
            margin: 40px auto;
            padding: 20px;
            line-height: 1.6;
            color: #333;
        }
        h1 { color: #7c3aed; border-bottom: 2px solid #7c3aed; padding-bottom: 10px; }
        h2 { color: #6d28d9; }
        code { background: #f4f4f4; padding: 2px 6px; border-radius: 3px; }
        pre { background: #f4f4f4; padding: 16px; border-radius: 6px; overflow-x: auto; }
        blockquote { border-left: 4px solid #7c3aed; margin: 0; padding-left: 16px; color: #666; }
    </style>
</head>
<body>
`

  let inList = false
  let inCodeBlock = false

  lines.forEach(line => {
    const trimmed = line.trim()

    // 代码块
    if (trimmed.startsWith('```')) {
      if (inCodeBlock) {
        html += '</code></pre>\n'
        inCodeBlock = false
      } else {
        html += '<pre><code>\n'
        inCodeBlock = true
      }
      return
    }

    if (inCodeBlock) {
      html += escapedHtml(trimmed) + '\n'
      return
    }

    // 标题
    if (trimmed.startsWith('# ')) {
      if (inList) {
        html += '</ul>\n'
        inList = false
      }
      html += `<h1>${trimmed.substring(2)}</h1>\n`
    } else if (trimmed.startsWith('## ')) {
      if (inList) {
        html += '</ul>\n'
        inList = false
      }
      html += `<h2>${trimmed.substring(3)}</h2>\n`
    } else if (trimmed.startsWith('### ')) {
      if (inList) {
        html += '</ul>\n'
        inList = false
      }
      html += `<h3>${trimmed.substring(4)}</h3>\n`
    }
    // 列表
    else if (trimmed.startsWith('- ') || trimmed.startsWith('* ')) {
      if (!inList) {
        html += '<ul>\n'
        inList = true
      }
      html += `<li>${processInlineFormatting(trimmed.substring(2))}</li>\n`
    }
    // 引用
    else if (trimmed.startsWith('> ')) {
      if (inList) {
        html += '</ul>\n'
        inList = false
      }
      html += `<blockquote>${trimmed.substring(2)}</blockquote>\n`
    }
    // 空行
    else if (trimmed === '') {
      if (inList) {
        html += '</ul>\n'
        inList = false
      }
      html += '\n'
    }
    // 普通段落
    else {
      if (inList) {
        html += '</ul>\n'
        inList = false
      }
      html += `<p>${processInlineFormatting(trimmed)}</p>\n`
    }
  })

  if (inList) {
    html += '</ul>\n'
  }

  html += '</body>\n</html>'
  convertedContent.value = html
}

// 处理内联格式（粗体、斜体等）
const processInlineFormatting = (text) => {
  let result = escapedHtml(text)
  
  // 粗体 **text**
  result = result.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
  
  // 斜体 *text*
  result = result.replace(/\*(.+?)\*/g, '<em>$1</em>')
  
  // 行内代码 `code`
  result = result.replace(/`(.+?)`/g, '<code>$1</code>')
  
  return result
}

// HTML 转义
const escapedHtml = (text) => {
  const div = document.createElement('div')
  div.textContent = text
  return div.innerHTML
}

// 转换为 TXT
const convertToTXT = () => {
  convertedContent.value = inputText.value
}

// 转换为 Markdown
const convertToMarkdown = () => {
  // 如果已经是 Markdown 格式，直接返回
  convertedContent.value = inputText.value
}

// 转换为 PDF（使用浏览器原生打印功能，无需第三方库）
const convertToPDF = () => {
  try {
    // 将文本转 HTML
    const text = inputText.value
    const htmlContent = textToHtml(text)

    // 打开新窗口并调用打印
    const printWindow = window.open('', '_blank')
    if (!printWindow) {
      $message.error('无法打开打印窗口，请检查浏览器弹窗拦截设置')
      convertedContent.value = `❌ PDF 转换失败\n\n浏览器拦截了弹窗，请在浏览器设置中允许此站点弹窗后重试`
      return
    }

    printWindow.document.write(htmlContent)
    printWindow.document.close()

    // 等待内容渲染后调用打印
    printWindow.onload = () => {
      setTimeout(() => {
        printWindow.focus()
        printWindow.print()
      }, 300)
    }

    convertedContent.value = `✅ PDF 转换已启动！\n\n` +
      `字符数：${inputText.value.length}\n` +
      `行数：${lineCount.value}\n\n` +
      `💡 提示：\n` +
      `1. 已打开打印预览窗口\n` +
      `2. 在打印对话框中选择"另存为 PDF"或"Microsoft Print to PDF"\n` +
      `3. 点击保存即可生成 PDF 文件`

    $message.success('已打开打印预览，请在对话框中选择另存为 PDF')
  } catch (error) {
    console.error('PDF 转换失败:', error)
    $message.error('PDF 转换失败: ' + error.message)
    convertedContent.value = `❌ PDF 转换失败\n\n错误信息：${error.message}`
  }
}

// 文本转 HTML（用于打印 PDF）
const textToHtml = (text) => {
  const lines = text.split('\n')
  let html = `<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <title>文档</title>
  <style>
    @page { margin: 15mm; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Microsoft YaHei', sans-serif;
      max-width: 800px;
      margin: 0 auto;
      padding: 20px;
      line-height: 1.6;
      color: #333;
      font-size: 14px;
    }
    h1 { color: #7c3aed; border-bottom: 2px solid #7c3aed; padding-bottom: 8px; }
    h2 { color: #6d28d9; margin-top: 24px; }
    h3 { color: #5b21b6; }
    code { background: #f4f4f4; padding: 2px 6px; border-radius: 3px; font-family: monospace; }
    pre { background: #f4f4f4; padding: 16px; border-radius: 6px; overflow-x: auto; }
    blockquote { border-left: 4px solid #7c3aed; margin: 0; padding-left: 16px; color: #666; }
    ul, ol { padding-left: 24px; }
  </style>
</head>
<body>
`
  let inList = false
  let inCodeBlock = false

  lines.forEach(line => {
    const trimmed = line.trim()

    // 代码块
    if (trimmed.startsWith('```')) {
      if (inCodeBlock) {
        html += '</code></pre>\n'
        inCodeBlock = false
      } else {
        html += '<pre><code>'
        inCodeBlock = true
      }
      return
    }

    if (inCodeBlock) {
      html += line + '\n'
      return
    }

    // 标题
    if (trimmed.startsWith('### ')) {
      if (inList) { html += '</ul>\n'; inList = false }
      html += `<h3>${escapedHtml(trimmed.slice(4))}</h3>\n`
    } else if (trimmed.startsWith('## ')) {
      if (inList) { html += '</ul>\n'; inList = false }
      html += `<h2>${escapedHtml(trimmed.slice(3))}</h2>\n`
    } else if (trimmed.startsWith('# ')) {
      if (inList) { html += '</ul>\n'; inList = false }
      html += `<h1>${escapedHtml(trimmed.slice(2))}</h1>\n`
    } else if (trimmed.startsWith('- ') || trimmed.startsWith('* ')) {
      if (!inList) { html += '<ul>\n'; inList = true }
      html += `<li>${processInlineFormatting(trimmed.slice(2))}</li>\n`
    } else if (trimmed.startsWith('> ')) {
      if (inList) { html += '</ul>\n'; inList = false }
      html += `<blockquote>${processInlineFormatting(trimmed.slice(2))}</blockquote>\n`
    } else if (trimmed === '') {
      if (inList) { html += '</ul>\n'; inList = false }
      html += '<br>\n'
    } else {
      if (inList) { html += '</ul>\n'; inList = false }
      html += `<p>${processInlineFormatting(trimmed)}</p>\n`
    }
  })

  if (inList) html += '</ul>\n'
  if (inCodeBlock) html += '</code></pre>\n'

  html += '</body>\n</html>'
  return html
}

// 加载示例
const loadSample = () => {
  inputText.value = `# 文档转换示例

这是一个**文档格式转换**工具的演示文档。

## 功能特点

- 支持多种格式转换
- 实时预览效果
- 一键导出文件
- *简单易用*

## 代码示例

\`\`\`javascript
function hello() {
  console.log("Hello, World!");
}
\`\`\`

## 引用示例

> 这是一段引用文本
> 可以跨越多行

## 列表示例

1. 第一项
2. 第二项
3. 第三项

---

**注意：** 此为演示文档，实际转换效果可能因格式而异。`
  $message.success('已加载示例文本')
}

// 清空
const clearAll = () => {
  inputText.value = ''
  convertedContent.value = ''
  $message.success('已清空')
}

// 复制结果
const copyResult = () => {
  if (!convertedContent.value) return
  navigator.clipboard.writeText(convertedContent.value)
  $message.success('已复制到剪贴板')
}

// 下载文件
const downloadFile = () => {
  if (!convertedContent.value) return

  const extensions = {
    html: 'html',
    txt: 'txt',
    markdown: 'md',
    pdf: 'txt' // PDF 模式下下载为文本
  }

  const mimeTypes = {
    html: 'text/html',
    txt: 'text/plain',
    markdown: 'text/markdown',
    pdf: 'text/plain'
  }

  const blob = new Blob([convertedContent.value], { 
    type: mimeTypes[outputFormat.value] 
  })
  
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `document.${extensions[outputFormat.value]}`
  a.click()
  URL.revokeObjectURL(url)
  
  $message.success('文件下载成功')
}

// 格式化文件大小
const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i]
}
</script>

<style scoped>
.tool-container {
  max-width: 1000px;
  margin: 0 auto;
}

.info-card {
  background: #f0f9ff;
  border-left: 4px solid #7c3aed;
  padding: 16px;
  border-radius: 8px;
  margin-bottom: 24px;
  color: #303133;
}

.card {
  background: white;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 24px;
  margin-bottom: 24px;
}

.form-group {
  margin-bottom: 12px;
}

.form-label {
  display: block;
  margin-bottom: 8px;
  font-size: 14px;
  color: #606266;
  font-weight: 500;
}

.text-input {
  width: 100%;
  padding: 12px 16px;
  border: 1px solid #dcdfe6;
  border-radius: 6px;
  font-size: 14px;
  line-height: 1.6;
  resize: vertical;
  font-family: 'Courier New', monospace;
  color: #303133;
}

.text-input:focus {
  outline: none;
  border-color: #7c3aed;
  box-shadow: 0 0 0 2px rgba(124, 58, 237, 0.1);
}

.input-stats {
  display: flex;
  gap: 20px;
  font-size: 13px;
  color: #909399;
  margin-top: 8px;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 20px;
}

.format-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.format-card {
  border: 2px solid #e4e7ed;
  border-radius: 12px;
  padding: 24px 16px;
  text-align: center;
  cursor: pointer;
  transition: all 0.2s ease;
  background: white;
}

.format-card:hover {
  border-color: #7c3aed;
  transform: translateY(-4px);
  box-shadow: 0 4px 12px rgba(124, 58, 237, 0.15);
}

.format-card.selected {
  border-color: #7c3aed;
  background: #f5f3ff;
  box-shadow: 0 4px 12px rgba(124, 58, 237, 0.2);
}

.format-icon {
  font-size: 48px;
  margin-bottom: 12px;
}

.format-name {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
}

.format-desc {
  font-size: 13px;
  color: #909399;
}

.action-bar {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.btn {
  padding: 12px 24px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.2s ease;
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-primary {
  background: #7c3aed;
  color: white;
}

.btn-primary:hover:not(:disabled) {
  background: #6d28d9;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(124, 58, 237, 0.3);
}

.btn-secondary {
  background: white;
  color: #606266;
  border: 1px solid #dcdfe6;
}

.btn-secondary:hover {
  background: #f5f7fa;
  border-color: #7c3aed;
  color: #7c3aed;
}

.btn-success {
  background: #10b981;
  color: white;
}

.btn-success:hover {
  background: #059669;
}

.btn-small {
  padding: 8px 16px;
  font-size: 13px;
}

.result-section {
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  flex-wrap: wrap;
  gap: 12px;
}

.result-header .section-title {
  margin: 0;
}

.result-actions {
  display: flex;
  gap: 8px;
}

.html-preview {
  background: white;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  overflow: hidden;
  margin-bottom: 16px;
}

.preview-frame {
  width: 100%;
  height: 500px;
  border: none;
  background: white;
}

.text-preview {
  background: #f5f7fa;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 16px;
}

.preview-content {
  font-family: 'Courier New', monospace;
  font-size: 14px;
  line-height: 1.6;
  color: #303133;
  white-space: pre-wrap;
  word-wrap: break-word;
  margin: 0;
  max-height: 500px;
  overflow-y: auto;
}

.file-info-bar {
  display: flex;
  gap: 24px;
  padding: 12px 16px;
  background: #f5f7fa;
  border-radius: 6px;
  font-size: 14px;
  color: #606266;
}

.tips-card {
  background: #fef3c7;
  border: 2px solid #f59e0b;
  border-radius: 8px;
  padding: 20px;
  margin-top: 24px;
}

.tips-card h4 {
  font-size: 16px;
  font-weight: 600;
  color: #92400e;
  margin-bottom: 12px;
}

.tips-list {
  list-style: none;
  padding: 0;
}

.tips-list li {
  padding: 8px 0;
  color: #78350f;
  font-size: 14px;
  line-height: 1.6;
}

.tips-list strong {
  color: #92400e;
}
</style>
