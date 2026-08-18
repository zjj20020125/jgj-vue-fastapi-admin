<template>
  <div class="project-management-container">
    <CommonPage show-footer title="项目管理">
      <div class="page-content">
        <div class="welcome-section">
          <h2>项目管理系统</h2>
          <p>欢迎使用新项目管理模块</p>
        </div>
        <div class="nav-cards">
          <div class="nav-card" @click="$router.push('/integrated/dashboard')">
            <div class="nav-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/>
              </svg>
            </div>
            <h3>项目总览</h3>
            <p>查看所有项目的统计概览</p>
          </div>
          <div class="nav-card" @click="$router.push('/project-management/list')">
            <div class="nav-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"/>
              </svg>
            </div>
            <h3>项目列表</h3>
            <p>浏览和管理所有项目</p>
          </div>
          <div class="nav-card" @click="$router.push('/project-management/main')">
            <div class="nav-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"/>
              </svg>
            </div>
            <h3>项目详情</h3>
            <p>查看项目详细信息</p>
          </div>
        </div>
      </div>
    </CommonPage>
  </div>
</template>

<script setup>
import CommonPage from '@/components/page/CommonPage.vue'
</script>

<style scoped>
.project-management-container {
  min-height: calc(100vh - 60px);
  background: #f5f7fa;
}

.page-content {
  padding: 30px;
}

.welcome-section {
  margin-bottom: 30px;
}

.welcome-section h2 {
  font-size: 28px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 8px;
}

.welcome-section p {
  font-size: 14px;
  color: #6b7280;
  margin: 0;
}

.nav-cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.nav-card {
  background: #fff;
  border-radius: 16px;
  padding: 24px;
  cursor: pointer;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  transition: transform 0.2s, box-shadow 0.2s;
  text-align: center;
}

.nav-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.nav-icon {
  width: 64px;
  height: 64px;
  border-radius: 16px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 16px;
  color: #fff;
}

.nav-icon svg {
  width: 32px;
  height: 32px;
  stroke-width: 2;
}

.nav-card h3 {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 8px;
}

.nav-card p {
  font-size: 13px;
  color: #6b7280;
  margin: 0;
}

@media (max-width: 900px) {
  .nav-cards {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 600px) {
  .nav-cards {
    grid-template-columns: 1fr;
  }
}
</style>