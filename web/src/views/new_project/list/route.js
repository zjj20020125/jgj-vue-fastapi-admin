export default {
  name: 'ProjectStatusSubtasksDetail',
  path: '/new_project/list/status/:status',
  component: () => import('@/views/project_management/main/index.vue'),
  isHidden: true,
  meta: {
    title: '项目状态子任务详情',
    icon: 'material-symbols:list-alt',
    keepAlive: true, // 开启缓存
  },
}
