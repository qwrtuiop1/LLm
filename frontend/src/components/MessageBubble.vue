<template>
  <div :class="['message-bubble', role]">
    <div class="bubble-content">
      <slot></slot>
    </div>
  </div>
</template>

<script setup>
defineProps({
  role: {
    type: String,
    default: 'user',
    validator: (value) => ['user', 'assistant'].includes(value)
  }
})
</script>

<style scoped>
.message-bubble {
  display: inline-block;
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 8px;
  word-wrap: break-word;
}

.message-bubble.user {
  background: #409eff;
  color: white;
  margin-left: auto;
}

.message-bubble.assistant {
  background: #f5f7fa;
  color: #303133;
}

.bubble-content {
  line-height: 1.6;
}
</style>

