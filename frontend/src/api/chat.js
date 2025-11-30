/**
 * 聊天相关API
 */
import request from './index'

/**
 * 发送聊天消息
 */
export function sendChatMessage(data) {
  return request({
    url: '/api/v1/chat',
    method: 'post',
    data
  })
}

/**
 * 获取聊天历史
 */
export function getChatHistory(sessionId) {
  return request({
    url: `/api/v1/history/${sessionId}`,
    method: 'get'
  })
}

