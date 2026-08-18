<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">部门管理</h2>
      <p class="page-subtitle">管理部门/班组信息</p>
    </div>

    <n-card size="small" :segmented="true" rounded-10>
      <template #header-extra>
        <n-space>
          <n-input v-model:value="searchParams.dept_name" placeholder="搜索部门名称" clearable style="width: 200px;" @keyup.enter="handleSearch" />
          <n-button type="primary" size="small" @click="handleSearch">查询</n-button>
          <n-button size="small" @click="handleAdd">新增</n-button>
        </n-space>
      </template>
      <n-data-table
        :columns="columns"
        :data="tableData"
        :loading="loading"
        :pagination="pagination"
        :bordered="false"
        size="small"
        striped
        remote
        @update:page="handlePageChange"
      />
    </n-card>

    <n-modal v-model:show="showModal" preset="dialog" :title="editMode ? '编辑部门' : '新增部门'" style="width: 500px;">
      <n-form :model="formData" label-placement="left" label-width="100">
        <n-form-item label="部门名称" path="dept_name">
          <n-input v-model:value="formData.dept_name" placeholder="请输入部门全称" />
        </n-form-item>
        <n-form-item label="部门类型" path="dept_type">
          <n-input v-model:value="formData.dept_type" placeholder="部门类型" />
        </n-form-item>
        <n-form-item label="排序" path="sort_order">
          <n-input-number v-model:value="formData.sort_order" :min="0" style="width: 100%;" />
        </n-form-item>
      </n-form>
      <template #action>
        <n-button @click="showModal = false">取消</n-button>
        <n-button type="primary" @click="handleSave">保存</n-button>
      </template>
    </n-modal>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, h } from 'vue'
import { NCard, NDataTable, NButton, NInput, NInputNumber, NSpace, NModal, NForm, NFormItem, NTag, useMessage } from 'naive-ui'
import honorApi from '@/api/honor'

const message = useMessage()
const loading = ref(false)
const tableData = ref([])
const showModal = ref(false)
const editMode = ref(false)

const searchParams = reactive({ dept_name: '' })

const pagination = reactive({
  page: 1, pageSize: 10, itemCount: 0,
  showSizePicker: true, pageSizes: [10, 20, 50],
  prefix: ({ itemCount }) => `共 ${itemCount} 条`,
})

const formData = reactive({ id: null, dept_name: '', dept_type: '', sort_order: 0 })

const columns = [
  { title: '部门名称', key: 'dept_name', width: 200 },
  { title: '部门类型', key: 'dept_type', width: 120, render: (r) => r.dept_type ? h(NTag, { type: 'info', size: 'small' }, { default: () => r.dept_type }) : '-' },
  { title: '排序', key: 'sort_order', width: 80 },
  { title: '创建时间', key: 'create_time', width: 160 },
  {
    title: '操作', key: 'actions', width: 140, fixed: 'right',
    render: (row) => h(NSpace, { size: 'small' }, {
      default: () => [
        h(NButton, { size: 'small', text: true, type: 'primary', onClick: () => handleEdit(row) }, { default: () => '编辑' }),
        h(NButton, { size: 'small', text: true, type: 'error', onClick: () => handleDelete(row) }, { default: () => '删除' }),
      ],
    }),
  },
]

async function loadData() {
  loading.value = true
  try {
    const res = await honorApi.getDepartments({ page: pagination.page, page_size: pagination.pageSize, dept_name: searchParams.dept_name || undefined })
    if (res.code === 200) { tableData.value = res.data?.data || []; pagination.itemCount = res.data?.total || 0 }
  } catch (e) { message.error('加载数据失败') }
  finally { loading.value = false }
}

function handleSearch() { pagination.page = 1; loadData() }
function handlePageChange(page) { pagination.page = page; loadData() }

function handleAdd() {
  editMode.value = false
  Object.assign(formData, { id: null, dept_name: '', dept_type: '', sort_order: 0 })
  showModal.value = true
}

function handleEdit(row) {
  editMode.value = true
  Object.assign(formData, { id: row.id, dept_name: row.dept_name, dept_type: row.dept_type || '', sort_order: row.sort_order || 0 })
  showModal.value = true
}

async function handleSave() {
  try {
    const data = { dept_name: formData.dept_name, dept_type: formData.dept_type, sort_order: formData.sort_order }
    if (editMode.value) { await honorApi.updateDepartment(formData.id, data); message.success('更新成功') }
    else { await honorApi.createDepartment(data); message.success('新增成功') }
    showModal.value = false; loadData()
  } catch (e) { message.error('保存失败') }
}

async function handleDelete(row) {
  try { await honorApi.deleteDepartment(row.id); message.success('删除成功'); loadData() }
  catch (e) { message.error('删除失败') }
}

onMounted(() => { loadData() })
</script>

<style scoped>
.page-container { padding: 16px; }
.page-header { margin-bottom: 16px; }
.page-title { font-size: 20px; font-weight: 700; margin: 0; color: #1f2937; }
.page-subtitle { font-size: 13px; color: #6b7280; margin: 4px 0 0; }
</style>
