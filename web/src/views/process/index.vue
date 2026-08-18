<template>
  <div class="process-container">
    <NCard title="工艺管理" :bordered="false">
      <NSpace vertical :size="16">
        <!-- 统计卡片 -->
        <NGrid cols="4" x-gap="12" y-gap="12">
          <NGi>
            <NStatistic label="工艺总数" :value="statistics.total">
              <template #prefix>
                <NIcon color="#2080f0">
                  <DocumentTextOutline />
                </NIcon>
              </template>
            </NStatistic>
          </NGi>
          <NGi>
            <NStatistic label="进行中" :value="statistics.active">
              <template #prefix>
                <NIcon color="#f0a020">
                  <TimeOutline />
                </NIcon>
              </template>
            </NStatistic>
          </NGi>
          <NGi>
            <NStatistic label="已归档" :value="statistics.archived">
              <template #prefix>
                <NIcon color="#18a058">
                  <CheckmarkCircleOutline />
                </NIcon>
              </template>
            </NStatistic>
          </NGi>
          <NGi>
            <NStatistic label="待审核" :value="statistics.pending">
              <template #prefix>
                <NIcon color="#d03050">
                  <AlertCircleOutline />
                </NIcon>
              </template>
            </NStatistic>
          </NGi>
        </NGrid>

        <!-- 搜索和操作栏 -->
        <NCard :bordered="false" content-style="padding: 0;">
          <NSpace justify="space-between">
            <NSpace>
              <NInput
                v-model:value="searchParams.keyword"
                placeholder="搜索工艺名称/编号"
                clearable
                style="width: 240px"
                @keyup.enter="handleSearch"
              >
                <template #prefix>
                  <NIcon><SearchOutline /></NIcon>
                </template>
              </NInput>
              <NSelect
                v-model:value="searchParams.category"
                placeholder="工艺类别"
                clearable
                style="width: 150px"
                :options="categoryOptions"
              />
              <NSelect
                v-model:value="searchParams.status"
                placeholder="状态筛选"
                clearable
                style="width: 150px"
                :options="statusOptions"
              />
              <NButton type="primary" @click="handleSearch">
                <template #icon>
                  <NIcon><SearchOutline /></NIcon>
                </template>
                搜索
              </NButton>
              <NButton @click="handleReset">
                <template #icon>
                  <NIcon><RefreshOutline /></NIcon>
                </template>
                重置
              </NButton>
            </NSpace>
            <NSpace>
              <NButton type="success" @click="handleAdd">
                <template #icon>
                  <NIcon><AddOutline /></NIcon>
                </template>
                新增工艺
              </NButton>
              <NButton @click="handleExport">
                <template #icon>
                  <NIcon><DownloadOutline /></NIcon>
                </template>
                导出
              </NButton>
            </NSpace>
          </NSpace>
        </NCard>

        <!-- 数据表格 -->
        <NDataTable
          :columns="columns"
          :data="tableData"
          :loading="loading"
          :pagination="pagination"
          :row-key="(row) => row.id"
          striped
          bordered
          @update:page="handlePageChange"
        />
      </NSpace>
    </NCard>

    <!-- 查看详情弹窗 -->
    <NModal v-model:show="showDetailModal" preset="card" title="工艺详情" style="width: 800px">
      <NDescriptions label-placement="left" bordered :column="2">
        <NDescriptionsItem label="工艺编号">{{ currentRecord?.processCode }}</NDescriptionsItem>
        <NDescriptionsItem label="工艺名称">{{ currentRecord?.processName }}</NDescriptionsItem>
        <NDescriptionsItem label="工艺类别">{{ currentRecord?.category }}</NDescriptionsItem>
        <NDescriptionsItem label="当前状态">
          <NTag :type="getStatusType(currentRecord?.status)">
            {{ currentRecord?.status }}
          </NTag>
        </NDescriptionsItem>
        <NDescriptionsItem label="适用产品">{{ currentRecord?.product }}</NDescriptionsItem>
        <NDescriptionsItem label="版本号">{{ currentRecord?.version }}</NDescriptionsItem>
        <NDescriptionsItem label="编制人">{{ currentRecord?.creator }}</NDescriptionsItem>
        <NDescriptionsItem label="编制日期">{{ currentRecord?.createDate }}</NDescriptionsItem>
        <NDescriptionsItem label="审核人">{{ currentRecord?.reviewer || '未审核' }}</NDescriptionsItem>
        <NDescriptionsItem label="审核日期">{{ currentRecord?.reviewDate || '-' }}</NDescriptionsItem>
        <NDescriptionsItem label="工序数量">{{ currentRecord?.operationCount }}</NDescriptionsItem>
        <NDescriptionsItem label="标准工时(h)">{{ currentRecord?.standardHours }}</NDescriptionsItem>
        <NDescriptionsItem label="备注" :span="2">{{ currentRecord?.remark || '无' }}</NDescriptionsItem>
      </NDescriptions>
      <template #footer>
        <NSpace justify="end">
          <NButton @click="showDetailModal = false">关闭</NButton>
        </NSpace>
      </template>
    </NModal>
  </div>
