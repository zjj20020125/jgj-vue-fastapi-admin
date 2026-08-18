export default {
  name: 'DepartmentIntro',
  path: 'department-intro',
  component: () => import('@/views/project_management/index.vue'),
  isHidden: false,
  meta: {
    title: '事业部介绍',
    icon: 'mdi:office-building',
    order: 6, // 设置排序，放在项目视图后面
    keepAlive: true,
  },
}
