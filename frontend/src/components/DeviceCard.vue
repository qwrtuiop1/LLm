<template>
  <el-card class="device-card" shadow="hover">
    <template #header>
      <div class="card-header">
        <span class="device-name">{{ device.name || device.id }}</span>
        <el-tag :type="getStatusType(device.status)" size="small">
          {{ getStatusText(device.status) }}
        </el-tag>
      </div>
    </template>
    <div class="device-info">
      <div class="info-item">
        <span class="label">设备类型：</span>
        <span class="value">{{ device.type || '-' }}</span>
      </div>
      <div class="info-item">
        <span class="label">位置：</span>
        <span class="value">{{ device.location || '-' }}</span>
      </div>
      <div class="info-item" v-if="device.lastMaintenance">
        <span class="label">上次维护：</span>
        <span class="value">{{ formatTime(device.lastMaintenance) }}</span>
      </div>
    </div>
    <div class="card-actions">
      <el-button size="small" @click="handleViewDetail">查看详情</el-button>
      <el-button size="small" type="primary" @click="handleQuery">快速查询</el-button>
    </div>
  </el-card>
</template>

<script setup>
import { formatTime } from '@/utils/format'

const props = defineProps({
  device: {
    type: Object,
    required: true
  }
})

const emit = defineEmits(['view-detail', 'query'])

const getStatusType = (status) => {
  const typeMap = {
    normal: 'success',
    warning: 'warning',
    error: 'danger'
  }
  return typeMap[status] || 'info'
}

const getStatusText = (status) => {
  const textMap = {
    normal: '正常',
    warning: '警告',
    error: '故障'
  }
  return textMap[status] || '未知'
}

const handleViewDetail = () => {
  emit('view-detail', props.device)
}

const handleQuery = () => {
  emit('query', props.device)
}
</script>

<style scoped>
.device-card {
  margin-bottom: 16px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.device-name {
  font-size: 16px;
  font-weight: 500;
}

.device-info {
  margin: 16px 0;
}

.info-item {
  display: flex;
  margin-bottom: 8px;
  line-height: 1.6;
}

.label {
  color: #909399;
  min-width: 80px;
}

.value {
  color: #303133;
  flex: 1;
}

.card-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 16px;
}
</style>

