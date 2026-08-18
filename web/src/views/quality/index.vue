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
  { 
    id: 1, 
    name: 'NCR管理', 
    route: '/quality/ncr-management',
    children: [
      { id: 11, name: 'NCR列表', route: '/quality/ncr-management' },
      { id: 12, name: 'NCR统计', route: '/quality/ncr-overview' }
    ] 
  },
  { 
    id: 2, 
    name: '文件管理', 
    route: '/quality/document-upload',
    children: [
      { id: 21, name: '文件上传', route: '/quality/document-upload' }
    ]
  },
  { 
    id: 3, 
    name: '质量问题跟踪', 
    route: '/quality/quality-issue',
    children: [
      { id: 31, name: '问题列表', route: '/quality/quality-issue' }
    ]
  },
  { id: 4, name: '质量报告', children: [] },
  { id: 5, name: '质量标准', children: [] },
])

// 质量管理分类点击事件
const nodeProps = ({ option }) => {
  return {
    onClick() {
      console.log('点击了质量分类:', option.name)
      if (option.route) {
        router.push(option.route)
      }
    },
  }
}

import { useRouter } from 'vue-router'
const router = useRouter()
</script>