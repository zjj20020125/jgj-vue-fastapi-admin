<script setup>import { ref, onMounted } from 'vue';
import * as echarts from 'echarts';
import { UploadFilled, Document } from '@element-plus/icons-vue';
import equipmentApi from '@/api/equipment';
import fixedAssetApi from '@/api/fixed_asset';
const activeTab = ref('overview');
const loading = ref(false);
const biUrl = ref('http://172.16.10.45:9080/#/de-link/Wj1bfC85');
const isFullscreen = ref(false);
const biContainerRef = ref(null);

function handleTabChange(tab) {
  if (tab === 'overview') loadOverview();
  if (tab === 'equipment') loadAssetList();
  if (tab === 'repair') loadRepairList();
  if (tab === 'apply') loadApplyList();
}

function toggleFullscreen() {
  if (!document.fullscreenElement) {
    const el = biContainerRef.value
    if (el?.requestFullscreen) {
      el.requestFullscreen().then(() => {
        isFullscreen.value = true
      }).catch(err => {
        console.error('全屏请求失败:', err)
      })
    }
  } else {
    document.exitFullscreen().then(() => {
      isFullscreen.value = false
    }).catch(err => {
      console.error('退出全屏失败:', err)
    })
  }
}

document.addEventListener('fullscreenchange', () => {
  isFullscreen.value = !!document.fullscreenElement;
});
const overviewStats = ref({
 total_equipment: 0,
 normal_count: 0,
 repair_count: 0,
 scrapped_count: 0,
 total_value: 0,
 pending_repair: 0,
 pending_apply: 0
});
const statusStats = ref([]);
const deptStats = ref([]);
const assetList = ref([]);
const assetTotal = ref(0);
const assetPage = ref(1);
const pageSize = ref(10);
const assetSearch = ref('');
const assetStatus = ref('');
const deptName = ref('');
const isOverAge = ref('');
const repairList = ref([]);
const repairTotal = ref(0);
const repairPage = ref(1);
const repairStatus = ref('');
const applyList = ref([]);
const applyTotal = ref(0);
const applyPage = ref(1);
const applyType = ref('');
const applyStatus = ref('');
const showAssetForm = ref(false);
const showRepairForm = ref(false);
const showApplyForm = ref(false);
const showDetailDialog = ref(false);
const showImportDialog = ref(false);
const editMode = ref(false);
const editingAssetId = ref(null);
const importFile = ref(null);
const importResult = ref(null);
const assetForm = ref({
 asset_code: '',
 asset_name: '',
 asset_model: '',
 asset_qty: 1,
 dept_name: '',
 user_name: '',
 location: '',
 entry_date: '',
 original_value: '',
 accum_depreciation: '',
 net_value: '',
 is_over_age: false,
 asset_status: '在用'
});
const repairForm = ref({
 equipment_id: '',
 applicant: '',
 applicant_job_number: '',
 apply_date: '',
 problem_description: '',
 repair_company: '',
 repair_cost: '',
 repair_date: '',
 completion_date: '',
 repair_result: '',
 remark: ''
});
const applyForm = ref({
 apply_type: 'new',
 equipment_name: '',
 model: '',
 brand: '',
 quantity: 1,
 applicant: '',
 applicant_job_number: '',
 dept_id: '',
 dept_name: '',
 apply_date: '',
 reason: ''
});
const selectedAsset = ref(null);
let statusChart = null;
let deptChart = null;
const statusMap = {
 '在用': { label: '在用', class: 'status-normal' },
 '闲置': { label: '闲置', class: 'status-idle' },
 '待报废': { label: '待报废', class: 'status-scrapped' }
};
const repairStatusMap = {
 'pending': { label: '待处理', class: 'status-pending' },
 'processing': { label: '维修中', class: 'status-processing' },
 'completed': { label: '已完成', class: 'status-completed' },
 'cancelled': { label: '已取消', class: 'status-cancelled' }
};
const applyStatusMap = {
 'pending': { label: '待审批', class: 'status-pending' },
 'approved': { label: '已批准', class: 'status-approved' },
 'rejected': { label: '已拒绝', class: 'status-rejected' },
 'purchased': { label: '已采购', class: 'status-purchased' },
 'issued': { label: '已发放', class: 'status-completed' },
 'cancelled': { label: '已取消', class: 'status-cancelled' }
};
const applyTypeMap = {
 'new': '新设备申请',
 'replacement': '设备更换',
 'transfer': '设备调拨'
};
async function loadOverview() {
 try {
 loading.value = true;
 await Promise.all([loadOverviewStats(), loadStatusStats(), loadDeptStats()]);
 await new Promise(resolve => setTimeout(resolve, 100));
 initCharts();
 }
 catch (error) {
 console.error('加载总览数据失败:', error);
 }
 finally {
 loading.value = false;
 }
}
async function loadOverviewStats() {
 const res = await fixedAssetApi.getOverview();
 overviewStats.value = res.data;
}
async function loadStatusStats() {
 const res = await fixedAssetApi.getStatusStats();
 statusStats.value = res.data;
}
async function loadDeptStats() {
 const res = await fixedAssetApi.getDeptStats();
 deptStats.value = res.data;
}
function initCharts() {
 if (statusChart)
 statusChart.dispose();
 if (deptChart)
 deptChart.dispose();
 const statusChartDom = document.getElementById('statusChart');
 const deptChartDom = document.getElementById('deptChart');
 if (statusChartDom) {
 statusChart = echarts.init(statusChartDom);
 const colors = ['#67c23a', '#e6a23c', '#f56c6c'];
 statusChart.setOption({
 tooltip: { trigger: 'item' },
 legend: { orient: 'horizontal', bottom: '0%' },
 series: [{
 name: '资产状态',
 type: 'pie',
 radius: ['40%', '70%'],
 avoidLabelOverlap: false,
 itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
 label: { show: true, formatter: '{b}\n{c}台 ({d}%)' },
 labelLine: { show: true },
 data: statusStats.value.map((item, index) => ({
 value: item.count,
 name: item.status_name,
 itemStyle: { color: colors[index] }
 }))
 }]
 });
 }
 if (deptChartDom) {
 deptChart = echarts.init(deptChartDom);
 deptChart.setOption({
 tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
 grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
 xAxis: { type: 'value', name: '资产数量' },
 yAxis: {
 type: 'category',
 data: deptStats.value.map(item => item.dept_name),
 axisLabel: { interval: 0, rotate: 30 }
 },
 series: [{
 name: '资产数量',
 type: 'bar',
 data: deptStats.value.map(item => item.count),
 itemStyle: { borderRadius: [0, 4, 4, 0] }
 }]
 });
 }
}
async function loadAssetList() {
 try {
 const params = {
 page: assetPage.value,
 page_size: pageSize.value
 };
 if (assetSearch.value) {
 params.asset_name = assetSearch.value;
 }
 if (assetStatus.value) {
 params.asset_status = assetStatus.value;
 }
 if (deptName.value) {
 params.dept_name = deptName.value;
 }
 if (isOverAge.value !== '') {
 params.is_over_age = isOverAge.value === 'true';
 }
 const res = await fixedAssetApi.getAssetList(params);
 assetList.value = res.data.data;
 assetTotal.value = res.data.total;
 }
 catch (error) {
 console.error('加载资产列表失败:', error);
 }
}
async function loadRepairList() {
 try {
 const params = {
 page: repairPage.value,
 page_size: pageSize.value
 };
 if (repairStatus.value) {
 params.status = repairStatus.value;
 }
 const res = await equipmentApi.getRepairList(params);
 repairList.value = res.data.data;
 repairTotal.value = res.data.total;
 }
 catch (error) {
 console.error('加载维修列表失败:', error);
 }
}
async function loadApplyList() {
 try {
 const params = {
 page: applyPage.value,
 page_size: pageSize.value
 };
 if (applyType.value) {
 params.apply_type = applyType.value;
 }
 if (applyStatus.value) {
 params.status = applyStatus.value;
 }
 const res = await equipmentApi.getApplyList(params);
 applyList.value = res.data.data;
 applyTotal.value = res.data.total;
 }
 catch (error) {
 console.error('加载申请列表失败:', error);
 }
}
function openAssetForm() {
  assetForm.value = {
    asset_code: '',
    asset_name: '',
    asset_model: '',
    asset_qty: 1,
    dept_name: '',
    user_name: '',
    location: '',
    entry_date: '',
    original_value: '',
    accum_depreciation: '',
    net_value: '',
    is_over_age: false,
    asset_status: '在用'
  };
  editMode.value = false;
  editingAssetId.value = null;
  showAssetForm.value = true;
}
function editAsset(asset) {
  assetForm.value = {
    asset_code: asset.asset_code,
    asset_name: asset.asset_name,
    asset_model: asset.asset_model || '',
    asset_qty: asset.asset_qty || 1,
    dept_name: asset.dept_name,
    user_name: asset.user_name || '',
    location: asset.location,
    entry_date: asset.entry_date,
    original_value: asset.original_value || '',
    accum_depreciation: asset.accum_depreciation || '',
    net_value: asset.net_value || '',
    is_over_age: asset.is_over_age || false,
    asset_status: asset.asset_status || '在用'
  };
  editMode.value = true;
  editingAssetId.value = asset.id;
  showAssetForm.value = true;
}
function openRepairForm(asset = null) {
 repairForm.value = {
 equipment_id: asset ? asset.id : '',
 applicant: '',
 applicant_job_number: '',
 apply_date: new Date().toISOString().split('T')[0],
 problem_description: '',
 repair_company: '',
 repair_cost: '',
 repair_date: '',
 completion_date: '',
 repair_result: '',
 remark: ''
 };
 showRepairForm.value = true;
}
function openApplyForm() {
 applyForm.value = {
 apply_type: 'new',
 equipment_name: '',
 model: '',
 brand: '',
 quantity: 1,
 applicant: '',
 applicant_job_number: '',
 dept_id: '',
 dept_name: '',
 apply_date: new Date().toISOString().split('T')[0],
 reason: ''
 };
 showApplyForm.value = true;
}
function openImportDialog() {
 importFile.value = null;
 importResult.value = null;
 showImportDialog.value = true;
}
async function submitAssetForm() {
  try {
    if (editMode.value) {
      await fixedAssetApi.updateAsset(editingAssetId.value, assetForm.value);
      window.$message?.success('资产修改成功');
    } else {
      await fixedAssetApi.createAsset(assetForm.value);
      window.$message?.success('资产新增成功');
    }
    showAssetForm.value = false;
    await loadAssetList();
  }
  catch (error) {
    console.error('操作失败:', error);
    window.$message?.error(editMode.value ? '修改资产失败' : '新增资产失败');
  }
}
async function submitRepairForm() {
 try {
 await equipmentApi.createRepair(repairForm.value);
 showRepairForm.value = false;
 await loadRepairList();
 await loadOverview();
 }
 catch (error) {
 console.error('提交维修申请失败:', error);
 }
}
async function submitApplyForm() {
 try {
 await equipmentApi.createApply(applyForm.value);
 showApplyForm.value = false;
 await loadApplyList();
 await loadOverview();
 }
 catch (error) {
 console.error('提交设备申请失败:', error);
 }
}
async function handleImport() {
 if (!importFile.value) {
 window.$message?.warning('请选择要导入的文件');
 return;
 }
 try {
 loading.value = true;
 const res = await fixedAssetApi.importAssets(importFile.value);
 importResult.value = res.data;
 window.$message?.success(`导入成功！成功${res.data.success_count}条，失败${res.data.fail_count}条`);
 await loadAssetList();
 await loadOverview();
 }
 catch (error) {
 console.error('导入失败:', error);
 window.$message?.error('导入失败，请检查文件格式');
 }
 finally {
 loading.value = false;
 }
}
function viewAssetDetail(asset) {
 selectedAsset.value = asset;
 showDetailDialog.value = true;
}
async function approveApply(apply) {
 try {
 await equipmentApi.updateApply(apply.id, { status: 'approved', approver: '管理员', approve_date: new Date().toISOString().split('T')[0] });
 await loadApplyList();
 await loadOverview();
 }
 catch (error) {
 console.error('审批失败:', error);
 }
}
async function rejectApply(apply) {
 try {
 await equipmentApi.updateApply(apply.id, { status: 'rejected', approver: '管理员', approve_date: new Date().toISOString().split('T')[0] });
 await loadApplyList();
 await loadOverview();
 }
 catch (error) {
 console.error('拒绝失败:', error);
 }
}
async function completeRepair(repair) {
 try {
 await equipmentApi.updateRepair(repair.id, {
 status: 'completed',
 completion_date: new Date().toISOString().split('T')[0],
 repair_result: '维修完成'
 });
 await loadRepairList();
 await loadOverview();
 }
 catch (error) {
 console.error('完成维修失败:', error);
 }
}
function getStatusType(status) {
 const typeMap = { '在用': 'success', '闲置': 'warning', '待报废': 'danger' };
 return typeMap[status] || 'info';
}
function getRepairStatusType(status) {
 const typeMap = { 'pending': 'warning', 'processing': 'primary', 'completed': 'success', 'cancelled': 'info' };
 return typeMap[status] || 'info';
}
function getApplyStatusType(status) {
 const typeMap = { 'pending': 'warning', 'approved': 'success', 'rejected': 'danger', 'purchased': 'primary', 'issued': 'success', 'cancelled': 'info' };
 return typeMap[status] || 'info';
}
onMounted(() => {
 loadOverview();
 loadAssetList();
 loadRepairList();
 loadApplyList();
 window.addEventListener('resize', initCharts);
});
</script>

