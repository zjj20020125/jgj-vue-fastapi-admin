<template>
  <div class="logistics-container">
    <NCard title="物流管理" :bordered="false">
      <NSpace vertical :size="16">
        <!-- 统计卡片 -->
        <NGrid cols="4" x-gap="12" y-gap="12">
          <NGi>
            <NStatistic label="总运单数" :value="statistics.total">
              <template #prefix>
                <NIcon color="#2080f0">
                  <DocumentTextOutline />
                </NIcon>
              </template>
            </NStatistic>
          </NGi>
          <NGi>
            <NStatistic label="运输中" :value="statistics.transit">
              <template #prefix>
                <NIcon color="#f0a020">
                  <TimeOutline />
                </NIcon>
              </template>
            </NStatistic>
          </NGi>
          <NGi>
            <NStatistic label="已送达" :value="statistics.delivered">
              <template #prefix>
                <NIcon color="#18a058">
                  <CheckmarkCircleOutline />
                </NIcon>
              </template>
            </NStatistic>
          </NGi>
          <NGi>
            <NStatistic label="异常件" :value="statistics.abnormal">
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
                placeholder="搜索运单号/发货方"
                clearable
                style="width: 240px"
                @keyup.enter="handleSearch"
              >
                <template #prefix>
                  <NIcon><SearchOutline /></NIcon>
                </template>
              </NInput>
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
                新增运单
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
    <NModal v-model:show="showDetailModal" preset="card" title="运单详情" style="width: 700px">
      <NDescriptions label-placement="left" bordered :column="2">
        <NDescriptionsItem label="运单号">{{ currentRecord?.waybillNo }}</NDescriptionsItem>
        <NDescriptionsItem label="物流状态">
          <NTag :type="getStatusType(currentRecord?.status)">
            {{ currentRecord?.status }}
          </NTag>
        </NDescriptionsItem>
        <NDescriptionsItem label="发货方">{{ currentRecord?.sender }}</NDescriptionsItem>
        <NDescriptionsItem label="收货方">{{ currentRecord?.receiver }}</NDescriptionsItem>
        <NDescriptionsItem label="发货地址">{{ currentRecord?.senderAddress }}</NDescriptionsItem>
        <NDescriptionsItem label="收货地址">{{ currentRecord?.receiverAddress }}</NDescriptionsItem>
        <NDescriptionsItem label="货物名称">{{ currentRecord?.cargoName }}</NDescriptionsItem>
        <NDescriptionsItem label="重量(kg)">{{ currentRecord?.weight }}</NDescriptionsItem>
        <NDescriptionsItem label="物流公司">{{ currentRecord?.logisticsCompany }}</NDescriptionsItem>
        <NDescriptionsItem label="联系电话">{{ currentRecord?.contactPhone }}</NDescriptionsItem>
        <NDescriptionsItem label="发货时间">{{ currentRecord?.sendTime }}</NDescriptionsItem>
        <NDescriptionsItem label="预计到达">{{ currentRecord?.estimatedArrival }}</NDescriptionsItem>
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
  total: 238,
  transit: 45,
  delivered: 188,
  abnormal: 5,
})

// 搜索参数
const searchParams = ref({
  keyword: '',
  status: null,
})

// 状态选项
const statusOptions = [
  { label: '待发货', value: '待发货' },
  { label: '运输中', value: '运输中' },
  { label: '已送达', value: '已送达' },
  { label: '异常', value: '异常' },
]

