<template>
  <div class="pc-list-container">
    <div class="page-header">
      <div class="header-text">
        <h2 class="page-title">工艺变更管理</h2>
        <p class="page-subtitle">管理工艺变更单及其物料明细，支持主从表数据联动</p>
      </div>
      <button class="btn-primary" @click="goCreate">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
          <path d="M12 5v14M5 12h14"/>
        </svg>
        新增变更单
      </button>
    </div>

    <div class="search-card">
      <div class="search-grid">
        <div class="search-item">
          <label>变更单编号</label>
          <input v-model="filters.change_no" placeholder="请输入编号" @keyup.enter="handleSearch" />
        </div>
        <div class="search-item">
          <label>流程名称</label>
          <input v-model="filters.process_name" placeholder="请输入流程名称" @keyup.enter="handleSearch" />
        </div>
        <div class="search-item">
          <label>发起人</label>
          <input v-model="filters.initiator" placeholder="请输入发起人" @keyup.enter="handleSearch" />
        </div>
        <div class="search-item">
          <label>变更来源</label>
          <select v-model="filters.change_source">
            <option value="">全部</option>
            <option value="客户变更">客户变更</option>
            <option value="设计变更">设计变更</option>
            <option value="工艺变更">工艺变更</option>
          </select>
        </div>
        <div class="search-item">
          <label>流程状态</label>
          <select v-model="filters.process_status">
            <option value="">全部</option>
            <option value="审批中">审批中</option>
            <option value="正常归档">正常归档</option>
          </select>
        </div>
        <div class="search-actions">
          <button class="btn-search" @click="handleSearch">查询</button>
          <button class="btn-reset" @click="handleReset">重置</button>
        </div>
      </div>
    </div>

    <div class="filter-tabs">
      <button
        v-for="tab in statusTabs"
        :key="tab.value"
        class="filter-tab"
        :class="{ active: activeStatus === tab.value }"
        @click="activeStatus = tab.value; handleSearch()"
      >
        {{ tab.label }}
        <span class="tab-count" v-if="tab.value !== ''">{{ getCount(tab.value) }}</span>
      </button>
    </div>

    <div class="table-card">
      <div class="table-container">
        <table class="data-table">
          <thead>
            <tr>
              <th class="col-expand"></th>
              <th>变更单编号</th>
              <th>流程名称</th>
              <th>发起人</th>
              <th>发起时间</th>
              <th>变更来源</th>
              <th>当前节点</th>
              <th>流程状态</th>
              <th>明细数</th>
              <th class="col-action">操作</th>
            </tr>
          </thead>
          <tbody>
            <template v-for="row in list" :key="row.change_id">
              <tr :class="{ expanded: expandedIds.includes(row.change_id) }">
                <td class="col-expand">
                  <button
                    class="expand-btn"
                    :class="{ rotated: expandedIds.includes(row.change_id) }"
                    @click="toggleExpand(row)"
                  >
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
                      <path d="M9 5l7 7-7 7"/>
                    </svg>
                  </button>
                </td>
                <td class="cell-no">{{ row.change_no || '-' }}</td>
                <td class="cell-name">{{ row.process_name }}</td>
                <td>{{ row.initiator }}</td>
                <td>{{ formatDateTime(row.launch_time) }}</td>
                <td>
                  <span class="tag tag-source" :class="getSourceClass(row.change_source)">
                    {{ row.change_source || '-' }}
                  </span>
                </td>
                <td>{{ row.current_node || '-' }}</td>
                <td>
                  <span class="status-badge" :class="getStatusClass(row.process_status)">
                    {{ row.process_status || '未启动' }}
                  </span>
                </td>
                <td>
                  <span class="item-count">{{ row.item_count ?? 0 }}</span>
                </td>
                <td class="col-action">
                  <button class="action-btn view" @click="goDetail(row.change_id)">详情</button>
                  <button class="action-btn edit" @click="goEdit(row.change_id)">编辑</button>
                  <button class="action-btn delete" @click="handleDelete(row)">删除</button>
                </td>
              </tr>
              <tr v-if="expandedIds.includes(row.change_id)" class="expand-row">
                <td :colspan="10">
                  <div class="detail-panel" v-if="row._items">
                    <div class="detail-empty" v-if="!row._items.length">
                      <span>该变更单暂无物料明细</span>
                    </div>
                    <table v-else class="sub-table">
                      <thead>
                        <tr>
                          <th>物料/零部件名称</th>
                          <th>原材料规格型号</th>
                          <th>半成品名称</th>
                          <th>成品名称</th>
                          <th>原材料处理方式</th>
                          <th>半成品处理方式</th>
                          <th>成品处理方式</th>
                          <th>处理情况</th>
                          <th>原材料数量</th>
                          <th>半成品数量</th>
                          <th>成品数量</th>
                          <th>备注</th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr v-for="item in row._items" :key="item.item_id">
                          <td>{{ item.item_name || '-' }}</td>
                          <td>{{ item.material_spec || '-' }}</td>
                          <td>{{ item.semi_product_name || '-' }}</td>
                          <td>{{ item.finished_product_name || '-' }}</td>
                          <td>{{ item.material_handle_method || '-' }}</td>
                          <td>{{ item.semi_handle_method || '-' }}</td>
                          <td>{{ item.finished_handle_method || '-' }}</td>
                          <td>
                            <span class="status-badge sm" :class="getItemStatusClass(item.handle_status)">
                              {{ item.handle_status || '-' }}
                            </span>
                          </td>
                          <td>{{ item.material_qty || '-' }}</td>
                          <td>{{ item.semi_qty || '-' }}</td>
                          <td>{{ item.finished_qty || '-' }}</td>
                          <td class="cell-remark">{{ item.remark || '-' }}</td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                  <div class="detail-loading" v-else>
                    <span class="loading-spinner"></span>
                    加载明细中...
                  </div>
                </td>
              </tr>
            </template>
            <tr v-if="!list.length">
              <td colspan="10" class="empty-row">
                <div class="empty-state">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <path d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"/>
                  </svg>
                  <p>暂无工艺变更数据</p>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="pagination" v-if="total > 0">
        <button class="page-btn" :disabled="page <= 1" @click="loadList(page - 1)">上一页</button>
        <span class="page-info">第 {{ page }} / {{ totalPages }} 页 · 共 {{ total }} 条</span>
        <button class="page-btn" :disabled="page >= totalPages" @click="loadList(page + 1)">下一页</button>
        <select v-model.number="pageSize" class="page-size-select" @change="loadList(1)">
          <option :value="10">10/页</option>
          <option :value="20">20/页</option>
          <option :value="50">50/页</option>
        </select>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, reactive } from 'vue'
