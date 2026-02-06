<template>
  <NLayout has-sider wh-full>
    <NLayoutSider
      bordered
      content-style="padding: 24px;"
      :collapsed-width="0"
      :width="240"
      show-trigger="arrow-circle"
    >
      <h1>文档分类</h1>
      <br />
      <NTree
        block-line
        :data="documentCategories"
        key-field="id"
        label-field="name"
        default-expand-all
        :node-props="nodeProps"
      >
      </NTree>
    </NLayoutSider>
    <NLayoutContent>
      <CommonPage show-footer title="图纸文档处理">
        <template #action>
          <NButton type="primary" @click="handleAdd">
            <TheIcon icon="material-symbols:add" :size="18" class="mr-5" />新增文档
          </NButton>
        </template>
        <!-- 表格 -->
        <CrudTable
          ref="$table"
          v-model:query-items="queryItems"
          :columns="columns"
          :get-data="getDocumentList"
        >
          <template #queryBar>
            <QueryBarItem label="文档名称" :label-width="60">
              <NInput
                v-model:value="queryItems.documentName"
                clearable
                type="text"
                placeholder="请输入文档名称"
                @keypress.enter="$table?.handleSearch()"
              />
            </QueryBarItem>
            <QueryBarItem label="文档编号" :label-width="60">
              <NInput
                v-model:value="queryItems.documentCode"
                clearable
                type="text"
                placeholder="请输入文档编号"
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
            :rules="validateAddDocument"
          >
            <NFormItem label="文档名称" path="documentName">
              <NInput v-model:value="modalForm.documentName" clearable placeholder="请输入文档名称" />
            </NFormItem>
            <NFormItem label="文档编号" path="documentCode">
              <NInput v-model:value="modalForm.documentCode" clearable placeholder="请输入文档编号" />
            </NFormItem>
            <NFormItem label="文档类型" path="documentType">
              <NSelect
                v-model:value="modalForm.documentType"
                :options="[
                  { label: '图纸', value: 'drawing' },
                  { label: '技术规范', value: 'specification' },
                  { label: '工艺文件', value: 'process' },
                  { label: '检验文件', value: 'inspection' },
                  { label: '其他', value: 'other' }
                ]"
                placeholder="请选择文档类型"
              />
            </NFormItem>
            <NFormItem label="版本号" path="version">
              <NInput v-model:value="modalForm.version" clearable placeholder="请输入版本号" />
            </NFormItem>
            <NFormItem label="文档状态" path="documentStatus">
              <NSwitch
                v-model:value="modalForm.documentStatus"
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
  NSelect,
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

// 模拟文档数据
const documentList = ref([
  {
    id: 1,
    documentName: '产品A装配图',
    documentCode: 'DOC001',
    documentType: 'drawing',
    version: 'V1.0',
    documentStatus: true,
    createdAt: new Date(),
  },
  {
    id: 2,
    documentName: '产品B工艺卡',
    documentCode: 'DOC002',
    documentType: 'process',
    version: 'V2.1',
    documentStatus: false,
    createdAt: new Date(),
  },
])

const modalVisible = ref(false)
const modalTitle = ref('')
const modalAction = ref('')
const modalLoading = ref(false)

const modalForm = ref({
  id: null,
  documentName: '',
  documentCode: '',
  documentType: 'drawing',
  version: '',
  documentStatus: true,
})

const modalFormRef = ref(null)

// 手动实现CRUD功能
const handleAdd = () => {
  modalAction.value = 'add'
  modalTitle.value = '新增文档'
  modalForm.value = {
    id: null,
    documentName: '',
    documentCode: '',
    documentType: 'drawing',
    version: '',
    documentStatus: true,
  }
  modalVisible.value = true
}

const handleEdit = (row) => {
  modalAction.value = 'edit'
  modalTitle.value = '编辑文档'
  modalForm.value = { ...row }
  modalVisible.value = true
}

const handleDelete = async (params, refresh = true) => {
  const documentId = params.id
  documentList.value = documentList.value.filter(item => item.id !== documentId)
  $message?.success('删除成功')
  if (refresh) $table.value?.handleSearch()
}

const handleSave = async () => {
  try {
    if (modalAction.value === 'add') {
      // 模拟添加文档
      const newDocument = {
        id: documentList.value.length + 1,
        ...modalForm.value,
        createdAt: new Date(),
      }
      documentList.value.push(newDocument)
      $message?.success('添加成功')
    } else {
      // 模拟更新文档
      const index = documentList.value.findIndex(item => item.id === modalForm.value.id)
      if (index !== -1) {
        documentList.value[index] = { ...modalForm.value }
        $message?.success('更新成功')
      }
    }
    modalVisible.value = false
    $table.value?.handleSearch()
  } catch (error) {
    $message?.error(error.message || '操作失败')
  }
}

// 模拟文档分类数据
const documentCategories = ref([
  { id: 1, name: '产品图纸', children: [] },
  { id: 2, name: '工艺文件', children: [] },
  { id: 3, name: '技术规范', children: [] },
  { id: 4, name: '检验文件', children: [] },
  { id: 5, name: '管理文件', children: [] },
])

onMounted(() => {
  $table.value?.handleSearch()
})

// 定义表格列
const columns = [
  {
    title: '文档名称',
    key: 'documentName',
    width: 100,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '文档编号',
    key: 'documentCode',
    width: 100,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '文档类型',
    key: 'documentType',
    width: 80,
    align: 'center',
    ellipsis: { tooltip: true },
    render(row) {
      const typeMap = {
        drawing: '图纸',
        specification: '技术规范',
        process: '工艺文件',
        inspection: '检验文件',
        other: '其他'
      }
      return h(
        NTag,
        { type: 'info', style: { margin: '2px 3px' } },
        { default: () => typeMap[row.documentType] || row.documentType }
      )
    },
  },
  {
    title: '版本号',
    key: 'version',
    width: 80,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '文档状态',
    key: 'documentStatus',
    width: 80,
    align: 'center',
    render(row) {
      return h(
        NTag,
        { type: row.documentStatus ? 'success' : 'error', style: { margin: '2px 3px' } },
        { default: () => (row.documentStatus ? '启用' : '禁用') }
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
            default: () => h('div', {}, '确定删除该文档吗?'),
          }
        ),
      ]
    },
  },
]

function getDocumentList(params = {}) {
  // 返回模拟数据
  return new Promise((resolve) => {
    setTimeout(() => {
      const page = params.page || 1
      const pageSize = params.page_size || 10
      
      // 简单的搜索过滤
      let filteredData = documentList.value
      if (params.documentName) {
        filteredData = filteredData.filter(item => 
          item.documentName.includes(params.documentName)
        )
      }
      if (params.documentCode) {
        filteredData = filteredData.filter(item => 
          item.documentCode.includes(params.documentCode)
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

// 文档分类点击事件
const nodeProps = ({ option }) => {
  return {
    onClick() {
      console.log('点击了分类:', option.name)
      // 这里可以实现按分类筛选文档
    },
  }
}

// 表单验证规则
const validateAddDocument = {
  documentName: [
    {
      required: true,
      message: '请输入文档名称',
      trigger: ['input', 'blur'],
    },
  ],
  documentCode: [
    {
      required: true,
      message: '请输入文档编号',
      trigger: ['input', 'blur'],
    },
  ],
}
</script>