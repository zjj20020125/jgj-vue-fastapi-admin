/**
 * 处理外部链接的路由守卫
 * 当访问以 /external- 开头的路由时，重定向到实际的外部 URL
 */
export function createExternalLinkGuard(router) {
  router.beforeEach((to, from, next) => {
    // 检查是否是外部链接路由
    if (to.path && to.path.startsWith('/external-')) {
      // 获取实际的外部 URL（从 redirect 中）
      const externalUrl = to.redirect || to.meta?.externalUrl
      
      if (externalUrl && (externalUrl.startsWith('http://') || externalUrl.startsWith('https://'))) {
        // 在新窗口打开外部链接
        window.open(externalUrl, '_blank')
        // 返回上一页或首页
        return false
      }
    }
    
    next()
  })
}
