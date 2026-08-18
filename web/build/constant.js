export const OUTPUT_DIR = 'dist'

export const PROXY_CONFIG = {
  // /**
  //  * @desc    替换匹配值
  //  * @请求路径  http://localhost:3100/api/user
  //  * @转发路径  http://localhost:9999/api/v1 +/user
  //  */
  // '/api': {
  //   target: 'http://localhost:9999',
  //   changeOrigin: true,
  //   rewrite: (path) => path.replace(new RegExp('^/api'), ''),
  // },
  /**
   * @desc    不替换匹配值
   * @请求路径  http://localhost:3100/api/v1/user
   * @转发路径  http://localhost:9999/api/v1/user
   */
  '/api/v1': {
    target: 'http://127.0.0.1:8002',  // 后端服务端口
    changeOrigin: true,
  },
  /**
   * @desc    人员监控服务代理
   * @请求路径  http://localhost:3100/monitoring-api/status
   * @转发路径  http://127.0.0.1:5001/api/status
   */
  '/monitoring-api': {
    target: 'http://127.0.0.1:5001',
    changeOrigin: true,
    rewrite: (path) => path.replace(new RegExp('^/monitoring-api'), '/api'),
  },
}