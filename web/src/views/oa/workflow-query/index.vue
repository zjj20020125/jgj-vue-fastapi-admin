<template>
  <CommonPage show-footer title="流程查询">
    <template #action>
      <NButton type="primary" @click="handleAdd">
        <TheIcon icon="material-symbols:add" :size="18" class="mr-5" />新建流程
      </NButton>
    </template>
    <!-- 表格 -->
    <CrudTable
      ref="$table"
      v-model:query-items="queryItems"
      :columns="columns"
      :get-data="getWorkflowList"
    >
      <template #queryBar>
        <QueryBarItem label="流程名称" :label-width="80">
          <NInput
            v-model:value="queryItems.workflowName"
            clearable
            type="text"
            placeholder="请输入流程名称"
            @keypress.enter="$table?.handleSearch()"
          />
        </QueryBarItem>
        <QueryBarItem label="申请人" :label-width="60">
          <NInput
            v-model:value="queryItems.applicant"
            clearable
            type="text"
            placeholder="请输入申请人"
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
        :rules="validateAddWorkflow"
      >
        <NFormItem label="流程名称" path="workflowName">
          <NInput v-model:value="modalForm.workflowName" clearable placeholder="请输入流程名称" />
        </NFormItem>
        <NFormItem label="申请人" path="applicant">
          <NInput v-model:value="modalForm.applicant" clearable placeholder="请输入申请人" />
        </NFormItem>
        <NFormItem label="流程状态" path="workflowStatus">
          <NSwitch
            v-model:value="modalForm.workflowStatus"
            :checked-value="true"
            :unchecked-value="false"
          />
        </NFormItem>
        <NFormItem label="流程描述" path="workflowDescription">
          <NInput v-model:value="modalForm.workflowDescription" clearable placeholder="请输入流程描述" />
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

// 模拟流程数据
const workflowList = ref([
  {
    id: 1,
    workflowName: '请假申请',
    applicant: '张三',
    workflowStatus: true,
    workflowDescription: '员工请假申请流程',
    createdAt: new Date(),
  },
  {
    id: 2,
    workflowName: '报销申请',
    applicant: '李四',
    workflowStatus: false,
    workflowDescription: '费用报销申请流程',
    createdAt: new Date(),
  },
  {
    id: 3,
    workflowName: '采购申请',
    applicant: '王五',
    workflowStatus: true,
    workflowDescription: '采购申请审批流程',
    createdAt: new Date(),
  },
])

const modalVisible = ref(false)
const modalTitle = ref('')
const modalAction = ref('')
const modalLoading = ref(false)

const modalForm = ref({
  id: null,
  workflowName: '',
  applicant: '',
  workflowStatus: true,
  workflowDescription: '',
})

const modalFormRef = ref(null)

// 手动实现CRUD功能
const handleAdd = () => {
  modalAction.value = 'add'
  modalTitle.value = '新建流程'
  modalForm.value = {
    id: null,
    workflowName: '',
    applicant: '',
    workflowStatus: true,
    workflowDescription: '',
  }
  modalVisible.value = true
}

const handleEdit = (row) => {
  modalAction.value = 'edit'
  modalTitle.value = '编辑流程'
  modalForm.value = { ...row }
  modalVisible.value = true
}

const handleDelete = async (params, refresh = true) => {
  const workflowId = params.id
  workflowList.value = workflowList.value.filter(item => item.id !== workflowId)
  $message?.success('删除成功')
  if (refresh) $table.value?.handleSearch()
}

const handleSave = async () => {
  try {
    if (modalAction.value === 'add') {
      // 模拟添加流程
      const newWorkflow = {
        id: workflowList.value.length + 1,
        ...modalForm.value,
        createdAt: new Date(),
      }
      workflowList.value.push(newWorkflow)
      $message?.success('添加成功')
    } else {
      // 模拟更新流程
      const index = workflowList.value.findIndex(item => item.id === modalForm.value.id)
      if (index !== -1) {
        workflowList.value[index] = { ...modalForm.value }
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
    title: '流程名称',
    key: 'workflowName',
    width: 120,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '申请人',
    key: 'applicant',
    width: 80,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '流程状态',
    key: 'workflowStatus',
    width: 80,
    align: 'center',
    render(row) {
      return h(
        NTag,
        { type: row.workflowStatus ? 'success' : 'error', style: { margin: '2px 3px' } },
        { default: () => (row.workflowStatus ? '进行中' : '已完成') }
      )
    },
  },
  {
    title: '流程描述',
    key: 'workflowDescription',
    width: 150,
    align: 'center',
    ellipsis: { tooltip: true },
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
            default: () => h('div', {}, '确定删除该流程吗?'),
          }
        ),
      ]
    },
  },
]

function getWorkflowList(params = {}) {
  // 返回模拟数据
  return new Promise((resolve) => {
    setTimeout(() => {
      const page = params.page || 1
      const pageSize = params.page_size || 10
      
      // 简单的搜索过滤
      let filteredData = workflowList.value
      if (params.workflowName) {
        filteredData = filteredData.filter(item => 
          item.workflowName.includes(params.workflowName)
        )
      }
      if (params.applicant) {
        filteredData = filteredData.filter(item => 
          item.applicant.includes(params.applicant)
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
const validateAddWorkflow = {
  workflowName: [
    {
      required: true,
      message: '请输入流程名称',
      trigger: ['input', 'blur'],
    },
  ],
  applicant: [
    {
      required: true,
      message: '请输入申请人',
      trigger: ['input', 'blur'],
    },
  ],
}
</script>