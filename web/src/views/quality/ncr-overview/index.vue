<template>
  <CommonPage show-footer title="NCR总览">
    <template #action>
      <NButton type="primary" @click="handleAdd">
        <TheIcon icon="material-symbols:add" :size="18" class="mr-5" />新建NCR
      </NButton>
    </template>
    <!-- 表格 -->
    <CrudTable
      ref="$table"
      v-model:query-items="queryItems"
      :columns="columns"
      :get-data="getNcrList"
    >
      <template #queryBar>
        <QueryBarItem label="NCR编号" :label-width="60">
          <NInput
            v-model:value="queryItems.ncrNumber"
            clearable
            type="text"
            placeholder="请输入NCR编号"
            @keypress.enter="$table?.handleSearch()"
          />
        </QueryBarItem>
        <QueryBarItem label="产品名称" :label-width="60">
          <NInput
            v-model:value="queryItems.productName"
            clearable
            type="text"
            placeholder="请输入产品名称"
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
        :rules="validateAddNcr"
      >
        <NFormItem label="NCR编号" path="ncrNumber">
          <NInput v-model:value="modalForm.ncrNumber" clearable placeholder="请输入NCR编号" />
        </NFormItem>
        <NFormItem label="产品名称" path="productName">
          <NInput v-model:value="modalForm.productName" clearable placeholder="请输入产品名称" />
        </NFormItem>
        <NFormItem label="问题描述" path="problemDescription">
          <NInput v-model:value="modalForm.problemDescription" clearable placeholder="请输入问题描述" />
        </NFormItem>
        <NFormItem label="NCR状态" path="ncrStatus">
          <NSwitch
            v-model:value="modalForm.ncrStatus"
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

// 模拟NCR数据
const ncrList = ref([
  {
    id: 1,
    ncrNumber: 'NCR-2023-001',
    productName: '结构件A',
    problemDescription: '尺寸偏差超出公差范围',
    ncrStatus: true,
    createdAt: new Date(),
  },
  {
    id: 2,
    ncrNumber: 'NCR-2023-002',
    productName: '结构件B',
    problemDescription: '表面划伤',
    ncrStatus: false,
    createdAt: new Date(),
  },
])

const modalVisible = ref(false)
const modalTitle = ref('')
const modalAction = ref('')
const modalLoading = ref(false)

const modalForm = ref({
  id: null,
  ncrNumber: '',
  productName: '',
  problemDescription: '',
  ncrStatus: true,
})

const modalFormRef = ref(null)

// 手动实现CRUD功能
const handleAdd = () => {
  modalAction.value = 'add'
  modalTitle.value = '新建NCR'
  modalForm.value = {
    id: null,
    ncrNumber: '',
    productName: '',
    problemDescription: '',
    ncrStatus: true,
  }
  modalVisible.value = true
}

const handleEdit = (row) => {
  modalAction.value = 'edit'
  modalTitle.value = '编辑NCR'
  modalForm.value = { ...row }
  modalVisible.value = true
}

const handleDelete = async (params, refresh = true) => {
  const ncrId = params.id
  ncrList.value = ncrList.value.filter(item => item.id !== ncrId)
  $message?.success('删除成功')
  if (refresh) $table.value?.handleSearch()
}

const handleSave = async () => {
  try {
    if (modalAction.value === 'add') {
      // 模拟添加NCR
      const newNcr = {
        id: ncrList.value.length + 1,
        ...modalForm.value,
        createdAt: new Date(),
      }
      ncrList.value.push(newNcr)
      $message?.success('添加成功')
    } else {
      // 模拟更新NCR
      const index = ncrList.value.findIndex(item => item.id === modalForm.value.id)
      if (index !== -1) {
        ncrList.value[index] = { ...modalForm.value }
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
    title: 'NCR编号',
    key: 'ncrNumber',
    width: 100,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '产品名称',
    key: 'productName',
    width: 100,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '问题描述',
    key: 'problemDescription',
    width: 150,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: 'NCR状态',
    key: 'ncrStatus',
    width: 80,
    align: 'center',
    render(row) {
      return h(
        NTag,
        { type: row.ncrStatus ? 'success' : 'error', style: { margin: '2px 3px' } },
        { default: () => (row.ncrStatus ? '处理中' : '已关闭') }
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
            default: () => h('div', {}, '确定删除该NCR吗?'),
          }
        ),
      ]
    },
  },
]

function getNcrList(params = {}) {
  // 返回模拟数据
  return new Promise((resolve) => {
    setTimeout(() => {
      const page = params.page || 1
      const pageSize = params.page_size || 10
      
      // 简单的搜索过滤
      let filteredData = ncrList.value
      if (params.ncrNumber) {
        filteredData = filteredData.filter(item => 
          item.ncrNumber.includes(params.ncrNumber)
        )
      }
      if (params.productName) {
        filteredData = filteredData.filter(item => 
          item.productName.includes(params.productName)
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
const validateAddNcr = {
  ncrNumber: [
    {
      required: true,
      message: '请输入NCR编号',
      trigger: ['input', 'blur'],
    },
  ],
  productName: [
    {
      required: true,
      message: '请输入产品名称',
      trigger: ['input', 'blur'],
    },
  ],
}
</script>