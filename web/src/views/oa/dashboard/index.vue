<template>
  <CommonPage show-footer title="OA数据看板">
    <template #action>
      <NButton type="primary" @click="handleAdd">
        <TheIcon icon="material-symbols:add" :size="18" class="mr-5" />添加指标
      </NButton>
    </template>
    <!-- 统计卡片区域 -->
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
      <div class="bg-gradient-to-r from-blue-500 to-blue-600 rounded-xl p-6 text-white shadow-lg">
        <div class="flex items-center">
          <div class="p-3 bg-blue-400 rounded-lg mr-4">
            <TheIcon icon="material-symbols:pending-actions" :size="28" />
          </div>
          <div>
            <p class="text-lg font-semibold">待办事项</p>
            <p class="text-3xl font-bold">24</p>
          </div>
        </div>
      </div>
      
      <div class="bg-gradient-to-r from-green-500 to-green-600 rounded-xl p-6 text-white shadow-lg">
        <div class="flex items-center">
          <div class="p-3 bg-green-400 rounded-lg mr-4">
            <TheIcon icon="material-symbols:check-circle" :size="28" />
          </div>
          <div>
            <p class="text-lg font-semibold">今日审批</p>
            <p class="text-3xl font-bold">12</p>
          </div>
        </div>
      </div>
      
      <div class="bg-gradient-to-r from-purple-500 to-purple-600 rounded-xl p-6 text-white shadow-lg">
        <div class="flex items-center">
          <div class="p-3 bg-purple-400 rounded-lg mr-4">
            <TheIcon icon="material-symbols:fact-check" :size="28" />
          </div>
          <div>
            <p class="text-lg font-semibold">本月流程</p>
            <p class="text-3xl font-bold">86</p>
          </div>
        </div>
      </div>
      
      <div class="bg-gradient-to-r from-orange-500 to-orange-600 rounded-xl p-6 text-white shadow-lg">
        <div class="flex items-center">
          <div class="p-3 bg-orange-400 rounded-lg mr-4">
            <TheIcon icon="material-symbols:people" :size="28" />
          </div>
          <div>
            <p class="text-lg font-semibold">总用户数</p>
            <p class="text-3xl font-bold">128</p>
          </div>
        </div>
      </div>
    </div>

    <!-- 表格 -->
    <CrudTable
      ref="$table"
      v-model:query-items="queryItems"
      :columns="columns"
      :get-data="getDashboardList"
    >
      <template #queryBar>
        <QueryBarItem label="指标名称" :label-width="80">
          <NInput
            v-model:value="queryItems.metricName"
            clearable
            type="text"
            placeholder="请输入指标名称"
            @keypress.enter="$table?.handleSearch()"
          />
        </QueryBarItem>
        <QueryBarItem label="指标类型" :label-width="80">
          <NInput
            v-model:value="queryItems.metricType"
            clearable
            type="text"
            placeholder="请输入指标类型"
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
        :rules="validateAddMetric"
      >
        <NFormItem label="指标名称" path="metricName">
          <NInput v-model:value="modalForm.metricName" clearable placeholder="请输入指标名称" />
        </NFormItem>
        <NFormItem label="指标类型" path="metricType">
          <NInput v-model:value="modalForm.metricType" clearable placeholder="请输入指标类型" />
        </NFormItem>
        <NFormItem label="指标值" path="metricValue">
          <NInputNumber v-model:value="modalForm.metricValue" clearable placeholder="请输入指标值" />
        </NFormItem>
        <NFormItem label="指标状态" path="metricStatus">
          <NSwitch
            v-model:value="modalForm.metricStatus"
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
  NInputNumber,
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

// 模拟看板数据
const dashboardList = ref([
  {
    id: 1,
    metricName: '待办事项',
    metricType: '任务',
    metricValue: 24,
    metricStatus: true,
    createdAt: new Date(),
  },
  {
    id: 2,
    metricName: '今日审批',
    metricType: '审批',
    metricValue: 12,
    metricStatus: true,
    createdAt: new Date(),
  },
  {
    id: 3,
    metricName: '本月流程',
    metricType: '流程',
    metricValue: 86,
    metricStatus: true,
    createdAt: new Date(),
  },
  {
    id: 4,
    metricName: '总用户数',
    metricType: '用户',
    metricValue: 128,
    metricStatus: true,
    createdAt: new Date(),
  },
])

const modalVisible = ref(false)
const modalTitle = ref('')
const modalAction = ref('')
const modalLoading = ref(false)

const modalForm = ref({
  id: null,
  metricName: '',
  metricType: '',
  metricValue: 0,
  metricStatus: true,
})

const modalFormRef = ref(null)

// 手动实现CRUD功能
const handleAdd = () => {
  modalAction.value = 'add'
  modalTitle.value = '添加指标'
  modalForm.value = {
    id: null,
    metricName: '',
    metricType: '',
    metricValue: 0,
    metricStatus: true,
  }
  modalVisible.value = true
}

const handleEdit = (row) => {
  modalAction.value = 'edit'
  modalTitle.value = '编辑指标'
  modalForm.value = { ...row }
  modalVisible.value = true
}

const handleDelete = async (params, refresh = true) => {
  const metricId = params.id
  dashboardList.value = dashboardList.value.filter(item => item.id !== metricId)
  $message?.success('删除成功')
  if (refresh) $table.value?.handleSearch()
}

const handleSave = async () => {
  try {
    if (modalAction.value === 'add') {
      // 模拟添加指标
      const newMetric = {
        id: dashboardList.value.length + 1,
        ...modalForm.value,
        createdAt: new Date(),
      }
      dashboardList.value.push(newMetric)
      $message?.success('添加成功')
    } else {
      // 模拟更新指标
      const index = dashboardList.value.findIndex(item => item.id === modalForm.value.id)
      if (index !== -1) {
        dashboardList.value[index] = { ...modalForm.value }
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
    title: '指标名称',
    key: 'metricName',
    width: 120,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '指标类型',
    key: 'metricType',
    width: 100,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '指标值',
    key: 'metricValue',
    width: 80,
    align: 'center',
    render(row) {
      return h('span', { class: 'font-bold' }, { default: () => row.metricValue })
    },
  },
  {
    title: '指标状态',
    key: 'metricStatus',
    width: 80,
    align: 'center',
    render(row) {
      return h(
        NTag,
        { type: row.metricStatus ? 'success' : 'error', style: { margin: '2px 3px' } },
        { default: () => (row.metricStatus ? '启用' : '停用') }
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
            default: () => h('div', {}, '确定删除该指标吗?'),
          }
        ),
      ]
    },
  },
]

function getDashboardList(params = {}) {
  // 返回模拟数据
  return new Promise((resolve) => {
    setTimeout(() => {
      const page = params.page || 1
      const pageSize = params.page_size || 10
      
      // 简单的搜索过滤
      let filteredData = dashboardList.value
      if (params.metricName) {
        filteredData = filteredData.filter(item => 
          item.metricName.includes(params.metricName)
        )
      }
      if (params.metricType) {
        filteredData = filteredData.filter(item => 
          item.metricType.includes(params.metricType)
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
const validateAddMetric = {
  metricName: [
    {
      required: true,
      message: '请输入指标名称',
      trigger: ['input', 'blur'],
    },
  ],
  metricType: [
    {
      required: true,
      message: '请输入指标类型',
      trigger: ['input', 'blur'],
    },
  ],
}
</script>