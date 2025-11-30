/**
 * 反馈相关API
 */
import request from './index'

/**
 * 提交反馈
 */
export function submitFeedback(data) {
  return request({
    url: '/api/v1/feedback',
    method: 'post',
    data
  })
}

/**
 * 获取反馈统计
 */
export function getFeedbackStats() {
  return request({
    url: '/api/v1/feedback/stats',
    method: 'get'
  })
}

