import toolsRoute from './tools/route.js'

export default {
  name: 'OAManagement',
  path: '/oa',
  component: () => import('@/views/oa/index.vue'),
  isHidden: false,
  redirect: '/oa/dashboard', // 默认跳转到数据看板
  meta: {
    title: 'OA 管理',
    icon: 'carbon:gui-management',
    order: 3,
    keepAlive: false,
  },
  children: [
    {
      name: 'OADashboard',
      path: 'dashboard',
      component: () => import('./dashboard/index.vue'),
      isHidden: false,
      meta: {
        title: '数据看板',
        icon: 'mdi:chart-box',
        keepAlive: false,
      },
    },
    // 办公文档处理工具
    {
      name: toolsRoute.name,
      path: 'tools',
      component: toolsRoute.component,
      redirect: toolsRoute.redirect,
      isHidden: toolsRoute.isHidden,
      meta: toolsRoute.meta,
      children: toolsRoute.children,
    },
  ],
}
