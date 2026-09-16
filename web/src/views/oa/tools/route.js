export default {
  name: 'OATools',
  path: 'tools',
  component: () => import('@/views/oa/tools/index.vue'),
  isHidden: false,
  redirect: '/oa/tools', // 默认显示工具列表
  meta: {
    title: '办公文档处理工具',
    icon: 'carbon:document',
    order: 3, // 设置在流程查询后面
    keepAlive: false,
  },
  children: [
    // PDF 工具类
    {
      name: 'OAToolsPDFMergeSplit',
      path: 'pdf-merge-split',
      component: () => import('@/views/oa/tools/pages/pdf-merge-split.vue'),
      isHidden: true,
      meta: {
        title: 'PDF 合并/拆分',
        keepAlive: false,
      },
    },
    {
      name: 'OAToolsPDFCompress',
      path: 'pdf-compress',
      component: () => import('@/views/oa/tools/pages/pdf-compress.vue'),
      isHidden: true,
      meta: {
        title: 'PDF 压缩',
        keepAlive: false,
      },
    },
    {
      name: 'OAToolsPDFConvert',
      path: 'pdf-convert',
      component: () => import('@/views/oa/tools/pages/pdf-convert.vue'),
      isHidden: true,
      meta: {
        title: 'PDF 格式互转',
        keepAlive: false,
      },
    },
    {
      name: 'OAToolsPDFEncrypt',
      path: 'pdf-encrypt',
      component: () => import('@/views/oa/tools/pages/pdf-encrypt.vue'),
      isHidden: true,
      meta: {
        title: 'PDF 加密水印',
        keepAlive: false,
      },
    },
    // Word 工具类
    {
      name: 'OAToolsWordConvert',
      path: 'word-convert',
      component: () => import('@/views/oa/tools/pages/word-convert.vue'),
      isHidden: true,
      meta: {
        title: 'Word 格式转换',
        keepAlive: false,
      },
    },
    {
      name: 'OAToolsWordDiff',
      path: 'word-diff',
      component: () => import('@/views/oa/tools/pages/word-diff.vue'),
      isHidden: true,
      meta: {
        title: '文档差异对比',
        keepAlive: false,
      },
    },
    // Excel 工具类
    {
      name: 'OAToolsBomProcess',
      path: 'bom-process',
      component: () => import('@/views/oa/tools/pages/bom-process.vue'),
      isHidden: true,
      meta: {
        title: 'BOM 表处理',
        keepAlive: false,
      },
    },
    {
      name: 'OAToolsExcelProcess',
      path: 'excel-process',
      component: () => import('@/views/oa/tools/pages/excel-process.vue'),
      isHidden: true,
      meta: {
        title: 'CSV/Excel 处理',
        keepAlive: false,
      },
    },
    {
      name: 'OAToolsExcelStats',
      path: 'excel-stats',
      component: () => import('@/views/oa/tools/pages/excel-stats.vue'),
      isHidden: true,
      meta: {
        title: '数据统计分析',
        keepAlive: false,
      },
    },
    // 通用工具类
    {
      name: 'OAToolsPPTGuide',
      path: 'ppt-guide',
      component: () => import('@/views/oa/tools/pages/ppt-guide.vue'),
      isHidden: true,
      meta: {
        title: 'PPT 转换指南',
        keepAlive: false,
      },
    },
    {
      name: 'OAToolsTextProcess',
      path: 'text-process',
      component: () => import('@/views/oa/tools/pages/text-process.vue'),
      isHidden: true,
      meta: {
        title: '文本批量处理',
        keepAlive: false,
      },
    },
    {
      name: 'OAToolsFileInfo',
      path: 'file-info',
      component: () => import('@/views/oa/tools/pages/file-info.vue'),
      isHidden: true,
      meta: {
        title: '文件信息查看',
        keepAlive: false,
      },
    },
    {
      name: 'OAToolsImageProcess',
      path: 'image-process',
      component: () => import('@/views/oa/tools/pages/image-process.vue'),
      isHidden: true,
      meta: {
        title: '图片处理',
        keepAlive: false,
      },
    },
    // PDF 扩展工具类
    {
      name: 'OAToolsPDFExtractText',
      path: 'pdf-extract-text',
      component: () => import('@/views/oa/tools/pages/pdf-extract-text.vue'),
      isHidden: true,
      meta: {
        title: 'PDF 文本提取',
        keepAlive: false,
      },
    },
    {
      name: 'OAToolsPDFExtractImages',
      path: 'pdf-extract-images',
      component: () => import('@/views/oa/tools/pages/pdf-extract-images.vue'),
      isHidden: true,
      meta: {
        title: 'PDF 图片提取',
        keepAlive: false,
      },
    },
    {
      name: 'OAToolsPDFRotate',
      path: 'pdf-rotate',
      component: () => import('@/views/oa/tools/pages/pdf-rotate.vue'),
      isHidden: true,
      meta: {
        title: 'PDF 页面旋转',
        keepAlive: false,
      },
    },
    {
      name: 'OAToolsPDFMetadata',
      path: 'pdf-metadata',
      component: () => import('@/views/oa/tools/pages/pdf-metadata.vue'),
      isHidden: true,
      meta: {
        title: 'PDF 元数据编辑',
        keepAlive: false,
      },
    },
    // Word 扩展工具类
    {
      name: 'OAToolsWordMerge',
      path: 'word-merge',
      component: () => import('@/views/oa/tools/pages/word-merge.vue'),
      isHidden: true,
      meta: {
        title: 'Word 文档合并',
        keepAlive: false,
      },
    },
    // Excel 扩展工具类
    {
      name: 'OAToolsExcelMerge',
      path: 'excel-merge',
      component: () => import('@/views/oa/tools/pages/excel-merge.vue'),
      isHidden: true,
      meta: {
        title: 'Excel 文件合并',
        keepAlive: false,
      },
    },
    // 通用工具扩展
    {
      name: 'OAToolsImageOCR',
      path: 'image-ocr',
      component: () => import('@/views/oa/tools/pages/image-ocr.vue'),
      isHidden: true,
      meta: {
        title: '图片 OCR 识别',
        keepAlive: false,
      },
    },
    {
      name: 'OAToolsJSONFormat',
      path: 'json-format',
      component: () => import('@/views/oa/tools/pages/json-format.vue'),
      isHidden: true,
      meta: {
        title: 'JSON 格式化',
        keepAlive: false,
      },
    },
  ],
}
