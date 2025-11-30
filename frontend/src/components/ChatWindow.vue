<template>
  <div class="chat-window">
    <div class="chat-messages" ref="messagesContainer">
      <div
        v-for="(message, index) in messages"
        :key="index"
        :class="['message-item', message.role]"
      >
        <div class="message-content">
          <div class="message-text" v-html="formatMessage(message.content)"></div>
          <div v-if="message.role === 'assistant' && message.sources" class="message-sources">
            <el-tag
              v-for="(source, idx) in message.sources"
              :key="idx"
              size="small"
              :type="getSourceType(source.type)"
              class="source-tag"
            >
              {{ getSourceText(source.type) }}
            </el-tag>
          </div>
          <div v-if="message.role === 'assistant' && message.suggestedActions" class="suggested-actions">
            <el-divider content-position="left">建议操作</el-divider>
            <ul>
              <li v-for="(action, idx) in message.suggestedActions" :key="idx">{{ action }}</li>
            </ul>
          </div>
          <div class="message-time">{{ formatTime(message.timestamp) }}</div>
        </div>
      </div>
      <div v-if="loading" class="message-item assistant">
        <div class="message-content">
          <el-icon class="is-loading"><Loading /></el-icon>
          <span style="margin-left: 8px">正在思考...</span>
        </div>
      </div>
    </div>
    <div class="chat-input">
      <el-input
        v-model="inputText"
        type="textarea"
        :rows="3"
        placeholder="请输入您的问题..."
        @keydown.ctrl.enter="handleSend"
        @keydown.meta.enter="handleSend"
      />
      <div class="input-actions">
        <el-button type="primary" @click="handleSend" :loading="loading">
          发送
        </el-button>
        <el-button @click="handleClear">清空</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, nextTick } from 'vue'
import { useChatStore } from '@/stores/chat'
import { formatTime } from '@/utils/format'
import { ElMessage } from 'element-plus'
import { Loading } from '@element-plus/icons-vue'

const chatStore = useChatStore()

const inputText = ref('')
const messagesContainer = ref(null)

const messages = computed(() => chatStore.messages)
const loading = computed(() => chatStore.loading)

// 滚动到底部
const scrollToBottom = () => {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}

// 监听消息变化，自动滚动
watch(messages, () => {
  scrollToBottom()
}, { deep: true })

// 发送消息
const handleSend = async () => {
  if (!inputText.value.trim()) {
    ElMessage.warning('请输入问题')
    return
  }

  try {
    await chatStore.sendMessage(inputText.value, 'user_001')
    inputText.value = ''
    scrollToBottom()
  } catch (err) {
    console.error('发送消息失败:', err)
  }
}

// 清空消息
const handleClear = () => {
  chatStore.clearMessages()
}

// 格式化消息（简单的Markdown支持）
const formatMessage = (text) => {
  if (!text) return ''
  // 简单的Markdown转换
  return text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\n/g, '<br>')
}

// 获取来源类型
const getSourceType = (type) => {
  const typeMap = {
    knowledge_graph: 'success',
    realtime_data: 'info',
    historical_case: 'warning',
    manual: 'primary'
  }
  return typeMap[type] || 'info'
}

// 获取来源文本
const getSourceText = (type) => {
  const textMap = {
    knowledge_graph: '知识图谱',
    realtime_data: '实时数据',
    historical_case: '历史案例',
    manual: '设备手册'
  }
  return textMap[type] || type
}
</script>

<style scoped>
.chat-window {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  min-height: 400px;
}

.message-item {
  margin-bottom: 20px;
  display: flex;
}

.message-item.user {
  justify-content: flex-end;
}

.message-item.assistant {
  justify-content: flex-start;
}

.message-content {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 8px;
  background: #f5f7fa;
}

.message-item.user .message-content {
  background: #409eff;
  color: white;
}

.message-text {
  line-height: 1.6;
  word-wrap: break-word;
}

.message-sources {
  margin-top: 8px;
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.source-tag {
  margin-right: 4px;
}

.suggested-actions {
  margin-top: 12px;
}

.suggested-actions ul {
  margin: 8px 0 0 0;
  padding-left: 20px;
}

.suggested-actions li {
  margin: 4px 0;
  line-height: 1.6;
}

.message-time {
  margin-top: 8px;
  font-size: 12px;
  color: #909399;
  text-align: right;
}

.message-item.user .message-time {
  color: rgba(255, 255, 255, 0.8);
}

.chat-input {
  padding: 16px;
  border-top: 1px solid #ebeef5;
}

.input-actions {
  margin-top: 12px;
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}
</style>

