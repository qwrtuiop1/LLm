<template>
  <div class="chat-page">
    <el-card class="chat-card">
      <template #header>
        <div class="card-header">
          <span>智能问答</span>
          <el-button size="small" @click="handleClear">清空对话</el-button>
        </div>
      </template>
      <ChatWindow />
    </el-card>
  </div>
</template>

<script setup>
import { useChatStore } from '@/stores/chat'
import ChatWindow from '@/components/ChatWindow.vue'
import { ElMessageBox } from 'element-plus'

const chatStore = useChatStore()

const handleClear = async () => {
  try {
    await ElMessageBox.confirm('确定要清空所有对话记录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    chatStore.clearMessages()
    ElMessage.success('已清空对话记录')
  } catch {
    // 用户取消
  }
}
</script>

<style scoped>
.chat-page {
  height: calc(100vh - 120px);
}

.chat-card {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.chat-card :deep(.el-card__body) {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>

