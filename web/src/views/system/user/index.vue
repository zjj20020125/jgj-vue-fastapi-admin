<script setup>
import { h, onMounted, ref, resolveDirective, withDirectives, computed } from 'vue'
import {
  NButton,
  NCheckbox,
  NCheckboxGroup,
  NForm,
  NFormItem,
  NInput,
  NSpace,
  NSwitch,
  NTag,
  NPopconfirm,
  NLayout,
  NLayoutContent,
} from 'naive-ui'

import CommonPage from '@/components/page/CommonPage.vue'
import QueryBarItem from '@/components/query-bar/QueryBarItem.vue'
import CrudModal from '@/components/table/CrudModal.vue'
import CrudTable from '@/components/table/CrudTable.vue'

import { formatDate, renderIcon } from '@/utils'
import { useCRUD } from '@/composables'
import api from '@/api'
import TheIcon from '@/components/icon/TheIcon.vue'
import { useUserStore } from '@/store'

defineOptions({ name: '用户管理' })

const $table = ref(null)
const queryItems = ref({})
const vPermission = resolveDirective('permission')

const {
  modalVisible,
  modalTitle,
  modalAction,
  modalLoading,
  handleSave,
  modalForm,
  modalFormRef,
  handleEdit,
  handleDelete,
  handleAdd,
} = useCRUD({
  name: '用户',
  initForm: {},
  doCreate: api.createUser,
  doUpdate: api.updateUser,
  doDelete: api.deleteUser,
  refresh: () => $table.value?.handleSearch(),
})

const roleOption = ref([])
const filterOptions = ref({
  departments: [],
  positions: [],
  emp_numbers: [],
  names: [],
  roles: [],
})

async function loadFilterOptions() {
  try {
    const { data } = await api.getUserFilterOptions()
    filterOptions.value = {
      departments: data.departments || [],
      positions: data.positions || [],
      emp_numbers: data.emp_numbers || [],
      names: data.names || [],
      roles: data.roles || [],
    }
  } catch (error) {
    console.error('加载筛选选项失败:', error)
  }
}

// 格式化手机号，只显示前三位和后四位
function formatPhone(phone) {
  if (!phone) return '-'
  const str = String(phone)
  if (str.length <= 7) return str
  return str.substring(0, 3) + '****' + str.substring(str.length - 4)
}

// 安全获取筛选选项
function getFilterOptions(arr) {
  return (arr || []).map(opt => ({ label: opt, value: opt }))
}

onMounted(async () => {
  await loadFilterOptions()
  await $table.value?.handleSearch()
  api.getRoleList({ page: 1, page_size: 9999 }).then((res) => (roleOption.value = res.data))
})

