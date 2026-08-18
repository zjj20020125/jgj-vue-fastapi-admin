<template>
  <CommonPage show-footer title="数据统计分析">
    <div class="tool-container">
      <!-- 功能说明 -->
      <div class="info-card">
        <p>📈 输入数字列表（逗号分隔），自动计算均值、中位数、众数、方差、标准差、偏度、极差，并绘制频率分布直方图</p>
      </div>

      <!-- 文件导入区域 -->
      <div class="card">
        <div class="import-header">
          <label class="form-label">📁 从文件导入数据</label>
          <span class="import-hint">支持 Excel (.xlsx/.xls)、CSV (.csv)、TXT (.txt) 文件</span>
        </div>
        <div class="import-actions">
          <label class="btn btn-secondary file-upload-label">
            📂 选择文件
            <input
              type="file"
              accept=".xlsx,.xls,.csv,.txt"
              @change="handleFileSelect"
              class="file-upload-input"
            />
          </label>
          <span v-if="importFile" class="file-name">📄 {{ importFile.name }}</span>
          <button v-if="importPreview" class="btn btn-secondary" @click="clearImport">✕ 清除</button>
        </div>

        <!-- 文件预览与选择 -->
        <div v-if="importPreview" class="preview-panel">
          <div class="preview-controls">
            <!-- 工作表选择（仅 Excel 多表时显示） -->
            <div v-if="importPreview.sheets.length > 1" class="control-group">
              <label class="control-label">工作表</label>
              <select v-model="selectedSheet" class="control-select">
                <option v-for="sheet in importPreview.sheets" :key="sheet.name" :value="sheet.name">
                  {{ sheet.name }}
                </option>
              </select>
            </div>

            <!-- 提取方向 -->
            <div class="control-group">
              <label class="control-label">提取方向</label>
              <select v-model="orientation" class="control-select">
                <option value="column">按列提取</option>
                <option value="row">按行提取</option>
              </select>
            </div>

            <!-- 列/行选择 -->
            <div class="control-group">
              <label class="control-label">{{ orientation === 'column' ? '选择列' : '选择行' }}</label>
              <select v-model.number="selectedIndex" class="control-select">
                <option
                  v-for="opt in indexOptions"
                  :key="opt.value"
                  :value="opt.value"
                >
                  {{ opt.label }}
                </option>
              </select>
            </div>

            <!-- 首行表头（仅按列提取时） -->
            <div v-if="orientation === 'column'" class="control-group control-checkbox">
              <label>
                <input type="checkbox" v-model="hasHeader" />
                首行为表头
              </label>
            </div>

            <button
              class="btn btn-primary import-btn"
              @click="doImport"
              :disabled="importing"
            >
              <span v-if="importing" class="spinner"></span>
              ⬇️ 导入数据
            </button>
          </div>

          <!-- 数据预览表格 -->
          <div v-if="currentSheet" class="preview-table-wrapper">
            <div class="preview-table-info">
              {{ currentSheet.name }}：{{ currentSheet.rowCount }} 行 × {{ currentSheet.columnCount }} 列
            </div>
            <table class="preview-table">
              <thead>
                <tr>
                  <th class="row-num">#</th>
                  <th
                    v-for="(header, idx) in currentSheet.headers"
                    :key="idx"
                    :class="{ 'col-selected': orientation === 'column' && idx === selectedIndex }"
                  >
                    {{ header || `列${idx + 1}` }}
                  </th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="(row, rowIdx) in currentSheet.previewRows"
                  :key="rowIdx"
                  :class="{ 'row-selected': orientation === 'row' && (rowIdx + (hasHeader ? 1 : 0)) === selectedIndex }"
                >
                  <td class="row-num">{{ rowIdx + 1 }}</td>
                  <td
                    v-for="(cell, colIdx) in row"
                    :key="colIdx"
                    :class="{ 'cell-selected': orientation === 'column' && colIdx === selectedIndex }"
                  >
                    {{ cell }}
                  </td>
                </tr>
              </tbody>
            </table>
            <div v-if="currentSheet.rowCount > currentSheet.previewRows.length" class="preview-more">
              仅显示前 {{ currentSheet.previewRows.length }} 行，共 {{ currentSheet.rowCount }} 行
            </div>
          </div>
        </div>
      </div>

      <!-- 输入区域 -->
      <div class="card">
        <div class="form-group">
          <label class="form-label">输入数据（用逗号或空格分隔）</label>
          <textarea 
            v-model="inputData" 
            class="text-input" 
            placeholder="例如：12, 15, 18, 22, 25, 28, 30, 35, 40, 45"
            rows="6"
          ></textarea>
        </div>
        <div class="action-bar">
          <button class="btn btn-primary" @click="analyze" :disabled="loading || !inputData.trim()">
            <span v-if="loading" class="spinner"></span>
            📊 开始分析
          </button>
          <button class="btn btn-secondary" @click="loadSample">📝 加载示例</button>
          <button class="btn btn-secondary" @click="clearData">🗑️ 清空</button>
        </div>
      </div>

      <!-- 统计结果 -->
      <div v-if="statsResult" class="results-section">
        <h3 class="section-title">📊 统计分析结果</h3>
        
        <div class="stats-grid">
          <div class="stat-card">
            <div class="stat-icon">📏</div>
            <div class="stat-info">
              <div class="stat-label">数据个数</div>
              <div class="stat-value">{{ statsResult.count }}</div>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon">📐</div>
            <div class="stat-info">
              <div class="stat-label">均值 (Mean)</div>
              <div class="stat-value">{{ statsResult.mean.toFixed(2) }}</div>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon">📍</div>
            <div class="stat-info">
              <div class="stat-label">中位数 (Median)</div>
              <div class="stat-value">{{ statsResult.median.toFixed(2) }}</div>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon">🔢</div>
            <div class="stat-info">
              <div class="stat-label">众数 (Mode)</div>
              <div class="stat-value">{{ statsResult.mode.join(', ') }}</div>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon">📊</div>
            <div class="stat-info">
              <div class="stat-label">方差 (Variance)</div>
              <div class="stat-value">{{ statsResult.variance.toFixed(2) }}</div>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon">📈</div>
            <div class="stat-info">
              <div class="stat-label">标准差 (Std Dev)</div>
              <div class="stat-value">{{ statsResult.stdDev.toFixed(2) }}</div>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon">↔️</div>
            <div class="stat-info">
              <div class="stat-label">极差 (Range)</div>
              <div class="stat-value">{{ statsResult.range.toFixed(2) }}</div>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon">📉</div>
            <div class="stat-info">
              <div class="stat-label">偏度 (Skewness)</div>
              <div class="stat-value">{{ statsResult.skewness.toFixed(2) }}</div>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon">⬇️</div>
            <div class="stat-info">
              <div class="stat-label">最小值</div>
              <div class="stat-value">{{ statsResult.min.toFixed(2) }}</div>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon">⬆️</div>
            <div class="stat-info">
              <div class="stat-label">最大值</div>
              <div class="stat-value">{{ statsResult.max.toFixed(2) }}</div>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon">➕</div>
            <div class="stat-info">
              <div class="stat-label">总和</div>
              <div class="stat-value">{{ statsResult.sum.toFixed(2) }}</div>
            </div>
          </div>
        </div>

        <!-- 频率分布直方图 -->
        <div class="chart-section">
          <h3 class="section-title">📊 频率分布直方图</h3>
          <div class="histogram-container">
            <div class="histogram">
              <div 
                v-for="(bar, index) in histogramData" 
                :key="index"
                class="histogram-bar-wrapper"
              >
                <div 
                  class="histogram-bar"
                  :style="{ height: bar.height + '%' }"
                  :title="`${bar.label}: ${bar.count} 个`"
                >
                  <span class="bar-count">{{ bar.count }}</span>
                </div>
                <div class="histogram-label">{{ bar.label }}</div>
              </div>
            </div>
          </div>
        </div>

        <!-- 数据摘要 -->
        <div class="summary-card">
          <h4 class="summary-title">📋 数据摘要</h4>
          <div class="summary-content">
            <p><strong>数据集：</strong>{{ statsResult.count }} 个数值</p>
            <p><strong>范围：</strong>[{{ statsResult.min.toFixed(2) }}, {{ statsResult.max.toFixed(2) }}]</p>
            <p><strong>集中趋势：</strong>均值 = {{ statsResult.mean.toFixed(2) }}, 中位数 = {{ statsResult.median.toFixed(2) }}</p>
            <p><strong>离散程度：</strong>标准差 = {{ statsResult.stdDev.toFixed(2) }}, 变异系数 = {{ ((statsResult.stdDev / statsResult.mean) * 100).toFixed(2) }}%</p>
            <p><strong>分布形态：</strong>{{ skewnessDescription }}</p>
          </div>
        </div>
      </div>
    </div>
  </CommonPage>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useMessage } from 'naive-ui'
