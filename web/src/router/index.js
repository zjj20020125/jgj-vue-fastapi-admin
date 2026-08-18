import { createRouter, createWebHistory, createWebHashHistory } from 'vue-router'
import { setupRouterGuard } from './guard'
import { basicRoutes, EMPTY_ROUTE, NOT_FOUND_ROUTE } from './routes'
import { getToken, isNullOrWhitespace } from '@/utils'
import { useUserStore, usePermissionStore } from '@/store'

const isHash = import.meta.env.VITE_USE_HASH === 'true'
export const router = createRouter({
  history: isHash ? createWebHashHistory('/') : createWebHistory('/'),
  routes: basicRoutes,
  scrollBehavior: () => ({ left: 0, top: 0 }),
})

export async function setupRouter(app) {
  await addDynamicRoutes()
  setupRouterGuard(router)
  app.use(router)
}

export async function resetRouter() {
  const basicRouteNames = getRouteNames(basicRoutes)
  router.getRoutes().forEach((route) => {
    const name = route.name
    if (!basicRouteNames.includes(name)) {
      router.removeRoute(name)
    }
  })
}

export async function addDynamicRoutes() {
  const token = getToken()
  console.log('开始加载动态路由，token存在:', !!token)

  // 没有token情况
  if (isNullOrWhitespace(token)) {
    console.warn('未检测到token，添加空路由')
    router.addRoute(EMPTY_ROUTE)
    return
  }
  
  // 有token的情况
  const userStore = useUserStore()
  const permissionStore = usePermissionStore()
  
  try {
    console.log('获取用户信息...')
    if (!userStore.userId) {
      const userInfoResult = await userStore.getUserInfo()
      // 如果获取用户信息失败且是认证错误，直接返回
      if (userInfoResult && userInfoResult.code === 401) {
        console.warn('用户信息获取失败，认证错误')
        return
      }
    }
    
    console.log('生成路由配置...')
    const accessRoutes = await permissionStore.generateRoutes()
    
    console.log('获取API权限...')
    await permissionStore.getAccessApis()
    
    console.log('添加路由到路由器...')
    accessRoutes.forEach((route) => {
      if (!router.hasRoute(route.name)) {
        router.addRoute(route)
        console.log('已添加路由:', route.name)
      }
    })
    
    if (router.hasRoute(EMPTY_ROUTE.name)) {
      router.removeRoute(EMPTY_ROUTE.name)
      console.log('移除空路由')
    }
    
    router.addRoute(NOT_FOUND_ROUTE)
    console.log('动态路由加载完成')
  } catch (error) {
    console.error('动态路由加载失败:', error)
    console.error('错误详情:', {
      message: error.message,
      code: error.code,
      stack: error.stack
    })
    
    // 只有在确实是认证问题时才登出
    if (error.code === 401) {
      console.warn('认证失败，执行登出')
      await userStore.logout()
      return // 不抛出错误，避免影响应用启动
    }
    
    // 对于其他错误，添加基础路由确保应用可以正常使用
    router.addRoute(NOT_FOUND_ROUTE)
    console.warn('路由加载出现非认证错误，已添加基础路由')
    // 不抛出错误，让应用继续运行
  }
}

export function getRouteNames(routes) {
  return routes.map((route) => getRouteName(route)).flat(1)
}

function getRouteName(route) {
  const names = [route.name]
  if (route.children && route.children.length) {
    names.push(...route.children.map((item) => getRouteName(item)).flat(1))
  }
  return names
}