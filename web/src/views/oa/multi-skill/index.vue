<template>
  <div class="ms-container" :class="{ 'ms-fullscreen': isFullscreen }">
    <div class="ms-toolbar">
      <button class="ms-fullscreen-btn" @click="toggleFullscreen">
        <svg v-if="!isFullscreen" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M8 3H5a2 2 0 0 0-2 2v3m18 0V5a2 2 0 0 0-2-2h-3m0 18h3a2 2 0 0 0 2-2v-3M3 16v3a2 2 0 0 0 2 2h3"/>
        </svg>
        <svg v-else xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M8 3v3a2 2 0 0 1-2 2H3m18 0h-3a2 2 0 0 1-2-2V3m0 18v-3a2 2 0 0 1 2-2h3M3 16h3a2 2 0 0 1 2 2v3"/>
        </svg>
        <span>{{ isFullscreen ? '退出全屏' : '全屏显示' }}</span>
      </button>
    </div>
    <div v-if="loading" class="ms-loading">
      <div class="ms-loading-spinner"></div>
      <span>加载中...</span>
    </div>
    <iframe
      v-if="htmlContent"
      :srcdoc="htmlContent"
      class="ms-iframe"
      frameborder="0"
      allowfullscreen
      @load="onIframeLoad"
    ></iframe>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const htmlContent = ref('')
const loading = ref(true)
const isFullscreen = ref(false)

const HTML_URL = '/oa/workflow-query/index.html'

const onIframeLoad = () => {
  loading.value = false
}

const loadHtml = async () => {
  loading.value = true
  try {
    const res = await fetch(HTML_URL)
    htmlContent.value = await res.text()
  } catch (e) {
    console.error('加载多技能看板失败:', e)
  } finally {
    loading.value = false
  }
}

const toggleFullscreen = async () => {
  if (!document.fullscreenElement) {
    await document.documentElement.requestFullscreen()
    isFullscreen.value = true
  } else {
    await document.exitFullscreen()
    isFullscreen.value = false
  }
}

const handleFullscreenChange = () => {
  isFullscreen.value = !!document.fullscreenElement
}

onMounted(() => {
  document.addEventListener('fullscreenchange', handleFullscreenChange)
  loadHtml()
})

onUnmounted(() => {
  document.removeEventListener('fullscreenchange', handleFullscreenChange)
  if (document.fullscreenElement) {
    document.exitFullscreen()
  }
})
</script>

<style lang="scss" scoped>
.ms-container {
  width: 100%;
  height: 100vh;
  overflow: hidden;
  position: relative;
}

.ms-fullscreen {
  position: fixed;
  top: 0;
  left: 0;
  z-index: 9999;
}

.ms-toolbar {
  position: absolute;
  top: 10px;
  right: 10px;
  z-index: 10;
  display: flex;
  gap: 10px;
}

.ms-fullscreen-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 12px;
  background: rgba(0, 0, 0, 0.6);
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: background 0.3s;
  svg {
    width: 16px;
    height: 16px;
  }
  &:hover {
    background: rgba(0, 0, 0, 0.8);
  }
}

.ms-loading {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  z-index: 10;
  color: #909399;
  font-size: 14px;
}

.ms-loading-spinner {
  width: 32px;
  height: 32px;
  border: 3px solid #e4e7ed;
  border-top-color: #409eff;
  border-radius: 50%;
  animation: ms-spin 0.8s linear infinite;
}

@keyframes ms-spin {
  to { transform: rotate(360deg); }
}

.ms-iframe {
  width: 100%;
  height: 100%;
  border: none;
}
</style>
