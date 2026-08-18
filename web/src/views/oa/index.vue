<template>
  <NLayout has-sider wh-full>
    <NLayoutSider
      bordered
      content-style="padding: 24px;"
      :collapsed-width="0"
      :width="240"
      show-trigger="arrow-circle"
    >
      <h1>OA管理分类</h1>
      <br />
      <NTree
        block-line
        :data="oaCategories"
        key-field="id"
        label-field="name"
        default-expand-all
        :node-props="nodeProps"
      >
      </NTree>
    </NLayoutSider>
    <NLayoutContent>
      <RouterView />
    </NLayoutContent>
  </NLayout>
</template>

<script setup>
import { ref } from 'vue'
import {
  NLayout,
  NLayoutSider,
  NLayoutContent,
  NTree,
} from 'naive-ui'
import { useRouter } from 'vue-router'

const router = useRouter()

// 模拟 OA 管理分类数据
const oaCategories = ref([
  { id: 1, name: '数据看板', path: '/oa/dashboard' },
  { id: 2, name: '流程管理', children: [] },
  { id: 3, name: '审批中心', children: [] },
  { id: 4, name: '通知公告', children: [] },
  { id: 5, name: '文档中心', children: [] },
])

// 初始化时跳转到 dashboard
import { onMounted } from 'vue'
onMounted(() => {
  // 如果当前路径是 /oa，自动跳转到 /oa/dashboard
  if (window.location.pathname === '/oa' || window.location.pathname === '/oa/') {
    router.push('/oa/dashboard')
  }
})

// OA 管理分类点击事件
const nodeProps = ({ option }) => {
  return {
    onClick() {
      console.log('点击了 OA 分类:', option.name)
      // 如果有路径则跳转
      if (option.path) {
        router.push(option.path)
      }
    },
  }
}
</script>