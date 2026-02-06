<template>
  <NLayout has-sider wh-full>
    <NLayoutSider
      bordered
      content-style="padding: 24px;"
      :collapsed-width="0"
      :width="240"
      show-trigger="arrow-circle"
    >
      <h1>项目分类</h1>
      <br />
      <NTree
        block-line
        :data="projectCategories"
        key-field="id"
        label-field="name"
        default-expand-all
        :node-props="nodeProps"
      >
      </NTree>
    </NLayoutSider>
    <NLayoutContent>
      <CommonPage show-footer title="项目列表">
        <template #action>
          <NButton type="primary" @click="handleAdd">
            <TheIcon icon="material-symbols:add" :size="18" class="mr-5" />新建项目
          </NButton>
        </template>
        <!-- 表格 -->
        <CrudTable
          ref="$table"
          v-model:query-items="queryItems"
          :columns="columns"
          :get-data="getProjectList"
        >
          <template #queryBar>
            <QueryBarItem label="项目名称" :label-width="80">
              <NInput
                v-model:value="queryItems.project_name"
                clearable
                type="text"
                placeholder="请输入项目名称"
                @keypress.enter="$table?.handleSearch()"
              />
            </QueryBarItem>
            <QueryBarItem label="项目编号" :label-width="80">
              <NInput
                v-model:value="queryItems.project_serial_number"
                clearable
                type="text"
                placeholder="请输入项目编号"
                @keypress.enter="$table?.handleSearch()"
              />
            </QueryBarItem>
            <QueryBarItem label="项目负责人" :label-width="80">
              <NInput
                v-model:value="queryItems.project_manager"
                clearable
                type="text"
                placeholder="请输入项目负责人"
                @keypress.enter="$table?.handleSearch()"
              />
            </QueryBarItem>
            <QueryBarItem label="项目状态" :label-width="80">
              <NSelect
                v-model:value="queryItems.project_status"
                clearable
                :options="statusOptions"
                placeholder="请选择项目状态"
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
            :label-width="120"
            :model="modalForm"
            :rules="validateProjectForm"
          >
            <NFormItem label="项目编号" path="project_serial_number">
              <NInput v-model:value="modalForm.project_serial_number" clearable placeholder="请输入项目编号" />
            </NFormItem>
            <NFormItem label="项目名称" path="project_name">
              <NInput v-model:value="modalForm.project_name" clearable placeholder="请输入项目名称" />
            </NFormItem>
            <NFormItem label="项目负责人" path="project_manager">
              <NInput v-model:value="modalForm.project_manager" clearable placeholder="请输入项目负责人" />
            </NFormItem>
            <NFormItem label="项目状态" path="project_status">
              <NSelect
                v-model:value="modalForm.project_status"
                :options="statusOptions"
                placeholder="请选择项目状态"
              />
            </NFormItem>
            <NFormItem label="计划开始日期" path="planned_start_date">
              <NDatePicker
                v-model:value="modalForm.planned_start_date"
                type="date"
                clearable
                placeholder="请选择计划开始日期"
              />
            </NFormItem>
            <NFormItem label="计划结束日期" path="planned_end_date">
              <NDatePicker
                v-model:value="modalForm.planned_end_date"
                type="date"
                clearable
                placeholder="请选择计划结束日期"
              />
            </NFormItem>
            <NFormItem label="实际完成时间" path="actual_end_date">
              <NDatePicker
                v-model:value="modalForm.actual_end_date"
                type="datetime"
                clearable
                placeholder="请选择实际完成时间"
              />
            </NFormItem>
          </NForm>
        </CrudModal>
      </CommonPage>
    </NLayoutContent>
  </NLayout>
</template>

<script setup>
import { h, onMounted, ref } from 'vue'
import {
  NButton,
  NForm,
  NFormItem,
  NInput,
  NSelect,
  NDatePicker,
  NSpace,
  NTag,
  NPopconfirm,
  NLayout,
  NLayoutSider,
  NLayoutContent,
  NTree,
  useMessage,
} from 'naive-ui'

import CommonPage from '@/components/page/CommonPage.vue'
import QueryBarItem from '@/components/query-bar/QueryBarItem.vue'
import CrudTable from '@/components/table/CrudTable.vue'
import CrudModal from '@/components/table/CrudModal.vue'

import { formatDate, renderIcon } from '@/utils'
import TheIcon from '@/components/icon/TheIcon.vue'
import projectApi from '@/api/project'

const $table = ref(null)
const queryItems = ref({})
const $message = useMessage()

const modalVisible = ref(false)
const modalTitle = ref('')
const modalAction = ref('')
const modalLoading = ref(false)

const modalForm = ref({
  project_id: null,
  project_serial_number: '',
  project_name: '',
  project_manager: '',
  planned_start_date: null,
  planned_end_date: null,
  actual_end_date: null,
  project_status: '进行中',
})

const modalFormRef = ref(null)

// 项目状态选项
const statusOptions = [
  { label: '进行中', value: '进行中' },
  { label: '已完成', value: '已完成' },
  { label: '暂停', value: '暂停' },
  { label: '计划中', value: '计划中' },
]

// 处理新增
const handleAdd = () => {
  modalAction.value = 'add'
  modalTitle.value = '新建项目'
  modalForm.value = {
    project_id: null,
    project_serial_number: '',
    project_name: '',
    project_manager: '',
    planned_start_date: null,
    planned_end_date: null,
    actual_end_date: null,
    project_status: '进行中',
  }
  modalVisible.value = true
}

