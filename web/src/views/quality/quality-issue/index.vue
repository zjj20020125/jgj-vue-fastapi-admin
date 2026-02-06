<template>
  <CommonPage show-footer title="质量问题">
    <template #action>
      <NButton type="primary" @click="handleAdd">
        <TheIcon icon="material-symbols:add" :size="18" class="mr-5" />新建问题
      </NButton>
    </template>
    <!-- 表格 -->
    <CrudTable
      ref="$table"
      v-model:query-items="queryItems"
      :columns="columns"
      :get-data="getIssueList"
    >
      <template #queryBar>
        <QueryBarItem label="项目名称" :label-width="60">
          <NInput
            v-model:value="queryItems.projectName"
            clearable
            type="text"
            placeholder="请输入项目名称"
            @keypress.enter="$table?.handleSearch()"
          />
        </QueryBarItem>
        <QueryBarItem label="车号" :label-width="60">
          <NInput
            v-model:value="queryItems.carNumber"
            clearable
            type="text"
            placeholder="请输入车号"
            @keypress.enter="$table?.handleSearch()"
          />
        </QueryBarItem>
        <QueryBarItem label="工序" :label-width="60">
          <NInput
            v-model:value="queryItems.processStep"
            clearable
            type="text"
            placeholder="请输入工序"
            @keypress.enter="$table?.handleSearch()"
          />
        </QueryBarItem>
      </template>
    </CrudTable>

    <!-- 新增/编辑 弹窗 -->
    <CrudModal
      v-model:visible="modalVisible"
      :title="modalTitle"
      :loading="modalLoading"
      @save="handleSave"
      :show-footer="!imageUploadMode"
    >
      <!-- 如果处于图片上传模式，则显示图片上传界面 -->
      <template v-if="imageUploadMode">
        <div class="image-upload-section">
          <h3>上传缺陷照片</h3>
          <div class="upload-container">
            <NUpload
              v-model:file-list="imageFileList"
              action="/api/upload"
              :headers="{ Authorization: `Bearer ${getToken()}` }"
              :max-count="10"
              list-type="image-card"
              @finish="handleImageUploadFinish"
            >
              <NButton>上传图片</NButton>
            </NUpload>
          </div>
          <div class="image-preview" v-if="previewImages.length > 0">
            <h4>已上传图片:</h4>
            <div class="preview-grid">
              <div v-for="(img, index) in previewImages" :key="index" class="preview-item">
                <img :src="img.url" :alt="img.name" class="preview-img" />
                <NButton size="tiny" @click="removeImage(index)" type="error">删除</NButton>
              </div>
            </div>
          </div>
          <div class="modal-actions">
            <NButton @click="cancelImageUpload">取消</NButton>
            <NButton @click="continueToForm" type="primary">继续编辑表单</NButton>
          </div>
        </div>
      </template>
      <!-- 正常表单模式 -->
      <template v-else>
        <NForm
          ref="modalFormRef"
          label-placement="left"
          label-align="left"
          :label-width="100"
          :model="modalForm"
          :rules="validateAddIssue"
        >
          <NFormItem label="序号" path="sequenceNumber">
            <NInput v-model:value="modalForm.sequenceNumber" clearable placeholder="请输入序号" />
          </NFormItem>
          <NFormItem label="项目名称" path="projectName">
            <NAutoComplete
              v-model:value="modalForm.projectName"
              :options="projectNameOptions"
              placeholder="请输入项目名称"
              :input-props="{
                autocomplete: 'disabled'
              }"
            />
          </NFormItem>
          <NFormItem label="车号" path="carNumber">
            <NAutoComplete
              v-model:value="modalForm.carNumber"
              :options="carNumberOptions"
              placeholder="请输入车号"
              :input-props="{
                autocomplete: 'disabled'
              }"
            />
          </NFormItem>
          <NFormItem label="工序" path="processStep">
            <NAutoComplete
              v-model:value="modalForm.processStep"
              :options="processStepOptions"
              placeholder="请输入工序"
              :input-props="{
                autocomplete: 'disabled'
              }"
            />
          </NFormItem>
          <NFormItem label="缺陷个数" path="defectCount">
            <NInputNumber
              v-model:value="modalForm.defectCount"
              :min="0"
              placeholder="请输入缺陷个数"
              style="width: 100%"
            />
          </NFormItem>
          <NFormItem label="缺陷照片" path="defectPhotos">
            <NButton @click="openImageUpload" type="primary" ghost>上传缺陷照片</NButton>
            <div class="photo-preview" v-if="modalForm.defectPhotos && modalForm.defectPhotos.length > 0">
              <div v-for="(photo, index) in modalForm.defectPhotos" :key="index" class="photo-item">
                <img :src="photo.url" :alt="photo.name" class="photo-thumb" @click="previewPhoto(photo.url)" />
              </div>
            </div>
          </NFormItem>
          <NFormItem label="返工人员" path="reworkPersonnel">
            <NSelect
              v-model:value="modalForm.reworkPersonnel"
              :options="personnelOptions"
              placeholder="请选择返工人员"
            />
          </NFormItem>
          <NFormItem label="复探人员" path="retestPersonnel">
            <NSelect
              v-model:value="modalForm.retestPersonnel"
              :options="personnelOptions"
              placeholder="请选择复探人员"
            />
          </NFormItem>
          <NFormItem label="复探结果" path="retestResult">
            <NInput
              v-model:value="modalForm.retestResult"
              type="textarea"
              :autosize="{ minRows: 3, maxRows: 5 }"
              placeholder="请输入复探结果"
            />
          </NFormItem>
        </NForm>
      </template>
    </CrudModal>
    
    <!-- 图片预览弹窗 -->
    <NModal v-model:show="showPreviewModal">
      <NCard
        style="width: 80%; max-width: 800px;"
        :bordered="true"
        size="huge"
        role="dialog"
        aria-modal="true"
      >
        <img :src="currentPreviewImage" style="width: 100%; height: auto;" />
      </NCard>
    </NModal>
  </CommonPage>
