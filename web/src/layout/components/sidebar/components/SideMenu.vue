<template>
  <n-menu
    ref="menu"
    class="side-menu"
    accordion
    :indent="18"
    :collapsed-icon-size="22"
    :collapsed-width="64"
    :options="menuOptions"
    :node-props="nodeProps"
    :value="activeKey"
    @update:value="handleMenuSelect"
  />
</template>

<script setup>
import { usePermissionStore, useAppStore } from '@/store'
import { renderCustomIcon, renderIcon, isExternal } from '@/utils'

const router = useRouter()
const curRoute = useRoute()
const permissionStore = usePermissionStore()
const appStore = useAppStore()

const activeKey = computed(() => curRoute.meta?.activeMenu || curRoute.name)

const externalUrlMap = {
  '项目总览': 'http://172.16.33.192:3000/homepage',
  'NCR总览': 'http://172.16.33.192:3000/ncr-enhanced',
}

// 需要高亮浅蓝色背景的重要模块（一级菜单）
const HIGHLIGHT_MODULES = [
  '工艺管理',
  '质量管理',
  '经营管理',
  '财务管理',
  '营销管理',
  '制造管理',
]

const menuOptions = computed(() => {
  return permissionStore.menus.map((item) => getMenuItem(item)).sort((a, b) => a.order - b.order)
})

const menu = ref(null)
watch(curRoute, async () => {
  await nextTick()
  menu.value?.showOption()
})

function resolvePath(basePath, path) {
  if (isExternal(path)) return path
  return (
    '/' +
    [basePath, path]
      .filter((path) => !!path && path !== '/')
      .map((path) => path.replace(/(^\/)|(\/$)/g, ''))
      .join('/')
  )
}

function getMenuItem(route, basePath = '') {
  let itemPath = route.path
  
  if (externalUrlMap[route.name]) {
    itemPath = externalUrlMap[route.name]
  } else if (route.meta?.externalUrl) {
    itemPath = route.meta.externalUrl
  }
  
  let menuItem = {
    label: (route.meta && route.meta.title) || route.name,
    key: route.name,
    path: resolvePath(basePath, itemPath),
    icon: getIcon(route.meta),
    order: route.meta?.order || 0,
  }

  // 一级重要模块标记高亮 class（通过 nodeProps 注入到 DOM）
  const menuTitle = (route.meta && route.meta.title) || route.name
  if (!basePath && HIGHLIGHT_MODULES.includes(menuTitle)) {
    menuItem.highlightModule = true
  }

  const visibleChildren = route.children
    ? route.children.filter((item) => item.name && !item.isHidden)
    : []

  if (!visibleChildren.length) return menuItem

  // 如果只有一个子路由且父菜单是 Layout 组件，则保持父子结构
  if (visibleChildren.length === 1 && route.meta?.originalComponent === 'Layout') {
    // 保持父菜单结构，不合并子菜单
    menuItem.children = visibleChildren
      .map((item) => getMenuItem(item, menuItem.path))
      .sort((a, b) => a.order - b.order)
  } else if (visibleChildren.length === 1) {
    const singleRoute = visibleChildren[0]
    let singlePath = singleRoute.path
    if (externalUrlMap[singleRoute.name]) {
      singlePath = externalUrlMap[singleRoute.name]
    } else if (singleRoute.meta?.externalUrl) {
      singlePath = singleRoute.meta.externalUrl
    }
    menuItem = {
      ...menuItem,
      label: singleRoute.meta?.title || singleRoute.name,
      key: singleRoute.name,
      path: resolvePath(menuItem.path, singlePath),
      icon: getIcon(singleRoute.meta),
    }
    const visibleItems = singleRoute.children
      ? singleRoute.children.filter((item) => item.name && !item.isHidden)
      : []

    if (visibleItems.length === 1) {
      menuItem = getMenuItem(visibleItems[0], menuItem.path)
    } else if (visibleItems.length > 1) {
      menuItem.children = visibleItems
        .map((item) => getMenuItem(item, menuItem.path))
        .sort((a, b) => a.order - b.order)
    }
  } else {
    menuItem.children = visibleChildren
      .map((item) => getMenuItem(item, menuItem.path))
      .sort((a, b) => a.order - b.order)
  }
  return menuItem
}

function getIcon(meta) {
  if (meta?.customIcon) return renderCustomIcon(meta.customIcon, { size: 18 })
  if (meta?.icon) return renderIcon(meta.icon, { size: 18 })
  return null
}

// 为重要模块菜单项注入高亮 class
function nodeProps(option) {
  if (option.highlightModule) {
    return { class: 'menu-item-highlight' }
  }
  return {}
}

function handleMenuSelect(key, item) {
  let targetPath = item.path
  
  if (isExternal(targetPath)) {
    window.open(targetPath)
  } else {
    if (targetPath === curRoute.path) {
      appStore.reloadPage()
    } else {
      router.push(targetPath)
    }
  }
}
</script>

<style lang="scss">
.side-menu:not(.n-menu--collapsed) {
  .n-menu-item-content {
    &::before {
      left: 5px;
      right: 5px;
    }
    &.n-menu-item-content--selected,
    &:hover {
      &::before {
        border-left: 4px solid var(--primary-color);
      }
    }
  }

  /* 菜单项文字大小统一 */
  .n-menu-item-content .n-menu-item-content-header {
    font-size: 14px;
  }

  /* 子菜单字体大小与一级菜单保持一致 */
  .n-submenu .n-menu-item-content .n-menu-item-content-header {
    font-size: 14px;
  }

  /* 重要模块一级菜单高亮 - 浅蓝色背景 */
  .menu-item-highlight {
    background-color: #e3f2fd !important;
    border-radius: 6px;
    margin: 2px 0;
    font-weight: 600;

    &:hover {
      background-color: #bbdefb !important;
    }

    &.n-menu-item-content--selected,
    &.n-menu-item-content--child-active {
      background-color: #bbdefb !important;
      &::before {
        border-left: 4px solid var(--primary-color);
      }
    }
  }
}

/* 折叠模式下也保持高亮 */
.side-menu.n-menu--collapsed .menu-item-highlight {
  background-color: #e3f2fd !important;
  border-radius: 6px;
}
</style>
