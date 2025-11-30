<template>
  <div class="dashboard-page">
    <el-row :gutter="20">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>设备健康状态仪表盘</span>
              <el-button size="small" @click="handleRefresh">刷新</el-button>
            </div>
          </template>
          <div v-loading="loading" class="devices-grid">
            <DeviceCard
              v-for="device in devices"
              :key="device.id"
              :device="device"
              @view-detail="handleViewDetail"
              @query="handleQuery"
            />
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" v-if="selectedDevice" style="margin-top: 20px">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>实时传感器数据 - {{ selectedDevice.name || selectedDevice.id }}</span>
          </template>
          <div v-loading="loading">
            <el-table :data="sensorData" style="width: 100%">
              <el-table-column prop="name" label="传感器名称" width="180" />
              <el-table-column prop="value" label="当前值" width="120">
                <template #default="{ row }">
                  {{ formatNumber(row.value, 2) }} {{ row.unit || '' }}
                </template>
              </el-table-column>
              <el-table-column prop="status" label="状态" width="100">
                <template #default="{ row }">
                  <el-tag :type="getStatusType(row.status)" size="small">
                    {{ getStatusText(row.status) }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="timestamp" label="更新时间" width="180">
                <template #default="{ row }">
                  {{ formatTime(row.timestamp) }}
                </template>
              </el-table-column>
            </el-table>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useDeviceStore } from '@/stores/device'
import { useRouter } from 'vue-router'
import { formatTime, formatNumber } from '@/utils/format'
import { SENSOR_STATUS_TEXT, SENSOR_STATUS_COLOR } from '@/utils/constants'
import DeviceCard from '@/components/DeviceCard.vue'
import { ElMessage } from 'element-plus'

const deviceStore = useDeviceStore()
const router = useRouter()

const devices = ref([])
const selectedDevice = ref(null)
const sensorData = ref([])
const loading = ref(false)

const loadDevices = async () => {
  loading.value = true
  try {
    await deviceStore.loadDevices()
    devices.value = deviceStore.devices
    // 模拟数据（实际应从API获取）
    if (devices.value.length === 0) {
      devices.value = [
        { id: 'DEK_01', name: 'DEK丝网印刷机', type: 'Printer', status: 'normal', location: 'C1车间-L5产线' },
        { id: 'PECVD_01', name: 'PECVD设备', type: 'PECVD', status: 'warning', location: 'C1车间-L5产线' },
        { id: 'Furnace_01', name: '烧结炉', type: 'Furnace', status: 'normal', location: 'C1车间-L5产线' }
      ]
    }
  } catch (err) {
    ElMessage.error('加载设备列表失败')
  } finally {
    loading.value = false
  }
}

const handleRefresh = () => {
  loadDevices()
  if (selectedDevice.value) {
    loadSensorData(selectedDevice.value.id)
  }
}

const handleViewDetail = (device) => {
  selectedDevice.value = device
  loadSensorData(device.id)
}

const handleQuery = (device) => {
  router.push({
    path: '/chat',
    query: { device: device.id }
  })
}

const loadSensorData = async (deviceId) => {
  loading.value = true
  try {
    const response = await deviceStore.loadRealtimeData(deviceId)
    sensorData.value = response.sensors || []
  } catch (err) {
    ElMessage.error('加载传感器数据失败')
  } finally {
    loading.value = false
  }
}

const getStatusType = (status) => {
  const typeMap = {
    0: 'success',
    1: 'warning',
    2: 'danger'
  }
  return typeMap[status] || 'info'
}

const getStatusText = (status) => {
  return SENSOR_STATUS_TEXT[status] || '未知'
}

onMounted(() => {
  loadDevices()
})
</script>

<style scoped>
.dashboard-page {
  padding: 0;
}

.devices-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>

