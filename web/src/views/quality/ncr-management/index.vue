<template>
  <div class="ncr-management-container">
    <!-- 统计卡片 -->
    <n-grid cols="1 s:2 m:4" responsive="screen" :x-gap="12" :y-gap="12" class="mb-4">
      <n-grid-item>
        <n-card>
          <n-statistic label="总NCR数" :value="statistics.total_count">
            <template #prefix>
              <n-icon :component="DocumentTextOutline" />
            </template>
          </n-statistic>
        </n-card>
      </n-grid-item>
      <n-grid-item>
        <n-card>
          <n-statistic label="待处理" :value="statistics.pending_count" :precision="0">
            <template #prefix>
              <n-icon :component="TimeOutline" color="#f0a020" />
            </template>
          </n-statistic>
        </n-card>
      </n-grid-item>
      <n-grid-item>
        <n-card>
          <n-statistic label="处理中" :value="statistics.processing_count" :precision="0">
            <template #prefix>
              <n-icon :component="SyncOutline" color="#2080f0" />
            </template>
          </n-statistic>
        </n-card>
      </n-grid-item>
      <n-grid-item>
        <n-card>
          <n-statistic label="已完成" :value="statistics.completed_count + statistics.closed_count" :precision="0">
            <template #prefix>
              <n-icon :component="CheckmarkDoneOutline" color="#18a058" />
            </template>
          </n-statistic>
        </n-card>
      </n-grid-item>
    </n-grid>

    <!-- 搜索和操作区域 -->
    <n-card class="mb-4">
      <n-space vertical>
        <n-space>
          <n-input 
            v-model:value="searchParams.project_name" 
            placeholder="项目名称" 
            clearable
            style="width: 200px"
          />
          <n-input 
            v-model:value="searchParams.defect_type" 
            placeholder="缺陷类型" 
            clearable
            style="width: 150px"
          />
          <n-select 
            v-model:value="searchParams.status" 
            :options="statusOptions" 
            placeholder="状态"
            clearable
            style="width: 120px"
          />
          <n-select 
            v-model:value="searchParams.priority" 
            :options="priorityOptions" 
            placeholder="优先级"
            clearable
            style="width: 120px"
          />
          <n-button type="primary" @click="handleSearch">搜索</n-button>
          <n-button @click="handleReset">重置</n-button>
          <n-button type="success" @click="handleCreate">新建NCR</n-button>
        </n-space>
      </n-space>
    </n-card>

    <!-- NCR列表 -->
    <n-card title="NCR列表">
      <n-data-table
        :columns="columns"
        :data="ncrList"
        :pagination="pagination"
        :loading="loading"
        striped
        @update:page="handlePageChange"
      />
    </n-card>

    <!-- 创建/编辑NCR弹窗 -->
    <n-modal v-model:show="showModal" preset="card" style="width: 800px" title="NCR管理">
      <n-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-placement="left"
        label-width="120px"
      >
        <n-grid cols="1 s:2" :x-gap="12">
          <n-form-item-grid-item label="NCR编号" path="ncr_number">
            <n-input v-model:value="formData.ncr_number" placeholder="请输入NCR编号" />
          </n-form-item-grid-item>
          <n-form-item-grid-item label="项目名称" path="project_name">
            <n-input v-model:value="formData.project_name" placeholder="请输入项目名称" />
          </n-form-item-grid-item>
          <n-form-item-grid-item label="产品名称" path="product_name">
            <n-input v-model:value="formData.product_name" placeholder="请输入产品名称" />
          </n-form-item-grid-item>
          <n-form-item-grid-item label="供应商名称" path="supplier_name">
            <n-input v-model:value="formData.supplier_name" placeholder="请输入供应商名称" />
          </n-form-item-grid-item>
          <n-form-item-grid-item label="缺陷类型" path="defect_type">
            <n-input v-model:value="formData.defect_type" placeholder="请输入缺陷类型" />
          </n-form-item-grid-item>
          <n-form-item-grid-item label="检验员" path="inspector">
            <n-input v-model:value="formData.inspector" placeholder="请输入检验员" />
          </n-form-item-grid-item>
          <n-form-item-grid-item label="责任部门" path="responsible_department">
            <n-input v-model:value="formData.responsible_department" placeholder="请输入责任部门" />
          </n-form-item-grid-item>
          <n-form-item-grid-item label="优先级" path="priority">
            <n-select v-model:value="formData.priority" :options="priorityOptions" />
          </n-form-item-grid-item>
          <n-form-item-grid-item label="发现问题日期" path="discovery_date">
            <n-date-picker v-model:value="formData.discovery_date" type="date" clearable />
          </n-form-item-grid-item>
          <n-form-item-grid-item label="措施截止日期" path="action_deadline">
            <n-date-picker v-model:value="formData.action_deadline" type="date" clearable />
          </n-form-item-grid-item>
        </n-grid>
        
        <n-form-item label="缺陷描述" path="defect_description">
          <n-input 
            v-model:value="formData.defect_description" 
            type="textarea" 
            placeholder="请输入缺陷描述"
            :autosize="{ minRows: 3 }"
          />
        </n-form-item>
        
        <n-form-item label="纠正措施" path="corrective_action">
          <n-input 
            v-model:value="formData.corrective_action" 
            type="textarea" 
            placeholder="请输入纠正措施"
            :autosize="{ minRows: 2 }"
          />
        </n-form-item>
        
        <n-form-item label="预防措施" path="preventive_action">
          <n-input 
            v-model:value="formData.preventive_action" 
            type="textarea" 
            placeholder="请输入预防措施"
            :autosize="{ minRows: 2 }"
          />
        </n-form-item>
      </n-form>
      
      <template #footer>
        <n-space justify="end">
          <n-button @click="showModal = false">取消</n-button>
          <n-button type="primary" @click="handleSubmit" :loading="submitLoading">保存</n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { 
  NCard, NGrid, NGridItem, NStatistic, NIcon, NSpace, NInput, NSelect, 
  NButton, NDataTable, NModal, NForm, NFormItem, NFormItemGridItem, 
  NDatePicker, useMessage 
} from 'naive-ui'
import { DocumentTextOutline, TimeOutline, SyncOutline, CheckmarkDoneOutline } from '@vicons/ionicons5'
import api from '@/api/jgjncr'