import CommonPage from '@/components/page/CommonPage.vue'
import dataToolsApi from '@/api/dataTools'

const $message = useMessage()
const inputData = ref('')
const loading = ref(false)
const statsResult = ref(null)
const histogramData = ref([])

// 文件导入相关状态
const importFile = ref(null)
const importPreview = ref(null)
const selectedSheet = ref('')
const selectedIndex = ref(0)
const orientation = ref('column')
const hasHeader = ref(true)
const importing = ref(false)

// 当前选中的工作表
const currentSheet = computed(() => {
  if (!importPreview.value) return null
  return importPreview.value.sheets.find(s => s.name === selectedSheet.value) || importPreview.value.sheets[0]
})

// 列/行选择下拉选项
const indexOptions = computed(() => {
  if (!currentSheet.value) return []
  if (orientation.value === 'column') {
    return currentSheet.value.headers.map((h, i) => ({
      value: i,
      label: h ? `${i + 1}. ${h}` : `列 ${i + 1}`
    }))
  }
  // 按行提取：行号从 0 开始（表头行=0）
  const count = currentSheet.value.rowCount
  const opts = []
  for (let i = 0; i < count; i++) {
    if (i === 0 && hasHeader.value) {
      opts.push({ value: 0, label: '0. (表头行)' })
    } else {
      opts.push({ value: i, label: `第 ${i + 1} 行` })
    }
  }
  return opts
})

