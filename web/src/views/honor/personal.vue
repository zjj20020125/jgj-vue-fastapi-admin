<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">个人荣誉明细</h2>
      <p class="page-subtitle">管理员工个人荣誉记录，支持新增、编辑、删除和查询</p>
    </div>

    <n-card size="small" :segmented="true" rounded-10>
      <template #header-extra>
        <n-space>
          <n-input v-model:value="searchParams.keyword" placeholder="搜索工号/姓名" clearable style="width: 200px;" @keyup.enter="handleSearch" />
          <n-select v-model:value="searchParams.year" placeholder="年份" clearable :options="yearOptions" style="width: 120px;" />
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

    <!-- 新增/编辑弹窗 -->
    <n-modal v-model:show="showModal" preset="dialog" :title="editMode ? '编辑个人荣誉' : '新增个人荣誉'" style="width: 600px;">
      <n-form ref="formRef" :model="formData" label-placement="left" label-width="100">
        <n-form-item label="工号" path="job_number">
          <n-input v-model:value="formData.job_number" placeholder="请输入工号" />
        </n-form-item>
        <n-form-item label="荣誉" path="honor_id">
          <n-select v-model:value="formData.honor_id" placeholder="选择荣誉" :options="honorOptions" />
        </n-form-item>
        <n-form-item label="表彰时间" path="award_time">
          <n-date-picker v-model:value="formData.award_time_ts" type="date" style="width: 100%;" />
        </n-form-item>
        <n-form-item label="所属单位" path="belong_unit">
          <n-input v-model:value="formData.belong_unit" placeholder="请输入所属单位" />
        </n-form-item>
        <n-form-item label="备注" path="remark">
          <n-input v-model:value="formData.remark" type="textarea" placeholder="备注信息" />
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
import { NCard, NDataTable, NButton, NInput, NSpace, NSelect, NModal, NForm, NFormItem, NDatePicker, NTag, useMessage } from 'naive-ui'
import honorApi from '@/api/honor'

const message = useMessage()
const loading = ref(false)
const tableData = ref([])
const showModal = ref(false)
const editMode = ref(false)
const formRef = ref(null)
const honorOptions = ref([])

const searchParams = reactive({
  keyword: '',
  year: null,
})

const yearOptions = []
for (let y = 2025; y >= 2015; y--) {
  yearOptions.push({ label: String(y), value: y })
}

const pagination = reactive({
  page: 1,
  pageSize: 10,
  itemCount: 0,
  showSizePicker: true,
  pageSizes: [10, 20, 50],
  prefix: ({ itemCount }) => `共 ${itemCount} 条`,
})

const formData = reactive({
  id: null,
  job_number: '',
  honor_id: null,
  award_time_ts: null,
  belong_unit: '',
  remark: '',
})

const columns = [
  { title: '工号', key: 'job_number', width: 100 },
  { title: '员工姓名', key: 'emp_name', width: 100 },
  { title: '荣誉名称', key: 'honor_name', width: 180 },
  { title: '荣誉等级', key: 'level_name', width: 100, render: (r) => r.level_name ? h(NTag, { type: 'info', size: 'small' }, { default: () => r.level_name }) : '-' },
  { title: '表彰时间', key: 'award_time', width: 120 },
  { title: '所属单位', key: 'belong_unit', width: 140 },
  { title: '备注', key: 'remark', width: 160 },
  {
    title: '操作',
    key: 'actions',
    width: 140,
    fixed: 'right',
    render: (row) =>
      h(NSpace, { size: 'small' }, {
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
    const res = await honorApi.getPersonalDetails({
      page: pagination.page,
      page_size: pagination.pageSize,
      keyword: searchParams.keyword || undefined,
      year: searchParams.year || undefined,
    })
    if (res.code === 200) {
      tableData.value = res.data?.data || []
      pagination.itemCount = res.data?.total || 0
    }
  } catch (e) {
    message.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

async function loadHonorOptions() {
  try {
    const res = await honorApi.getHonorInfo({ page: 1, page_size: 100 })
    if (res.code === 200) {
      honorOptions.value = (res.data?.data || []).map((h) => ({ label: h.honor_name, value: h.id }))
    }
  } catch (e) { /* ignore */ }
}

function handleSearch() {
  pagination.page = 1
  loadData()
}

function handlePageChange(page) {
  pagination.page = page
  loadData()
}

function handleAdd() {
  editMode.value = false
  Object.assign(formData, { id: null, job_number: '', honor_id: null, award_time_ts: null, belong_unit: '', remark: '' })
  showModal.value = true
}

function handleEdit(row) {
  editMode.value = true
  Object.assign(formData, {
    id: row.id,
    job_number: row.job_number,
    honor_id: row.honor_id,
    award_time_ts: row.award_time ? new Date(row.award_time).getTime() : null,
    belong_unit: row.belong_unit || '',
    remark: row.remark || '',
  })
  showModal.value = true
}

async function handleSave() {
  try {
    const data = {
      job_number: formData.job_number,
      honor_id: formData.honor_id,
      award_time: formData.award_time_ts ? new Date(formData.award_time_ts).toISOString().split('T')[0] : null,
      belong_unit: formData.belong_unit,
      remark: formData.remark,
    }
    if (editMode.value) {
      await honorApi.updatePersonalDetail(formData.id, data)
      message.success('更新成功')
    } else {
      await honorApi.createPersonalDetail(data)
      message.success('新增成功')
    }
    showModal.value = false
    loadData()
  } catch (e) {
    message.error('保存失败')
  }
}

async function handleDelete(row) {
  try {
    await honorApi.deletePersonalDetail(row.id)
    message.success('删除成功')
    loadData()
  } catch (e) {
    message.error('删除失败')
  }
}

onMounted(() => {
  loadHonorOptions()
  loadData()
})
</script>

<style scoped>
.page-container { padding: 16px; }
.page-header { margin-bottom: 16px; }
.page-title { font-size: 20px; font-weight: 700; margin: 0; color: #1f2937; }
.page-subtitle { font-size: 13px; color: #6b7280; margin: 4px 0 0; }
</style>
