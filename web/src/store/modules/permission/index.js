import { defineStore } from 'pinia'
import { shallowRef } from 'vue'
import { basicRoutes, vueModules } from '@/router/routes'
import Layout from '@/layout/index.vue'
import NestedLayout from '@/layout/NestedLayout.vue'
import api from '@/api'



// * 后端路由相关函数
// 根据后端传来数据构建出前端路由

function buildRoutes(routes = []) {
  const hiddenMenuNames = ['项目管理首页', 'NCR管理', '客户反馈']
  
  const vueModulesKeys = Object.keys(vueModules)
  
  function findComponent(component) {
    if (!component || !component.trim()) return null
    
    const comp = component.trim()
    
    if (comp.endsWith('.vue')) {
      const candidates = [
        `@/views${comp}`,
        `/src/views${comp}`,
        comp.startsWith('@') ? comp : `@${comp}`,
      ]
      for (const key of candidates) {
        if (vueModules[key]) return vueModules[key]
      }
    } else {
      const viewPath = comp.replace(/^\//, '')
      const candidates = [
        `@/views/${viewPath}/index.vue`,
        `/src/views/${viewPath}/index.vue`,
        `@/views${comp}/index.vue`,
        `/src/views${comp}/index.vue`,
        `@/views/${viewPath}.vue`,
        `/src/views/${viewPath}.vue`,
      ]
      for (const key of candidates) {
        if (vueModules[key]) return vueModules[key]
      }
      
      const foundKey = vueModulesKeys.find(k => 
        k.includes(viewPath) || k.includes(comp.replace(/\//g, '_'))
      )
      if (foundKey) return vueModules[foundKey]
    }
    
    return null
  }

  // 递归处理子菜单
  function processChildren(children) {
    if (!children || children.length === 0) return []
    
    return children
      .filter((child) => !hiddenMenuNames.includes(child.name))
      .map((child) => {
        const childIsExternalLink = child.path && (child.path.startsWith('http://') || child.path.startsWith('https://'))
        // catalog类型(组件为Layout)使用NestedLayout组件，支持多级嵌套
        const isLayoutComponent = child.component === 'Layout' || !child.component
        const componentPath = isLayoutComponent ? shallowRef(NestedLayout) : findComponent(child.component)
        
        let finalPath = child.path
        let childRedirect = undefined
        if (childIsExternalLink) {
          if (componentPath) {
            finalPath = child.name.toLowerCase().replace(/\s+/g, '-')
          } else {
            // 外部链接无组件时，创建内部路径并重定向到外部URL
            finalPath = `external-${child.name.toLowerCase().replace(/\s+/g, '-')}`
            childRedirect = child.path
          }
        } else if (finalPath && finalPath.startsWith('/')) {
          // 非外部链接的绝对路径改为相对路径，确保嵌套路由路径正确
          finalPath = finalPath.slice(1)
        }
        
        const childRoute = {
          name: child.name,
          path: finalPath,
          component: componentPath,
          isHidden: child.is_hidden,
          redirect: childRedirect || ((child.redirect && (child.redirect.startsWith('http://') || child.redirect.startsWith('https://'))) ? undefined : (child.redirect || undefined)),
          meta: {
            title: child.name,
            icon: child.icon,
            order: child.order,
            keepAlive: child.keepalive,
            originalComponent: child.component,
            externalUrl: childIsExternalLink ? child.path : undefined,
          },
          children: [],
        }
        
        // 递归处理子菜单的子菜单
        if (child.children && child.children.length > 0) {
          childRoute.children = processChildren(child.children)
        }
        
        return childRoute
      })
  }

  return routes
    .filter((e) => !hiddenMenuNames.includes(e.name))
    .map((e) => {
    const isExternalLink = e.path && (e.path.startsWith('http://') || e.path.startsWith('https://'))
    
    const route = {
      name: e.name,
      path: isExternalLink ? `/external-${e.name}` : e.path,
      component: shallowRef(Layout),
      isHidden: e.is_hidden,
      redirect: isExternalLink ? e.path : e.redirect,
      meta: {
        title: e.name,
        icon: e.icon,
        order: e.order,
        keepAlive: e.keepalive,
        originalComponent: e.component,
      },
      children: [],
    }

    if (e.children && e.children.length > 0) {
      route.children = processChildren(e.children)
    } else {
      const componentPath = findComponent(e.component)
      
      route.children.push({
        name: `${e.name}Default`,
        path: '',
        component: componentPath,
        isHidden: true,
        meta: {
          title: e.name,
          icon: e.icon,
          order: e.order,
          keepAlive: e.keepalive,
        },
      })
    }

    return route
  })
}

export const usePermissionStore = defineStore('permission', {
  state() {
    return {
      accessRoutes: [],
      accessApis: [],
    }
  },
  getters: {
    routes() {
      return basicRoutes.concat(this.accessRoutes)
    },
    menus() {
      return this.routes.filter((route) => route.name && !route.isHidden)
    },
    apis() {
      return this.accessApis
    },
  },
  actions: {
    async generateRoutes() {
      console.log('开始获取用户菜单...')
      try {
        const res = await api.getUserMenu() // 调用接口获取后端传来的菜单路由
        console.log('获取菜单成功:', res.data)
        this.accessRoutes = buildRoutes(res.data) // 处理成前端路由格式
        console.log('构建路由完成:', this.accessRoutes)
        return this.accessRoutes
      } catch (error) {
        console.error('获取用户菜单失败:', error)
        throw error
      }
    },
    async getAccessApis() {
      const res = await api.getUserApi()
      this.accessApis = res.data
      return this.accessApis
    },
    resetPermission() {
      this.$reset()
    },
  },
})