// 偏度描述
const skewnessDescription = computed(() => {
  if (!statsResult.value) return ''
  const skew = statsResult.value.skewness
  if (Math.abs(skew) < 0.5) return '近似对称分布'
  if (skew > 0) return '右偏分布（正偏）'
  return '左偏分布（负偏）'
})

// 解析输入数据
const parseData = () => {
  const text = inputData.value.replace(/[\n\r]/g, ',')
  const numbers = text.split(/[,\s]+/)
    .map(s => s.trim())
    .filter(s => s !== '')
    .map(s => parseFloat(s))
    .filter(n => !isNaN(n))
  
  return numbers
}

// 计算统计指标
const calculateStats = (data) => {
  const n = data.length
  if (n === 0) return null

  // 排序
  const sorted = [...data].sort((a, b) => a - b)

  // 均值
  const sum = data.reduce((a, b) => a + b, 0)
  const mean = sum / n

  // 中位数
  let median
  if (n % 2 === 0) {
    median = (sorted[n / 2 - 1] + sorted[n / 2]) / 2
  } else {
    median = sorted[Math.floor(n / 2)]
  }

  // 众数
  const frequency = {}
  data.forEach(num => {
    frequency[num] = (frequency[num] || 0) + 1
  })
  const maxFreq = Math.max(...Object.values(frequency))
  const mode = Object.keys(frequency)
    .filter(key => frequency[key] === maxFreq)
    .map(Number)
    .sort((a, b) => a - b)

  // 方差和标准差
  const variance = data.reduce((sum, num) => sum + Math.pow(num - mean, 2), 0) / n
  const stdDev = Math.sqrt(variance)

  // 偏度
  const skewness = data.reduce((sum, num) => sum + Math.pow((num - mean) / stdDev, 3), 0) * n / ((n - 1) * (n - 2))

  // 极差
  const range = sorted[n - 1] - sorted[0]

  return {
    count: n,
    mean,
    median,
    mode,
    variance,
    stdDev,
    skewness: isNaN(skewness) ? 0 : skewness,
    range,
    min: sorted[0],
    max: sorted[n - 1],
    sum
  }
}

