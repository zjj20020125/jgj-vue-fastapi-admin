export default {
  name: 'Tools',
  path: 'tools',
  component: () => import('@/views/project_management/index.vue'),
  isHidden: false,
  meta: {
    title: '辅助工具',
    icon: 'mdi:tools',
    order: 7, // 设置在事业部介绍后面
    keepAlive: true,
  },
}
