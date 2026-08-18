<script setup>
import { h, onMounted, ref, resolveDirective, withDirectives } from 'vue'
import { NButton, NForm, NFormItem, NInput, NInputNumber, NPopconfirm, NTreeSelect, NSpace, NCheckbox, NModal } from 'naive-ui'

import CommonPage from '@/components/page/CommonPage.vue'
import QueryBarItem from '@/components/query-bar/QueryBarItem.vue'
import CrudModal from '@/components/table/CrudModal.vue'
import CrudTable from '@/components/table/CrudTable.vue'
import TheIcon from '@/components/icon/TheIcon.vue'

import { renderIcon } from '@/utils'
import { useCRUD } from '@/composables'
import api from '@/api'

defineOptions({ name: '部门管理' })

const $table = ref(null)
const queryItems = ref({})
const vPermission = resolveDirective('permission')

const {
  modalVisible,
  modalTitle,
  modalLoading,
  handleSave,
  modalForm,
  modalFormRef,
  handleEdit,
  handleDelete,
  handleAdd,
} = useCRUD({
  name: 'API',
  initForm: { order: 0 },
  doCreate: api.createDept,
  doUpdate: api.updateDept,
  doDelete: api.deleteDept,
  refresh: () => $table.value?.handleSearch(),
})

const deptOption = ref([])
const isDisabled = ref(false)

const permissionModalVisible = ref(false)
const permissionModalLoading = ref(false)
const permissionModalDeptId = ref(null)
const permissionModalDeptName = ref('')
const allRoles = ref([])
const selectedRoleIds = ref([])

onMounted(() => {
  $table.value?.handleSearch()
  api.getDepts().then((res) => (deptOption.value = res.data))
})

async function openPermissionModal(row) {
  permissionModalDeptId.value = row.id
  permissionModalDeptName.value = row.name
  permissionModalVisible.value = true
  
  try {
    const rolesRes = await api.getAllRoles()
    allRoles.value = rolesRes.data
    
    const permissionsRes = await api.getDeptPermissions({ dept_id: row.id })
    selectedRoleIds.value = permissionsRes.data.map(r => r.id)
  } catch (error) {
    console.error('获取权限信息失败:', error)
  }
}

async function savePermission() {
  permissionModalLoading.value = true
  try {
    await api.assignDeptPermissions({ dept_id: permissionModalDeptId.value }, selectedRoleIds.value)
    $message.success('权限分配成功')
    permissionModalVisible.value = false
  } catch (error) {
    console.error('分配权限失败:', error)
    $message.error('权限分配失败')
  } finally {
    permissionModalLoading.value = false
  }
}

function toggleRole(roleId) {
  const index = selectedRoleIds.value.indexOf(roleId)
  if (index > -1) {
    selectedRoleIds.value.splice(index, 1)
  } else {
    selectedRoleIds.value.push(roleId)
  }
}

const deptRules = {
  name: [
    {
      required: true,
      message: '请输入部门名称',
      trigger: ['input', 'blur', 'change'],
    },
  ],
}

async function addDepts() {
  isDisabled.value = false
  handleAdd()
}