const columns = computed(() => [
  {
    title: '员工编号',
    key: 'emp_number',
    width: 120,
    align: 'center',
    ellipsis: { tooltip: true },
    filterOptions: getFilterOptions(filterOptions.value.emp_numbers),
    filter: true,
    multiple: true,
  },
  {
    title: '姓名',
    key: 'name',
    width: 100,
    align: 'center',
    ellipsis: { tooltip: true },
    filterOptions: getFilterOptions(filterOptions.value.names),
    filter: true,
    multiple: true,
  },
  {
    title: '部门',
    key: 'department',
    align: 'center',
    width: 120,
    ellipsis: { tooltip: true },
    filterOptions: getFilterOptions(filterOptions.value.departments),
    filter: true,
    multiple: true,
  },
  {
    title: '职位',
    key: 'position',
    align: 'center',
    width: 120,
    ellipsis: { tooltip: true },
    filterOptions: getFilterOptions(filterOptions.value.positions),
    filter: true,
    multiple: true,
  },
  {
    title: '邮箱',
    key: 'email',
    width: 160,
    align: 'center',
    ellipsis: { tooltip: true },
  },
  {
    title: '手机号',
    key: 'phone',
    width: 120,
    align: 'center',
    ellipsis: { tooltip: false },
    render(row) {
      return h('span', {}, formatPhone(row.phone))
    },
  },
  {
    title: '用户角色',
    key: 'role',
    width: 120,
    align: 'center',
    filterOptions: getFilterOptions(filterOptions.value.roles),
    filter: true,
    multiple: true,
    render(row) {
      const roles = row.roles ?? []
      const group = []
      for (let i = 0; i < roles.length; i++)
        group.push(
          h(NTag, { type: 'info', style: { margin: '2px 3px' } }, { default: () => roles[i].name })
        )
      return h('span', group)
    },
  },
  {
    title: '上次登录时间',
    key: 'last_login',
    align: 'center',
    width: 140,
    ellipsis: { tooltip: true },
    render(row) {
      return h(
        NButton,
        { size: 'small', type: 'text', ghost: true },
        {
          default: () => (row.last_login !== null ? formatDate(row.last_login) : null),
          icon: renderIcon('mdi:update', { size: 16 }),
        }
      )
    },
  },
  {
    title: '禁用',
    key: 'is_active',
    width: 80,
    align: 'center',
    render(row) {
      return h(NSwitch, {
        size: 'small',
        rubberBand: false,
        value: row.is_active,
        loading: !!row.publishing,
        checkedValue: false,
        uncheckedValue: true,
        onUpdateValue: () => handleUpdateDisable(row),
      })
    },
  },
  {
    title: '操作',
    key: 'actions',
    width: 160,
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
              style: 'margin-right: 8px;',
              onClick: () => {
                handleEdit(row)
                modalForm.value.role_ids = row.roles.map((e) => (e = e.id))
              },
            },
            {
              default: () => '编辑',
              icon: renderIcon('material-symbols:edit', { size: 16 }),
            }
          ),
          [[vPermission, 'post/api/v1/user/update']]
        ),
        h(
          NPopconfirm,
          {
            onPositiveClick: () => handleDelete({ user_id: row.id }, false),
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
                    style: 'margin-right: 8px;',
                  },
                  {
                    default: () => '删除',
                    icon: renderIcon('material-symbols:delete-outline', { size: 16 }),
                  }
                ),
                [[vPermission, 'delete/api/v1/user/delete']]
              ),
            default: () => h('div', {}, '确定删除该用户吗?'),
          }
        ),
        h(
          NPopconfirm,
          {
            onPositiveClick: async () => {
              try {
                await api.resetPassword({ user_id: row.id })
                $message.success('密码已成功重置为123456')
                await $table.value?.handleSearch()
              } catch (error) {
                $message.error('重置密码失败: ' + error.message)
              }
            },
            onNegativeClick: () => {},
          },
          {
            trigger: () =>
              withDirectives(
                h(
                  NButton,
                  {
                    size: 'small',
                    type: 'warning',
                    style: 'margin-right: 8px;',
                  },
                  {
                    default: () => '重置密码',
                    icon: renderIcon('material-symbols:lock-reset', { size: 16 }),
                  }
                ),
                [[vPermission, 'post/api/v1/user/reset_password']]
              ),
            default: () => h('div', {}, '确定重置用户密码为123456吗?'),
          }
        ),
      ]
    },
  },
])

// 修改用户禁用状态
async function handleUpdateDisable(row) {
  if (!row.id) return
  const userStore = useUserStore()
  if (userStore.userId === row.id) {
    $message.error('当前登录用户不可禁用！')
    return
  }
  row.publishing = true
  row.is_active = row.is_active === false ? true : false
  row.publishing = false
  const role_ids = []
  row.roles.forEach((e) => {
    role_ids.push(e.id)
  })
  row.role_ids = role_ids
  try {
    await api.updateUser(row)
    $message?.success(row.is_active ? '已取消禁用该用户' : '已禁用该用户')
    $table.value?.handleSearch()
  } catch (err) {
    row.is_active = row.is_active === false ? true : false
  } finally {
    row.publishing = false
  }
}

