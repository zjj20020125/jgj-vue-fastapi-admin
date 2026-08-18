<script setup>
import { ref, onMounted } from 'vue'

const targetUrl = 'https://172.16.10.73:11901/static/dataCenter/DataDisplay.html'
const iframeSrc = ref('')
const iframeLoaded = ref(false)

const openInNewTab = () => {
  window.open(targetUrl, '_blank', 'noopener,noreferrer')
}

onMounted(() => {
  // 通过后端代理访问，规避HTTPS证书不匹配问题
  iframeSrc.value = '/api/v1/agv-proxy/static/dataCenter/DataDisplay.html'
})
</script>

<template>
  <div class="agv-container">
    <div class="agv-header">
      <div class="header-left">
        <h1 class="page-title">AGV管理</h1>
        <p class="page-subtitle">AGV数据监控大屏</p>
      </div>
      <button class="open-btn" @click="openInNewTab">
        在新标签打开
      </button>
    </div>
    <div class="iframe-wrapper">
      <div v-if="!iframeLoaded" class="loading-mask">
        <div class="loading-spinner"></div>
        <p class="loading-text">正在加载大屏...</p>
      </div>
      <iframe
        v-if="iframeSrc"
        :src="iframeSrc"
        class="agv-iframe"
        frameborder="0"
        allowfullscreen
        @load="iframeLoaded = true"
      ></iframe>
    </div>
  </div>
</template>

<style scoped>
.agv-container {
  padding: 16px;
  height: calc(100vh - 100px);
  display: flex;
  flex-direction: column;
}

.agv-header {
  margin-bottom: 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-left {
  display: flex;
  flex-direction: column;
}

.page-title {
  font-size: 22px;
  font-weight: 600;
  color: #333;
  margin: 0 0 4px 0;
}

.page-subtitle {
  font-size: 13px;
  color: #888;
  margin: 0;
}

.open-btn {
  padding: 8px 16px;
  background: #fff;
  color: #409eff;
  border: 1px solid #409eff;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
}

.open-btn:hover {
  background: #409eff;
  color: #fff;
}

.iframe-wrapper {
  position: relative;
  flex: 1;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  overflow: hidden;
}

.agv-iframe {
  width: 100%;
  height: 100%;
  display: block;
  border: none;
}

.loading-mask {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.9);
  z-index: 10;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 3px solid #e0e0e0;
  border-top-color: #409eff;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
  margin-bottom: 12px;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.loading-text {
  color: #666;
  font-size: 14px;
}
</style>
