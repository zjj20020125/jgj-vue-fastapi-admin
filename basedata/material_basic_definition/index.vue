<template>
  <NLayout has-sider wh-full>
    <NLayoutSider
      bordered
      content-style="padding: 24px;"
      :collapsed-width="0"
      :width="240"
      show-trigger="arrow-circle"
    >
      <h1>物料分类</h1>
      <br />
      <NTree
        block-line
        :data="materialCategories"
        key-field="id"
        label-field="name"
        default-expand-all
        :node-props="nodeProps"
      >
      </NTree>
    </NLayoutSider>
    <NLayoutContent>
      <CommonPage show-footer title="物料基础定义">
        <template #action>
          <NButton type="primary" @click="handleAdd">
            <TheIcon icon="material-symbols:add" :size="18" class="mr-5" />新增物料
          </NButton>
        </template>
        <!-- 表格 -->
        <CrudTable
          ref="$table"
          v-model:query-items="queryItems"
          :columns="columns"
          :get-data="getMaterialList"
        >
          <template #queryBar>
            <QueryBarItem label="物料名称" :label-width="60">
              <NInput
                v-model:value="queryItems.materialName"
                clearable
                type="text"
                placeholder="请输入物料名称"
                @keypress.enter="$table?.handleSearch()"
              />
            </QueryBarItem>
            <QueryBarItem label="物料编码" :label-width="60">
              <NInput
                v-model:value="queryItems.materialCode"
                clearable
                type="text"
                placeholder="请输入物料编码"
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
            :rules="validateAddMaterial"
          >
            <NFormItem label="物料名称" path="materialName">
              <NInput v-model:value="modalForm.materialName" clearable placeholder="请输入物料名称" />
            </NFormItem>
            <NFormItem label="物料编码" path="materialCode">
              <NInput v-model:value="modalForm.materialCode" clearable placeholder="请输入物料编码" />
            </NFormItem>
            <NFormItem label="规格型号" path="specification">
              <NInput v-model:value="modalForm.specification" clearable placeholder="请输入规格型号" />
            </NFormItem>
            <NFormItem label="单位" path="unit">
              <NInput v-model:value="modalForm.unit" clearable placeholder="请输入单位" />
            </NFormItem>
            <NFormItem label="物料状态" path="materialStatus">
              <NSwitch
                v-model:value="modalForm.materialStatus"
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

// 模拟物料数据
const materialList = ref([
  {
    id: 1,
    materialName: '钢材A',
    materialCode: 'MAT001',
    specification: 'Q235 10mm',
    unit: 'kg',
    materialStatus: true,
    createdAt: new Date(),
  },
  {
    id: 2,
    materialName: '铝材B',
    materialCode: 'MAT002',
    specification: '6061 5mm',
    unit: 'kg',
    materialStatus: false,
    createdAt: new Date(),
  },
])

const modalVisible = ref(false)
const modalTitle = ref('')
const modalAction = ref('')
const modalLoading = ref(false)

const modalForm = ref({
  id: null,
  materialName: '',
  materialCode: '',
  specification: '',
  unit: '',
  materialStatus: true,
})

const modalFormRef = ref(null)

// 手动实现CRUD功能
const handleAdd = () => {
  modalAction.value = 'add'
  modalTitle.value = '新增物料'
  modalForm.value = {
    id: null,
    materialName: '',
    materialCode: '',
    specification: '',
    unit: '',
    materialStatus: true,
  }
  modalVisible.value = true
}

const handleEdit = (row) => {
  modalAction.value = 'edit'
  modalTitle.value = '编辑物料'
  modalForm.value = { ...row }
  modalVisible.value = true
}

const handleDelete = async (params, refresh = true) => {
  const materialId = params.id
  materialList.value = materialList.value.filter(item => item.id !== materialId)
  $message?.success('删除成功')
  if (refresh) $table.value?.handleSearch()
}

const handleSave = async () => {
  try {
    if (modalAction.value === 'add') {
      // 模拟添加物料
      const newMaterial = {
        id: materialList.value.length + 1,
        ...modalForm.value,
        createdAt: new Date(),
      }
      materialList.value.push(newMaterial)
      $message?.success('添加成功')
    } else {
      // 模拟更新物料
      const index = materialList.value.findIndex(item => item.id === modalForm.value.id)
      if (index !== -1) {
        materialList.value[index] = { ...modalForm.value }
        $message?.success('更新成功')
      }
    }
    modalVisible.value = false
    $table.value?.handleSearch()
  } catch (error) {
    $message?.error(error.message || '操作失败')
  }
}

// 模拟物料分类数据
const materialCategories = ref([
  { id: 1, name: '原材料', children: [] },
  { id: 2, name: '半成品', children: [] },
  { id: 3, name: '成品', children: [] },
  { id: 4, name: '辅助材料', children: [] },
  { id: 5, name: '包装材料', children: [] },
])

onMounted(() => {
  $table.value?.handleSearch()
})

// 定义表格列
const columns = [
  {
    title: '物料名称',
    key: 'materialName',
    width: 100,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '物料编码',
    key: 'materialCode',
    width: 100,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '规格型号',
    key: 'specification',
    width: 100,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '单位',
    key: 'unit',
    width: 60,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '物料状态',
    key: 'materialStatus',
    width: 80,
    align: 'center',
    render(row) {
      return h(
        NTag,
        { type: row.materialStatus ? 'success' : 'error', style: { margin: '2px 3px' } },
        { default: () => (row.materialStatus ? '启用' : '禁用') }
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
            default: () => h('div', {}, '确定删除该物料吗?'),
          }
        ),
      ]
    },
  },
]

function getMaterialList(params = {}) {
  // 返回模拟数据
  return new Promise((resolve) => {
    setTimeout(() => {
      const page = params.page || 1
      const pageSize = params.page_size || 10
      
      // 简单的搜索过滤
      let filteredData = materialList.value
      if (params.materialName) {
        filteredData = filteredData.filter(item => 
          item.materialName.includes(params.materialName)
        )
      }
      if (params.materialCode) {
        filteredData = filteredData.filter(item => 
          item.materialCode.includes(params.materialCode)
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

// 物料分类点击事件
const nodeProps = ({ option }) => {
  return {
    onClick() {
      console.log('点击了分类:', option.name)
      // 这里可以实现按分类筛选物料
    },
  }
}

// 表单验证规则
const validateAddMaterial = {
  materialName: [
    {
      required: true,
      message: '请输入物料名称',
      trigger: ['input', 'blur'],
    },
  ],
  materialCode: [
    {
      required: true,
      message: '请输入物料编码',
      trigger: ['input', 'blur'],
    },
  ],
}
</script>