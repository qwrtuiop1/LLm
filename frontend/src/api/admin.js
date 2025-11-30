/**
 * 系统管理相关API
 */
import request from './index'

/**
 * 获取系统日志
 */
export function getSystemLogs(params) {
  return request({
    url: '/api/v1/admin/logs',
    method: 'get',
    params
  })
}

/**
 * 获取交互日志
 */
export function getInteractionLogs(params) {
  return request({
    url: '/api/v1/admin/interaction-logs',
    method: 'get',
    params
  })
}

/**
 * 获取系统统计信息
 */
export function getSystemStats(days = 7) {
  return request({
    url: '/api/v1/admin/stats',
    method: 'get',
    params: { days }
  })
}

/**
 * 获取系统配置
 */
export function getSystemConfig() {
  return request({
    url: '/api/v1/admin/config',
    method: 'get'
  })
}

/**
 * 获取系统健康状态
 */
export function getSystemHealth() {
  return request({
    url: '/api/v1/admin/health',
    method: 'get'
  })
}