const message = useMessage()

// 统计数据
const statistics = reactive({
  total_count: 0,
  pending_count: 0,
  processing_count: 0,
  completed_count: 0,
  closed_count: 0,
  high_priority_count: 0,
  medium_priority_count: 0,
  low_priority_count: 0,
  avg_resolution_days: 0,
  cost_impact_total: 0
})

// 搜索参数
const searchParams = reactive({
  project_name: '',
  defect_type: '',
  status: null,
  priority: null
})

// 状态选项
const statusOptions = [
  { label: '待处理', value: '待处理' },
  { label: '处理中', value: '处理中' },
  { label: '已完成', value: '已完成' },
  { label: '关闭', value: '关闭' }
]

// 优先级选项
const priorityOptions = [
  { label: '高', value: '高' },
  { label: '中', value: '中' },
  { label: '低', value: '低' }
]

// 表格数据
const ncrList = ref([])
const loading = ref(false)
const pagination = reactive({
  page: 1,
  pageSize: 10,
  itemCount: 0,
  showSizePicker: true,
  pageSizes: [10, 20, 50]
})

// 表格列定义
const columns = [
  {
    title: 'NCR编号',
    key: 'ncr_number',
    width: 120
  },
  {
    title: '项目名称',
    key: 'project_name',
    width: 150
  },
  {
    title: '产品名称',
    key: 'product_name',
    width: 120
  },
  {
    title: '缺陷类型',
    key: 'defect_type',
    width: 120
  },
  {
    title: '状态',
    key: 'status',
    width: 100,
    render(row) {
      const statusMap = {
        '待处理': { type: 'warning', text: '待处理' },
        '处理中': { type: 'info', text: '处理中' },
        '已完成': { type: 'success', text: '已完成' },
        '关闭': { type: 'default', text: '关闭' }
      }
      const status = statusMap[row.status] || { type: 'default', text: row.status }
      return h(NTag, { type: status.type }, { default: () => status.text })
    }
  },
  {
    title: '优先级',
    key: 'priority',
    width: 80,
    render(row) {
      const priorityMap = {
        '高': { type: 'error', text: '高' },
        '中': { type: 'warning', text: '中' },
        '低': { type: 'success', text: '低' }
      }
      const priority = priorityMap[row.priority] || { type: 'default', text: row.priority }
      return h(NTag, { type: priority.type }, { default: () => priority.text })
    }
  },
  {
    title: '检验员',
    key: 'inspector',
    width: 100
  },
  {
    title: '创建时间',
    key: 'created_at',
    width: 150,
    render(row) {
      return new Date(row.created_at).toLocaleDateString()
    }
  },
  {
    title: '操作',
    key: 'actions',
    width: 200,
    fixed: 'right',
    render(row) {
      return h(NSpace, {}, {
        default: () => [
          h(NButton, {
            size: 'small',
            onClick: () => handleView(row)
          }, { default: () => '查看' }),
          h(NButton, {
            size: 'small',
            type: 'primary',
            onClick: () => handleEdit(row)
          }, { default: () => '编辑' }),
          h(NButton, {
            size: 'small',
            type: 'success',
            onClick: () => handleUpdateStatus(row)
          }, { default: () => '更新状态' }),
          h(NButton, {
            size: 'small',
            type: 'error',
            onClick: () => handleDelete(row)
          }, { default: () => '删除' })
        ]
      })
    }
  }
]