// 分页配置
const pagination = ref({
  page: 1,
  pageSize: 10,
  itemCount: 238,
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
    title: '运单号',
    key: 'waybillNo',
    width: 150,
  },
  {
    title: '发货方',
    key: 'sender',
    width: 120,
  },
  {
    title: '收货方',
    key: 'receiver',
    width: 120,
  },
  {
    title: '货物名称',
    key: 'cargoName',
    width: 150,
    ellipsis: {
      tooltip: true,
    },
  },
  {
    title: '重量(kg)',
    key: 'weight',
    width: 90,
    align: 'right',
  },
  {
    title: '物流公司',
    key: 'logisticsCompany',
    width: 120,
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
    title: '发货时间',
    key: 'sendTime',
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
    waybillNo: 'SF1234567890',
    sender: '张三',
    receiver: '李四',
    senderAddress: '北京市朝阳区XX路1号',
    receiverAddress: '上海市浦东新区YY路2号',
    cargoName: '电子元器件',
    weight: 15.5,
    logisticsCompany: '顺丰速运',
    contactPhone: '13800138000',
    status: '运输中',
    sendTime: '2024-01-20 09:30:00',
    estimatedArrival: '2024-01-22 18:00:00',
    remark: '易碎品，轻拿轻放',
  },
  {
    id: 2,
    waybillNo: 'YT9876543210',
    sender: '王五',
    receiver: '赵六',
    senderAddress: '广州市天河区AA街3号',
    receiverAddress: '深圳市南山区BB街4号',
    cargoName: '办公设备',
    weight: 45.0,
    logisticsCompany: '圆通速递',
    contactPhone: '13900139000',
    status: '已送达',
    sendTime: '2024-01-18 14:20:00',
    estimatedArrival: '2024-01-20 12:00:00',
    remark: '',
  },
  {
    id: 3,
    waybillNo: 'ZTO5678901234',
    sender: '陈七',
    receiver: '周八',
    senderAddress: '杭州市西湖区CC路5号',
    receiverAddress: '南京市鼓楼区DD路6号',
    cargoName: '服装样品',
    weight: 8.2,
    logisticsCompany: '中通快递',
    contactPhone: '13700137000',
    status: '待发货',
    sendTime: '-',
    estimatedArrival: '-',
    remark: '等待取件',
  },
  {
    id: 4,
    waybillNo: 'STO3456789012',
    sender: '吴九',
    receiver: '郑十',
    senderAddress: '成都市武侯区EE街7号',
    receiverAddress: '重庆市渝中区FF街8号',
    cargoName: '机械零件',
    weight: 120.0,
    logisticsCompany: '申通快递',
    contactPhone: '13600136000',
    status: '异常',
    sendTime: '2024-01-19 10:15:00',
    estimatedArrival: '2024-01-21 16:00:00',
    remark: '包裹破损，正在处理',
  },
  {
    id: 5,
    waybillNo: 'JD7890123456',
    sender: '孙十一',
    receiver: '刘十二',
    senderAddress: '武汉市江汉区GG路9号',
    receiverAddress: '长沙市岳麓区HH路10号',
    cargoName: '图书资料',
    weight: 25.8,
    logisticsCompany: '京东物流',
    contactPhone: '13500135000',
    status: '已送达',
    sendTime: '2024-01-17 08:45:00',
    estimatedArrival: '2024-01-19 14:00:00',
    remark: '',
  },
  {
    id: 6,
    waybillNo: 'SF2345678901',
    sender: '马十三',
    receiver: '朱十四',
    senderAddress: '西安市雁塔区II街11号',
    receiverAddress: '郑州市金水区JJ街12号',
    cargoName: '医疗器械',
    weight: 35.6,
    logisticsCompany: '顺丰速运',
    contactPhone: '13400134000',
    status: '运输中',
    sendTime: '2024-01-21 11:30:00',
    estimatedArrival: '2024-01-23 10:00:00',
    remark: '温控运输',
  },
  {
    id: 7,
    waybillNo: 'YT6789012345',
    sender: '胡十五',
    receiver: '林十六',
    senderAddress: '青岛市市南区KK路13号',
    receiverAddress: '济南市历下区LL路14号',
    cargoName: '海鲜产品',
    weight: 18.3,
    logisticsCompany: '圆通速递',
    contactPhone: '13300133000',
    status: '已送达',
    sendTime: '2024-01-16 15:00:00',
    estimatedArrival: '2024-01-18 09:00:00',
    remark: '冷链配送',
  },
  {
    id: 8,
    waybillNo: 'ZTO8901234567',
    sender: '高十七',
    receiver: '何十八',
    senderAddress: '福州市鼓楼区MM街15号',
    receiverAddress: '厦门市思明区NN街16号',
    cargoName: '茶叶礼盒',
    weight: 5.5,
    logisticsCompany: '中通快递',
    contactPhone: '13200132000',
    status: '待发货',
    sendTime: '-',
    estimatedArrival: '-',
    remark: '客户预约明天取件',
  },
])

// 获取状态类型
const getStatusType = (status) => {
  const typeMap = {
    '待发货': 'default',
    '运输中': 'warning',
    '已送达': 'success',
    '异常': 'error',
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
    status: null,
  }
  message.info('已重置搜索条件')
}

// 新增
const handleAdd = () => {
  message.info('打开新增运单对话框')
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
  message.info(`编辑运单: ${row.waybillNo}`)
}

// 删除
const handleDelete = (row) => {
  message.warning(`删除运单: ${row.waybillNo}`)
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
.logistics-container {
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