// 生成直方图数据
const generateHistogram = (data) => {
  const min = Math.min(...data)
  const max = Math.max(...data)
  const range = max - min
  
  // 确定分组数（使用 Sturges 公式）
  const numBins = Math.ceil(Math.log2(data.length)) + 1
  const binWidth = range / numBins

  // 创建分组
  const bins = Array(numBins).fill(0)
  const labels = []

  for (let i = 0; i < numBins; i++) {
    const lower = min + i * binWidth
    const upper = lower + binWidth
    labels.push(`${lower.toFixed(1)}-${upper.toFixed(1)}`)
  }

  // 统计每个分组的频数
  data.forEach(num => {
    const binIndex = Math.min(Math.floor((num - min) / binWidth), numBins - 1)
    bins[binIndex]++
  })

  // 归一化高度（最大高度为 100%）
  const maxCount = Math.max(...bins)
  return bins.map((count, index) => ({
    label: labels[index],
    count,
    height: maxCount > 0 ? (count / maxCount) * 100 : 0
  }))
}

// 执行分析
const analyze = async () => {
  const data = parseData()
  
  if (data.length === 0) {
    $message.warning('请输入有效的数字数据')
    return
  }

  if (data.length < 2) {
    $message.warning('至少需要 2 个数据点才能进行统计分析')
    return
  }

  loading.value = true
  statsResult.value = null

  // 计算统计指标
  statsResult.value = calculateStats(data)

  // 生成直方图
  histogramData.value = generateHistogram(data)

  loading.value = false
  $message.success('分析完成')
}

// 加载示例
const loadSample = () => {
  inputData.value = '12, 15, 18, 22, 25, 28, 30, 35, 40, 45, 48, 52, 55, 58, 62, 65, 68, 72, 75, 78'
  $message.success('已加载示例数据')
}

// 清空数据
const clearData = () => {
  inputData.value = ''
  statsResult.value = null
  histogramData.value = []
}

// === 文件导入相关方法 ===

// 选择文件后自动预览
const handleFileSelect = async (e) => {
  const file = e.target.files[0]
  if (!file) return

  importFile.value = file
  importPreview.value = null
  importing.value = false

  // 校验文件类型
  const ext = file.name.split('.').pop().toLowerCase()
  if (!['xlsx', 'xls', 'csv', 'txt'].includes(ext)) {
    $message.error('不支持的文件格式，请上传 .xlsx/.xls/.csv/.txt 文件')
    importFile.value = null
    e.target.value = ''
    return
  }

  try {
    importing.value = true
    const res = await dataToolsApi.previewFile(file)
    importPreview.value = res.data
    // 默认选中第一个工作表
    selectedSheet.value = res.data.sheets[0].name
    // 默认选中第一列/第一行
    selectedIndex.value = 0
    orientation.value = 'column'
    hasHeader.value = true
    $message.success(`已加载文件：${res.data.fileName}`)
  } catch (err) {
    $message.error(err?.message || '文件预览失败')
    importFile.value = null
    importPreview.value = null
  } finally {
    importing.value = false
    e.target.value = ''
  }
}

// 执行导入：提取数据填入输入框
const doImport = async () => {
  if (!importFile.value) {
    $message.warning('请先选择文件')
    return
  }

  try {
    importing.value = true
    const res = await dataToolsApi.extractData(importFile.value, {
      sheetName: selectedSheet.value,
      index: selectedIndex.value,
      orientation: orientation.value,
      hasHeader: hasHeader.value,
      skipNonNumeric: true,
    })
    const { numbers, count, skipped } = res.data
    if (count === 0) {
      $message.warning('未提取到任何数值数据，请检查选择的列/行是否包含数字')
      return
    }
    // 填入输入框（逗号分隔）
    inputData.value = numbers.join(', ')
    $message.success(`成功导入 ${count} 个数值${skipped > 0 ? `（跳过 ${skipped} 个非数值）` : ''}`)
    // 清除分析结果以便重新分析
    statsResult.value = null
    histogramData.value = []
  } catch (err) {
    $message.error(err?.message || '数据导入失败')
  } finally {
    importing.value = false
  }
}

// 清除导入
const clearImport = () => {
  importFile.value = null
  importPreview.value = null
  selectedSheet.value = ''
  selectedIndex.value = 0
}
</script>

