<template>
  <AppPage :show-footer="true" bg-cover :style="{ backgroundImage: `url(${bgImg})` }">
    <div
      style="transform: translateY(25px)"
      class="m-auto max-w-1500 min-w-345 f-c-c rounded-10 bg-white bg-opacity-60 p-15 card-shadow"
      dark:bg-dark
    >
      <div hidden w-380 px-20 py-35 md:block>
        <icon-custom-front-page pt-10 text-300 color-primary></icon-custom-front-page>
      </div>

      <div w-320 flex-col px-20 py-35>
        <h5 f-c-c text-24 font-normal color="#6a6a6a">
          <icon-custom-logo mr-10 text-50 color-primary />{{ $t('app_name') }}
        </h5>
        <div mt-30>
          <n-input
            v-model:value="loginInfo.username"
            autofocus
            class="h-50 items-center pl-10 text-16"
            placeholder="请输入工号"
            :maxlength="20"
          >
            <template #prefix>
              <img src="/login.png" alt="工号" class="w-16 h-16" />
            </template>
          </n-input>
        </div>
        <div mt-30>
          <n-input
            v-model:value="loginInfo.password"
            class="h-50 items-center pl-10 text-16"
            type="password"
            show-password-on="mousedown"
            placeholder="123456"
            :maxlength="20"
            @keypress.enter="handleLogin"
          >
            <template #prefix>
              <img src="/login.png" alt="密码" class="w-16 h-16" />
            </template>
          </n-input>
        </div>

        <div mt-20>
          <n-button
            h-50
            w-full
            rounded-5
            text-16
            type="primary"
            :loading="loading"
            @click="handleLogin"
          >
            {{ $t('views.login.text_login') }}
          </n-button>
        </div>
      </div>
    </div>
  </AppPage>
</template>

<script setup>
import { lStorage, setToken } from '@/utils'
import bgImg from '@/assets/images/all.jpg'
import api from '@/api'
import { addDynamicRoutes } from '@/router'
import { useI18n } from 'vue-i18n'

const router = useRouter()
const { query } = useRoute()
const { t } = useI18n({ useScope: 'global' })

const loginInfo = ref({
  username: '',
  password: '',
})

initLoginInfo()

function initLoginInfo() {
  const localLoginInfo = lStorage.get('loginInfo')
  if (localLoginInfo) {
    loginInfo.value.username = localLoginInfo.username || ''
    loginInfo.value.password = localLoginInfo.password || ''
  }
}

const loading = ref(false)
let loadingMessage = null

async function handleLogin() {
  const { username, password } = loginInfo.value
  if (!username || !password) {
    $message.warning(t('views.login.message_input_username_password'))
    return
  }
  try {
    loading.value = true
    // 使用loading方法并保存引用以便后续关闭
    loadingMessage = $message.loading(t('views.login.message_verifying') + ' (可能需要几秒钟，请耐心等待...)', { duration: 0 })
    const res = await api.login({ username, password: password.toString() })
    
    // 关闭加载消息
    if (loadingMessage) {
      loadingMessage.destroy()
    }
    
    $message.success(t('views.login.message_login_success'))
    setToken(res.data.access_token)
    
    // 立即跳转到首页，不等待动态路由加载完成
    if (query.redirect) {
      const path = query.redirect
      console.log('path', { path, query })
      Reflect.deleteProperty(query, 'redirect')
      router.push({ path, query })
    } else {
      router.push('/')
    }
    
    // 在后台异步加载动态路由，避免阻塞登录流程
    try {
      await addDynamicRoutes()
    } catch (error) {
      console.error('加载动态路由失败:', error)
      $message.error('权限加载失败，部分功能可能受限')
    }
  } catch (e) {
    // 关闭加载消息
    if (loadingMessage) {
      loadingMessage.destroy()
    }
    
    console.error('login error', e.error)
    let errorMessage = t('views.login.message_login_failed')
    if (e.code === 408) {
      errorMessage = '登录请求超时，请检查网络连接或稍后再试'
    } else if (e.message && e.message.includes('timeout')) {
      errorMessage = '登录超时，请检查服务器连接状态'
    } else if (e.error && e.error.detail) {
      errorMessage = e.error.detail
    } else if (e.message) {
      errorMessage = e.message
    }
    $message.error(errorMessage)
  } finally {
    loading.value = false
  }
}
</script>