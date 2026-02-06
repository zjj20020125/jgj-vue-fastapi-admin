<template>
  <CommonPage>
    <div class="p-20">
      <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
        <div class="rounded-8 p-20 bg-white shadow">
          <h3 class="text-lg font-bold mb-10">项目总览</h3>
          <div class="flex items-center justify-between">
            <div>
              <p class="text-32 font-bold text-primary">12</p>
              <p class="text-gray-500">总项目数</p>
            </div>
            <div class="p-10 rounded-full bg-primary bg-opacity-10">
              <TheIcon icon="material-symbols:work" :size="24" class="text-primary" />
            </div>
          </div>
        </div>
        
        <div class="rounded-8 p-20 bg-white shadow">
          <h3 class="text-lg font-bold mb-10">进行中</h3>
          <div class="flex items-center justify-between">
            <div>
              <p class="text-32 font-bold text-success">8</p>
              <p class="text-gray-500">进行中项目</p>
            </div>
            <div class="p-10 rounded-full bg-success bg-opacity-10">
              <TheIcon icon="material-symbols:play-circle" :size="24" class="text-success" />
            </div>
          </div>
        </div>
        
        <div class="rounded-8 p-20 bg-white shadow">
          <h3 class="text-lg font-bold mb-10">已完成</h3>
          <div class="flex items-center justify-between">
            <div>
              <p class="text-32 font-bold text-warning">3</p>
              <p class="text-gray-500">已完成项目</p>
            </div>
            <div class="p-10 rounded-full bg-warning bg-opacity-10">
              <TheIcon icon="material-symbols:check-circle" :size="24" class="text-warning" />
            </div>
          </div>
        </div>
        
        <div class="rounded-8 p-20 bg-white shadow">
          <h3 class="text-lg font-bold mb-10">逾期项目</h3>
          <div class="flex items-center justify-between">
            <div>
              <p class="text-32 font-bold text-error">1</p>
              <p class="text-gray-500">逾期项目</p>
            </div>
            <div class="p-10 rounded-full bg-error bg-opacity-10">
              <TheIcon icon="material-symbols:error" :size="24" class="text-error" />
            </div>
          </div>
        </div>
      </div>
      
      <div class="mt-20 rounded-8 p-20 bg-white shadow">
        <h3 class="text-lg font-bold mb-15">项目进度概览</h3>
        <div class="h-300">
          <!-- 这里可以放置图表或项目进度列表 -->
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div class="border rounded-4 p-10">
              <h4 class="font-bold mb-10">项目状态分布</h4>
              <div class="flex items-center justify-center h-200">
                <div class="text-center">
                  <div class="inline-block p-10 rounded-full bg-primary bg-opacity-10 mb-10">
                    <TheIcon icon="material-symbols:pie-chart" :size="40" class="text-primary" />
                  </div>
                  <p>项目状态分布图表</p>
                </div>
              </div>
            </div>
            
            <div class="border rounded-4 p-10">
              <h4 class="font-bold mb-10">近期项目活动</h4>
              <div class="h-160 overflow-y-auto">
                <div v-for="i in 5" :key="i" class="flex items-start pb-10 mb-10 border-b">
                  <div class="mr-10 mt-5">
                    <div class="w-8 h-8 rounded-full bg-primary flex items-center justify-center text-white text-sm">
                      {{ i }}
                    </div>
                  </div>
                  <div class="flex-1">
                    <p class="font-medium">项目更新 #{{ i }}</p>
                    <p class="text-sm text-gray-500">2023-01-{{ 10 + i }}</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </CommonPage>
</template>

<script setup>
import CommonPage from '@/components/page/CommonPage.vue'
import TheIcon from '@/components/icon/TheIcon.vue'
</script>