// 弹窗相关
const showModal = ref(false)
const submitLoading = ref(false)
const formRef = ref(null)

const formData = reactive({
  id: null,
  ncr_number: '',
  project_name: '',
  product_name: '',
  supplier_name: '',
  defect_type: '',
  defect_description: '',
  defect_location: '',
  discovery_date: null,
  inspector: '',
  responsible_department: '',
  responsible_person: '',
  priority: '中',
  corrective_action: '',
  preventive_action: '',
  action_deadline: null
})

const formRules = {
  ncr_number: { required: true, message: '请输入NCR编号', trigger: 'blur' },
  project_name: { required: true, message: '请输入项目名称', trigger: 'blur' },
  product_name: { required: true, message: '请输入产品名称', trigger: 'blur' },
  defect_type: { required: true, message: '请输入缺陷类型', trigger: 'blur' },
  defect_description: { required: true, message: '请输入缺陷描述', trigger: 'blur' },
  discovery_date: { required: true, message: '请选择发现问题日期', trigger: 'change' },
  inspector: { required: true, message: '请输入检验员', trigger: 'blur' },
  responsible_department: { required: true, message: '请输入责任部门', trigger: 'blur' }
}

// 方法
const loadStatistics = async () => {
  try {
    const result = await api.getNcrStatistics()
    Object.assign(statistics, result)
  } catch (error) {
    console.error('加载统计信息失败:', error)
  }
}

const loadNcrList = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
      ...searchParams
    }
    const result = await api.getNcrList(params)
    ncrList.value = result.data
    pagination.itemCount = result.total
  } catch (error) {
    message.error('加载NCR列表失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.page = 1
  loadNcrList()
}

const handleReset = () => {
  Object.keys(searchParams).forEach(key => {
    searchParams[key] = key === 'status' || key === 'priority' ? null : ''
  })
  handleSearch()
}

const handlePageChange = (page) => {
  pagination.page = page
  loadNcrList()
}

const handleCreate = () => {
  resetFormData()
  showModal.value = true
}

const handleView = (row) => {
  // 查看详情逻辑
  message.info(`查看NCR: ${row.ncr_number}`)
}

const handleEdit = (row) => {
  Object.assign(formData, row)
  formData.discovery_date = row.discovery_date ? new Date(row.discovery_date).getTime() : null
  formData.action_deadline = row.action_deadline ? new Date(row.action_deadline).getTime() : null
  showModal.value = true
}

const handleUpdateStatus = async (row) => {
  try {
    await api.updateNcrStatus(row.id)
    message.success('状态更新成功')
    loadNcrList()
    loadStatistics()
  } catch (error) {
    message.error('状态更新失败')
  }
}

const handleDelete = async (row) => {
  try {
    await $dialog.confirm({
      title: '确认删除',
      content: `确定要删除NCR ${row.ncr_number} 吗？`,
      async confirm() {
        await api.deleteNcr(row.id)
        message.success('删除成功')
        loadNcrList()
        loadStatistics()
      }
    })
  } catch (error) {
    message.error('删除失败')
  }
}

const handleSubmit = async () => {
  try {
    await formRef.value.validate()
    submitLoading.value = true
    
    const submitData = { ...formData }
    if (submitData.discovery_date) {
      submitData.discovery_date = new Date(submitData.discovery_date).toISOString().split('T')[0]
    }
    if (submitData.action_deadline) {
      submitData.action_deadline = new Date(submitData.action_deadline).toISOString().split('T')[0]
    }
    
    if (formData.id) {
      await api.updateNcr(formData.id, submitData)
      message.success('更新成功')
    } else {
      await api.createNcr(submitData)
      message.success('创建成功')
    }
    
    showModal.value = false
    loadNcrList()
    loadStatistics()
  } catch (error) {
    if (error instanceof Error) {
      message.error(error.message)
    }
  } finally {
    submitLoading.value = false
  }
}

const resetFormData = () => {
  Object.keys(formData).forEach(key => {
    if (key === 'priority') {
      formData[key] = '中'
    } else if (key === 'id') {
      formData[key] = null
    } else {
      formData[key] = ''
    }
  })
  formData.discovery_date = null
  formData.action_deadline = null
}

// 生命周期
onMounted(() => {
  loadStatistics()
  loadNcrList()
})
</script>

<style scoped>
.ncr-management-container {
  padding: 20px;
}

.mb-4 {
  margin-bottom: 1rem;
}
</style>