<style scoped>
.tool-container {
  max-width: 1200px;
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
  margin-bottom: 20px;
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

.action-bar {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

/* 文件导入区域样式 */
.import-header {
  display: flex;
  align-items: baseline;
  gap: 12px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.import-header .form-label {
  margin-bottom: 0;
}

.import-hint {
  font-size: 12px;
  color: #909399;
}

.import-actions {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.file-upload-label {
  position: relative;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
}

.file-upload-input {
  position: absolute;
  width: 0;
  height: 0;
  opacity: 0;
  overflow: hidden;
}

.file-name {
  font-size: 14px;
  color: #606266;
  padding: 4px 10px;
  background: #f5f3ff;
  border-radius: 4px;
}

.preview-panel {
  margin-top: 20px;
  border-top: 1px dashed #e4e7ed;
  padding-top: 20px;
}

.preview-controls {
  display: flex;
  align-items: flex-end;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 20px;
}

.control-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.control-checkbox {
  flex-direction: row;
  align-items: center;
  padding-bottom: 12px;
}

.control-checkbox label {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  color: #606266;
  cursor: pointer;
}

.control-label {
  font-size: 12px;
  color: #909399;
}

.control-select {
  padding: 8px 12px;
  border: 1px solid #dcdfe6;
  border-radius: 6px;
  font-size: 14px;
  color: #303133;
  background: white;
  min-width: 140px;
  cursor: pointer;
}

.control-select:focus {
  outline: none;
  border-color: #7c3aed;
}

.import-btn {
  margin-left: auto;
}

.preview-table-wrapper {
  overflow-x: auto;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
}

.preview-table-info {
  padding: 10px 16px;
  background: #fafafa;
  font-size: 13px;
  color: #606266;
  border-bottom: 1px solid #e4e7ed;
}

.preview-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.preview-table th,
.preview-table td {
  padding: 8px 12px;
  border: 1px solid #ebeef5;
  text-align: left;
  white-space: nowrap;
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
}

.preview-table th {
  background: #f5f7fa;
  font-weight: 600;
  color: #303133;
}

.preview-table .row-num {
  color: #909399;
  font-size: 12px;
  text-align: center;
  width: 40px;
  background: #fafafa;
}

.preview-table .col-selected,
.preview-table .cell-selected {
  background: #f5f3ff;
  color: #7c3aed;
  font-weight: 600;
}

.preview-table tr.row-selected {
  background: #f5f3ff;
}

.preview-more {
  padding: 8px 16px;
  font-size: 12px;
  color: #909399;
  text-align: center;
  border-top: 1px solid #e4e7ed;
  background: #fafafa;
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

.section-title {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 20px;
}

.results-section {
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 16px;
  margin-bottom: 32px;
}

.stat-card {
  background: white;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  transition: all 0.2s ease;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  border-color: #7c3aed;
}

.stat-icon {
  font-size: 32px;
  width: 56px;
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f3ff;
  border-radius: 12px;
}

.stat-info {
  flex: 1;
}

.stat-label {
  font-size: 13px;
  color: #909399;
  margin-bottom: 4px;
}

.stat-value {
  font-size: 20px;
  font-weight: bold;
  color: #303133;
}

.chart-section {
  background: white;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 24px;
  margin-bottom: 24px;
}

.histogram-container {
  overflow-x: auto;
}

.histogram {
  display: flex;
  align-items: flex-end;
  gap: 12px;
  height: 300px;
  padding: 20px;
  background: #fafafa;
  border-radius: 8px;
  min-width: fit-content;
}

.histogram-bar-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex: 1;
  min-width: 60px;
}

.histogram-bar {
  width: 100%;
  background: linear-gradient(to top, #7c3aed, #a78bfa);
  border-radius: 6px 6px 0 0;
  transition: all 0.3s ease;
  position: relative;
  cursor: pointer;
  min-height: 4px;
}

.histogram-bar:hover {
  opacity: 0.8;
  transform: scaleY(1.05);
  transform-origin: bottom;
}

.bar-count {
  position: absolute;
  top: -24px;
  left: 50%;
  transform: translateX(-50%);
  font-size: 12px;
  font-weight: 600;
  color: #7c3aed;
  white-space: nowrap;
}

.histogram-label {
  margin-top: 8px;
  font-size: 11px;
  color: #606266;
  text-align: center;
  writing-mode: vertical-rl;
  text-orientation: mixed;
  max-height: 80px;
  overflow: hidden;
}

.summary-card {
  background: #f0f9ff;
  border-left: 4px solid #7c3aed;
  border-radius: 8px;
  padding: 20px;
}

.summary-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 12px;
}

.summary-content {
  color: #606266;
  line-height: 1.8;
}

.summary-content p {
  margin: 8px 0;
}

.spinner {
  display: inline-block;
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
