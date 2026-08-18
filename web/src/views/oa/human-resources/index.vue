<template>
  <div class="hr-container" :class="{ 'hr-fullscreen': isFullscreen }">
    <div class="hr-toolbar">
      <button class="hr-fullscreen-btn" @click="toggleFullscreen">
        <svg v-if="!isFullscreen" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M8 3H5a2 2 0 0 0-2 2v3m18 0V5a2 2 0 0 0-2-2h-3m0 18h3a2 2 0 0 0 2-2v-3M3 16v3a2 2 0 0 0 2 2h3"/>
        </svg>
        <svg v-else xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M8 3v3a2 2 0 0 1-2 2H3m18 0h-3a2 2 0 0 1-2-2V3m0 18v-3a2 2 0 0 1 2-2h3M3 16h3a2 2 0 0 1 2 2v3"/>
        </svg>
        <span>{{ isFullscreen ? '退出全屏' : '全屏显示' }}</span>
      </button>
    </div>
    <iframe 
      :src="iframeUrl" 
      class="hr-iframe"
      frameborder="0"
      allowfullscreen
    ></iframe>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const iframeUrl = computed(() => route.meta?.externalUrl || 'http://172.16.10.45:9080/#/de-link/AVTPtF4j')
const isFullscreen = ref(false)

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
})

onUnmounted(() => {
  document.removeEventListener('fullscreenchange', handleFullscreenChange)
  if (document.fullscreenElement) {
    document.exitFullscreen()
  }
})
</script>

<style lang="scss" scoped>
.hr-container {
  width: 100%;
  height: 100vh;
  overflow: hidden;
  position: relative;
}

.hr-fullscreen {
  position: fixed;
  top: 0;
  left: 0;
  z-index: 9999;
}

.hr-toolbar {
  position: absolute;
  top: 10px;
  right: 10px;
  z-index: 10;
  display: flex;
  gap: 10px;
}

.hr-fullscreen-btn {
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

.hr-iframe {
  width: 100%;
  height: 100%;
}
</style>