const columns = [
  {
    title: '部门名称',
    key: 'name',
    width: 'auto',
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '备注',
    key: 'desc',
    align: 'center',
    width: 'auto',
    ellipsis: { tooltip: true },
  },
  {
    title: '操作',
    key: 'actions',
    width: 'auto',
    align: 'center',
    fixed: 'right',
    render(row) {
      return [
        withDirectives(
          h(
            NButton,
            {
              size: 'small',
              type: 'primary',
              style: 'margin-left: 8px;',
              onClick: () => {
                console.log('row', row.parent_id)
                if (row.parent_id === 0) {
                  isDisabled.value = true
                } else {
                  isDisabled.value = false
                }
                handleEdit(row)
              },
            },
            {
              default: () => '编辑',
              icon: renderIcon('material-symbols:edit', { size: 16 }),
            }
          ),
          [[vPermission, 'post/api/v1/dept/update']]
        ),
        h(
          NPopconfirm,
          {
            onPositiveClick: () => handleDelete({ dept_id: row.id }, false),
            onNegativeClick: () => {},
          },
          {
            trigger: () =>
              withDirectives(
                h(
                  NButton,
                  {
                    size: 'small',
                    type: 'error',
                    style: 'margin-left: 8px;',
                  },
                  {
                    default: () => '删除',
                    icon: renderIcon('material-symbols:delete-outline', { size: 16 }),
                  }
                ),
                [[vPermission, 'delete/api/v1/dept/delete']]
              ),
            default: () => h('div', {}, '确定删除该部门吗?'),
          }
        ),
        withDirectives(
          h(
            NButton,
            {
              size: 'small',
              type: 'info',
              style: 'margin-left: 8px;',
              onClick: () => openPermissionModal(row),
            },
            {
              default: () => '权限管理',
              icon: renderIcon('material-symbols:shield-outline', { size: 16 }),
            }
          ),
          [[vPermission, 'post/api/v1/dept/permissions']]
        ),
      ]
    },
  },
]
</script>

<template>
  <!-- 业务页面 -->
  <CommonPage show-footer title="部门列表">
    <template #action>
      <div>
        <NButton
          v-permission="'post/api/v1/dept/create'"
          class="float-right mr-15"
          type="primary"
          @click="addDepts"
        >
          <TheIcon icon="material-symbols:add" :size="18" class="mr-5" />新建部门
        </NButton>
      </div>
    </template>
    <!-- 表格 -->
    <CrudTable
      ref="$table"
      v-model:query-items="queryItems"
      :columns="columns"
      :get-data="api.getDepts"
    >
      <template #queryBar>
        <QueryBarItem label="部门名称" :label-width="80">
          <NInput
            v-model:value="queryItems.name"
            clearable
            link
            placeholder="请输入部门名称"
            @keypress.enter="$table?.handleSearch()"
          />
        </QueryBarItem>
      </template>
    </CrudTable>

    <!-- 新增/编辑 弹窗 -->
    <CrudModal
      v-model:visible="modalVisible"
      :title="modalTitle"
      :loading="modalLoading"
      @save="handleSave"
    >
      <NForm
        ref="modalFormRef"
        label-placement="left"
        label-align="left"
        :label-width="80"
        :model="modalForm"
        :rules="deptRules"
      >
        <NFormItem label="父级部门" path="parent_id">
          <NTreeSelect
            v-model:value="modalForm.parent_id"
            :options="deptOption"
            key-field="id"
            label-field="name"
            placeholder="请选择父级部门"
            clearable
            default-expand-all
            :disabled="isDisabled"
          ></NTreeSelect>
        </NFormItem>
        <NFormItem label="部门名称" path="name">
          <NInput v-model:value="modalForm.name" clearable placeholder="请输入部门名称" />
        </NFormItem>
        <NFormItem label="备注" path="desc">
          <NInput v-model:value="modalForm.desc" type="textarea" clearable />
        </NFormItem>
        <NFormItem label="排序" path="order">
          <NInputNumber v-model:value="modalForm.order" min="0"></NInputNumber>
        </NFormItem>
      </NForm>
    </CrudModal>

    <!-- 权限管理弹窗 -->
    <NModal
      v-model:show="permissionModalVisible"
      :title="`${permissionModalDeptName} - 权限管理`"
      preset="dialog"
      :width="500"
      :loading="permissionModalLoading"
    >
      <div>
        <NForm label-placement="left" label-align="left" :label-width="80">
          <NFormItem label="可选角色">
            <NSpace vertical>
              <NCheckbox
                v-for="role in allRoles"
                :key="role.id"
                :checked="selectedRoleIds.includes(role.id)"
                :value="role.id"
                @click="toggleRole(role.id)"
              >
                {{ role.name }}
              </NCheckbox>
            </NSpace>
          </NFormItem>
        </NForm>
      </div>
      <template #footer>
        <NSpace>
          <NButton @click="permissionModalVisible = false">取消</NButton>
          <NButton type="primary" @click="savePermission">保存</NButton>
        </NSpace>
      </template>
    </NModal>
  </CommonPage>
</template>

