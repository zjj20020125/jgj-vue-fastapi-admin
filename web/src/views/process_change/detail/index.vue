<template>
  <div class="pc-detail-container">
    <div class="page-header">
      <button class="back-btn" @click="goBack">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
          <path d="M15 19l-7-7 7-7"/>
        </svg>
        返回列表
      </button>
      <div class="header-info">
        <h2 class="page-title">{{ main.process_name || '工艺变更单详情' }}</h2>
        <span class="page-meta">{{ main.change_no || `#${main.change_id}` }}</span>
      </div>
      <button class="btn-edit" @click="goEdit" v-if="main.change_id">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
          <path d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/>
        </svg>
        编辑
      </button>
    </div>

    <div v-if="loading" class="loading-state">
      <span class="loading-spinner"></span>
      加载中...
    </div>

    <template v-else-if="main.change_id">
      <!-- 状态条 -->
      <div class="status-bar">
        <div class="status-item">
          <span class="status-label">流程状态</span>
          <span class="status-badge" :class="getStatusClass(main.process_status)">
            {{ main.process_status || '未启动' }}
          </span>
        </div>
        <div class="status-item">
          <span class="status-label">变更来源</span>
          <span class="tag tag-source" :class="getSourceClass(main.change_source)">
            {{ main.change_source || '-' }}
          </span>
        </div>
        <div class="status-item">
          <span class="status-label">当前节点</span>
          <span class="status-value">{{ main.current_node || '-' }}</span>
        </div>
        <div class="status-item">
          <span class="status-label">发起时间</span>
          <span class="status-value">{{ formatDateTime(main.launch_time) }}</span>
        </div>
        <div class="status-item">
          <span class="status-label">结束时间</span>
          <span class="status-value">{{ formatDateTime(main.finish_time) }}</span>
        </div>
      </div>

      <!-- 基本信息 -->
      <div class="section-card">
        <h3 class="section-title">基本信息</h3>
        <div class="info-grid">
          <div class="info-item">
            <span class="info-label">变更单编号</span>
            <span class="info-value mono">{{ main.change_no || '-' }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">流程名称</span>
            <span class="info-value">{{ main.process_name }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">发起人</span>
            <span class="info-value">{{ main.initiator }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">编制人员</span>
            <span class="info-value">{{ main.compiler || '-' }}</span>
          </div>
          <div class="info-item info-item-wide">
            <span class="info-label">发放部门</span>
            <span class="info-value">{{ main.distribute_dept || '-' }}</span>
          </div>
        </div>
      </div>

      <!-- 表1：变更内容 -->
      <div class="section-card">
        <h3 class="section-title">表1 - 工艺变更内容</h3>
        <div class="info-grid">
          <div class="info-item info-item-wide">
            <span class="info-label">工艺变更产品名称图号</span>
            <span class="info-value">{{ main.product_name_drawing || '-' }}</span>
          </div>
          <div class="info-item info-item-wide">
            <span class="info-label">变更原因</span>
            <span class="info-value textarea">{{ main.change_reason_main || '-' }}</span>
          </div>
          <div class="info-item info-item-wide">
            <span class="info-label">变更内容</span>
            <span class="info-value textarea">{{ main.change_content_main || '-' }}</span>
          </div>
        </div>
      </div>

      <!-- 表2：更改原因 -->
      <div class="section-card">
        <h3 class="section-title">表2 - 更改原因</h3>
        <div class="info-grid">
          <div class="info-item info-item-wide">
            <span class="info-label">产品名称及图号</span>
            <span class="info-value">{{ main.product_name_drawing2 || '-' }}</span>
          </div>
          <div class="info-item info-item-wide">
            <span class="info-label">更改原因</span>
            <span class="info-value textarea">{{ main.change_reason_detail || '-' }}</span>
          </div>
        </div>
      </div>

      <!-- 处理决定 -->
      <div class="section-card">
        <h3 class="section-title">制品材料处理决定</h3>
        <div class="info-grid grid-2">
          <div class="info-item info-item-wide">
            <span class="info-label">内部处理决定</span>
            <span class="info-value textarea">{{ main.handle_internal || '-' }}</span>
          </div>
          <div class="info-item info-item-wide">
            <span class="info-label">供应商端处理决定</span>
            <span class="info-value textarea">{{ main.handle_supplier || '-' }}</span>
          </div>
          <div class="info-item info-item-wide">
            <span class="info-label">客户处处理决定</span>
            <span class="info-value textarea">{{ main.handle_customer || '-' }}</span>
          </div>
          <div class="info-item info-item-wide">
            <span class="info-label">运输途中处理决定</span>
            <span class="info-value textarea">{{ main.handle_transit || '-' }}</span>
          </div>
        </div>
      </div>

      <!-- 处理人员 -->
      <div class="section-card">
        <h3 class="section-title">处理人员</h3>
        <div class="info-grid grid-4">
          <div class="info-item">
            <span class="info-label">工艺处理人员</span>
            <span class="info-value">{{ main.process_engineering_user || '-' }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">资料处理人员</span>
            <span class="info-value">{{ main.process_document_user || '-' }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">原材料处理人员</span>
            <span class="info-value">{{ main.process_material_user || '-' }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">半成品处理人员</span>
            <span class="info-value">{{ main.process_semi_user || '-' }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">成品处理人员</span>
            <span class="info-value">{{ main.process_finished_user || '-' }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">质量处理人员</span>
            <span class="info-value">{{ main.process_quality_user || '-' }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">生产物流处理人员</span>
            <span class="info-value">{{ main.process_logistics_user || '-' }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">售后处理人员</span>
            <span class="info-value">{{ main.process_aftersale_user || '-' }}</span>
          </div>
        </div>
      </div>

      <!-- 数量车号 -->
      <div class="section-card">
        <h3 class="section-title">数量（车号）</h3>
        <div class="info-grid grid-5">
          <div class="info-item">
            <span class="info-label">计划数量（车号）</span>
            <span class="info-value">{{ main.plan_qty_car || '-' }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">委外计划数量（车号）</span>
            <span class="info-value">{{ main.outsource_plan_qty_car || '-' }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">物料数量（车号）</span>
            <span class="info-value">{{ main.material_qty_car || '-' }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">库存数量（车号）</span>
            <span class="info-value">{{ main.stock_qty_car || '-' }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">客户未装车数量（车号）</span>
            <span class="info-value">{{ main.customer_uninstalled_qty_car || '-' }}</span>
          </div>
        </div>
      </div>

      <!-- 物料明细 -->
      <div class="section-card">
        <div class="section-header">
          <h3 class="section-title">物料明细</h3>
          <span class="item-count-tag">{{ items.length }} 条</span>
        </div>
        <div class="table-container" v-if="items.length">
          <table class="data-table">
            <thead>
              <tr>
                <th>序号</th>
                <th>物料/零部件名称</th>
                <th>原材料规格型号</th>
                <th>半成品名称</th>
                <th>成品名称</th>
                <th>修改文件名称</th>
                <th>外借图纸更换</th>
                <th>原材料处理</th>
                <th>半成品处理</th>
                <th>成品处理</th>
                <th>报废单处理</th>
                <th>处理情况</th>
                <th>反馈单处理</th>
                <th>原材料数量</th>
                <th>半成品数量</th>
                <th>成品数量</th>
                <th>备注</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(it, idx) in items" :key="it.item_id || idx">
                <td>{{ idx + 1 }}</td>
                <td class="cell-strong">{{ it.item_name || '-' }}</td>
                <td>{{ it.material_spec || '-' }}</td>
                <td>{{ it.semi_product_name || '-' }}</td>
                <td>{{ it.finished_product_name || '-' }}</td>
                <td>{{ it.modify_file_name || '-' }}</td>
                <td>{{ it.drawing_replace_status || '-' }}</td>
                <td>{{ it.material_handle_method || '-' }}</td>
                <td>{{ it.semi_handle_method || '-' }}</td>
                <td>{{ it.finished_handle_method || '-' }}</td>
                <td>{{ it.scrap_order_status || '-' }}</td>
                <td>
                  <span class="status-badge sm" :class="getItemStatusClass(it.handle_status)">
                    {{ it.handle_status || '-' }}
                  </span>
                </td>
                <td>{{ it.feedback_status || '-' }}</td>
                <td>{{ it.material_qty || '-' }}</td>
                <td>{{ it.semi_qty || '-' }}</td>
                <td>{{ it.finished_qty || '-' }}</td>
                <td class="cell-remark">{{ it.remark || '-' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div class="empty-tip" v-else>暂无物料明细</div>
      </div>
    </template>

    <div class="empty-state" v-else>
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
        <path d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"/>
      </svg>
      <p>未找到该工艺变更单</p>
      <button class="btn-back-empty" @click="goBack">返回列表</button>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import processChangeApi from '@/api/processChange'

const router = useRouter()
const route = useRoute()
const loading = ref(true)

const main = reactive({})
const items = ref([])

function getSourceClass(source) {
  if (source === '客户变更') return 'src-customer'
  if (source === '设计变更') return 'src-design'
  if (source === '工艺变更') return 'src-process'
  return 'src-other'
}

function getStatusClass(status) {
  if (status === '正常归档') return 'success'
  if (status === '审批中') return 'warning'
  return 'info'
}

function getItemStatusClass(status) {
  if (!status) return 'info'
  if (status.includes('已处理') || status.includes('无需')) return 'success'
  if (status.includes('处理中') || status.includes('待')) return 'warning'
  if (status.includes('异常')) return 'danger'
  return 'info'
}

function formatDateTime(dateStr) {
  if (!dateStr) return '-'
  const d = new Date(dateStr)
  if (isNaN(d.getTime())) return dateStr
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

async function loadDetail() {
  const id = route.query.id ? parseInt(route.query.id) : null
  if (!id) {
    loading.value = false
    return
  }
  try {
    const res = await processChangeApi.getDetail(id)
    if (res && res.code === 200 && res.data) {
      Object.assign(main, res.data.main || {})
      items.value = res.data.items || []
    }
  } catch (e) {
    console.error('加载详情失败:', e)
  } finally {
    loading.value = false
  }
}

function goBack() {
  router.push('/process-tech/logistics/index')
}

function goEdit() {
  if (main.change_id) {
    router.push(`/process-tech/logistics/edit?id=${main.change_id}`)
  }
}

onMounted(() => {
  loadDetail()
})
</script>

<style scoped>
.pc-detail-container {
  padding: 20px;
  min-height: calc(100vh - 100px);
  background: #f5f7fa;
}

.page-header {
  display: flex;
  align-items: center;
  margin-bottom: 24px;
  gap: 16px;
}

.back-btn {
  display: inline-flex;
  align-items: center;
  padding: 8px 16px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  background: #fff;
  color: #374151;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s;
}

.back-btn:hover {
  border-color: #667eea;
  color: #667eea;
}

.back-btn svg {
  width: 18px;
  height: 18px;
  stroke-width: 2;
  margin-right: 6px;
}

.header-info {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.page-title {
  font-size: 22px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.page-meta {
  font-size: 13px;
  color: #6b7280;
  margin-top: 4px;
  font-family: 'SF Mono', Monaco, Consolas, monospace;
}

.btn-edit {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 18px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 8px;
  color: #fff;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.btn-edit:hover {
  transform: translateY(-1px);
  box-shadow: 0 6px 16px rgba(102, 126, 234, 0.4);
}

.btn-edit svg {
  width: 16px;
  height: 16px;
  stroke-width: 2;
}

.status-bar {
  display: flex;
  gap: 32px;
  background: #fff;
  border-radius: 16px;
  padding: 16px 24px;
  margin-bottom: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  flex-wrap: wrap;
}

.status-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.status-label {
  font-size: 12px;
  color: #9ca3af;
}

.status-value {
  font-size: 14px;
  color: #1f2937;
  font-weight: 500;
}

.status-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
  align-self: flex-start;
}

.status-badge.success {
  background: #dcfce7;
  color: #16a34a;
}

.status-badge.warning {
  background: #fef3c7;
  color: #d97706;
}

.status-badge.info {
  background: #dbeafe;
  color: #2563eb;
}

.tag {
  display: inline-block;
  padding: 3px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
  align-self: flex-start;
}

.tag-source.src-customer {
  background: #e0f2fe;
  color: #0369a1;
}

.tag-source.src-design {
  background: #fef3c7;
  color: #b45309;
}

.tag-source.src-process {
  background: #ede9fe;
  color: #6d28d9;
}

.tag-source.src-other {
  background: #f3f4f6;
  color: #4b5563;
}

.section-card {
  background: #fff;
  border-radius: 16px;
  padding: 20px 24px;
  margin-bottom: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 14px;
  border-bottom: 1px solid #f3f4f6;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 20px;
}

.section-header .section-title {
  margin: 0;
}

.item-count-tag {
  padding: 2px 10px;
  background: #ede9fe;
  color: #6d28d9;
  border-radius: 10px;
  font-size: 12px;
  font-weight: 600;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 18px 24px;
}

.info-grid.grid-2 {
  grid-template-columns: repeat(2, 1fr);
}

.info-grid.grid-4 {
  grid-template-columns: repeat(4, 1fr);
}

.info-grid.grid-5 {
  grid-template-columns: repeat(5, 1fr);
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.info-item-wide {
  grid-column: span 3;
}

.info-grid.grid-2 .info-item-wide {
  grid-column: span 2;
}

.info-label {
  font-size: 12px;
  color: #9ca3af;
}

.info-value {
  font-size: 14px;
  color: #1f2937;
  font-weight: 500;
  word-break: break-all;
}

.info-value.mono {
  font-family: 'SF Mono', Monaco, Consolas, monospace;
  color: #4338ca;
}

.info-value.textarea {
  font-weight: 400;
  color: #374151;
  white-space: pre-wrap;
  line-height: 1.6;
}

.table-container {
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.data-table th,
.data-table td {
  padding: 10px 12px;
  text-align: left;
  border-bottom: 1px solid #f3f4f6;
  white-space: nowrap;
}

.data-table th {
  background: #f9fafb;
  font-weight: 600;
  color: #4b5563;
  font-size: 12px;
}

.data-table tbody tr:hover {
  background: #fafbff;
}

.cell-strong {
  font-weight: 600;
  color: #1f2937;
}

.cell-remark {
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
}

.status-badge.sm {
  padding: 2px 8px;
  font-size: 11px;
}

.status-badge.danger {
  background: #fee2e2;
  color: #dc2626;
}

.empty-tip {
  text-align: center;
  padding: 32px;
  color: #9ca3af;
  font-size: 13px;
}

.loading-state {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 80px;
  color: #9ca3af;
  gap: 12px;
  font-size: 14px;
  background: #fff;
  border-radius: 16px;
}

.loading-spinner {
  width: 18px;
  height: 18px;
  border: 2px solid #e5e7eb;
  border-top-color: #667eea;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  background: #fff;
  border-radius: 16px;
  color: #9ca3af;
}

.empty-state svg {
  width: 56px;
  height: 56px;
  stroke-width: 1.5;
  margin-bottom: 16px;
}

.empty-state p {
  font-size: 15px;
  margin: 0 0 20px;
}

.btn-back-empty {
  padding: 10px 28px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 8px;
  color: #fff;
  font-size: 14px;
  cursor: pointer;
}

@media (max-width: 900px) {
  .info-grid,
  .info-grid.grid-4,
  .info-grid.grid-5 {
    grid-template-columns: repeat(2, 1fr);
  }
  .info-item-wide,
  .info-grid.grid-2 .info-item-wide {
    grid-column: span 2;
  }
}
</style>
