<template>
  <CommonPage show-footer title="JSON 格式化工具">
    <div class="tool-container">
      <el-row :gutter="20">
        <el-col :span="12">
          <el-card class="editor-card">
            <template #header>
              <div class="card-header">
                <span>📝 输入 JSON</span>
                <div class="header-actions">
                  <el-button size="small" @click="formatJson" icon="MagicStick">格式化</el-button>
                  <el-button size="small" @click="clearInput" icon="Delete">清空</el-button>
                </div>
              </div>
            </template>
            <el-input
              v-model="inputJson"
              type="textarea"
              :rows="20"
              placeholder='请输入 JSON 字符串，例如：{"name":"test","value":123}'
              class="json-input"
            />
          </el-card>
        </el-col>

        <el-col :span="12">
          <el-card class="result-card">
            <template #header>
              <div class="card-header">
                <span>📋 格式化结果</span>
                <div class="header-actions">
                  <el-button size="small" @click="copyResult" icon="DocumentCopy">复制</el-button>
                </div>
              </div>
            </template>
            <el-input
              v-model="formattedJson"
              type="textarea"
              :rows="20"
              readonly
              class="json-output"
            />
          </el-card>
        </el-col>
      </el-row>

      <el-card class="info-card">
        <template #header>
          <span>ℹ️ 使用说明</span>
        </template>
        <div class="info-content">
          <p>JSON 格式化工具可以帮助您美化和验证 JSON 数据。</p>
          <ul>
            <li>支持压缩的 JSON 字符串格式化</li>
            <li>自动验证 JSON 格式是否正确</li>
            <li>提供一键复制功能</li>
          </ul>
        </div>
      </el-card>
    </div>
  </CommonPage>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import CommonPage from '@/components/page/CommonPage.vue'

const inputJson = ref('')
const formattedJson = ref('')

const formatJson = () => {
  if (!inputJson.value.trim()) {
    ElMessage.warning('请输入 JSON 字符串')
    return
  }

  try {
    const parsed = JSON.parse(inputJson.value)
    formattedJson.value = JSON.stringify(parsed, null, 2)
    ElMessage.success('格式化成功')
  } catch (error) {
    ElMessage.error('JSON 格式错误：' + error.message)
    formattedJson.value = ''
  }
}

const clearInput = () => {
  inputJson.value = ''
  formattedJson.value = ''
}

const copyResult = () => {
  if (formattedJson.value) {
    navigator.clipboard.writeText(formattedJson.value)
    ElMessage.success('已复制到剪贴板')
  }
}
</script>

<style scoped>
.tool-container {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  gap: 5px;
}

.json-input,
.json-output {
  font-family: 'Courier New', monospace;
  font-size: 13px;
}

.info-card {
  margin-top: 20px;
  background-color: #f8f9fa;
}

.info-content p {
  line-height: 1.8;
  color: #606266;
}

.info-content ul {
  margin-top: 10px;
  padding-left: 20px;
}

.info-content li {
  line-height: 2;
  color: #606266;
}
</style>