<template>
  <div class="equipment-container">
    <div class="page-header">
      <h1 class="page-title">固定资产管理</h1>
      <p class="page-subtitle">管理公司固定资产的资产信息、维修和申请流程</p>
    </div>

    <el-tabs v-model="activeTab" @tab-change="handleTabChange">
      <el-tab-pane label="总览" name="overview">
        <div class="bi-iframe-wrapper">
          <div class="bi-iframe-header">
            <span class="bi-title">BI报表总览</span>
            <el-button 
              link 
              @click="toggleFullscreen"
              class="fullscreen-btn"
              :title="isFullscreen ? '退出全屏' : '全屏显示'"
            >
              <svg v-if="!isFullscreen" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M8 3H5a2 2 0 0 0-2 2v3m18 0V5a2 2 0 0 0-2-2h-3m0 18h3a2 2 0 0 0 2-2v-3M3 16v3a2 2 0 0 0 2 2h3"/>
              </svg>
              <svg v-else width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M8 3v3a2 2 0 0 1-2 2H3m18 0h-3a2 2 0 0 1-2-2V3m0 18v-3a2 2 0 0 1 2-2h3M3 16h3a2 2 0 0 1 2 2v3"/>
              </svg>
            </el-button>
          </div>
          <div ref="biContainerRef" class="bi-iframe-container" :class="{ 'fullscreen': isFullscreen }">
            <iframe 
              :src="biUrl" 
              class="bi-iframe"
              frameborder="0"
              allowfullscreen
            ></iframe>
          </div>
        </div>
      </el-tab-pane>

      <el-tab-pane label="资产列表" name="equipment">
        <div class="table-card">
          <div class="card-header">
            <h3>固定资产明细</h3>
            <div class="table-actions">
              <el-select v-model="assetStatus" placeholder="状态筛选" @change="loadAssetList">
                <el-option label="全部" value=""></el-option>
                <el-option label="在用" value="在用"></el-option>
                <el-option label="闲置" value="闲置"></el-option>
                <el-option label="待报废" value="待报废"></el-option>
              </el-select>
              <el-select v-model="isOverAge" placeholder="逾龄筛选" @change="loadAssetList">
                <el-option label="全部" value=""></el-option>
                <el-option label="逾龄资产" value="true"></el-option>
                <el-option label="未逾龄" value="false"></el-option>
              </el-select>
              <el-input v-model="assetSearch" placeholder="搜索资产名称" class="search-input" @keyup.enter="loadAssetList"></el-input>
              <el-button type="primary" @click="openAssetForm">新增资产</el-button>
              <el-button type="success" @click="openImportDialog">导入资产</el-button>
            </div>
          </div>
          <el-table :data="assetList" border style="width: 100%" :loading="loading">
            <el-table-column prop="id" label="ID" width="60"></el-table-column>
            <el-table-column prop="asset_code" label="资产编码" width="120"></el-table-column>
            <el-table-column prop="asset_name" label="资产名称" width="120"></el-table-column>
            <el-table-column prop="asset_model" label="规格型号" width="150"></el-table-column>
            <el-table-column prop="asset_qty" label="数量" width="80"></el-table-column>
            <el-table-column prop="dept_name" label="使用部门" width="120"></el-table-column>
            <el-table-column prop="user_name" label="使用人" width="100"></el-table-column>
            <el-table-column prop="location" label="存放地点" width="120"></el-table-column>
            <el-table-column prop="entry_date" label="入账日期" width="120"></el-table-column>
            <el-table-column prop="original_value" label="资产原值" width="120">
              <template #default="scope">
                {{ Number(scope.row.original_value).toFixed(2) }}
              </template>
            </el-table-column>
            <el-table-column prop="accum_depreciation" label="累计折旧" width="120">
              <template #default="scope">
                {{ Number(scope.row.accum_depreciation).toFixed(2) }}
              </template>
            </el-table-column>
            <el-table-column prop="net_value" label="净值" width="100">
              <template #default="scope">
                {{ Number(scope.row.net_value).toFixed(2) }}
              </template>
            </el-table-column>
            <el-table-column prop="is_over_age" label="逾龄" width="80">
              <template #default="scope">
                <el-tag :type="scope.row.is_over_age ? 'danger' : 'success'">{{ scope.row.is_over_age ? '是' : '否' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="asset_status" label="使用状态" width="100">
              <template #default="scope">
                <el-tag :type="getStatusType(scope.row.asset_status)">{{ statusMap[scope.row.asset_status]?.label || scope.row.asset_status }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="200">
              <template #default="scope">
                <el-button size="small" @click="viewAssetDetail(scope.row)">查看</el-button>
                <el-button size="small" type="primary" @click="editAsset(scope.row)">修改</el-button>
                <el-button size="small" type="danger" @click="fixedAssetApi.deleteAsset(scope.row.id); loadAssetList()">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
          <div class="pagination-container">
            <el-pagination
              v-model:current-page="assetPage"
              v-model:page-size="pageSize"
              :total="assetTotal"
              layout="total, sizes, prev, pager, next, jumper"
              @size-change="loadAssetList"
              @current-change="loadAssetList"
            ></el-pagination>
          </div>
        </div>
      </el-tab-pane>

      <el-tab-pane label="维修管理" name="repair">
        <div class="table-card">
          <div class="card-header">
            <h3>设备维修记录</h3>
            <div class="table-actions">
              <el-select v-model="repairStatus" placeholder="状态筛选" @change="loadRepairList">
                <el-option label="全部" value=""></el-option>
                <el-option label="待处理" value="pending"></el-option>
                <el-option label="维修中" value="processing"></el-option>
                <el-option label="已完成" value="completed"></el-option>
                <el-option label="已取消" value="cancelled"></el-option>
              </el-select>
              <el-button type="primary" @click="openRepairForm()">新建维修申请</el-button>
            </div>
          </div>
          <el-table :data="repairList" border style="width: 100%" :loading="loading">
            <el-table-column prop="id" label="ID" width="60"></el-table-column>
            <el-table-column prop="equipment_name" label="设备名称" width="150"></el-table-column>
            <el-table-column prop="equipment_code" label="设备编码" width="120"></el-table-column>
            <el-table-column prop="applicant" label="申请人" width="100"></el-table-column>
            <el-table-column prop="apply_date" label="申请日期" width="120"></el-table-column>
            <el-table-column prop="problem_description" label="故障描述" width="200"></el-table-column>
            <el-table-column prop="status" label="状态" width="100">
              <template #default="scope">
                <el-tag :type="getRepairStatusType(scope.row.status)">{{ repairStatusMap[scope.row.status]?.label || scope.row.status }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="repair_company" label="维修单位" width="120"></el-table-column>
            <el-table-column prop="repair_cost" label="维修费用" width="100"></el-table-column>
            <el-table-column prop="completion_date" label="完成日期" width="120"></el-table-column>
            <el-table-column label="操作" width="150">
              <template #default="scope">
                <el-button v-if="scope.row.status === 'pending'" size="small" type="success" @click="equipmentApi.updateRepair(scope.row.id, { status: 'processing' }); loadRepairList()">开始维修</el-button>
                <el-button v-if="scope.row.status === 'processing'" size="small" type="primary" @click="completeRepair(scope.row)">完成维修</el-button>
                <el-button size="small" type="danger" @click="equipmentApi.deleteRepair(scope.row.id); loadRepairList()">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
          <div class="pagination-container">
            <el-pagination
              v-model:current-page="repairPage"
              v-model:page-size="pageSize"
              :total="repairTotal"
              layout="total, sizes, prev, pager, next, jumper"
              @size-change="loadRepairList"
              @current-change="loadRepairList"
            ></el-pagination>
          </div>
        </div>
      </el-tab-pane>

      <el-tab-pane label="设备申请" name="apply">
        <div class="table-card">
          <div class="card-header">
            <h3>设备申请记录</h3>
            <div class="table-actions">
              <el-select v-model="applyType" placeholder="申请类型" @change="loadApplyList">
                <el-option label="全部" value=""></el-option>
                <el-option label="新设备申请" value="new"></el-option>
                <el-option label="设备更换" value="replacement"></el-option>
                <el-option label="设备调拨" value="transfer"></el-option>
              </el-select>
              <el-select v-model="applyStatus" placeholder="状态筛选" @change="loadApplyList">
                <el-option label="全部" value=""></el-option>
                <el-option label="待审批" value="pending"></el-option>
                <el-option label="已批准" value="approved"></el-option>
                <el-option label="已拒绝" value="rejected"></el-option>
                <el-option label="已采购" value="purchased"></el-option>
                <el-option label="已发放" value="issued"></el-option>
              </el-select>
              <el-button type="primary" @click="openApplyForm()">新建申请</el-button>
            </div>
          </div>
          <el-table :data="applyList" border style="width: 100%" :loading="loading">
            <el-table-column prop="id" label="ID" width="60"></el-table-column>
            <el-table-column prop="apply_type" label="申请类型" width="120">
              <template #default="scope">
                {{ applyTypeMap[scope.row.apply_type] || scope.row.apply_type }}
              </template>
            </el-table-column>
            <el-table-column prop="equipment_name" label="设备名称" width="150"></el-table-column>
            <el-table-column prop="model" label="型号" width="150"></el-table-column>
            <el-table-column prop="quantity" label="数量" width="80"></el-table-column>
            <el-table-column prop="applicant" label="申请人" width="100"></el-table-column>
            <el-table-column prop="dept_name" label="所属部门" width="120"></el-table-column>
            <el-table-column prop="apply_date" label="申请日期" width="120"></el-table-column>
            <el-table-column prop="reason" label="申请理由" width="200"></el-table-column>
            <el-table-column prop="status" label="状态" width="100">
              <template #default="scope">
                <el-tag :type="getApplyStatusType(scope.row.status)">{{ applyStatusMap[scope.row.status]?.label || scope.row.status }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="200">
              <template #default="scope">
                <el-button v-if="scope.row.status === 'pending'" size="small" type="success" @click="approveApply(scope.row)">批准</el-button>
                <el-button v-if="scope.row.status === 'pending'" size="small" type="danger" @click="rejectApply(scope.row)">拒绝</el-button>
                <el-button v-if="scope.row.status === 'approved'" size="small" type="primary" @click="equipmentApi.updateApply(scope.row.id, { status: 'purchased' }); loadApplyList()">标记采购</el-button>
                <el-button v-if="scope.row.status === 'purchased'" size="small" type="success" @click="equipmentApi.updateApply(scope.row.id, { status: 'issued' }); loadApplyList()">标记发放</el-button>
                <el-button size="small" type="danger" @click="equipmentApi.deleteApply(scope.row.id); loadApplyList()">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
          <div class="pagination-container">
            <el-pagination
              v-model:current-page="applyPage"
              v-model:page-size="pageSize"
              :total="applyTotal"
              layout="total, sizes, prev, pager, next, jumper"
              @size-change="loadApplyList"
              @current-change="loadApplyList"
            ></el-pagination>
          </div>
        </div>
      </el-tab-pane>
    </el-tabs>

    <el-dialog :title="editMode ? '修改资产' : '新增资产'" v-model="showAssetForm" width="700px">
      <el-form :model="assetForm" label-width="120px">
        <el-form-item label="资产编码">
          <el-input v-model="assetForm.asset_code"></el-input>
        </el-form-item>
        <el-form-item label="资产名称">
          <el-input v-model="assetForm.asset_name"></el-input>
        </el-form-item>
        <el-form-item label="规格型号">
          <el-input v-model="assetForm.asset_model"></el-input>
        </el-form-item>
        <el-form-item label="资产数量">
          <el-input-number v-model="assetForm.asset_qty" :min="1"></el-input-number>
        </el-form-item>
        <el-form-item label="使用部门">
          <el-input v-model="assetForm.dept_name"></el-input>
        </el-form-item>
        <el-form-item label="使用人">
          <el-input v-model="assetForm.user_name"></el-input>
        </el-form-item>
        <el-form-item label="存放地点">
          <el-input v-model="assetForm.location"></el-input>
        </el-form-item>
        <el-form-item label="入账日期">
          <el-date-picker v-model="assetForm.entry_date" type="date"></el-date-picker>
        </el-form-item>
        <el-form-item label="资产原值">
          <el-input v-model="assetForm.original_value" placeholder="单位：元"></el-input>
        </el-form-item>
        <el-form-item label="累计折旧">
          <el-input v-model="assetForm.accum_depreciation" placeholder="单位：元"></el-input>
        </el-form-item>
        <el-form-item label="净值">
          <el-input v-model="assetForm.net_value" placeholder="单位：元"></el-input>
        </el-form-item>
        <el-form-item label="是否逾龄">
          <el-switch v-model="assetForm.is_over_age"></el-switch>
        </el-form-item>
        <el-form-item label="使用状态">
          <el-select v-model="assetForm.asset_status">
            <el-option label="在用" value="在用"></el-option>
            <el-option label="闲置" value="闲置"></el-option>
            <el-option label="待报废" value="待报废"></el-option>
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAssetForm = false">取消</el-button>
        <el-button type="primary" @click="submitAssetForm">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog title="导入资产" v-model="showImportDialog" width="500px">
      <div class="import-container">
        <el-upload
          class="upload-demo"
          drag
          :auto-upload="false"
          :show-file-list="false"
          @change="(e) => importFile = e.raw"
        >
          <el-icon class="el-icon--upload"><upload-filled /></el-icon>
          <div class="el-upload__text">拖拽文件到此处，或<em>点击上传</em></div>
          <template #tip>
            <div class="el-upload__tip">支持 .xls 和 .xlsx 格式的Excel文件</div>
          </template>
        </el-upload>
        <div v-if="importFile" class="file-info">
          <el-icon><document /></el-icon>
          <span>{{ importFile.name }}</span>
        </div>
        <div v-if="importResult" class="import-result">
          <div class="result-item">
            <span class="result-label">成功导入：</span>
            <span class="result-success">{{ importResult.success_count }} 条</span>
          </div>
          <div class="result-item">
            <span class="result-label">失败：</span>
            <span class="result-fail">{{ importResult.fail_count }} 条</span>
          </div>
          <div v-if="importResult.fail_messages && importResult.fail_messages.length > 0" class="fail-messages">
            <h4>失败详情：</h4>
            <ul>
              <li v-for="(msg, index) in importResult.fail_messages.slice(0, 10)" :key="index">{{ msg }}</li>
            </ul>
          </div>
        </div>
      </div>
      <template #footer>
        <el-button @click="showImportDialog = false">取消</el-button>
        <el-button type="primary" @click="handleImport">开始导入</el-button>
      </template>
    </el-dialog>

    <el-dialog title="资产详情" v-model="showDetailDialog" width="600px">
      <div v-if="selectedAsset" class="detail-info">
        <div class="detail-row">
          <span class="detail-label">资产编码：</span>
          <span class="detail-value">{{ selectedAsset.asset_code }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">资产名称：</span>
          <span class="detail-value">{{ selectedAsset.asset_name }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">规格型号：</span>
          <span class="detail-value">{{ selectedAsset.asset_model || '-' }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">数量：</span>
          <span class="detail-value">{{ selectedAsset.asset_qty }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">使用部门：</span>
          <span class="detail-value">{{ selectedAsset.dept_name }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">使用人：</span>
          <span class="detail-value">{{ selectedAsset.user_name || '-' }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">存放地点：</span>
          <span class="detail-value">{{ selectedAsset.location }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">入账日期：</span>
          <span class="detail-value">{{ selectedAsset.entry_date }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">资产原值：</span>
          <span class="detail-value">{{ Number(selectedAsset.original_value).toFixed(2) }} 元</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">累计折旧：</span>
          <span class="detail-value">{{ Number(selectedAsset.accum_depreciation).toFixed(2) }} 元</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">净值：</span>
          <span class="detail-value">{{ Number(selectedAsset.net_value).toFixed(2) }} 元</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">是否逾龄：</span>
          <span class="detail-value">{{ selectedAsset.is_over_age ? '是' : '否' }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">使用状态：</span>
          <span class="detail-value">{{ selectedAsset.asset_status }}</span>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<style scoped>
.equipment-container {
  padding: 20px;
}
.page-header {
  margin-bottom: 20px;
}
.page-title {
  font-size: 24px;
  font-weight: bold;
  margin: 0 0 5px 0;
}
.page-subtitle {
  font-size: 14px;
  color: #999;
  margin: 0;
}
.bi-iframe-wrapper {
  border: 1px solid #ebeef5;
  border-radius: 8px;
  overflow: hidden;
}
.bi-iframe-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 20px;
  background: #f5f7fa;
  border-bottom: 1px solid #ebeef5;
}
.bi-title {
  font-size: 16px;
  font-weight: 600;
}
.fullscreen-btn {
  padding: 0;
}
.bi-iframe-container {
  height: 600px;
  position: relative;
}
.bi-iframe-container.fullscreen {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 9999;
  background: #fff;
  width: 100vw;
  height: 100vh;
}
/* 浏览器原生全屏：容器自身成为全屏元素 */
.bi-iframe-container:fullscreen {
  width: 100vw;
  height: 100vh;
  background: #fff;
}
.bi-iframe-container:fullscreen .bi-iframe {
  width: 100%;
  height: 100%;
}
.bi-iframe {
  width: 100%;
  height: 100%;
}
.table-card {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
.card-header h3 {
  margin: 0;
  font-size: 18px;
}
.table-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}
.search-input {
  width: 200px;
}
.pagination-container {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
}
.import-container {
  padding: 20px;
}
.file-info {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 16px;
  padding: 12px;
  background: #f5f7fa;
  border-radius: 4px;
}
.import-result {
  margin-top: 20px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 4px;
}
.result-item {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}
.result-label {
  font-weight: 600;
}
.result-success {
  color: #67c23a;
  font-weight: 600;
}
.result-fail {
  color: #f56c6c;
  font-weight: 600;
}
.fail-messages {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
}
.fail-messages h4 {
  margin: 0 0 8px 0;
  font-size: 14px;
}
.fail-messages ul {
  margin: 0;
  padding-left: 20px;
}
.fail-messages li {
  font-size: 13px;
  color: #f56c6c;
  margin-bottom: 4px;
}
.detail-info {
  padding: 10px 0;
}
.detail-row {
  display: flex;
  padding: 8px 0;
  border-bottom: 1px dashed #ebeef5;
}
.detail-label {
  width: 120px;
  font-weight: 600;
  color: #606266;
}
.detail-value {
  flex: 1;
  color: #303133;
}
</style>
