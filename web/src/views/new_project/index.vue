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
      <CommonPage show-footer title="新制项目管理">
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
            <QueryBarItem label="项目名称" :label-width="60">
              <NInput
                v-model:value="queryItems.projectName"
                clearable
                type="text"
                placeholder="请输入项目名称"
                @keypress.enter="$table?.handleSearch()"
              />
            </QueryBarItem>
            <QueryBarItem label="项目编号" :label-width="60">
              <NInput
                v-model:value="queryItems.projectCode"
                clearable
                type="text"
                placeholder="请输入项目编号"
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
            :rules="validateAddProject"
          >
            <NFormItem label="项目名称" path="projectName">
              <NInput v-model:value="modalForm.projectName" clearable placeholder="请输入项目名称" />
            </NFormItem>
            <NFormItem label="项目编号" path="projectCode">
              <NInput v-model:value="modalForm.projectCode" clearable placeholder="请输入项目编号" />
            </NFormItem>
            <NFormItem label="项目负责人" path="projectManager">
              <NInput v-model:value="modalForm.projectManager" clearable placeholder="请输入项目负责人" />
            </NFormItem>
            <NFormItem label="项目状态" path="projectStatus">
              <NSwitch
                v-model:value="modalForm.projectStatus"
                :checked-value="true"
                :unchecked-value="false"
              />
            </NFormItem>
          </NForm>
        </CrudModal>
      </CommonPage>
    </NLayoutContent>
  </NLayout>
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
  NLayout,
  NLayoutSider,
  NLayoutContent,
  NTree,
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

// 模拟项目数据
const projectList = ref([
  {
    id: 1,
    projectName: '结构件A项目',
    projectCode: 'PJ001',
    projectManager: '张三',
    projectStatus: true,
    createdAt: new Date(),
  },
  {
    id: 2,
    projectName: '结构件B项目',
    projectCode: 'PJ002',
    projectManager: '李四',
    projectStatus: false,
    createdAt: new Date(),
  },
])

const modalVisible = ref(false)
const modalTitle = ref('')
const modalAction = ref('')
const modalLoading = ref(false)

const modalForm = ref({
  id: null,
  projectName: '',
  projectCode: '',
  projectManager: '',
  projectStatus: true,
})

const modalFormRef = ref(null)

// 手动实现CRUD功能
const handleAdd = () => {
  modalAction.value = 'add'
  modalTitle.value = '新建项目'
  modalForm.value = {
    id: null,
    projectName: '',
    projectCode: '',
    projectManager: '',
    projectStatus: true,
  }
  modalVisible.value = true
}

const handleEdit = (row) => {
  modalAction.value = 'edit'
  modalTitle.value = '编辑项目'
  modalForm.value = { ...row }
  modalVisible.value = true
}

const handleDelete = async (params, refresh = true) => {
  const projectId = params.id
  projectList.value = projectList.value.filter(item => item.id !== projectId)
  $message?.success('删除成功')
  if (refresh) $table.value?.handleSearch()
}

const handleSave = async () => {
  try {
    if (modalAction.value === 'add') {
      // 模拟添加项目
      const newProject = {
        id: projectList.value.length + 1,
        ...modalForm.value,
        createdAt: new Date(),
      }
      projectList.value.push(newProject)
      $message?.success('添加成功')
    } else {
      // 模拟更新项目
      const index = projectList.value.findIndex(item => item.id === modalForm.value.id)
      if (index !== -1) {
        projectList.value[index] = { ...modalForm.value }
        $message?.success('更新成功')
      }
    }
    modalVisible.value = false
    $table.value?.handleSearch()
  } catch (error) {
    $message?.error(error.message || '操作失败')
  }
}

// 模拟项目分类数据
const projectCategories = ref([
  { id: 1, name: '进行中项目', children: [] },
  { id: 2, name: '已完成项目', children: [] },
  { id: 3, name: '暂停项目', children: [] },
  { id: 4, name: '计划中项目', children: [] },
  { id: 5, name: '历史项目', children: [] },
])

onMounted(() => {
  $table.value?.handleSearch()
})

// 定义表格列
const columns = [
  {
    title: '项目名称',
    key: 'projectName',
    width: 100,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '项目编号',
    key: 'projectCode',
    width: 100,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '项目负责人',
    key: 'projectManager',
    width: 80,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '项目状态',
    key: 'projectStatus',
    width: 80,
    align: 'center',
    render(row) {
      return h(
        NTag,
        { type: row.projectStatus ? 'success' : 'error', style: { margin: '2px 3px' } },
        { default: () => (row.projectStatus ? '进行中' : '已暂停') }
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
            default: () => h('div', {}, '确定删除该项目吗?'),
          }
        ),
      ]
    },
  },
]

function getProjectList(params = {}) {
  // 返回模拟数据
  return new Promise((resolve) => {
    setTimeout(() => {
      const page = params.page || 1
      const pageSize = params.page_size || 10
      
      // 简单的搜索过滤
      let filteredData = projectList.value
      if (params.projectName) {
        filteredData = filteredData.filter(item => 
          item.projectName.includes(params.projectName)
        )
      }
      if (params.projectCode) {
        filteredData = filteredData.filter(item => 
          item.projectCode.includes(params.projectCode)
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

// 项目分类点击事件
const nodeProps = ({ option }) => {
  return {
    onClick() {
      console.log('点击了分类:', option.name)
      // 这里可以实现按分类筛选项目
    },
  }
}

// 表单验证规则
const validateAddProject = {
  projectName: [
    {
      required: true,
      message: '请输入项目名称',
      trigger: ['input', 'blur'],
    },
  ],
  projectCode: [
    {
      required: true,
      message: '请输入项目编号',
      trigger: ['input', 'blur'],
    },
  ],
}
</script>
