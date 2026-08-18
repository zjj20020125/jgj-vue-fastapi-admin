<template>
  <div class="oa-performance-container">
    <NCard title="OA流程绩效" :bordered="false">
      <NSpace vertical :size="16">
        <!-- 统计卡片 -->
        <NGrid cols="4" x-gap="12" y-gap="12">
          <NGi>
            <NStatistic label="总流程数" :value="statistics.total">
              <template #prefix>
                <NIcon color="#2080f0">
                  <DocumentTextOutline />
                </NIcon>
              </template>
            </NStatistic>
          </NGi>
          <NGi>
            <NStatistic label="进行中" :value="statistics.processing">
              <template #prefix>
                <NIcon color="#f0a020">
                  <TimeOutline />
                </NIcon>
              </template>
            </NStatistic>
          </NGi>
          <NGi>
            <NStatistic label="已完成" :value="statistics.completed">
              <template #prefix>
                <NIcon color="#18a058">
                  <CheckmarkCircleOutline />
                </NIcon>
              </template>
            </NStatistic>
          </NGi>
          <NGi>
            <NStatistic label="平均耗时(天)" :value="statistics.avgTime">
              <template #prefix>
                <NIcon color="#722ed1">
                  <SpeedometerOutline />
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
                placeholder="搜索流程名称/申请人"
                clearable
                style="width: 240px"
                @keyup.enter="handleSearch"
              >
                <template #prefix>
                  <NIcon><SearchOutline /></NIcon>
                </template>
              </NInput>
              <NSelect
                v-model:value="searchParams.type"
                placeholder="流程类型"
                clearable
                style="width: 150px"
                :options="typeOptions"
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
              <NButton @click="handleExport">
                <template #icon>
                  <NIcon><DownloadOutline /></NIcon>
                </template>
                导出报表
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
    <NModal v-model:show="showDetailModal" preset="card" title="流程详情" style="width: 700px">
      <NDescriptions label-placement="left" bordered :column="2">
        <NDescriptionsItem label="流程编号">{{ currentRecord?.processNo }}</NDescriptionsItem>
        <NDescriptionsItem label="流程名称">{{ currentRecord?.processName }}</NDescriptionsItem>
        <NDescriptionsItem label="流程类型">{{ currentRecord?.processType }}</NDescriptionsItem>
        <NDescriptionsItem label="当前状态">
          <NTag :type="getStatusType(currentRecord?.status)">
            {{ currentRecord?.status }}
          </NTag>
        </NDescriptionsItem>
        <NDescriptionsItem label="申请人">{{ currentRecord?.applicant }}</NDescriptionsItem>
        <NDescriptionsItem label="申请部门">{{ currentRecord?.department }}</NDescriptionsItem>
        <NDescriptionsItem label="申请时间">{{ currentRecord?.applyTime }}</NDescriptionsItem>
        <NDescriptionsItem label="完成时间">{{ currentRecord?.completeTime || '未完成' }}</NDescriptionsItem>
        <NDescriptionsItem label="耗时(天)">{{ currentRecord?.duration }}</NDescriptionsItem>
        <NDescriptionsItem label="审批节点">{{ currentRecord?.approvalNodes }}</NDescriptionsItem>
        <NDescriptionsItem label="当前节点">{{ currentRecord?.currentNode }}</NDescriptionsItem>
        <NDescriptionsItem label="优先级">
          <NTag :type="getPriorityType(currentRecord?.priority)">
            {{ currentRecord?.priority }}
          </NTag>
        </NDescriptionsItem>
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
  SpeedometerOutline,
  SearchOutline,
  DownloadOutline,
  RefreshOutline,
  EyeOutline,
} from '@vicons/ionicons5'

const message = useMessage()
const loading = ref(false)
const showDetailModal = ref(false)
const currentRecord = ref(null)

// 统计数据
const statistics = ref({
  total: 342,
  processing: 68,
  completed: 274,
  avgTime: 3.5,
})

// 搜索参数
const searchParams = ref({
  keyword: '',
  type: null,
  status: null,
})

// 流程类型选项
const typeOptions = [
  { label: '请假申请', value: '请假申请' },
  { label: '报销申请', value: '报销申请' },
  { label: '采购申请', value: '采购申请' },
  { label: '合同审批', value: '合同审批' },
  { label: '人事调动', value: '人事调动' },
]

// 状态选项
const statusOptions = [
  { label: '审批中', value: '审批中' },
  { label: '已完成', value: '已完成' },
  { label: '已驳回', value: '已驳回' },
  { label: '已撤回', value: '已撤回' },
]