import { useRouter } from 'vue-router'
import processChangeApi from '@/api/processChange'

const router = useRouter()

const list = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)
const expandedIds = ref([])
const activeStatus = ref('')

const filters = reactive({
  change_no: '',
  process_name: '',
  initiator: '',
  change_source: '',
  process_status: '',
})

const statusTabs = [
  { label: '全部', value: '' },
  { label: '审批中', value: '审批中' },
  { label: '正常归档', value: '正常归档' },
]

const totalPages = computed(() => Math.max(1, Math.ceil(total.value / pageSize.value)))

function getCount(value) {
  return list.value.filter(r => r.process_status === value).length
}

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
  if (status.includes('完成') || status.includes('已处理')) return 'success'
  if (status.includes('处理中') || status.includes('待')) return 'warning'
  if (status.includes('异常') || status.includes('报废')) return 'danger'
  return 'info'
}

function formatDateTime(dateStr) {
  if (!dateStr) return '-'
  const d = new Date(dateStr)
  if (isNaN(d.getTime())) return dateStr
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

async function loadList(targetPage = 1) {
  page.value = targetPage
  const params = {
    page: page.value,
    page_size: pageSize.value,
    change_no: filters.change_no || undefined,
    process_name: filters.process_name || undefined,
    initiator: filters.initiator || undefined,
    change_source: filters.change_source || undefined,
    process_status: activeStatus.value || filters.process_status || undefined,
  }
  try {
    const res = await processChangeApi.getList(params)
    if (res && res.code === 200) {
      list.value = (res.data.items || []).map(row => ({ ...row, _items: null, item_count: row.item_count || 0 }))
      total.value = res.data.total || 0
      // 重置展开状态
      expandedIds.value = []
    }
  } catch (e) {
    console.error('加载列表失败:', e)
    list.value = []
    total.value = 0
  }
}

async function toggleExpand(row) {
  const idx = expandedIds.value.indexOf(row.change_id)
  if (idx >= 0) {
    expandedIds.value.splice(idx, 1)
    return
  }
  expandedIds.value.push(row.change_id)
  if (row._items) return
  try {
    const res = await processChangeApi.getItems(row.change_id)
    if (res && res.code === 200) {
      row._items = res.data || []
      row.item_count = row._items.length
    } else {
      row._items = []
    }
  } catch (e) {
    console.error('加载明细失败:', e)
    row._items = []
  }
}

function handleSearch() {
  loadList(1)
}

function handleReset() {
  filters.change_no = ''
  filters.process_name = ''
  filters.initiator = ''
  filters.change_source = ''
  filters.process_status = ''
  activeStatus.value = ''
  loadList(1)
}

function goCreate() {
  router.push('/process-tech/logistics/edit')
}

function goEdit(id) {
  router.push(`/process-tech/logistics/edit?id=${id}`)
}

function goDetail(id) {
  router.push(`/process-tech/logistics/detail?id=${id}`)
}

async function handleDelete(row) {
  if (!confirm(`确认删除变更单「${row.change_no || row.process_name}」及其所有明细吗？`)) return
  try {
    const res = await processChangeApi.remove(row.change_id)
    if (res && res.code === 200) {
      loadList(page.value)
    } else {
      alert('删除失败: ' + (res?.msg || '未知错误'))
    }
  } catch (e) {
    console.error('删除失败:', e)
    alert('删除失败，请稍后重试')
  }
}

onMounted(() => {
  loadList(1)
})
</script>

<style scoped>
.pc-list-container {
  padding: 20px;
  min-height: calc(100vh - 100px);
  background: #f5f7fa;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
}

.header-text {
  display: flex;
  flex-direction: column;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 6px;
}

.page-subtitle {
  font-size: 13px;
  color: #6b7280;
  margin: 0;
}

.btn-primary {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 10px 22px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 8px;
  color: #fff;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.btn-primary:hover {
  transform: translateY(-1px);
  box-shadow: 0 6px 16px rgba(102, 126, 234, 0.4);
}

.btn-primary svg {
  width: 18px;
  height: 18px;
  stroke-width: 2.5;
}

.search-card {
  background: #fff;
  border-radius: 16px;
  padding: 20px 24px;
  margin-bottom: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.search-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr) auto;
  gap: 16px;
  align-items: end;
}

