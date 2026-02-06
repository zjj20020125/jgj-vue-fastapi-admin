<template>
  <NLayout has-sider wh-full>
    <NLayoutSider
      bordered
      content-style="padding: 24px;"
      :collapsed-width="0"
      :width="240"
      show-trigger="arrow-circle"
    >
      <h1>质量管理分类</h1>
      <br />
      <NTree
        block-line
        :data="qualityCategories"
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

// 模拟质量管理分类数据
const qualityCategories = ref([
  { id: 1, name: 'NCR管理', children: [] },
  { id: 2, name: '文件管理', children: [] },
  { id: 3, name: '质量问题跟踪', children: [] },
  { id: 4, name: '质量报告', children: [] },
  { id: 5, name: '质量标准', children: [] },
])

// 质量管理分类点击事件
const nodeProps = ({ option }) => {
  return {
    onClick() {
      console.log('点击了质量分类:', option.name)
      // 这里可以实现按分类筛选质量管理相关内容
    },
  }
}
</script>