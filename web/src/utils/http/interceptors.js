import { getToken } from '@/utils'
import { resolveResError } from './helpers'
import { useUserStore } from '@/store'

export function reqResolve(config) {
  // 处理不需要token的请求
  if (config.noNeedToken) {
    return config
  }

  const token = getToken()
  if (token) {
    config.headers.token = config.headers.token || token
  }

  return config
}

export function reqReject(error) {
  return Promise.reject(error)
}

export function resResolve(response) {
  const { data, status, statusText, config } = response
  // Blob/ArrayBuffer 等非 JSON 响应直接返回完整 response
  // 注意：不能用 instanceof Blob 判断（跨 realm 时会失效），优先用 config.responseType 判断
  if (config?.responseType === 'blob' || config?.responseType === 'arraybuffer' || data instanceof Blob || data instanceof ArrayBuffer) {
    return Promise.resolve(response)
  }
  if (data?.code !== 200) {
    const code = data?.code ?? status
    /** 根据code处理对应的操作，并返回处理后的message */
    const message = resolveResError(code, data?.msg ?? statusText)
    window.$message?.error(message, { keepAliveOnHover: true })
    return Promise.reject({ code, message, error: data || response })
  }
  return Promise.resolve(data)
}

export async function resReject(error) {
  console.error('HTTP请求错误:', error)
  
  if (!error || !error.response) {
    const code = error?.code
    /** 根据code处理对应的操作，并返回处理后的message */
    const message = resolveResError(code, error.message)
    window.$message?.error(message)
    return Promise.reject({ code, message, error })
  }
  
  const { data, status, config } = error.response

  // 当请求设置了 responseType: 'blob'/'arraybuffer' 时，错误响应体也会被包装成 Blob，
  // 这里读取并解析成 JSON，以便提取真实的错误信息
  let parsedData = data
  if (config?.responseType === 'blob' || config?.responseType === 'arraybuffer') {
    if (data instanceof Blob) {
      try {
        parsedData = JSON.parse(await data.text())
      } catch {
        // 响应体不是 JSON，保持原样
        parsedData = data
      }
    } else if (data instanceof ArrayBuffer) {
      try {
        parsedData = JSON.parse(new TextDecoder().decode(data))
      } catch {
        parsedData = data
      }
    }
  }

  console.error('响应错误详情:', {
    url: config?.url,
    status: status,
    code: parsedData?.code,
    message: parsedData?.msg || error.message
  })

  if (parsedData?.code === 401) {
    console.warn('Token失效，执行登出操作')
    try {
      const userStore = useUserStore()
      userStore.logout()
    } catch (logoutError) {
      console.error('登出过程出错:', logoutError)
      return
    }
  }
  
  // 后端返回的response数据
  const code = parsedData?.code ?? status
  const message = resolveResError(code, parsedData?.msg ?? error.message)
  window.$message?.error(message, { keepAliveOnHover: true })
  return Promise.reject({ code, message, error: parsedData || error.response })
}