.search-item {
  display: flex;
  flex-direction: column;
}

.search-item label {
  font-size: 12px;
  color: #6b7280;
  margin-bottom: 6px;
  font-weight: 500;
}

.search-item input,
.search-item select {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  font-size: 13px;
  outline: none;
  transition: all 0.2s;
  box-sizing: border-box;
  background: #fff;
}

.search-item input:focus,
.search-item select:focus {
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.12);
}

.search-actions {
  display: flex;
  gap: 8px;
  align-self: end;
}

.btn-search,
.btn-reset {
  padding: 8px 20px;
  border: none;
  border-radius: 8px;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-search {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
}

.btn-search:hover {
  opacity: 0.9;
}

.btn-reset {
  background: #f3f4f6;
  color: #374151;
  border: 1px solid #d1d5db;
}

.btn-reset:hover {
  background: #e5e7eb;
}

.filter-tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
}

.filter-tab {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 18px;
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 20px;
  font-size: 13px;
  color: #6b7280;
  cursor: pointer;
  transition: all 0.2s;
}

.filter-tab:hover {
  border-color: #667eea;
  color: #667eea;
}

.filter-tab.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-color: transparent;
  color: #fff;
}

.tab-count {
  padding: 1px 8px;
  background: rgba(0, 0, 0, 0.06);
  border-radius: 10px;
  font-size: 11px;
  font-weight: 600;
}

.filter-tab.active .tab-count {
  background: rgba(255, 255, 255, 0.25);
}

.table-card {
  background: #fff;
  border-radius: 16px;
  padding: 20px 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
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
  padding: 12px 14px;
  text-align: left;
  border-bottom: 1px solid #f3f4f6;
  white-space: nowrap;
}

