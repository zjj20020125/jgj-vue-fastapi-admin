<template>
  <CommonPage show-footer title="文件上传">
    <template #action>
      <NButton type="primary" @click="handleAdd">
        <TheIcon icon="material-symbols:add" :size="18" class="mr-5" />上传文件
      </NButton>
    </template>
    <!-- 表格 -->
    <CrudTable
      ref="$table"
      v-model:query-items="queryItems"
      :columns="columns"
      :get-data="getFileList"
    >
      <template #queryBar>
        <QueryBarItem label="文件名" :label-width="60">
          <NInput
            v-model:value="queryItems.fileName"
            clearable
            type="text"
            placeholder="请输入文件名"
            @keypress.enter="$table?.handleSearch()"
          />
        </QueryBarItem>
        <QueryBarItem label="文件类型" :label-width="60">
          <NInput
            v-model:value="queryItems.fileType"
            clearable
            type="text"
            placeholder="请输入文件类型"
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
    >
      <NForm
        ref="modalFormRef"
        label-placement="left"
        label-align="left"
        :label-width="80"
        :model="modalForm"
        :rules="validateAddFile"
      >
        <NFormItem label="文件名" path="fileName">
          <NInput v-model:value="modalForm.fileName" clearable placeholder="请输入文件名" />
        </NFormItem>
        <NFormItem label="文件类型" path="fileType">
          <NInput v-model:value="modalForm.fileType" clearable placeholder="请输入文件类型" />
        </NFormItem>
        <NFormItem label="文件描述" path="fileDescription">
          <NInput v-model:value="modalForm.fileDescription" clearable placeholder="请输入文件描述" />
        </NFormItem>
        <NFormItem label="文件状态" path="fileStatus">
          <NSwitch
            v-model:value="modalForm.fileStatus"
            :checked-value="true"
            :unchecked-value="false"
          />
        </NFormItem>
      </NForm>
    </CrudModal>
  </CommonPage>
</template>

<script setup>
import { h, onMounted, ref, resolveDirective, withDirectives } from 'vue'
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
} from 'naive-ui'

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

// 模拟文件数据
const fileList = ref([
  {
    id: 1,
    fileName: '质量标准规范.pdf',
    fileType: 'PDF',
    fileDescription: '公司内部质量标准规范文档',
    fileStatus: true,
    createdAt: new Date(),
  },
  {
    id: 2,
    fileName: '检验报告.docx',
    fileType: 'DOCX',
    fileDescription: '产品检验报告模板',
    fileStatus: false,
    createdAt: new Date(),
  },
])

const modalVisible = ref(false)
const modalTitle = ref('')
const modalAction = ref('')
const modalLoading = ref(false)

const modalForm = ref({
  id: null,
  fileName: '',
  fileType: '',
  fileDescription: '',
  fileStatus: true,
})

const modalFormRef = ref(null)

// 手动实现CRUD功能
const handleAdd = () => {
  modalAction.value = 'add'
  modalTitle.value = '上传文件'
  modalForm.value = {
    id: null,
    fileName: '',
    fileType: '',
    fileDescription: '',
    fileStatus: true,
  }
  modalVisible.value = true
}

const handleEdit = (row) => {
  modalAction.value = 'edit'
  modalTitle.value = '编辑文件'
  modalForm.value = { ...row }
  modalVisible.value = true
}

const handleDelete = async (params, refresh = true) => {
  const fileId = params.id
  fileList.value = fileList.value.filter(item => item.id !== fileId)
  $message?.success('删除成功')
  if (refresh) $table.value?.handleSearch()
}

const handleSave = async () => {
  try {
    if (modalAction.value === 'add') {
      // 模拟上传文件
      const newFile = {
        id: fileList.value.length + 1,
        ...modalForm.value,
        createdAt: new Date(),
      }
      fileList.value.push(newFile)
      $message?.success('上传成功')
    } else {
      // 模拟更新文件
      const index = fileList.value.findIndex(item => item.id === modalForm.value.id)
      if (index !== -1) {
        fileList.value[index] = { ...modalForm.value }
        $message?.success('更新成功')
      }
    }
    modalVisible.value = false
    $table.value?.handleSearch()
  } catch (error) {
    $message?.error(error.message || '操作失败')
  }
}

onMounted(() => {
  $table.value?.handleSearch()
})

// 定义表格列
const columns = [
  {
    title: '文件名',
    key: 'fileName',
    width: 150,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '文件类型',
    key: 'fileType',
    width: 80,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '文件描述',
    key: 'fileDescription',
    width: 200,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '文件状态',
    key: 'fileStatus',
    width: 80,
    align: 'center',
    render(row) {
      return h(
        NTag,
        { type: row.fileStatus ? 'success' : 'error', style: { margin: '2px 3px' } },
        { default: () => (row.fileStatus ? '有效' : '无效') }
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
    width: 120,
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
            default: () => h('div', {}, '确定删除该文件吗?'),
          }
        ),
      ]
    },
  },
]

function getFileList(params = {}) {
  // 返回模拟数据
  return new Promise((resolve) => {
    setTimeout(() => {
      const page = params.page || 1
      const pageSize = params.page_size || 10
      
      // 简单的搜索过滤
      let filteredData = fileList.value
      if (params.fileName) {
        filteredData = filteredData.filter(item => 
          item.fileName.includes(params.fileName)
        )
      }
      if (params.fileType) {
        filteredData = filteredData.filter(item => 
          item.fileType.includes(params.fileType)
        )
      }
      
      const start = (page - 1) * pageSize
      const end = start + pageSize
      const data = filteredData.slice(start, end)
      
      resolve({
        data,
        total: filteredData.length,
        page,
        page_size: pageSize,
      })
    }, 100)
  })
}

// 表单验证规则
const validateAddFile = {
  fileName: [
    {
      required: true,
      message: '请输入文件名',
      trigger: ['input', 'blur'],
    },
  ],
  fileType: [
    {
      required: true,
      message: '请输入文件类型',
      trigger: ['input', 'blur'],
    },
  ],
}
</script>