</template>

<script setup>
import { ref, h } from 'vue'
import { useMessage, NTag, NButton, NSpace } from 'naive-ui'
import {
  DocumentTextOutline,
  TimeOutline,
  CheckmarkCircleOutline,
  AlertCircleOutline,
  SearchOutline,
  AddOutline,
  DownloadOutline,
  RefreshOutline,
  EyeOutline,
  CreateOutline,
  TrashOutline,
} from '@vicons/ionicons5'

const message = useMessage()
const loading = ref(false)
const showDetailModal = ref(false)
const currentRecord = ref(null)

// 统计数据
const statistics = ref({
  total: 186,
  active: 95,
  archived: 78,
  pending: 13,
})

// 搜索参数
const searchParams = ref({
  keyword: '',
  category: null,
  status: null,
})

// 工艺类别选项
const categoryOptions = [
  { label: '机械加', value: '机械加工' },
  { label: '焊接工艺', value: '焊接工艺' },
  { label: '热处理', value: '热处理' },
  { label: '表面处理', value: '表面处理' },
  { label: '装配工艺', value: '装配工艺' },
]

// 状态选项
const statusOptions = [
  { label: '编制中', value: '编制中' },
  { label: '待审核', value: '待审核' },
  { label: '已发布', value: '已发布' },
  { label: '已归档', value: '已归档' },
]

// 分页配置
const pagination = ref({
  page: 1,
  pageSize: 10,
  itemCount: 186,
  showSizePicker: true,
  pageSizes: [10, 20, 50, 100],
})

// 表格列定义
const columns = [
  {
    title: '序号',
    key: 'index',
    width: 70,
    render: (row, index) => index + 1,
  },
  {
    title: '工艺编号',
    key: 'processCode',
    width: 140,
  },
  {
    title: '工艺名称',
    key: 'processName',
    width: 200,
    ellipsis: {
      tooltip: true,
    },
  },
  {
    title: '工艺类别',
    key: 'category',
    width: 100,
  },
  {
    title: '适用产品',
    key: 'product',
    width: 150,
    ellipsis: {
      tooltip: true,
    },
  },
  {
    title: '版本号',
    key: 'version',
    width: 90,
  },
  {
    title: '工序数',
    key: 'operationCount',
    width: 80,
    align: 'right',
  },
  {
    title: '标准工时(h)',
    key: 'standardHours',
    width: 100,
    align: 'right',
  },
  {
    title: '状态',
    key: 'status',
    width: 90,
    render: (row) => {
      return h(NTag, {
        type: getStatusType(row.status),
        size: 'small',
      }, {
        default: () => row.status,
      })
    },
  },
  {
    title: '编制日期',
    key: 'createDate',
    width: 160,
  },
  {
    title: '操作',
    key: 'actions',
    width: 180,
    fixed: 'right',
    render: (row) => {
      return h(NSpace, {}, {
        default: () => [
          h(NButton, {
            size: 'small',
            type: 'primary',
            ghost: true,
            onClick: () => handleView(row),
          }, {
            default: () => '查看',
            icon: () => h(EyeOutline),
          }),
          h(NButton, {
            size: 'small',
            type: 'info',
            ghost: true,
            onClick: () => handleEdit(row),
          }, {
            default: () => '编辑',
            icon: () => h(CreateOutline),
          }),
          h(NButton, {
            size: 'small',
            type: 'error',
            ghost: true,
            onClick: () => handleDelete(row),
          }, {
            default: () => '删除',
            icon: () => h(TrashOutline),
          }),
        ],
      })
    },
  },
]