.data-table th {
  background: #f9fafb;
  font-weight: 600;
  color: #374151;
  position: sticky;
  top: 0;
  z-index: 10;
}

.data-table tbody tr {
  transition: background 0.2s;
}

.data-table tbody tr:hover {
  background: #fafbff;
}

.data-table tr.expanded {
  background: #f3f4ff;
}

.col-expand {
  width: 40px;
  text-align: center;
}

.col-action {
  width: 200px;
  text-align: right;
}

.expand-btn {
  width: 26px;
  height: 26px;
  border: none;
  background: transparent;
  border-radius: 6px;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: #6b7280;
  transition: all 0.2s;
}

.expand-btn:hover {
  background: #e5e7eb;
}

.expand-btn svg {
  width: 14px;
  height: 14px;
  stroke-width: 2.5;
  transition: transform 0.2s;
}

.expand-btn.rotated svg {
  transform: rotate(90deg);
}

.cell-no {
  font-family: 'SF Mono', Monaco, Consolas, monospace;
  color: #4338ca;
  font-weight: 500;
}

.cell-name {
  font-weight: 500;
  color: #1f2937;
  max-width: 240px;
  overflow: hidden;
  text-overflow: ellipsis;
}

.tag {
  display: inline-block;
  padding: 3px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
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

.status-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.status-badge.sm {
  padding: 2px 8px;
  font-size: 11px;
}

.status-badge.success {
  background: #dcfce7;
  color: #16a34a;
}

.status-badge.warning {
  background: #fef3c7;
  color: #d97706;
}

.status-badge.danger {
  background: #fee2e2;
  color: #dc2626;
}

.status-badge.info {
  background: #dbeafe;
  color: #2563eb;
}

.item-count {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 28px;
  height: 24px;
  padding: 0 8px;
  background: #ede9fe;
  color: #6d28d9;
  border-radius: 12px;
  font-weight: 600;
  font-size: 12px;
}

.action-btn {
  padding: 5px 12px;
  border: none;
  border-radius: 6px;
  font-size: 12px;
  cursor: pointer;
  margin-left: 6px;
  transition: all 0.2s;
}

.action-btn.view {
  background: #e0f2fe;
  color: #0369a1;
}

.action-btn.view:hover {
  background: #bae6fd;
}

.action-btn.edit {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
}

.action-btn.edit:hover {
  opacity: 0.9;
}

.action-btn.delete {
  background: #fee2e2;
  color: #dc2626;
}

.action-btn.delete:hover {
  background: #fecaca;
}

.expand-row td {
  padding: 0;
  background: #fafbff;
}

.detail-panel {
  padding: 16px 24px;
}

.detail-loading,
.detail-empty {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  color: #9ca3af;
  font-size: 13px;
  gap: 8px;
}

.loading-spinner {
  width: 16px;
  height: 16px;
  border: 2px solid #e5e7eb;
  border-top-color: #667eea;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.sub-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
  background: #fff;
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid #e5e7eb;
}

.sub-table th,
.sub-table td {
  padding: 10px 12px;
  text-align: left;
  border-bottom: 1px solid #f3f4f6;
  white-space: nowrap;
}

.sub-table th {
  background: #f9fafb;
  font-weight: 600;
  color: #4b5563;
  font-size: 11px;
  text-transform: uppercase;
}

.sub-table tbody tr:hover {
  background: #f9fafb;
}

.cell-remark {
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
}

.empty-row td {
  padding: 40px;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  color: #9ca3af;
}

.empty-state svg {
  width: 48px;
  height: 48px;
  stroke-width: 1.5;
}

.empty-state p {
  margin: 0;
  font-size: 14px;
}

.pagination {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 12px;
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid #f3f4f6;
}

.page-btn {
  padding: 6px 14px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  background: #fff;
  color: #374151;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
}

.page-btn:hover:not(:disabled) {
  border-color: #667eea;
  color: #667eea;
}

.page-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.page-info {
  font-size: 13px;
  color: #6b7280;
}

.page-size-select {
  padding: 6px 10px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 13px;
  background: #fff;
  cursor: pointer;
  outline: none;
}

@media (max-width: 1100px) {
  .search-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  .search-actions {
    grid-column: span 2;
    justify-content: flex-end;
  }
}
</style>
