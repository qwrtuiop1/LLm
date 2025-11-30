/**
 * 设备状态管理
 */
import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getRealtimeData, getDeviceList } from '@/api/data'

export const useDeviceStore = defineStore('device', () => {
  // 状态
  const devices = ref([])
  const currentDevice = ref(null)
  const sensorData = ref([])
  const loading = ref(false)

  // Actions
  async function loadDevices() {
    loading.value = true
    try {
      const response = await getDeviceList()
      devices.value = response.devices || []
    } catch (err) {
      console.error('加载设备列表失败:', err)
    } finally {
      loading.value = false
    }
  }

  async function loadRealtimeData(deviceId, sensors) {
    loading.value = true
    try {
      const response = await getRealtimeData({
        device_id: deviceId,
        sensors: sensors ? sensors.join(',') : undefined
      })
      sensorData.value = response.sensors || []
      return response
    } catch (err) {
      console.error('加载实时数据失败:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  function setCurrentDevice(device) {
    currentDevice.value = device
  }

  return {
    // 状态
    devices,
    currentDevice,
    sensorData,
    loading,
    // Actions
    loadDevices,
    loadRealtimeData,
    setCurrentDevice
  }
})

