<template>
  <div class="pc-edit-container">
    <div class="page-header">
      <button class="back-btn" @click="goBack">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
          <path d="M15 19l-7-7 7-7"/>
        </svg>
        返回
      </button>
      <h2 class="page-title">{{ isEdit ? '编辑工艺变更单' : '新增工艺变更单' }}</h2>
      <div class="header-spacer"></div>
    </div>

    <div class="form-sections" v-if="loaded">
      <!-- 基本信息 -->
      <div class="section-card">
        <div class="section-header">
          <h3 class="section-title">基本信息</h3>
          <span class="section-hint">流程属性 · 发起信息</span>
        </div>
        <div class="form-grid">
          <div class="form-item">
            <label>变更单编号</label>
            <input v-model="form.change_no" placeholder="留空则系统自动生成" />
          </div>
          <div class="form-item">
            <label class="required">流程名称</label>
            <input v-model="form.process_name" placeholder="如：车体焊接工艺变更" />
          </div>
          <div class="form-item">
            <label class="required">发起人</label>
            <input v-model="form.initiator" placeholder="请输入发起人姓名" />
          </div>
          <div class="form-item">
            <label class="required">发起时间</label>
            <input v-model="form.launch_time" type="datetime-local" />
          </div>
          <div class="form-item">
            <label>变更来源</label>
            <select v-model="form.change_source">
              <option value="">请选择</option>
              <option value="客户变更">客户变更</option>
              <option value="设计变更">设计变更</option>
              <option value="工艺变更">工艺变更</option>
            </select>
          </div>
          <div class="form-item">
            <label>编制人员</label>
            <input v-model="form.compiler" placeholder="请输入编制人员" />
          </div>
          <div class="form-item">
            <label>当前流程节点</label>
            <input v-model="form.current_node" placeholder="如：工艺审核中" />
          </div>
          <div class="form-item">
            <label>流程状态</label>
            <select v-model="form.process_status">
              <option value="">请选择</option>
              <option value="审批中">审批中</option>
              <option value="正常归档">正常归档</option>
            </select>
          </div>
          <div class="form-item">
            <label>流程结束时间</label>
            <input v-model="form.finish_time" type="datetime-local" />
          </div>
          <div class="form-item form-item-wide">
            <label>发放部门</label>
            <input v-model="form.distribute_dept" placeholder="多个部门用逗号分隔" />
          </div>
        </div>
      </div>

      <!-- 表1：变更内容 -->
      <div class="section-card">
        <div class="section-header">
          <h3 class="section-title">表1 - 工艺变更内容</h3>
          <span class="section-hint">产品图号 · 变更原因与内容</span>
        </div>
        <div class="form-grid">
          <div class="form-item form-item-wide">
            <label>工艺变更产品名称图号</label>
            <input v-model="form.product_name_drawing" placeholder="请输入产品名称及图号" />
          </div>
          <div class="form-item form-item-wide">
            <label>变更原因</label>
            <textarea v-model="form.change_reason_main" rows="3" placeholder="请输入变更原因"></textarea>
          </div>
          <div class="form-item form-item-wide">
            <label>变更内容</label>
            <textarea v-model="form.change_content_main" rows="3" placeholder="请输入变更内容"></textarea>
          </div>
        </div>
      </div>

      <!-- 表2：更改原因 -->
      <div class="section-card">
        <div class="section-header">
          <h3 class="section-title">表2 - 更改原因</h3>
          <span class="section-hint">产品名称图号 · 详细更改原因</span>
        </div>
        <div class="form-grid">
          <div class="form-item form-item-wide">
            <label>产品名称及图号</label>
            <input v-model="form.product_name_drawing2" placeholder="请输入产品名称及图号" />
          </div>
          <div class="form-item form-item-wide">
            <label>更改原因</label>
            <textarea v-model="form.change_reason_detail" rows="3" placeholder="请输入更改原因"></textarea>
          </div>
        </div>
      </div>

      <!-- 处理决定 -->
      <div class="section-card">
        <div class="section-header">
          <h3 class="section-title">制品材料处理决定</h3>
          <span class="section-hint">按物料位置分别记录处理方案</span>
        </div>
        <div class="form-grid">
          <div class="form-item form-item-wide">
            <label>内部处理决定</label>
            <textarea v-model="form.handle_internal" rows="2" placeholder="内部库存/在制/完工制品处理"></textarea>
          </div>
          <div class="form-item form-item-wide">
            <label>供应商端处理决定</label>
            <textarea v-model="form.handle_supplier" rows="2" placeholder="供应商在制/已交货制品处理"></textarea>
          </div>
          <div class="form-item form-item-wide">
            <label>客户处处理决定</label>
            <textarea v-model="form.handle_customer" rows="2" placeholder="客户已收/在途/在装制品处理"></textarea>
          </div>
          <div class="form-item form-item-wide">
            <label>运输途中处理决定</label>
            <textarea v-model="form.handle_transit" rows="2" placeholder="运输途中制品处理"></textarea>
          </div>
        </div>
      </div>

      <!-- 处理人员 -->
      <div class="section-card">
        <div class="section-header">
          <h3 class="section-title">处理人员</h3>
          <span class="section-hint">各角色负责人</span>
        </div>
        <div class="form-grid grid-4">
          <div class="form-item">
            <label>工艺处理人员</label>
            <input v-model="form.process_engineering_user" />
          </div>
          <div class="form-item">
            <label>资料处理人员</label>
            <input v-model="form.process_document_user" />
          </div>
          <div class="form-item">
            <label>原材料处理人员</label>
            <input v-model="form.process_material_user" />
          </div>
          <div class="form-item">
            <label>半成品处理人员</label>
            <input v-model="form.process_semi_user" />
          </div>
          <div class="form-item">
            <label>成品处理人员</label>
            <input v-model="form.process_finished_user" />
          </div>
          <div class="form-item">
            <label>质量处理人员</label>
            <input v-model="form.process_quality_user" />
          </div>
          <div class="form-item">
            <label>生产物流处理人员</label>
            <input v-model="form.process_logistics_user" />
          </div>
          <div class="form-item">
            <label>售后处理人员</label>
            <input v-model="form.process_aftersale_user" />
          </div>
        </div>
      </div>

      <!-- 数量车号 -->
      <div class="section-card">
        <div class="section-header">
          <h3 class="section-title">数量（车号）</h3>
          <span class="section-hint">各状态下的数量与车号清单</span>
        </div>
        <div class="form-grid grid-5">
          <div class="form-item">
            <label>计划数量（车号）</label>
            <input v-model="form.plan_qty_car" />
          </div>
          <div class="form-item">
            <label>委外计划数量（车号）</label>
            <input v-model="form.outsource_plan_qty_car" />
          </div>
          <div class="form-item">
            <label>物料数量（车号）</label>
            <input v-model="form.material_qty_car" />
          </div>
          <div class="form-item">
            <label>库存数量（车号）</label>
            <input v-model="form.stock_qty_car" />
          </div>
          <div class="form-item">
            <label>客户未装车数量（车号）</label>
            <input v-model="form.customer_uninstalled_qty_car" />
          </div>
        </div>
      </div>

      <!-- 物料明细 -->
      <div class="section-card">
        <div class="section-header">
          <div class="title-group">
            <h3 class="section-title">物料明细</h3>
            <span class="item-count-tag">{{ items.length }} 条</span>
          </div>
          <button class="btn-add-item" @click="openItemModal()">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
              <path d="M12 5v14M5 12h14"/>
            </svg>
            添加明细
          </button>
        </div>
        <div class="item-table-container">
          <table class="item-table">
            <thead>
              <tr>
                <th>序号</th>
                <th>物料/零部件名称</th>
                <th>原材料规格型号</th>
                <th>半成品名称</th>
                <th>成品名称</th>
                <th>修改文件名称</th>
                <th>原材料处理</th>
                <th>半成品处理</th>
                <th>成品处理</th>
                <th>处理情况</th>
                <th>原材料数量</th>
                <th>半成品数量</th>
                <th>成品数量</th>
                <th class="col-action">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(it, idx) in items" :key="idx">
                <td>{{ idx + 1 }}</td>
                <td>{{ it.item_name || '-' }}</td>
                <td>{{ it.material_spec || '-' }}</td>
                <td>{{ it.semi_product_name || '-' }}</td>
                <td>{{ it.finished_product_name || '-' }}</td>
                <td>{{ it.modify_file_name || '-' }}</td>
                <td>{{ it.material_handle_method || '-' }}</td>
                <td>{{ it.semi_handle_method || '-' }}</td>
                <td>{{ it.finished_handle_method || '-' }}</td>
                <td>
                  <span class="status-badge sm" :class="getItemStatusClass(it.handle_status)">
                    {{ it.handle_status || '-' }}
                  </span>
                </td>
                <td>{{ it.material_qty || '-' }}</td>
                <td>{{ it.semi_qty || '-' }}</td>
                <td>{{ it.finished_qty || '-' }}</td>
                <td class="col-action">
                  <button class="action-btn edit" @click="openItemModal(idx)">编辑</button>
                  <button class="action-btn delete" @click="removeItem(idx)">删除</button>
                </td>
              </tr>
              <tr v-if="!items.length">
                <td colspan="14" class="empty-row">
                  <div class="empty-tip">暂无物料明细，点击右上角「添加明细」开始录入</div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- 底部操作 -->
      <div class="form-actions">
        <button class="btn-cancel" @click="goBack">取消</button>
        <button class="btn-save" @click="handleSave" :disabled="saving">
          {{ saving ? '保存中...' : (isEdit ? '保存修改' : '创建变更单') }}
        </button>
      </div>
    </div>

    <div class="loading-state" v-else>
      <span class="loading-spinner"></span>
      加载中...
    </div>

    <!-- 明细编辑弹窗 -->
    <div class="modal-overlay" v-if="showItemModal" @click="closeItemModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3 class="modal-title">{{ editingIndex === null ? '新增物料明细' : '编辑物料明细' }}</h3>
          <button class="modal-close" @click="closeItemModal">×</button>
        </div>
        <div class="modal-body">
          <div class="form-grid">
            <div class="form-item">
              <label>物料/零部件名称</label>
              <input v-model="itemForm.item_name" />
            </div>
            <div class="form-item">
              <label>原材料规格型号</label>
              <input v-model="itemForm.material_spec" />
            </div>
            <div class="form-item">
              <label>半成品名称</label>
              <input v-model="itemForm.semi_product_name" />
            </div>
            <div class="form-item">
              <label>成品名称</label>
              <input v-model="itemForm.finished_product_name" />
            </div>
            <div class="form-item">
              <label>修改文件名称</label>
              <input v-model="itemForm.modify_file_name" />
            </div>
            <div class="form-item">
              <label>外借图纸更换情况</label>
              <input v-model="itemForm.drawing_replace_status" />
            </div>
            <div class="form-item">
              <label>原材料处理方式</label>
              <input v-model="itemForm.material_handle_method" />
            </div>
            <div class="form-item">
              <label>半成品处理方式</label>
              <input v-model="itemForm.semi_handle_method" />
            </div>
            <div class="form-item">
              <label>成品处理方式</label>
              <input v-model="itemForm.finished_handle_method" />
            </div>
            <div class="form-item">
              <label>产品报废单处理情况</label>
              <input v-model="itemForm.scrap_order_status" />
            </div>
            <div class="form-item">
              <label>整体处理情况</label>
              <select v-model="itemForm.handle_status">
                <option value="">请选择</option>
                <option value="待处理">待处理</option>
                <option value="处理中">处理中</option>
                <option value="已处理">已处理</option>
                <option value="无需处理">无需处理</option>
                <option value="异常">异常</option>
              </select>
            </div>
            <div class="form-item">
              <label>信息反馈单处理情况</label>
              <input v-model="itemForm.feedback_status" />
            </div>
            <div class="form-item">
              <label>原材料数量</label>
              <input v-model="itemForm.material_qty" />
            </div>
            <div class="form-item">
              <label>半成品数量</label>
              <input v-model="itemForm.semi_qty" />
            </div>
            <div class="form-item">
              <label>成品数量</label>
              <input v-model="itemForm.finished_qty" />
            </div>
            <div class="form-item form-item-wide">
              <label>备注</label>
              <textarea v-model="itemForm.remark" rows="2"></textarea>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn-cancel" @click="closeItemModal">取消</button>
          <button class="btn-save" @click="saveItem">确定</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import processChangeApi from '@/api/processChange'