// 模拟表格数据
const tableData = ref([
  {
    id: 1,
    processCode: 'PS-2024-001',
    processName: '精密轴类零件车削加工工艺',
    category: '机械加工',
    product: '高精度伺服电机',
    version: 'V2.1',
    creator: '张工程师',
    createDate: '2024-01-10',
    reviewer: '李主管',
    reviewDate: '2024-01-12',
    operationCount: 8,
    standardHours: 4.5,
    status: '已发布',
    remark: '适用于直径50-100mm的轴类零件',
  },
  {
    id: 2,
    processCode: 'PS-2024-002',
    processName: '不锈钢薄板激光焊接工艺',
    category: '焊接工艺',
    product: '自动化仓储系统',
    version: 'V1.0',
    creator: '王工程师',
    createDate: '2024-01-12',
    reviewer: '赵主管',
    reviewDate: '2024-01-15',
    operationCount: 5,
    standardHours: 3.2,
    status: '已发布',
    remark: '板厚0.5-2mm，焊缝宽度≤3mm',
  },
  {
    id: 3,
    processCode: 'PS-2024-003',
    processName: '齿轮渗碳淬火热处理工艺',
    category: '热处理',
    product: '工业机器人减速器',
    version: 'V3.0',
    creator: '陈工程师',
    createDate: '2024-01-14',
    reviewer: null,
    reviewDate: null,
    operationCount: 6,
    standardHours: 12.0,
    status: '待审核',
    remark: '渗碳层深度0.8-1.2mm，硬度HRC58-62',
  },
  {
    id: 4,
    processCode: 'PS-2024-004',
    processName: '铝合金阳极氧化表面处理工艺',
    category: '表面处理',
    product: '智能检测设备外壳',
    version: 'V1.5',
    creator: '刘工程师',
    createDate: '2024-01-16',
    reviewer: '周主管',
    reviewDate: '2024-01-18',
    operationCount: 7,
    standardHours: 6.8,
    status: '已发布',
    remark: '膜厚10-15μm，颜色可根据需求调整',
  },
  {
    id: 5,
    processCode: 'PS-2024-005',
    processName: '电控柜总装工艺流程',
    category: '装配工艺',
    product: '数字化车间控制系统',
    version: 'V2.0',
    creator: '吴工程师',
    createDate: '2024-01-18',
    reviewer: '郑主管',
    reviewDate: '2024-01-20',
    operationCount: 12,
    standardHours: 8.5,
    status: '已发布',
    remark: '包含布线、接线、调试等工序',
  },
  {
    id: 6,
    processCode: 'PS-2024-006',
    processName: '大型结构件数控铣削工艺',
    category: '机械加工',
    product: 'AGV小车底盘',
    version: 'V1.0',
    creator: '孙工程师',
    createDate: '2024-01-20',
    reviewer: null,
    reviewDate: null,
    operationCount: 10,
    standardHours: 15.0,
    status: '编制中',
    remark: '加工尺寸范围2000x1500x500mm',
  },
  {
    id: 7,
    processCode: 'PS-2024-007',
    processName: '铜管钎焊连接工艺',
    category: '焊接工艺',
    product: '能源管理系统',
    version: 'V1.2',
    creator: '马工程师',
    createDate: '2024-01-22',
    reviewer: '朱主管',
    reviewDate: '2024-01-24',
    operationCount: 4,
    standardHours: 2.5,
    status: '已发布',
    remark: '适用于直径6-25mm铜管连接',
  },
  {
    id: 8,
    processCode: 'PS-2024-008',
    processName: '模具钢调质热处理工艺',
    category: '热处理',
    product: '注塑模具',
    version: 'V2.5',
    creator: '胡工程师',
    createDate: '2024-01-24',
    reviewer: null,
    reviewDate: null,
    operationCount: 5,
    standardHours: 18.0,
    status: '待审核',
    remark: '淬火温度850-880℃，回火温度560-600℃',
  },
])

// 获取状态类型
const getStatusType = (status) => {
  const typeMap = {
    '编制中': 'default',
    '待审核': 'warning',
    '已发布': 'success',
    '已归档': 'info',
  }
  return typeMap[status] || 'default'
}

// 搜索
const handleSearch = () => {
  loading.value = true
  setTimeout(() => {
    message.success('搜索完成')
    loading.value = false
  }, 500)
}

// 重置
const handleReset = () => {
  searchParams.value = {
    keyword: '',
    category: null,
    status: null,
  }
  message.info('已重置搜索条件')
}

// 新增
const handleAdd = () => {
  message.info('打开新增工艺对话框')
}

// 导出
const handleExport = () => {
  message.success('导出成功')
}

// 查看详情
const handleView = (row) => {
  currentRecord.value = row
  showDetailModal.value = true
}

// 编辑
const handleEdit = (row) => {
  message.info(`编辑工艺: ${row.processCode}`)
}

// 删除
const handleDelete = (row) => {
  message.warning(`删除工艺: ${row.processCode}`)
}

// 分页变化
const handlePageChange = (page) => {
  pagination.value.page = page
  loading.value = true
  setTimeout(() => {
    loading.value = false
  }, 300)
}
</script>

<style scoped>
.process-container {
  padding: 16px;
  height: 100%;
  background-color: #f5f7fa;
}

:deep(.n-statistic) {
  padding: 12px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

:deep(.n-card) {
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}
</style>
