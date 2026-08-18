const routes = [
  {
    name: 'ProjectCategoryDetail',
    path: '/project-category-detail/:status',
    component: () => import('@/views/project_management/main/index.vue'),
    isHidden: true,
    meta: {
      title: '项目分类详情',
      icon: 'material-symbols:list-alt',
      keepAlive: true, // 开启缓存
    },
  },
  {
    name: 'ProjectProgressDetail',
    path: '/project-progress-detail',
    component: () => import('@/views/project_management/list/index.vue'),
    isHidden: false,
    meta: {
      title: '项目进度明细表',
      icon: 'material-symbols:table-chart',
      keepAlive: true, // 开启缓存
    },
  },
  {
    name: 'ProjectDetail',
    path: '/project-detail/:id',
    component: () => import('@/views/project_management/list/index.vue'),
    isHidden: true,
    meta: {
      title: '项目详情',
      icon: 'material-symbols:description',
      keepAlive: true,
    },
  }
]

export default routes