const router = useRouter()
const route = useRoute()

const editId = computed(() => route.query.id ? parseInt(route.query.id) : null)
const isEdit = computed(() => !!editId.value)
const loaded = ref(false)
const saving = ref(false)

const form = reactive({
  change_no: '',
  process_name: '',
  initiator: '',
  launch_time: '',
  change_source: '',
  compiler: '',
  current_node: '',
  process_status: '',
  finish_time: '',
  product_name_drawing: '',
  change_reason_main: '',
  change_content_main: '',
  distribute_dept: '',
  product_name_drawing2: '',
  change_reason_detail: '',
  handle_internal: '',
  handle_supplier: '',
  handle_customer: '',
  handle_transit: '',
  process_engineering_user: '',
  process_document_user: '',
  process_material_user: '',
  process_semi_user: '',
  process_finished_user: '',
  process_quality_user: '',
  process_logistics_user: '',
  process_aftersale_user: '',
  plan_qty_car: '',
  outsource_plan_qty_car: '',
  material_qty_car: '',
  stock_qty_car: '',
  customer_uninstalled_qty_car: '',
})

const items = ref([])

const showItemModal = ref(false)
const editingIndex = ref(null)
const itemForm = reactive(createEmptyItem())

function createEmptyItem() {
  return {
    item_name: '',
    material_spec: '',
    semi_product_name: '',
    finished_product_name: '',
    modify_file_name: '',
    drawing_replace_status: '',
    material_handle_method: '',
    semi_handle_method: '',
    finished_handle_method: '',
    scrap_order_status: '',
    handle_status: '',
    feedback_status: '',
    material_qty: '',
    semi_qty: '',
    finished_qty: '',
    remark: '',
  }
}

