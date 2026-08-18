<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">员工管理</h2>
      <p class="page-subtitle">管理员工基础信息，关联荣誉记录</p>
    </div>

    <n-card size="small" :segmented="true" rounded-10>
      <template #header-extra>
        <n-space>
          <n-input v-model:value="searchParams.emp_name" placeholder="搜索姓名/工号" clearable style="width: 200px;" @keyup.enter="handleSearch" />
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

    <n-modal v-model:show="showModal" preset="dialog" :title="editMode ? '编辑员工' : '新增员工'" style="width: 500px;">
      <n-form :model="formData" label-placement="left" label-width="100">
        <n-form-item label="工号" path="job_number">
          <n-input v-model:value="formData.job_number" placeholder="请输入工号" />
        </n-form-item>
        <n-form-item label="姓名" path="emp_name">
          <n-input v-model:value="formData.emp_name" placeholder="请输入姓名" />
        </n-form-item>
        <n-form-item label="性别" path="gender">
          <n-select v-model:value="formData.gender" placeholder="选择性别" :options="[{label:'男',value:'男'},{label:'女',value:'女'}]" clearable />
        </n-form-item>
        <n-form-item label="所属部门" path="dept_id">
          <n-select v-model:value="formData.dept_id" placeholder="选择部门" :options="deptOptions" clearable filterable />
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
import { NCard, NDataTable, NButton, NInput, NSpace, NSelect, NModal, NForm, NFormItem, NTag, useMessage } from 'naive-ui'
import honorApi from '@/api/honor'

const message = useMessage()
const loading = ref(false)
const tableData = ref([])
const showModal = ref(false)
const editMode = ref(false)
const deptOptions = ref([])

const searchParams = reactive({ emp_name: '' })

const pagination = reactive({
  page: 1, pageSize: 10, itemCount: 0,
  showSizePicker: true, pageSizes: [10, 20, 50],
  prefix: ({ itemCount }) => `共 ${itemCount} 条`,
})

const formData = reactive({ id: null, job_number: '', emp_name: '', gender: null, dept_id: null })

const columns = [
  { title: '工号', key: 'job_number', width: 100 },
  { title: '姓名', key: 'emp_name', width: 100 },
  { title: '性别', key: 'gender', width: 80, render: (r) => r.gender ? h(NTag, { type: r.gender === '男' ? 'info' : 'error', size: 'small' }, { default: () => r.gender }) : '-' },
  { title: '部门', key: 'dept_name', width: 160 },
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
    const res = await honorApi.getEmployees({ page: pagination.page, page_size: pagination.pageSize, emp_name: searchParams.emp_name || undefined })
    if (res.code === 200) { tableData.value = res.data?.data || []; pagination.itemCount = res.data?.total || 0 }
  } catch (e) { message.error('加载数据失败') }
  finally { loading.value = false }
}

async function loadDeptOptions() {
  try {
    const res = await honorApi.getDepartments({ page: 1, page_size: 100 })
    if (res.code === 200) deptOptions.value = (res.data?.data || []).map((d) => ({ label: d.dept_name, value: d.id }))
  } catch (e) { /* ignore */ }
}

function handleSearch() { pagination.page = 1; loadData() }
function handlePageChange(page) { pagination.page = page; loadData() }

function handleAdd() {
  editMode.value = false
  Object.assign(formData, { id: null, job_number: '', emp_name: '', gender: null, dept_id: null })
  showModal.value = true
}

function handleEdit(row) {
  editMode.value = true
  Object.assign(formData, { id: row.id, job_number: row.job_number, emp_name: row.emp_name, gender: row.gender, dept_id: row.dept_id })
  showModal.value = true
}

async function handleSave() {
  try {
    const data = { job_number: formData.job_number, emp_name: formData.emp_name, gender: formData.gender, dept_id: formData.dept_id }
    if (editMode.value) { await honorApi.updateEmployee(formData.id, data); message.success('更新成功') }
    else { await honorApi.createEmployee(data); message.success('新增成功') }
    showModal.value = false; loadData()
  } catch (e) { message.error('保存失败') }
}

async function handleDelete(row) {
  try { await honorApi.deleteEmployee(row.id); message.success('删除成功'); loadData() }
  catch (e) { message.error('删除失败') }
}

onMounted(() => { loadDeptOptions(); loadData() })
</script>

<style scoped>
.page-container { padding: 16px; }
.page-header { margin-bottom: 16px; }
.page-title { font-size: 20px; font-weight: 700; margin: 0; color: #1f2937; }
.page-subtitle { font-size: 13px; color: #6b7280; margin: 4px 0 0; }
</style>
