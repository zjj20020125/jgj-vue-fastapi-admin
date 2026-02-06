<template>
  <NLayout has-sider wh-full>
    <NLayoutSider
      bordered
      content-style="padding: 24px;"
      :collapsed-width="0"
      :width="240"
      show-trigger="arrow-circle"
    >
      <h1>BOM分类</h1>
      <br />
      <NTree
        block-line
        :data="bomCategories"
        key-field="id"
        label-field="name"
        default-expand-all
        :node-props="nodeProps"
      >
      </NTree>
    </NLayoutSider>
    <NLayoutContent>
      <CommonPage show-footer title="BOM管理">
        <template #action>
          <NButton type="primary" @click="handleAdd">
            <TheIcon icon="material-symbols:add" :size="18" class="mr-5" />新增BOM
          </NButton>
        </template>
        <!-- 表格 -->
        <CrudTable
          ref="$table"
          v-model:query-items="queryItems"
          :columns="columns"
          :get-data="getBomList"
        >
          <template #queryBar>
            <QueryBarItem label="BOM名称" :label-width="60">
              <NInput
                v-model:value="queryItems.bomName"
                clearable
                type="text"
                placeholder="请输入BOM名称"
                @keypress.enter="$table?.handleSearch()"
              />
            </QueryBarItem>
            <QueryBarItem label="BOM编码" :label-width="60">
              <NInput
                v-model:value="queryItems.bomCode"
                clearable
                type="text"
                placeholder="请输入BOM编码"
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
            :rules="validateAddBom"
          >
            <NFormItem label="BOM名称" path="bomName">
              <NInput v-model:value="modalForm.bomName" clearable placeholder="请输入BOM名称" />
            </NFormItem>
            <NFormItem label="BOM编码" path="bomCode">
              <NInput v-model:value="modalForm.bomCode" clearable placeholder="请输入BOM编码" />
            </NFormItem>
            <NFormItem label="产品型号" path="productModel">
              <NInput v-model:value="modalForm.productModel" clearable placeholder="请输入产品型号" />
            </NFormItem>
            <NFormItem label="版本号" path="version">
              <NInput v-model:value="modalForm.version" clearable placeholder="请输入版本号" />
            </NFormItem>
            <NFormItem label="BOM状态" path="bomStatus">
              <NSwitch
                v-model:value="modalForm.bomStatus"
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

// 模拟BOM数据
const bomList = ref([
  {
    id: 1,
    bomName: '产品A-BOM',
    bomCode: 'BOM001',
    productModel: 'Product-A',
    version: 'V1.0',
    bomStatus: true,
    createdAt: new Date(),
  },
  {
    id: 2,
    bomName: '产品B-BOM',
    bomCode: 'BOM002',
    productModel: 'Product-B',
    version: 'V2.1',
    bomStatus: false,
    createdAt: new Date(),
  },
])

const modalVisible = ref(false)
const modalTitle = ref('')
const modalAction = ref('')
const modalLoading = ref(false)

const modalForm = ref({
  id: null,
  bomName: '',
  bomCode: '',
  productModel: '',
  version: '',
  bomStatus: true,
})

const modalFormRef = ref(null)

// 手动实现CRUD功能
const handleAdd = () => {
  modalAction.value = 'add'
  modalTitle.value = '新增BOM'
  modalForm.value = {
    id: null,
    bomName: '',
    bomCode: '',
    productModel: '',
    version: '',
    bomStatus: true,
  }
  modalVisible.value = true
}

const handleEdit = (row) => {
  modalAction.value = 'edit'
  modalTitle.value = '编辑BOM'
  modalForm.value = { ...row }
  modalVisible.value = true
}

const handleDelete = async (params, refresh = true) => {
  const bomId = params.id
  bomList.value = bomList.value.filter(item => item.id !== bomId)
  $message?.success('删除成功')
  if (refresh) $table.value?.handleSearch()
}

const handleSave = async () => {
  try {
    if (modalAction.value === 'add') {
      // 模拟添加BOM
      const newBom = {
        id: bomList.value.length + 1,
        ...modalForm.value,
        createdAt: new Date(),
      }
      bomList.value.push(newBom)
      $message?.success('添加成功')
    } else {
      // 模拟更新BOM
      const index = bomList.value.findIndex(item => item.id === modalForm.value.id)
      if (index !== -1) {
        bomList.value[index] = { ...modalForm.value }
        $message?.success('更新成功')
      }
    }
    modalVisible.value = false
    $table.value?.handleSearch()
  } catch (error) {
    $message?.error(error.message || '操作失败')
  }
}

// 模拟BOM分类数据
const bomCategories = ref([
  { id: 1, name: '产品BOM', children: [] },
  { id: 2, name: '组件BOM', children: [] },
  { id: 3, name: '子装配BOM', children: [] },
  { id: 4, name: '工程BOM', children: [] },
  { id: 5, name: '制造BOM', children: [] },
])

onMounted(() => {
  $table.value?.handleSearch()
})

// 定义表格列
const columns = [
  {
    title: 'BOM名称',
    key: 'bomName',
    width: 100,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: 'BOM编码',
    key: 'bomCode',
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
    title: 'BOM状态',
    key: 'bomStatus',
    width: 80,
    align: 'center',
    render(row) {
      return h(
        NTag,
        { type: row.bomStatus ? 'success' : 'error', style: { margin: '2px 3px' } },
        { default: () => (row.bomStatus ? '启用' : '禁用') }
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
            default: () => h('div', {}, '确定删除该BOM吗?'),
          }
        ),
      ]
    },
  },
]

function getBomList(params = {}) {
  // 返回模拟数据
  return new Promise((resolve) => {
    setTimeout(() => {
      const page = params.page || 1
      const pageSize = params.page_size || 10
      
      // 简单的搜索过滤
      let filteredData = bomList.value
      if (params.bomName) {
        filteredData = filteredData.filter(item => 
          item.bomName.includes(params.bomName)
        )
      }
      if (params.bomCode) {
        filteredData = filteredData.filter(item => 
          item.bomCode.includes(params.bomCode)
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

// BOM分类点击事件
const nodeProps = ({ option }) => {
  return {
    onClick() {
      console.log('点击了分类:', option.name)
      // 这里可以实现按分类筛选BOM
    },
  }
}

// 表单验证规则
const validateAddBom = {
  bomName: [
    {
      required: true,
      message: '请输入BOM名称',
      trigger: ['input', 'blur'],
    },
  ],
  bomCode: [
    {
      required: true,
      message: '请输入BOM编码',
      trigger: ['input', 'blur'],
    },
  ],
}
</script>