import Layout from '@/layout/index.vue'

export default {
  name: '质量管理详情',
  path: '/quality/ncr-details',
  component: Layout,
  redirect: '/quality/ncr-details/total',
  meta: {
    title: 'NCR详情',
    icon: 'material-symbols:analytics',
    order: 3,
  },
  children: [
    {
      path: 'total',
      component: () => import('@/views/quality/ncr-details/total.vue'),
      name: 'NcrTotalDetails',
      meta: {
        title: '总NCR数量详情',
        icon: 'material-symbols:format-list-numbered',
      },
    },
    {
      path: 'reviewing',
      component: () => import('@/views/quality/ncr-details/reviewing.vue'),
      name: 'NcrReviewingDetails',
      meta: {
        title: '评审中NCR详情',
        icon: 'material-symbols:rate-review',
      },
    },
    {
      path: 'processing',
      component: () => import('@/views/quality/ncr-details/processing.vue'),
      name: 'NcrProcessingDetails',
      meta: {
        title: '处理中NCR详情',
        icon: 'material-symbols:settings',
      },
    },
    {
      path: 'completion',
      component: () => import('@/views/quality/ncr-details/completion.vue'),
      name: 'NcrCompletionDetails',
      meta: {
        title: '完成率详情',
        icon: 'material-symbols:check-circle',
      },
    },
  ],
}