</template>

<script setup>
import { h, onMounted, ref, resolveDirective, withDirectives, reactive } from 'vue'
import {
  NButton,
  NForm,
  NFormItem,
  NInput,
  NSpace,
  NSwitch,
  NTag,
  NPopconfirm,
  useMessage,
  NUpload,
  NAutoComplete,
  NInputNumber,
  NSelect,
  NModal,
  NCard
} from 'naive-ui'
import { getToken } from '@/utils/auth'
import api from '@/api'

import CommonPage from '@/components/page/CommonPage.vue'
import QueryBarItem from '@/components/query-bar/QueryBarItem.vue'
import CrudModal from '@/components/table/CrudModal.vue'
import CrudTable from '@/components/table/CrudTable.vue'

import { formatDate, renderIcon } from '@/utils'
import TheIcon from '@/components/icon/TheIcon.vue'

const $table = ref(null)
const queryItems = ref({})
const vPermission = resolveDirective('permission')
const $message = useMessage()

// 图片上传相关
const imageUploadMode = ref(false)
const imageFileList = ref([])
const previewImages = ref([])
const showPreviewModal = ref(false)
const currentPreviewImage = ref('')

// 历史记录选项
const projectNameOptions = ref([])
const carNumberOptions = ref([])
const processStepOptions = ref([])

// 人员选项
const personnelOptions = ref([
  { label: '张三', value: '张三' },
  { label: '李四', value: '李四' },
  { label: '王五', value: '王五' },
  { label: '赵六', value: '赵六' },
  { label: '钱七', value: '钱七' }
])

// 模态框状态
const modalVisible = ref(false)
const modalTitle = ref('')
const modalAction = ref('')
const modalLoading = ref(false)

const modalForm = ref({
  id: null,
  sequenceNumber: '',
  projectName: '',
  carNumber: '',
  processStep: '',
  defectCount: 0,
  defectPhotos: [],
  reworkPersonnel: null,
  retestPersonnel: null,
  retestResult: '',
})

const modalFormRef = ref(null)