function getItemStatusClass(status) {
  if (!status) return 'info'
  if (status.includes('已处理') || status.includes('无需')) return 'success'
  if (status.includes('处理中') || status.includes('待')) return 'warning'
  if (status.includes('异常')) return 'danger'
  return 'info'
}

function toLocalDatetime(iso) {
  if (!iso) return ''
  // 后端返回 'YYYY-MM-DD HH:MM:SS' 或 ISO，转成 input[type=datetime-local] 接受的 'YYYY-MM-DDTHH:MM'
  const d = new Date(iso.replace(' ', 'T'))
  if (isNaN(d.getTime())) return ''
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`
}

function fromLocalDatetime(local) {
  if (!local) return null
  // 转成 ISO 字符串传给后端
  const d = new Date(local)
  if (isNaN(d.getTime())) return null
  return d.toISOString()
}

async function loadDetail(id) {
  try {
    const res = await processChangeApi.getDetail(id)
    if (res && res.code === 200 && res.data) {
      const m = res.data.main || {}
      Object.keys(form).forEach(k => {
        if (k === 'launch_time' || k === 'finish_time') {
          form[k] = toLocalDatetime(m[k])
        } else {
          form[k] = m[k] ?? ''
        }
      })
      items.value = (res.data.items || []).map(it => ({ ...it }))
    }
  } catch (e) {
    console.error('加载详情失败:', e)
    alert('加载详情失败')
  }
}

function openItemModal(idx = null) {
  editingIndex.value = idx === null ? null : idx
  const source = idx === null ? createEmptyItem() : { ...items.value[idx] }
  Object.keys(createEmptyItem()).forEach(k => {
    itemForm[k] = source[k] ?? ''
  })
  showItemModal.value = true
}

function closeItemModal() {
  showItemModal.value = false
  editingIndex.value = null
}

function saveItem() {
  const data = { ...itemForm }
  if (editingIndex.value === null) {
    items.value.push(data)
  } else {
    items.value[editingIndex.value] = data
  }
  closeItemModal()
}

function removeItem(idx) {
  if (!confirm('确认删除该明细行？')) return
  items.value.splice(idx, 1)
}

function buildPayload() {
  const main = { ...form }
  main.launch_time = fromLocalDatetime(main.launch_time)
  main.finish_time = fromLocalDatetime(main.finish_time)
  // 创建时不传 change_id
  const itemsData = items.value.map(it => ({ ...it }))
  return { main, items: itemsData }
}

async function handleSave() {
  // 基础校验
  if (!form.process_name || !form.initiator || !form.launch_time) {
    alert('请填写必填项：流程名称、发起人、发起时间')
    return
  }
  saving.value = true
  try {
    const payload = buildPayload()
    let res
    if (isEdit.value) {
      res = await processChangeApi.update(editId.value, payload)
    } else {
      res = await processChangeApi.create(payload)
    }
    if (res && res.code === 200) {
      alert(isEdit.value ? '保存成功' : '创建成功')
      router.push('/process-tech/logistics/index')
    } else {
      alert('保存失败: ' + (res?.msg || '未知错误'))
    }
  } catch (e) {
    console.error('保存失败:', e)
    alert('保存失败，请稍后重试')
  } finally {
    saving.value = false
  }
}

function goBack() {
  router.push('/process-tech/logistics/index')
}

onMounted(async () => {
  if (isEdit.value) {
    await loadDetail(editId.value)
  } else {
    // 默认发起时间为当前
    const now = new Date()
    const pad = (n) => String(n).padStart(2, '0')
    form.launch_time = `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}T${pad(now.getHours())}:${pad(now.getMinutes())}`
  }
  loaded.value = true
})
</script>

<style scoped>
.pc-edit-container {
  padding: 20px;
  min-height: calc(100vh - 100px);
  background: #f5f7fa;
}

.page-header {
  display: flex;
  align-items: center;
  margin-bottom: 24px;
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
  margin-right: 20px;
  transition: all 0.2s;
}

.back-btn:hover {
  background: #f3f4f6;
  border-color: #667eea;
  color: #667eea;
}

.back-btn svg {
  width: 18px;
  height: 18px;
  stroke-width: 2;
  margin-right: 6px;
}

.page-title {
  font-size: 22px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
  flex: 1;
}

.header-spacer {
  flex: 1;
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

.title-group {
  display: flex;
  align-items: center;
  gap: 12px;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.section-hint {
  font-size: 12px;
  color: #9ca3af;
}

.item-count-tag {
  padding: 2px 10px;
  background: #ede9fe;
  color: #6d28d9;
  border-radius: 10px;
  font-size: 12px;
  font-weight: 600;
}

.btn-add-item {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 6px 14px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 6px;
  color: #fff;
  font-size: 12px;
  cursor: pointer;
  transition: opacity 0.2s;
}

.btn-add-item:hover {
  opacity: 0.9;
}

.btn-add-item svg {
  width: 14px;
  height: 14px;
  stroke-width: 2.5;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.form-grid.grid-4 {
  grid-template-columns: repeat(4, 1fr);
}

.form-grid.grid-5 {
  grid-template-columns: repeat(5, 1fr);
}

.form-item {
  display: flex;
  flex-direction: column;
}

.form-item-wide {
  grid-column: span 3;
}

.form-item label {
  font-size: 12px;
  color: #6b7280;
  margin-bottom: 6px;
  font-weight: 500;
}

.form-item label.required::after {
  content: ' *';
  color: #ef4444;
}

.form-item input,
.form-item select,
.form-item textarea {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  font-size: 13px;
  outline: none;
  transition: all 0.2s;
  box-sizing: border-box;
  background: #fff;
  font-family: inherit;
  resize: vertical;
}

.form-item input:focus,
.form-item select:focus,
.form-item textarea:focus {
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.12);
}

.item-table-container {
  overflow-x: auto;
}

.item-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  overflow: hidden;
}

.item-table th,
.item-table td {
  padding: 10px 12px;
  text-align: left;
  border-bottom: 1px solid #f3f4f6;
  white-space: nowrap;
}

.item-table th {
  background: #f9fafb;
  font-weight: 600;
  color: #4b5563;
}

.item-table tbody tr:hover {
  background: #fafbff;
}

.col-action {
  text-align: right;
  width: 130px;
}

.action-btn {
  padding: 4px 10px;
  border: none;
  border-radius: 5px;
  font-size: 11px;
  cursor: pointer;
  margin-left: 4px;
  transition: all 0.2s;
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

.status-badge {
  display: inline-block;
  padding: 3px 10px;
  border-radius: 10px;
  font-size: 11px;
  font-weight: 500;
}

.status-badge.sm {
  padding: 2px 8px;
  font-size: 10px;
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

.empty-row {
  text-align: center;
  padding: 32px;
}

.empty-tip {
  color: #9ca3af;
  font-size: 13px;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 20px 0;
}

.btn-cancel {
  padding: 10px 28px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  background: #fff;
  color: #374151;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-cancel:hover {
  background: #f3f4f6;
}

.btn-save {
  padding: 10px 28px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 8px;
  color: #fff;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.btn-save:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 6px 16px rgba(102, 126, 234, 0.4);
}

.btn-save:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.loading-state {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 80px;
  color: #9ca3af;
  gap: 12px;
  font-size: 14px;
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

/* 弹窗 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(17, 24, 39, 0.55);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: #fff;
  border-radius: 16px;
  width: 92%;
  max-width: 920px;
  max-height: 88vh;
  display: flex;
  flex-direction: column;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 18px 24px;
  border-bottom: 1px solid #f3f4f6;
}

.modal-title {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.modal-close {
  width: 30px;
  height: 30px;
  border: none;
  border-radius: 8px;
  background: #f3f4f6;
  color: #6b7280;
  font-size: 20px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.modal-close:hover {
  background: #e5e7eb;
  color: #1f2937;
}

.modal-body {
  padding: 24px;
  overflow-y: auto;
  flex: 1;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 16px 24px;
  border-top: 1px solid #f3f4f6;
}

@media (max-width: 900px) {
  .form-grid,
  .form-grid.grid-4,
  .form-grid.grid-5 {
    grid-template-columns: repeat(2, 1fr);
  }
  .form-item-wide {
    grid-column: span 2;
  }
}
</style>
