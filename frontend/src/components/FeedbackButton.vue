<template>
  <div class="feedback-buttons">
    <el-button
      :type="rating === 1 ? 'success' : 'default'"
      :icon="Like"
      size="small"
      @click="handleLike"
      :disabled="disabled"
    >
      有用
    </el-button>
    <el-button
      :type="rating === -1 ? 'danger' : 'default'"
      :icon="Dislike"
      size="small"
      @click="handleDislike"
      :disabled="disabled"
    >
      无用
    </el-button>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { Like, Dislike } from '@element-plus/icons-vue'
import { useChatStore } from '@/stores/chat'
import { ElMessage } from 'element-plus'

const props = defineProps({
  sessionId: {
    type: String,
    required: true
  },
  disabled: {
    type: Boolean,
    default: false
  }
})

const chatStore = useChatStore()
const rating = ref(null)

const handleLike = async () => {
  if (rating.value === 1) {
    rating.value = null
  } else {
    rating.value = 1
    try {
      await chatStore.submitFeedbackAction(1, '')
      ElMessage.success('感谢您的反馈')
    } catch (err) {
      rating.value = null
    }
  }
}

const handleDislike = async () => {
  if (rating.value === -1) {
    rating.value = null
  } else {
    rating.value = -1
    try {
      await chatStore.submitFeedbackAction(-1, '')
      ElMessage.success('感谢您的反馈，我们会持续改进')
    } catch (err) {
      rating.value = null
    }
  }
}
</script>

<style scoped>
.feedback-buttons {
  display: flex;
  gap: 8px;
  margin-top: 8px;
}
</style>

