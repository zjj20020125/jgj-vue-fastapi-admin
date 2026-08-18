<template>
  <CommonPage show-footer title="处理中NCR详情" title-center>
    <template #action>
      <NButton type="info" @click="refreshData">
        <TheIcon icon="material-symbols:refresh" :size="18" class="mr-2" />刷新
      </NButton>
    </template>
    
    <n-result status="404" title="页面建设中" description="处理中NCR详情页面正在开发中...">
      <template #footer>
        <n-button @click="goBack">返回概览</n-button>
      </template>
    </n-result>
  </CommonPage>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { NButton, NResult } from 'naive-ui'
import CommonPage from '@/components/page/CommonPage.vue'
import TheIcon from '@/components/icon/TheIcon.vue'

const router = useRouter()

function refreshData() {
  // 刷新数据逻辑
}

function goBack() {
  router.push('/quality/ncr-overview')
}
</script>