const validateAddUser = {
  name: [
    {
      required: true,
      message: '请输入姓名',
      trigger: ['input', 'blur'],
    },
  ],
  email: [
    {
      required: true,
      message: '请输入邮箱地址',
      trigger: ['input', 'change'],
    },
    {
      trigger: ['blur'],
      validator: (rule, value, callback) => {
        const re = /^[a-zA-Z0-9_-]+@[a-zA-Z0-9_-]+(\.[a-zA-Z0-9_-]+)+$/
        if (!re.test(modalForm.value.email)) {
          callback('邮箱格式错误')
          return
        }
        callback()
      },
    },
  ],
  password: [
    {
      required: true,
      message: '请输入密码',
      trigger: ['input', 'blur', 'change'],
    },
  ],
  confirmPassword: [
    {
      required: true,
      message: '请再次输入密码',
      trigger: ['input'],
    },
    {
      trigger: ['blur'],
      validator: (rule, value, callback) => {
        if (value !== modalForm.value.password) {
          callback('两次密码输入不一致')
          return
        }
        callback()
      },
    },
  ],
  role_ids: [
    {
      type: 'array',
      required: true,
      message: '请至少选择一个角色',
      trigger: ['blur', 'change'],
    },
  ],
}
</script>

<template>
  <NLayout wh-full>
    <NLayoutContent>
      <CommonPage show-footer title="用户列表">
        <template #action>
          <NButton v-permission="'post/api/v1/user/create'" type="primary" @click="handleAdd">
            <TheIcon icon="material-symbols:add" :size="18" class="mr-5" />新建用户
          </NButton>
        </template>
        <!-- 表格 -->
        <CrudTable
          ref="$table"
          v-model:query-items="queryItems"
          :columns="columns"
          :get-data="api.getUserList"
          filter-mode="and"
        >
          <template #queryBar>
            <QueryBarItem label="姓名" :label-width="40">
              <NInput
                v-model:value="queryItems.name"
                clearable
                link
                placeholder="请输入姓名"
                @keypress.enter="$table?.handleSearch()"
              />
            </QueryBarItem>
            <QueryBarItem label="工号" :label-width="40">
              <NInput
                v-model:value="queryItems.emp_number"
                clearable
                link
                placeholder="请输入员工编号"
                @keypress.enter="$table?.handleSearch()"
              />
            </QueryBarItem>
            <QueryBarItem label="部门" :label-width="40">
              <NInput
                v-model:value="queryItems.department"
                clearable
                link
                placeholder="请输入部门"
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
            :rules="validateAddUser"
          >
            <NFormItem label="姓名" path="name">
              <NInput v-model:value="modalForm.name" clearable placeholder="请输入姓名" />
            </NFormItem>
            <NFormItem label="员工编号" path="emp_number">
              <NInput v-model:value="modalForm.emp_number" clearable placeholder="请输入员工编号" />
            </NFormItem>
            <NFormItem label="邮箱" path="email">
              <NInput v-model:value="modalForm.email" clearable placeholder="请输入邮箱" />
            </NFormItem>
            <NFormItem label="手机号" path="phone">
              <NInput v-model:value="modalForm.phone" clearable placeholder="请输入手机号" />
            </NFormItem>
            <NFormItem label="部门" path="department">
              <NInput v-model:value="modalForm.department" clearable placeholder="请输入部门" />
            </NFormItem>
            <NFormItem label="职位" path="position">
              <NInput v-model:value="modalForm.position" clearable placeholder="请输入职位" />
            </NFormItem>
            <NFormItem v-if="modalAction === 'add'" label="密码" path="password">
              <NInput
                v-model:value="modalForm.password"
                show-password-on="mousedown"
                type="password"
                clearable
                placeholder="请输入密码"
              />
            </NFormItem>
            <NFormItem v-if="modalAction === 'add'" label="确认密码" path="confirmPassword">
              <NInput
                v-model:value="modalForm.confirmPassword"
                show-password-on="mousedown"
                type="password"
                clearable
                placeholder="请确认密码"
              />
            </NFormItem>
            <NFormItem label="角色" path="role_ids">
              <NCheckboxGroup v-model:value="modalForm.role_ids">
                <NSpace item-style="display: flex;">
                  <NCheckbox
                    v-for="item in roleOption"
                    :key="item.id"
                    :value="item.id"
                    :label="item.name"
                  />
                </NSpace>
              </NCheckboxGroup>
            </NFormItem>
            <NFormItem label="禁用" path="is_active">
              <NSwitch
                v-model:value="modalForm.is_active"
                :checked-value="false"
                :unchecked-value="true"
                :default-value="true"
              />
            </NFormItem>
          </NForm>
        </CrudModal>
      </CommonPage>
    </NLayoutContent>
  </NLayout>
  <!-- 业务页面 -->
</template>