// 分页配置
const pagination = ref({
  page: 1,
  pageSize: 10,
  itemCount: 342,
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
    title: '流程编号',
    key: 'processNo',
    width: 140,
  },
  {
    title: '流程名称',
    key: 'processName',
    width: 180,
    ellipsis: {
      tooltip: true,
    },
  },
  {
    title: '流程类型',
    key: 'processType',
    width: 110,
  },
  {
    title: '申请人',
    key: 'applicant',
    width: 90,
  },
  {
    title: '申请部门',
    key: 'department',
    width: 120,
  },
  {
    title: '耗时(天)',
    key: 'duration',
    width: 90,
    align: 'right',
    render: (row) => {
      const duration = row.duration
      const color = duration <= 2 ? '#18a058' : duration <= 5 ? '#f0a020' : '#d03050'
      return h('span', { style: { color, fontWeight: 'bold' } }, duration)
    },
  },
  {
    title: '优先级',
    key: 'priority',
    width: 80,
    render: (row) => {
      return h(NTag, {
        type: getPriorityType(row.priority),
        size: 'small',
      }, {
        default: () => row.priority,
      })
    },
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
    title: '申请时间',
    key: 'applyTime',
    width: 160,
  },
  {
    title: '操作',
    key: 'actions',
    width: 100,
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
        ],
      })
    },
  },
]

// 模拟表格数据
const tableData = ref([
  {
    id: 1,
    processNo: 'OA-2024-001',
    processName: '春节假期申请',
    processType: '请假申请',
    applicant: '张三',
    department: '技术部',
    applyTime: '2024-01-15 09:30:00',
    completeTime: '2024-01-16 14:20:00',
    duration: 1.2,
    approvalNodes: 3,
    currentNode: '已完成',
    priority: '普通',
    status: '已完成',
    remark: '',
  },
  {
    id: 2,
    processNo: 'OA-2024-002',
    processName: '差旅费用报销',
    processType: '报销申请',
    applicant: '李四',
    department: '市场部',
    applyTime: '2024-01-16 10:15:00',
    completeTime: '2024-01-18 16:30:00',
    duration: 2.3,
    approvalNodes: 4,
    currentNode: '已完成',
    priority: '普通',
    status: '已完成',
    remark: '包含交通、住宿、餐饮费用',
  },
  {
    id: 3,
    processNo: 'OA-2024-003',
    processName: '办公设备采购',
    processType: '采购申请',
    applicant: '王五',
    department: '行政部',
    applyTime: '2024-01-17 14:20:00',
    completeTime: null,
    duration: 5.8,
    approvalNodes: 5,
    currentNode: '财务审批',
    priority: '紧急',
    status: '审批中',
    remark: '急需采购10台笔记本电脑',
  },
  {
    id: 4,
    processNo: 'OA-2024-004',
    processName: '技术服务合同审批',
    processType: '合同审批',
    applicant: '赵六',
    department: '项目部',
    applyTime: '2024-01-18 11:00:00',
    completeTime: null,
    duration: 3.5,
    approvalNodes: 6,
    currentNode: '法务审核',
    priority: '重要',
    status: '审批中',
    remark: '年度技术服务框架合同',
  },
  {
    id: 5,
    processNo: 'OA-2024-005',
    processName: '岗位调动申请',
    processType: '人事调动',
    applicant: '陈七',
    department: '人力资源部',
    applyTime: '2024-01-19 09:45:00',
    completeTime: '2024-01-22 10:00:00',
    duration: 3.0,
    approvalNodes: 5,
    currentNode: '已完成',
    priority: '普通',
    status: '已完成',
    remark: '',
  },
  {
    id: 6,
    processNo: 'OA-2024-006',
    processName: '项目经费报销',
    processType: '报销申请',
    applicant: '周八',
    department: '研发部',
    applyTime: '2024-01-20 15:30:00',
    completeTime: null,
    duration: 1.2,
    approvalNodes: 4,
    currentNode: '部门经理审批',
    priority: '普通',
    status: '审批中',
    remark: '',
  },
  {
    id: 7,
    processNo: 'OA-2024-007',
    processName: '病假申请',
    processType: '请假申请',
    applicant: '吴九',
    department: '财务部',
    applyTime: '2024-01-21 08:20:00',
    completeTime: '2024-01-21 09:00:00',
    duration: 0.3,
    approvalNodes: 2,
    currentNode: '已完成',
    priority: '紧急',
    status: '已完成',
    remark: '突发疾病，需休息3天',
  },
  {
    id: 8,
    processNo: 'OA-2024-008',
    processName: '营销材料采购',
    processType: '采购申请',
    applicant: '郑十',
    department: '市场部',
    applyTime: '2024-01-22 13:15:00',
    completeTime: null,
    duration: 0.5,
    approvalNodes: 4,
    currentNode: '总经理审批',
    priority: '重要',
    status: '审批中',
    remark: '展会宣传材料制作',
  },
])

// 获取状态类型
const getStatusType = (status) => {
  const typeMap = {
    '审批中': 'warning',
    '已完成': 'success',
    '已驳回': 'error',
    '已撤回': 'default',
  }
  return typeMap[status] || 'default'
}

// 获取优先级类型
const getPriorityType = (priority) => {
  const typeMap = {
    '普通': 'default',
    '重要': 'warning',
    '紧急': 'error',
  }
  return typeMap[priority] || 'default'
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
    type: null,
    status: null,
  }
  message.info('已重置搜索条件')
}

// 导出
const handleExport = () => {
  message.success('报表导出成功')
}

// 查看详情
const handleView = (row) => {
  currentRecord.value = row
  showDetailModal.value = true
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
.oa-performance-container {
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
