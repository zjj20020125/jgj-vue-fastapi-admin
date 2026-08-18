<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">荣誉信息管理</h2>
      <p class="page-subtitle">管理荣誉名称、等级、颁发单位等基础信息</p>
    </div>

    <n-card size="small" :segmented="true" rounded-10>
      <template #header-extra>
        <n-space>
          <n-input v-model:value="searchParams.honor_name" placeholder="搜索荣誉名称" clearable style="width: 200px;" @keyup.enter="handleSearch" />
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

    <n-modal v-model:show="showModal" preset="dialog" :title="editMode ? '编辑荣誉' : '新增荣誉'" style="width: 600px;">
      <n-form :model="formData" label-placement="left" label-width="100">
        <n-form-item label="荣誉名称" path="honor_name">
          <n-input v-model:value="formData.honor_name" placeholder="请输入荣誉名称" />
        </n-form-item>
        <n-form-item label="荣誉等级" path="level_id">
          <n-select v-model:value="formData.level_id" placeholder="选择荣誉等级" :options="levelOptions" />
        </n-form-item>
        <n-form-item label="颁发单位" path="award_unit">
          <n-input v-model:value="formData.award_unit" placeholder="请输入颁发单位" />
        </n-form-item>
        <n-form-item label="荣誉描述" path="honor_desc">
          <n-input v-model:value="formData.honor_desc" type="textarea" placeholder="荣誉描述" />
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
const levelOptions = ref([])

const searchParams = reactive({ honor_name: '' })

const pagination = reactive({
  page: 1, pageSize: 10, itemCount: 0,
  showSizePicker: true, pageSizes: [10, 20, 50],
  prefix: ({ itemCount }) => `共 ${itemCount} 条`,
})

const formData = reactive({ id: null, honor_name: '', level_id: null, award_unit: '', honor_desc: '' })

const columns = [
  { title: '荣誉名称', key: 'honor_name', width: 200 },
  { title: '荣誉等级', key: 'level_name', width: 120, render: (r) => r.level_name ? h(NTag, { type: 'info', size: 'small' }, { default: () => r.level_name }) : '-' },
  { title: '颁发单位', key: 'award_unit', width: 160 },
  { title: '描述', key: 'honor_desc', width: 200 },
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
    const res = await honorApi.getHonorInfo({ page: pagination.page, page_size: pagination.pageSize, honor_name: searchParams.honor_name || undefined })
    if (res.code === 200) { tableData.value = res.data?.data || []; pagination.itemCount = res.data?.total || 0 }
  } catch (e) { message.error('加载数据失败') }
  finally { loading.value = false }
}

async function loadLevels() {
  try {
    const res = await honorApi.getHonorLevels()
    if (res.code === 200) levelOptions.value = (res.data || []).map((l) => ({ label: l.level_name, value: l.id }))
  } catch (e) { /* ignore */ }
}

function handleSearch() { pagination.page = 1; loadData() }
function handlePageChange(page) { pagination.page = page; loadData() }

function handleAdd() {
  editMode.value = false
  Object.assign(formData, { id: null, honor_name: '', level_id: null, award_unit: '', honor_desc: '' })
  showModal.value = true
}

function handleEdit(row) {
  editMode.value = true
  Object.assign(formData, { id: row.id, honor_name: row.honor_name, level_id: row.level_id, award_unit: row.award_unit || '', honor_desc: row.honor_desc || '' })
  showModal.value = true
}

async function handleSave() {
  try {
    const data = { honor_name: formData.honor_name, level_id: formData.level_id, award_unit: formData.award_unit, honor_desc: formData.honor_desc }
    if (editMode.value) { await honorApi.updateHonorInfo(formData.id, data); message.success('更新成功') }
    else { await honorApi.createHonorInfo(data); message.success('新增成功') }
    showModal.value = false; loadData()
  } catch (e) { message.error('保存失败') }
}

async function handleDelete(row) {
  try { await honorApi.deleteHonorInfo(row.id); message.success('删除成功'); loadData() }
  catch (e) { message.error('删除失败') }
}

onMounted(() => { loadLevels(); loadData() })
</script>

<style scoped>
.page-container { padding: 16px; }
.page-header { margin-bottom: 16px; }
.page-title { font-size: 20px; font-weight: 700; margin: 0; color: #1f2937; }
.page-subtitle { font-size: 13px; color: #6b7280; margin: 4px 0 0; }
</style>
