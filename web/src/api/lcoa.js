/**
 * LCOA系统API接口调用
 */
import { request } from '@/utils'

// ==================== LCOA表接口 ====================

/**
 * 获取LCOA 数据总量
 */
export function getLcoaCount() {
  return request({
    url: '/api/v1/lcoa/lcoa/count',
    method: 'get'
  })
}

/**
 * 获取LCOA 表所有数据
 */
export function getLcoaData() {
  return request({
    url: '/api/v1/lcoa/lcoa',
    method: 'get'
  })
}

// ==================== SysNodeal表接口 ====================

/**
 * 获取未处理流程总量
 */
export function getSysNodealCount() {
  return request({
    url: '/api/v1/lcoa/sys_nodeal/count',
    method: 'get'
  })
}

/**
 * 获取所有未处理流程详细数据
 */
export function getSysNodealData() {
  return request({
    url: '/api/v1/lcoa/sys_nodeal',
    method: 'get'
  })
}

// ==================== SysClub表接口 ====================

/**
 * 获取部门最新日期
 */
export function getSysClubLatestDate() {
  return request({
    url: '/api/v1/lcoa/sys_club/latest_date',
    method: 'get'
  })
}

/**
 * 获取最新日期的部门人员分布数据
 */
export function getSysClubLatest() {
  return request({
    url: '/api/v1/lcoa/sys_club/latest',
    method: 'get'
  })
}

// ==================== SysXiangxi表接口 ====================

/**
 * 获取详细信息最新日期
 */
export function getSysXiangxiLatestDate() {
  return request({
    url: '/api/v1/lcoa/sys_xiangxi/latest_date',
    method: 'get'
  })
}

/**
 * 获取最新日期的详细信息数据
 */
export function getSysXiangxiLatest() {
  return request({
    url: '/api/v1/lcoa/sys_xiangxi/latest',
    method: 'get'
  })
}

/**
 * 获取最近七天数据统计
 */
export function getSysXiangxiDailyStats() {
  return request({
    url: '/api/v1/lcoa/sys_xiangxi/daily_stats',
    method: 'get'
  })
}

// ==================== 统一导出 ====================

export default {
  getLcoaCount,
  getLcoaData,
  getSysNodealCount,
  getSysNodealData,
  getSysClubLatestDate,
  getSysClubLatest,
  getSysXiangxiLatestDate,
  getSysXiangxiLatest,
  getSysXiangxiDailyStats
}