// 处理编辑
const handleEdit = (row) => {
  modalAction.value = 'edit'
  modalTitle.value = '编辑项目'
  modalForm.value = { ...row }
  // 转换日期格式
  if (modalForm.value.planned_start_date) {
    modalForm.value.planned_start_date = new Date(modalForm.value.planned_start_date).getTime()
  }
  if (modalForm.value.planned_end_date) {
    modalForm.value.planned_end_date = new Date(modalForm.value.planned_end_date).getTime()
  }
  if (modalForm.value.actual_end_date) {
    modalForm.value.actual_end_date = new Date(modalForm.value.actual_end_date).getTime()
  }
  modalVisible.value = true
}

// 处理删除
const handleDelete = async (params) => {
  try {
    await projectApi.deleteProject(params.project_id)
    $message?.success('删除成功')
    $table.value.handleSearch()
  } catch (error) {
    $message?.error(error.message || '删除失败')
  }
}

// 处理保存
const handleSave = async () => {
  try {
    await modalFormRef.value?.validate()
    
    modalLoading.value = true
    
    const formData = { ...modalForm.value }
    
    // 转换日期格式
    if (formData.planned_start_date) {
      formData.planned_start_date = new Date(formData.planned_start_date).toISOString().split('T')[0]
    }
    if (formData.planned_end_date) {
      formData.planned_end_date = new Date(formData.planned_end_date).toISOString().split('T')[0]
    }
    if (formData.actual_end_date) {
      formData.actual_end_date = new Date(formData.actual_end_date).toISOString()
    }
    
    if (modalAction.value === 'add') {
      await projectApi.createProject(formData)
      $message?.success('添加成功')
    } else {
      await projectApi.updateProject(formData.project_id, formData)
      $message?.success('更新成功')
    }
    
    modalVisible.value = false
    $table.value.handleSearch()
  } catch (error) {
    if (error.message) {
      $message?.error(error.message)
    }
  } finally {
    modalLoading.value = false
  }
}

// 项目分类数据
const projectCategories = ref([
  { id: 1, name: '进行中项目', status: '进行中' },
  { id: 2, name: '已完成项目', status: '已完成' },
  { id: 3, name: '暂停项目', status: '暂停' },
  { id: 4, name: '计划中项目', status: '计划中' },
])

onMounted(() => {
  $table.value.handleSearch()
})

// 表格列定义
const columns = [
  {
    title: '项目编号',
    key: 'project_serial_number',
    width: 120,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '项目名称',
    key: 'project_name',
    width: 150,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '项目负责人',
    key: 'project_manager',
    width: 100,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '计划开始日期',
    key: 'planned_start_date',
    width: 120,
    align: 'center',
    render(row) {
      return row.planned_start_date ? formatDate(row.planned_start_date) : '-'
    },
  },
  {
    title: '计划结束日期',
    key: 'planned_end_date',
    width: 120,
    align: 'center',
    render(row) {
      return row.planned_end_date ? formatDate(row.planned_end_date) : '-'
    },
  },
  {
    title: '项目状态',
    key: 'project_status',
    width: 100,
    align: 'center',
    render(row) {
      const statusMap = {
        '进行中': { type: 'info', text: '进行中' },
        '已完成': { type: 'success', text: '已完成' },
        '暂停': { type: 'warning', text: '暂停' },
        '计划中': { type: 'default', text: '计划中' },
      }
      const statusInfo = statusMap[row.project_status] || { type: 'default', text: row.project_status }
      return h(
        NTag,
        { type: statusInfo.type, style: { margin: '2px 3px' } },
        { default: () => statusInfo.text }
      )
    },
  },
  {
    title: '创建时间',
    key: 'created_at',
    align: 'center',
    width: 150,
    ellipsis: { tooltip: true },
    render(row) {
      return formatDate(row.created_at)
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
            onPositiveClick: () => handleDelete({ project_id: row.project_id }),
          },
          {
            trigger: () =>
              h(
                NButton,
                {
                  size: 'small',
                  type: 'error',
                },
                {
                  default: () => '删除',
                  icon: renderIcon('material-symbols:delete-outline', { size: 16 }),
                }
              ),
            default: () => h('div', {}, '确定删除该项目吗?'),
          }
        ),
      ]
    },
  },
]

// 获取项目列表
async function getProjectList(params = {}) {
  try {
    const response = await projectApi.getProjectList({
      page: params.page,
      page_size: params.page_size,
      project_name: params.project_name,
      project_serial_number: params.project_serial_number,
      project_manager: params.project_manager,
      project_status: params.project_status,
    })
    return response.data
  } catch (error) {
    $message?.error('获取项目列表失败')
    return { data: [], total: 0 }
  }
}

// 项目分类点击事件
const nodeProps = ({ option }) => {
  return {
    onClick() {
      queryItems.value.project_status = option.status
      $table.value.handleSearch()
    },
  }
}

// 表单验证规则
const validateProjectForm = {
  project_serial_number: [
    {
      required: true,
      message: '请输入项目编号',
      trigger: ['input', 'blur'],
    },
  ],
  project_name: [
    {
      required: true,
      message: '请输入项目名称',
      trigger: ['input', 'blur'],
    },
  ],
  project_manager: [
    {
      required: true,
      message: '请输入项目负责人',
      trigger: ['input', 'blur'],
    },
  ],
  project_status: [
    {
      required: true,
      message: '请选择项目状态',
      trigger: ['change'],
    },
  ],
}
</script>