import i18n from '~/i18n'
const { t } = i18n.global

const Layout = () => import('@/layout/index.vue')

export const basicRoutes = [
  {
    path: '/',
    redirect: '/workbench', // 默认跳转到首页
    meta: { order: 0 },
  },
  // 综合管理 - 静态路由（不依赖后端）
  {
    name: '综合管理',
    path: '/integrated',
    component: Layout,
    redirect: '/integrated/dashboard',
    isHidden: true,  // 隐藏在侧边栏
    meta: {
      title: '综合管理',
      icon: 'material-symbols:dashboard-customize',
      order: 3,
    },
    children: [
      {
        path: 'dashboard',
        component: () => import('@/views/project_management/dashboard/index.vue'),
        name: 'ProjectDashboard',
        meta: {
          title: '项目总览',
          icon: 'material-symbols:dashboard',
        },
      },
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
  },

  // iframe嵌入页面路由
  {
    name: 'HomePage',
    path: '/homepage',
    component: () => import('@/views/project_management/index.vue'),
    isHidden: true,  // 隐藏在侧边栏
    meta: {
      title: '项目管理首页',
    },
  },
  {
    name: 'NcrEnhanced',
    path: '/ncr-enhanced',
    component: () => import('@/views/quality/ncr-overview/NcrEnhancedDashboard.vue'),
    isHidden: true,  // 隐藏在侧边栏
    meta: {
      title: 'NCR管理',
    },
  },
  {
    name: 'CustomerFeedback',
    path: '/customer-feedback',
    component: () => import('@/views/quality/customer-feedback/index.vue'),
    isHidden: true,  // 隐藏在侧边栏
    meta: {
      title: '客户反馈',
    },
  },
  {
    name: t('views.workbench.label_workbench'),
    path: '/workbench',
    component: Layout,
    children: [
      {
        path: '',
        component: () => import('@/views/workbench/index.vue'),
        name: `${t('views.workbench.label_workbench')}Default`,
        meta: {
          title: t('views.workbench.label_workbench'),
          icon: 'icon-park-outline:workbench',
          affix: true,
        },
      },
    ],
    meta: { order: 1 },
  },
  {
    name: 'BigScreen',
    path: '/bigscreen',
    component: () => import('@/views/bigscreen/index.vue'),
    isHidden: true,
    meta: {
      title: '数据大屏',
      icon: 'material-symbols:dashboard-customize',
    },
  },
  {
    name: t('views.profile.label_profile'),
    path: '/profile',
    component: Layout,
    isHidden: true,
    children: [
      {
        path: '',
        component: () => import('@/views/profile/index.vue'),
        name: `${t('views.profile.label_profile')}Default`,
        meta: {
          title: t('views.profile.label_profile'),
          icon: 'user',
          affix: true,
        },
      },
    ],
    meta: { order: 99 },
  },
  {
    name: 'ErrorPage',
    path: '/error-page',
    component: Layout,
    redirect: '/error-page/404',
    isHidden: true,
    meta: {
      title: t('views.errors.label_error'),
      icon: 'mdi:alert-circle-outline',
      order: 99,
    },
    children: [
      {
        name: 'ERROR-401',
        path: '401',
        component: () => import('@/views/error-page/401.vue'),
        meta: {
          title: '401',
          icon: 'material-symbols:authenticator',
        },
      },
      {
        name: 'ERROR-403',
        path: '403',
        component: () => import('@/views/error-page/403.vue'),
        meta: {
          title: '403',
          icon: 'solar:forbidden-circle-line-duotone',
        },
      },
      {
        name: 'ERROR-404',
        path: '404',
        component: () => import('@/views/error-page/404.vue'),
        meta: {
          title: '404',
          icon: 'tabler:error-404',
        },
      },
      {
        name: 'ERROR-500',
        path: '500',
        component: () => import('@/views/error-page/500.vue'),
        meta: {
          title: '500',
          icon: 'clarity:rack-server-outline-alerted',
        },
      },
    ],
  },
  {
    name: '403',
    path: '/403',
    component: () => import('@/views/error-page/403.vue'),
    isHidden: true,
  },
  {
    name: '404',
    path: '/404',
    component: () => import('@/views/error-page/404.vue'),
    isHidden: true,
  },
  {
    name: 'Login',
    path: '/login',
    component: () => import('@/views/login/index.vue'),
    isHidden: true,
    meta: {
      title: '登录页',
    },
  },
  // 双流一致 - 生产异常管理
  {
    name: 'Shuangliu',
    path: '/shuangliu',
    component: Layout,
    redirect: '/shuangliu/index',
    isHidden: true,
    meta: {
      title: '双流一致',
      icon: 'material-symbols:activity',
      order: 28,
    },
    children: [
      {
        path: 'index',
        component: () => import('@/views/shuangliu/index.vue'),
        name: 'ShuangliuIndex',
        meta: {
          title: '双流一致',
          icon: 'material-symbols:dashboard',
        },
      },
      {
        path: 'sections/:type',
        component: () => import('@/views/shuangliu/sections/detail.vue'),
        name: 'ShuangliuSectionDetail',
        meta: {
          title: '版块详情',
          icon: 'material-symbols:table-chart',
        },
      },
    ],
  },
  // 项目分类详情页 - 作为项目总览的子路由
  {
    name: 'ProjectCategoryDetail',
    path: '/project-category-detail/:status',
    component: () => import('@/layout/index.vue'),
    isHidden: true,
    meta: {
      title: '项目分类详情',
      icon: 'material-symbols:list-alt',
      keepAlive: true,
    },
    children: [
      {
        path: '',
        component: () => import('@/views/project_management/main/index.vue'),
        name: 'ProjectCategoryDetailDefault',
        meta: {
          title: '项目分类详情',
          icon: 'material-symbols:list-alt',
          keepAlive: true,
        },
      },
    ],
  },
  // 项目视图页面 - 包含子路由
  {
    name: 'ProjectViews',
    path: '/new-project-views',
    component: Layout,
    redirect: '/new-project-views/index',
    isHidden: true,
    meta: {
      title: '项目视图',
      icon: 'material-symbols:table-chart',
      order: 5,
    },
    children: [
      {
        name: 'ProjectViewsIndex',
        path: 'index',
        component: () => import('@/views/project_management/list/index.vue'),
        meta: {
          title: '项目视图',
          icon: 'material-symbols:table-chart',
          affix: true,
        },
      },
      {
        name: 'ProjectStatusDetail',
        path: 'status-detail/:status',
        component: () => import('@/views/project_management/main/index.vue'),
        meta: {
          title: '项目分类详情',
          icon: 'material-symbols:list-alt',
          keepAlive: true,
        },
      },
    ],
  },
  // 办公文档处理工具 - 静态路由（不依赖后端菜单）
  {
    name: 'OATools',
    path: '/oa/tools',
    component: Layout,
    redirect: '/oa/tools',
    isHidden: true,  // 隐藏在侧边栏，通过主页卡片访问
    meta: {
      title: '办公文档处理工具',
      icon: 'carbon:document',
    },
    children: [
      {
        name: 'OAToolsIndex',
        path: '',
        component: () => import('@/views/oa/tools/index.vue'),
        meta: {
          title: '工具列表',
          icon: 'carbon:document',
        },
      },
      // 技术工具类
      {
        name: 'OAToolsBomProcess',
        path: 'bom-process',
        component: () => import('@/views/oa/tools/pages/bom-process.vue'),
        meta: {
          title: 'BOM 表处理',
        },
      },
      // PDF 工具类
      {
        name: 'OAToolsPDFMergeSplit',
        path: 'pdf-merge-split',
        component: () => import('@/views/oa/tools/pages/pdf-merge-split.vue'),
        meta: {
          title: 'PDF 合并/拆分',
        },
      },
      {
        name: 'OAToolsPDFCompress',
        path: 'pdf-compress',
        component: () => import('@/views/oa/tools/pages/pdf-compress.vue'),
        meta: {
          title: 'PDF 压缩',
        },
      },
      {
        name: 'OAToolsPDFConvert',
        path: 'pdf-convert',
        component: () => import('@/views/oa/tools/pages/pdf-convert.vue'),
        meta: {
          title: 'PDF 格式互转',
        },
      },
      {
        name: 'OAToolsPDFEncrypt',
        path: 'pdf-encrypt',
        component: () => import('@/views/oa/tools/pages/pdf-encrypt.vue'),
        meta: {
          title: 'PDF 加密水印',
        },
      },
      // Word 工具类
      {
        name: 'OAToolsWordConvert',
        path: 'word-convert',
        component: () => import('@/views/oa/tools/pages/word-convert.vue'),
        meta: {
          title: 'Word 格式转换',
        },
      },
      {
        name: 'OAToolsWordDiff',
        path: 'word-diff',
        component: () => import('@/views/oa/tools/pages/word-diff.vue'),
        meta: {
          title: '文档差异对比',
        },
      },
      // Excel 工具类
      {
        name: 'OAToolsExcelProcess',
        path: 'excel-process',
        component: () => import('@/views/oa/tools/pages/excel-process.vue'),
        meta: {
          title: 'CSV/Excel 处理',
        },
      },
      {
        name: 'OAToolsExcelStats',
        path: 'excel-stats',
        component: () => import('@/views/oa/tools/pages/excel-stats.vue'),
        meta: {
          title: '数据统计分析',
        },
      },
      // 通用工具类
      {
        name: 'OAToolsPPTGuide',
        path: 'ppt-guide',
        component: () => import('@/views/oa/tools/pages/ppt-guide.vue'),
        meta: {
          title: 'PPT 转换指南',
        },
      },
      {
        name: 'OAToolsTextProcess',
        path: 'text-process',
        component: () => import('@/views/oa/tools/pages/text-process.vue'),
        meta: {
          title: '文本批量处理',
        },
      },
      {
        name: 'OAToolsFileInfo',
        path: 'file-info',
        component: () => import('@/views/oa/tools/pages/file-info.vue'),
        meta: {
          title: '文件信息查看',
        },
      },
      {
        name: 'OAToolsImageProcess',
        path: 'image-process',
        component: () => import('@/views/oa/tools/pages/image-process.vue'),
        meta: {
          title: '图片处理',
        },
      },
    ],
  },
]

export const NOT_FOUND_ROUTE = {
  name: 'NotFound',
  path: '/:pathMatch(.*)*',
  redirect: '/404',
  isHidden: true,
}

export const EMPTY_ROUTE = {
  name: 'Empty',
  path: '/:pathMatch(.*)*',
  component: null,
}

const modules = import.meta.glob('@/views/**/route.js', { eager: true })
const asyncRoutes = []
Object.keys(modules).forEach((key) => {
  asyncRoutes.push(modules[key].default)
})

// 加载 views 下所有 .vue 文件
const vueModules = import.meta.glob('@/views/**/*.vue')

export { asyncRoutes, vueModules }
