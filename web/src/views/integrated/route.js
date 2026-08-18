import Layout from '@/layout/index.vue'

export default {
  name: '综合管理',
  path: '/integrated',
  component: Layout,
  redirect: '/integrated/project',
  meta: {
    title: '综合管理',
    icon: 'material-symbols:dashboard-customize',
    order: 3,
  },
  children: [
    {
      path: 'project',
      component: () => import('@/views/integrated/index.vue'),
      name: 'IntegratedProject',
      meta: {
        title: '项目管理',
        icon: 'material-symbols:folder-open',
      },
    },
    {
      path: 'ncr',
      component: () => import('@/views/integrated/index.vue'),
      name: 'IntegratedNcr',
      meta: {
        title: 'NCR管理',
        icon: 'material-symbols:list-alt',
      },
    },
    {
      path: 'feedback',
      component: () => import('@/views/integrated/index.vue'),
      name: 'IntegratedFeedback',
      meta: {
        title: '客户反馈',
        icon: 'material-symbols:message-square',
      },
    },
  ],
}
