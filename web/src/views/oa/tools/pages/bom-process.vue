<template>
  <div class="bom-convert-container">
    <h1>设计BOM转换工具（EAS BOM导入模板 + 原材料定额表 + 自制件申请表）</h1>

    <div class="section">
      <div class="section-title">1. 选择设计批次（单位）</div>
      <select v-model="batchCode" class="select-input" :disabled="loading">
        <option value="DKH">DKH</option>
        <option value="CG">CG</option>
        <option value="JC">JC</option>
      </select>
    </div>

    <div class="section">
      <div class="section-title">2. 选择要输出的表格（可多选/全选）</div>
      <div class="checkbox-group">
        <label class="checkbox-item">
          <input type="checkbox" v-model="allSelected" :disabled="loading" /> 全选
        </label>
        <label class="checkbox-item">
          <input type="checkbox" v-model="selectedOutputs" value="design" :disabled="loading" /> 设计BOM转换结果.xlsx
        </label>
        <label class="checkbox-item">
          <input type="checkbox" v-model="selectedOutputs" value="quota" :disabled="loading" /> 原材料定额表.xlsx
        </label>
        <label class="checkbox-item">
          <input type="checkbox" v-model="selectedOutputs" value="selfmade" :disabled="loading" /> 自制件申请表.xlsx
        </label>
      </div>
    </div>

    <div class="section">
      <div class="section-title">3. 选择定额类型（原材料定额表）</div>
      <select v-model="quotaType" class="select-input" :disabled="loading">
        <option value="台">台</option>
        <option value="列">列</option>
        <option value="柜">柜</option>
        <option value="个">个</option>
        <option value="批">批</option>
      </select>
    </div>

    <div class="section">
      <div class="section-title">4. 选择物料组（自制件申请表）</div>
      <select v-model="groupCode" class="select-input" :disabled="loading">
        <option :value="0" disabled>请选择物料组系列</option>
        <option v-for="g in materialGroups" :key="g.group_code" :value="g.group_code">
          {{ g.group_name }}（{{ g.group_code }}）
        </option>
      </select>
    </div>

    <div class="section">
      <div class="section-title">5. 填写技术员姓名（自制件申请表备注）</div>
      <input v-model="technicianName" type="text" class="select-input" placeholder="如：张三" :disabled="loading" />
    </div>

    <div class="section">
      <div class="section-title">6. 上传【需求.xls】（包含流程表、物料分类对照表）</div>
      <div class="upload-wrap" @click="$refs.fileReq.click()">
        <p>点击选择文件，或者拖拽文件到此区域</p>
        <input
          ref="fileReq"
          type="file"
          accept=".xls,.xlsx"
          @change="handleReqFileChange"
          hidden
        />
      </div>
      <div v-if="reqFileName" class="file-item">
        <span>已选择：{{ reqFileName }}</span>
      </div>
    </div>

    <div class="btn-group">
      <button class="btn-primary" :disabled="!canRun || loading" @click="runConvert">
        {{ loading ? '转换中...' : `开始转换并下载结果文件（${selectedOutputs.length} 个表格）` }}
      </button>
    </div>

    <div class="section">
      <div class="section-title">运行日志</div>
      <div class="log-area">{{ logText }}</div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import bomApi from '@/api/bom'

// 数据状态
const batchCode = ref('DKH')
// 输出表格选项
const allOutputs = ['design', 'quota', 'selfmade']
const selectedOutputs = ref([...allOutputs])
const allSelected = computed({
  get: () => selectedOutputs.value.length === allOutputs.length,
  set: (val) => {
    selectedOutputs.value = val ? [...allOutputs] : []
  },
})
const quotaType = ref('台')
const groupCode = ref(0)
const technicianName = ref('')
const materialGroups = ref([])
const reqFile = ref(null)
const reqFileName = ref('')
const logText = ref('')
const loading = ref(false)
const flowRuleCount = ref(0)

const fileReq = ref(null)

const canRun = computed(() => !!reqFile.value && selectedOutputs.value.length > 0 && !loading.value)

// 日志打印
const addLog = (msg) => {
  const time = new Date().toLocaleTimeString()
  logText.value += `[${time}] ${msg}\n`
}

