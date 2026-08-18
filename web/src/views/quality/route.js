import Layout from '@/layout/index.vue'

export default {
  name: '质量管理',
  path: '/quality',
  component: Layout,
  redirect: '/quality/ncr-overview',
  meta: {
    title: '质量管理',
    icon: 'material-symbols:monitor-heart',
    order: 4,
  },
  children: [
    {
      path: 'ncr-overview',
      component: () => import('@/views/quality/ncr-overview/index.vue'),
      name: 'NcrOverview',
      meta: {
        title: 'NCR总览',
        icon: 'material-symbols:overview',
      },
    },
    {
      path: 'ncr-management',
      component: () => import('@/views/quality/ncr-management/index.vue'),
      name: 'NcrManagement',
      meta: {
        title: 'NCR管理',
        icon: 'material-symbols:list-alt',
      },
    },
    {
      path: 'document-upload',
      component: () => import('@/views/quality/document-upload/index.vue'),
      name: 'DocumentUpload',
      meta: {
        title: '文件上传',
        icon: 'material-symbols:upload-file',
      },
    },
    {
      path: 'quality-issue',
      component: () => import('@/views/quality/quality-issue/index.vue'),
      name: 'QualityIssue',
      meta: {
        title: '质量问题跟踪',
        icon: 'material-symbols:bug-report',
      },
    },
  ],
}