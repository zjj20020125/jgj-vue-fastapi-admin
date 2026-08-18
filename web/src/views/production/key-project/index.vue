<template>
  <div class="key-project-container">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>重点项目</span>
        </div>
      </template>
      
      <div class="content">
        <el-empty description="重点项目功能开发中..." />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'

// 这里可以添加重点项目的业务逻辑
const loading = ref(false)
</script>

<style scoped>
.key-project-container {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
  font-size: 16px;
}

.content {
  min-height: 400px;
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>
