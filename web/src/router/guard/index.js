import { createPageLoadingGuard } from './page-loading-guard'
import { createPageTitleGuard } from './page-title-guard'
import { createAuthGuard } from './auth-guard'
import { createExternalLinkGuard } from './external-link-guard'

export function setupRouterGuard(router) {
  createPageLoadingGuard(router)
  createAuthGuard(router)
  createExternalLinkGuard(router)  // 添加外部链接处理守卫
  createPageTitleGuard(router)
}
