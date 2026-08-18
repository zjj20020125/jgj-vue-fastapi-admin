export default {
  path: 'dashboard',
  name: 'OADashboard',
  component: () => import('./index.vue'),
  meta: {
    title: '数据看板',
    icon: 'mdi:chart-box',
    parentPath: '/oa', // 指定父级路径
  },
}