// 获取历史记录
const fetchHistoryRecords = async () => {
  try {
    // 获取项目名称历史记录
    const projectRes = await api.get('/quality_issue', { params: { limit: 100 } })
    const projects = [...new Set(projectRes.data.data.map(item => item.projectName))]
    projectNameOptions.value = projects.map(name => ({ label: name, value: name }))
    
    // 获取车号历史记录
    const cars = [...new Set(projectRes.data.data.map(item => item.carNumber))]
    carNumberOptions.value = cars.map(name => ({ label: name, value: name }))
    
    // 获取工序历史记录
    const processes = [...new Set(projectRes.data.data.map(item => item.processStep))]
    processStepOptions.value = processes.map(name => ({ label: name, value: name }))
  } catch (error) {
    console.error('获取历史记录失败:', error)
    // 如果API不可用，使用默认选项
    projectNameOptions.value = [
      { label: '项目A', value: '项目A' },
      { label: '项目B', value: '项目B' },
      { label: '项目C', value: '项目C' },
      { label: '项目D', value: '项目D' }
    ]
    
    carNumberOptions.value = [
      { label: '车号001', value: '车号001' },
      { label: '车号002', value: '车号002' },
      { label: '车号003', value: '车号003' },
      { label: '车号004', value: '车号004' }
    ]
    
    processStepOptions.value = [
      { label: '焊接工序', value: '焊接工序' },
      { label: '装配工序', value: '装配工序' },
      { label: '涂装工序', value: '涂装工序' },
      { label: '检验工序', value: '检验工序' }
    ]
  }
}

// 手动实现CRUD功能
const handleAdd = () => {
  modalAction.value = 'add'
  modalTitle.value = '新建问题'
  modalForm.value = {
    id: null,
    sequenceNumber: '',
    projectName: '',
    carNumber: '',
    processStep: '',
    defectCount: 0,
    defectPhotos: [],
    reworkPersonnel: null,
    retestPersonnel: null,
    retestResult: '',
  }
  imageUploadMode.value = false
  modalVisible.value = true
}

const handleEdit = (row) => {
  modalAction.value = 'edit'
  modalTitle.value = '编辑问题'
  // 克隆行数据以防止直接修改原数据
  modalForm.value = { ...row }
  imageUploadMode.value = false
  modalVisible.value = true
}

const handleDelete = async (params, refresh = true) => {
  try {
    const res = await api.delete(`/quality_issue/${params.id}`)
    $message?.success('删除成功')
    if (refresh) $table.value?.handleSearch()
  } catch (error) {
    $message?.error('删除失败: ' + (error.response?.data?.detail || error.message))
  }
}

const handleSave = async () => {
  try {
    // 验证表单
    await modalFormRef.value?.validate()
    
    if (modalAction.value === 'add') {
      // 添加新记录
      const res = await api.post('/quality_issue', {
        ...modalForm.value,
        defectPhotos: JSON.stringify(modalForm.value.defectPhotos || [])
      })
      $message?.success('添加成功')
    } else {
      // 更新现有记录
      const res = await api.put(`/quality_issue/${modalForm.value.id}`, {
        ...modalForm.value,
        defectPhotos: JSON.stringify(modalForm.value.defectPhotos || [])
      })
      $message?.success('更新成功')
    }
    modalVisible.value = false
    $table.value?.handleSearch()
  } catch (error) {
    $message?.error(error.message || '操作失败')
  }
}

onMounted(() => {
  $table.value?.handleSearch()
  fetchHistoryRecords()
})

// 定义表格列
const columns = [
  {
    title: '序号',
    key: 'sequenceNumber',
    width: 100,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '项目名称',
    key: 'projectName',
    width: 120,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '车号',
    key: 'carNumber',
    width: 100,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '工序',
    key: 'processStep',
    width: 100,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '缺陷个数',
    key: 'defectCount',
    width: 80,
    align: 'center',
  },
  {
    title: '返工人员',
    key: 'reworkPersonnel',
    width: 80,
    align: 'center',
  },
  {
    title: '复探人员',
    key: 'retestPersonnel',
    width: 80,
    align: 'center',
  },
  {
    title: '状态',
    key: 'isActive',
    width: 80,
    align: 'center',
    render(row) {
      return h(
        NTag,
        { type: row.isActive ? 'success' : 'error', style: { margin: '2px 3px' } },
        { default: () => (row.isActive ? '激活' : '停用') }
      )
    },
  },
  {
    title: '创建时间',
    key: 'createdAt',
    align: 'center',
    width: 100,
    ellipsis: { tooltip: true },
    render(row) {
      return h(
        NButton,
        { size: 'small', type: 'text', ghost: true },
        {
          default: () => formatDate(row.createdAt),
          icon: renderIcon('mdi:update', { size: 16 }),
        }
      )
    },
  },
  {
    title: '操作',
    key: 'actions',
    width: 150,
    align: 'center',
    fixed: 'right',
    render(row) {
      return [
        h(
          NButton,
          {
            size: 'small',
            type: 'primary',
            style: 'margin-right: 8px;',
            onClick: () => handleEdit(row),
          },
          {
            default: () => '编辑',
            icon: renderIcon('material-symbols:edit', { size: 16 }),
          }
        ),
        h(
          NPopconfirm,
          {
            onPositiveClick: () => handleDelete({ id: row.id }, false),
          },
          {
            trigger: () =>
              h(
                NButton,
                {
                  size: 'small',
                  type: 'error',
                  style: 'margin-right: 8px;',
                },
                {
                  default: () => '删除',
                  icon: renderIcon('material-symbols:delete-outline', { size: 16 }),
                }
              ),
            default: () => h('div', {}, '确定删除该问题吗?'),
          }
        ),
      ]
    },
  },
]