// 加载数据库中的物料分类→设计BOM流程对照表（仅用于展示状态）
const loadFlowRules = async () => {
  try {
    const res = await bomApi.getFlowRules()
    flowRuleCount.value = (res.data || []).length
    addLog(`已从数据库加载物料分类对照表，共 ${flowRuleCount.value} 条规则`)
  } catch (err) {
    addLog(`加载物料分类对照表失败：${err.message || '未知错误'}`)
  }
}

// 加载物料组编码字典（自制件系列，用于自制件申请表）
const loadMaterialGroups = async () => {
  try {
    const res = await bomApi.getMaterialGroups('自制件')
    materialGroups.value = res.data || []
    addLog(`已加载物料组系列，共 ${materialGroups.value.length} 个（如：城轨系列2100）`)
  } catch (err) {
    addLog(`加载物料组系列失败：${err.message || '未知错误'}`)
  }
}
onMounted(() => {
  loadFlowRules()
  loadMaterialGroups()
})

// 需求文件选择
const handleReqFileChange = (e) => {
  const f = e.target.files[0]
  if (!f) return
  reqFile.value = f
  reqFileName.value = f.name
  addLog(`已加载需求文件：${f.name}`)
}

// 执行转换（调用后端接口）
const runConvert = async () => {
  logText.value = ''
  loading.value = true
  addLog('=====开始转换=====')
  try {
    addLog(`上传需求文件并提交转换，批次：${batchCode.value}，输出：${selectedOutputs.value.join('、')}，定额类型：${quotaType.value}，物料组：${groupCode.value}，技术员：${technicianName.value || '未填'} ...`)
    const response = await bomApi.convertBom({
      reqFile: reqFile.value,
      batchCode: batchCode.value,
      outputs: selectedOutputs.value.join(','),
      quotaType: quotaType.value,
      groupCode: groupCode.value,
      technicianName: technicianName.value,
    })

    // 触发浏览器下载（zip：勾选输出的表格）
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.download = 'BOM转换输出结果.zip'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)

    // 展示后端返回的警告信息
    const warningsRaw = response.headers?.['x-bom-warnings']
    if (warningsRaw) {
      let warnings = []
      try {
        warnings = JSON.parse(decodeURIComponent(warningsRaw))
      } catch (e) {
        warnings = [warningsRaw]
      }
      if (warnings.length) {
        warnings.forEach((w) => addLog(`警告：${w}`))
      }
    }

    addLog('转换完成！已自动下载 BOM转换输出结果.zip（包含勾选的表格）')
  } catch (err) {
    const msg = err?.error?.detail || err?.response?.data?.detail || err.message || '未知错误'
    addLog(`转换失败：${msg}`)
    console.error(err)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.bom-convert-container {
  max-width: 900px;
  margin: 30px auto;
  padding: 32px;
  background: #fff;
  border-radius: 10px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}
h1 {
  font-size: 22px;
  color: #1f2937;
  margin-bottom: 24px;
}
.section {
  margin-bottom: 24px;
}
.section-title {
  font-size: 16px;
  font-weight: bold;
  margin-bottom: 12px;
  color: #374151;
}
.select-input {
  padding: 8px 12px;
  min-width: 220px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 14px;
}
.checkbox-group {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  padding: 10px 0;
}
.checkbox-item {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  color: #374151;
  cursor: pointer;
  user-select: none;
}
.checkbox-item input[type='checkbox'] {
  width: 16px;
  height: 16px;
  cursor: pointer;
}
.upload-wrap {
  border: 2px dashed #cbd5e1;
  border-radius: 6px;
  padding: 20px;
  text-align: center;
  cursor: pointer;
  transition: all 0.2s;
}
.upload-wrap:hover {
  border-color: #3b82f6;
  background-color: #f0f7ff;
}
.file-item {
  margin-top: 10px;
  padding: 8px 12px;
  background: #eff6ff;
  border-radius: 4px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.btn-group {
  margin-top: 30px;
}
.btn-primary {
  padding: 10px 24px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 15px;
  background-color: #2563eb;
  color: white;
}
.btn-primary:disabled {
  background: #94a3b8;
  cursor: not-allowed;
}
.log-area {
  margin-top: 10px;
  background: #1e293b;
  color: #10fa47;
  padding: 14px;
  border-radius: 6px;
  min-height: 140px;
  font-family: Consolas, monospace;
  font-size: 13px;
  white-space: pre-wrap;
}
</style>
