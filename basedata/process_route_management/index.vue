<template>
  <NLayout has-sider wh-full>
    <NLayoutSider
      bordered
      content-style="padding: 24px;"
      :collapsed-width="0"
      :width="240"
      show-trigger="arrow-circle"
    >
      <h1>工艺路线分类</h1>
      <br />
      <NTree
        block-line
        :data="routeCategories"
        key-field="id"
        label-field="name"
        default-expand-all
        :node-props="nodeProps"
      >
      </NTree>
    </NLayoutSider>
    <NLayoutContent>
      <CommonPage show-footer title="工艺路线管理">
        <template #action>
          <NButton type="primary" @click="handleAdd">
            <TheIcon icon="material-symbols:add" :size="18" class="mr-5" />新增工艺路线
          </NButton>
        </template>
        <!-- 表格 -->
        <CrudTable
          ref="$table"
          v-model:query-items="queryItems"
          :columns="columns"
          :get-data="getRouteList"
        >
          <template #queryBar>
            <QueryBarItem label="路线名称" :label-width="60">
              <NInput
                v-model:value="queryItems.routeName"
                clearable
                type="text"
                placeholder="请输入路线名称"
                @keypress.enter="$table?.handleSearch()"
              />
            </QueryBarItem>
            <QueryBarItem label="路线编码" :label-width="60">
              <NInput
                v-model:value="queryItems.routeCode"
                clearable
                type="text"
                placeholder="请输入路线编码"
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
            :rules="validateAddRoute"
          >
            <NFormItem label="路线名称" path="routeName">
              <NInput v-model:value="modalForm.routeName" clearable placeholder="请输入路线名称" />
            </NFormItem>
            <NFormItem label="路线编码" path="routeCode">
              <NInput v-model:value="modalForm.routeCode" clearable placeholder="请输入路线编码" />
            </NFormItem>
            <NFormItem label="产品型号" path="productModel">
              <NInput v-model:value="modalForm.productModel" clearable placeholder="请输入产品型号" />
            </NFormItem>
            <NFormItem label="版本号" path="version">
              <NInput v-model:value="modalForm.version" clearable placeholder="请输入版本号" />
            </NFormItem>
            <NFormItem label="工艺路线状态" path="routeStatus">
              <NSwitch
                v-model:value="modalForm.routeStatus"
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

// 模拟工艺路线数据
const routeList = ref([
  {
    id: 1,
    routeName: '产品A工艺路线',
    routeCode: 'ROUTE001',
    productModel: 'Product-A',
    version: 'V1.0',
    routeStatus: true,
    createdAt: new Date(),
  },
  {
    id: 2,
    routeName: '产品B工艺路线',
    routeCode: 'ROUTE002',
    productModel: 'Product-B',
    version: 'V2.1',
    routeStatus: false,
    createdAt: new Date(),
  },
])

const modalVisible = ref(false)
const modalTitle = ref('')
const modalAction = ref('')
const modalLoading = ref(false)

const modalForm = ref({
  id: null,
  routeName: '',
  routeCode: '',
  productModel: '',
  version: '',
  routeStatus: true,
})

const modalFormRef = ref(null)

// 手动实现CRUD功能
const handleAdd = () => {
  modalAction.value = 'add'
  modalTitle.value = '新增工艺路线'
  modalForm.value = {
    id: null,
    routeName: '',
    routeCode: '',
    productModel: '',
    version: '',
    routeStatus: true,
  }
  modalVisible.value = true
}

const handleEdit = (row) => {
  modalAction.value = 'edit'
  modalTitle.value = '编辑工艺路线'
  modalForm.value = { ...row }
  modalVisible.value = true
}

const handleDelete = async (params, refresh = true) => {
  const routeId = params.id
  routeList.value = routeList.value.filter(item => item.id !== routeId)
  $message?.success('删除成功')
  if (refresh) $table.value?.handleSearch()
}

const handleSave = async () => {
  try {
    if (modalAction.value === 'add') {
      // 模拟添加工艺路线
      const newRoute = {
        id: routeList.value.length + 1,
        ...modalForm.value,
        createdAt: new Date(),
      }
      routeList.value.push(newRoute)
      $message?.success('添加成功')
    } else {
      // 模拟更新工艺路线
      const index = routeList.value.findIndex(item => item.id === modalForm.value.id)
      if (index !== -1) {
        routeList.value[index] = { ...modalForm.value }
        $message?.success('更新成功')
      }
    }
    modalVisible.value = false
    $table.value?.handleSearch()
  } catch (error) {
    $message?.error(error.message || '操作失败')
  }
}

// 模拟工艺路线分类数据
const routeCategories = ref([
  { id: 1, name: '机加工艺', children: [] },
  { id: 2, name: '焊接工艺', children: [] },
  { id: 3, name: '装配工艺', children: [] },
  { id: 4, name: '表面处理', children: [] },
  { id: 5, name: '检验工艺', children: [] },
])

onMounted(() => {
  $table.value?.handleSearch()
})

// 定义表格列
const columns = [
  {
    title: '路线名称',
    key: 'routeName',
    width: 100,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '路线编码',
    key: 'routeCode',
    width: 100,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '产品型号',
    key: 'productModel',
    width: 100,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '版本号',
    key: 'version',
    width: 80,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '工艺路线状态',
    key: 'routeStatus',
    width: 80,
    align: 'center',
    render(row) {
      return h(
        NTag,
        { type: row.routeStatus ? 'success' : 'error', style: { margin: '2px 3px' } },
        { default: () => (row.routeStatus ? '启用' : '禁用') }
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
            default: () => h('div', {}, '确定删除该工艺路线吗?'),
          }
        ),
      ]
    },
  },
]

function getRouteList(params = {}) {
  // 返回模拟数据
  return new Promise((resolve) => {
    setTimeout(() => {
      const page = params.page || 1
      const pageSize = params.page_size || 10
      
      // 简单的搜索过滤
      let filteredData = routeList.value
      if (params.routeName) {
        filteredData = filteredData.filter(item => 
          item.routeName.includes(params.routeName)
        )
      }
      if (params.routeCode) {
        filteredData = filteredData.filter(item => 
          item.routeCode.includes(params.routeCode)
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

// 工艺路线分类点击事件
const nodeProps = ({ option }) => {
  return {
    onClick() {
      console.log('点击了分类:', option.name)
      // 这里可以实现按分类筛选工艺路线
    },
  }
}

// 表单验证规则
const validateAddRoute = {
  routeName: [
    {
      required: true,
      message: '请输入路线名称',
      trigger: ['input', 'blur'],
    },
  ],
  routeCode: [
    {
      required: true,
      message: '请输入路线编码',
      trigger: ['input', 'blur'],
    },
  ],
}
</script>