// API调用函数
function getIssueList(params = {}) {
  // 调用API获取质量问题列表
  return new Promise(async (resolve) => {
    try {
      const queryParams = {
        skip: ((params.page || 1) - 1) * (params.page_size || 10),
        limit: params.page_size || 10,
        ...params
      }
      const res = await api.get('/quality_issue', { params: queryParams })
      resolve(res.data)
    } catch (error) {
      console.error('获取质量问题列表失败:', error)
      // 返回模拟数据
      resolve({
        data: [],
        total: 0,
        page: params.page || 1,
        page_size: params.page_size || 10,
      })
    }
  })
}

// 图片上传功能
const openImageUpload = () => {
  // 初始化图片列表
  previewImages.value = [...(modalForm.value.defectPhotos || [])]
  imageUploadMode.value = true
}

const handleImageUploadFinish = (options) => {
  // 处理上传完成的图片
  const newImage = {
    url: options.response?.url || options.file.url || 'https://via.placeholder.com/150',
    name: options.file.name || 'uploaded_image.jpg'
  }
  previewImages.value.push(newImage)
  return newImage
}

const removeImage = (index) => {
  previewImages.value.splice(index, 1)
}

const cancelImageUpload = () => {
  imageUploadMode.value = false
}

const continueToForm = () => {
  // 将选中的图片同步到表单
  modalForm.value.defectPhotos = [...previewImages.value]
  imageUploadMode.value = false
}

const previewPhoto = (imageUrl) => {
  currentPreviewImage.value = imageUrl
  showPreviewModal.value = true
}

// 表单验证规则
const validateAddIssue = {
  sequenceNumber: [
    {
      required: true,
      message: '请输入序号',
      trigger: ['input', 'blur'],
    },
  ],
  projectName: [
    {
      required: true,
      message: '请输入项目名称',
      trigger: ['input', 'blur'],
    },
  ],
  carNumber: [
    {
      required: true,
      message: '请输入车号',
      trigger: ['input', 'blur'],
    },
  ],
  processStep: [
    {
      required: true,
      message: '请输入工序',
      trigger: ['input', 'blur'],
    },
  ],
  defectCount: [
    {
      required: true,
      message: '请输入缺陷个数',
      trigger: ['input', 'blur'],
    },
  ],
  reworkPersonnel: [
    {
      required: true,
      message: '请选择返工人员',
      trigger: ['change'],
    },
  ],
  retestPersonnel: [
    {
      required: true,
      message: '请选择复探人员',
      trigger: ['change'],
    },
  ],
}
</script>

<style scoped>
.image-upload-section {
  padding: 20px;
}

.upload-container {
  margin-bottom: 20px;
}

.image-preview {
  margin-top: 20px;
}

.preview-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
  gap: 10px;
}

.preview-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.preview-img {
  width: 100px;
  height: 100px;
  object-fit: cover;
  border: 1px solid #eee;
  border-radius: 4px;
}

.photo-preview {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 10px;
}

.photo-item {
  position: relative;
}

.photo-thumb {
  width: 80px;
  height: 80px;
  object-fit: cover;
  border: 1px solid #eee;
  border-radius: 4px;
  cursor: pointer;
}

.modal-actions {
  display: flex;
  justify-content: space-between;
  margin-top: 20px;
}
</style>