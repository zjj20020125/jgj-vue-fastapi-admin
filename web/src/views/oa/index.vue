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

// 模拟OA管理分类数据
const oaCategories = ref([
  { id: 1, name: '数据看板', children: [] },
  { id: 2, name: '流程管理', children: [] },
  { id: 3, name: '审批中心', children: [] },
  { id: 4, name: '通知公告', children: [] },
  { id: 5, name: '文档中心', children: [] },
])

// OA管理分类点击事件
const nodeProps = ({ option }) => {
  return {
    onClick() {
      console.log('点击了OA分类:', option.name)
      // 这里可以实现按分类筛选OA相关内容
    },
  }
}
</script>