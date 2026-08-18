<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const router = useRouter()
const route = useRoute()

// 当前激活的标签
const activeTab = ref('project')

// 标签列表
const tabs = [
  { key: 'project', label: '项目管理' },
  { key: 'ncr', label: 'NCR管理' },
  { key: 'feedback', label: '客户反馈' },
]

// iframe路径配置（使用当前项目端口）
const iframeUrls = {
  project: '/homepage',
  ncr: '/ncr-enhanced',
  feedback: '/customer-feedback',
}

const currentUrl = computed(() => iframeUrls[activeTab.value])

// 更新激活标签
const updateActiveTab = () => {
  const path = route.path
  if (path.includes('/integrated/project')) {
    activeTab.value = 'project'
  } else if (path.includes('/integrated/ncr')) {
    activeTab.value = 'ncr'
  } else if (path.includes('/integrated/feedback')) {
    activeTab.value = 'feedback'
  }
}

onMounted(() => {
  updateActiveTab()
})

watch(() => route.path, () => {
  updateActiveTab()
})

const handleTabChange = (key) => {
  activeTab.value = key
  router.push(`/integrated/${key}`)
}
</script>

<template>
  <div class="integrated-container">
    <!-- Tab 切换栏 -->
    <div class="tab-header">
      <div
        v-for="tab in tabs"
        :key="tab.key"
        :class="['tab-item', { active: activeTab === tab.key }]"
        @click="handleTabChange(tab.key)"
      >
        <span class="tab-label">{{ tab.label }}</span>
      </div>
    </div>

    <!-- 内容区域 - 使用iframe嵌入 -->
    <div class="content-area">
      <iframe
        :src="currentUrl"
        width="100%"
        height="100%"
        frameborder="0"
        style="border: none;"
        class="content-iframe"
      ></iframe>
    </div>
  </div>
</template>

<style lang="scss" scoped>
.integrated-container {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: var(--card-bg-color);
  border-radius: 8px;
  overflow: hidden;
}

.tab-header {
  display: flex;
  background: var(--bg-color);
  border-bottom: 1px solid var(--border-color);
  padding: 0 16px;
}

.tab-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 14px 24px;
  cursor: pointer;
  color: var(--text-color-secondary);
  font-size: 14px;
  font-weight: 500;
  border-bottom: 2px solid transparent;
  transition: all 0.2s ease;

  &:hover {
    color: var(--primary-color);
    background: rgba(var(--primary-color-rgb), 0.05);
  }

  &.active {
    color: var(--primary-color);
    border-bottom-color: var(--primary-color);
    background: rgba(var(--primary-color-rgb), 0.05);
  }
}

.content-area {
  flex: 1;
  position: relative;
  overflow: hidden;
}

.content-iframe {
  display: block;
  width: 100%;
  height: 100%;
}
</style>
