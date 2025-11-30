/**
 * 聊天状态管理
 */
import { defineStore } from 'pinia'
import { ref } from 'vue'
import { sendChatMessage } from '@/api/chat'
import { submitFeedback } from '@/api/feedback'
import { ElMessage } from 'element-plus'

export const useChatStore = defineStore('chat', () => {
  // 状态
  const currentSessionId = ref(null)
  const messages = ref([])
  const loading = ref(false)
  const error = ref(null)

  // Actions
  async function sendMessage(query, userId) {
    loading.value = true
    error.value = null
    
    try {
      // 添加用户消息
      const userMessage = {
        role: 'user',
        content: query,
        timestamp: new Date()
      }
      messages.value.push(userMessage)

      // 调用API
      const response = await sendChatMessage({
        query,
        user_id: userId || 'anonymous',
        session_id: currentSessionId.value
      })

      // 更新会话ID
      if (response.session_id) {
        currentSessionId.value = response.session_id
      }

      // 添加AI回复
      const aiMessage = {
        role: 'assistant',
        content: response.answer,
        sources: response.sources,
        confidence: response.confidence,
        suggestedActions: response.suggested_actions,
        timestamp: new Date(response.timestamp)
      }
      messages.value.push(aiMessage)

      return response
    } catch (err) {
      error.value = err.message || '发送消息失败'
      ElMessage.error(error.value)
      throw err
    } finally {
      loading.value = false
    }
  }

  async function submitFeedbackAction(rating, comment) {
    if (!currentSessionId.value) {
      ElMessage.warning('没有可反馈的会话')
      return
    }

    try {
      await submitFeedback({
        session_id: currentSessionId.value,
        rating,
        comment
      })
      ElMessage.success('反馈提交成功')
    } catch (err) {
      ElMessage.error('反馈提交失败')
      throw err
    }
  }

  function clearMessages() {
    messages.value = []
    currentSessionId.value = null
    error.value = null
  }

  function setSessionId(sessionId) {
    currentSessionId.value = sessionId
  }

  return {
    // 状态
    currentSessionId,
    messages,
    loading,
    error,
    // Actions
    sendMessage,
    submitFeedbackAction,
    clearMessages,
    setSessionId
  }
})

