/**
 * 数据查询相关API
 */
import request from './index'

/**
 * 获取实时数据
 */
export function getRealtimeData(params) {
  return request({
    url: '/api/v1/data/realtime',
    method: 'get',
    params
  })
}

/**
 * 获取历史数据
 */
export function getHistoricalData(data) {
  return request({
    url: '/api/v1/data/historical',
    method: 'post',
    data
  })
}

/**
 * 获取设备列表
 */
export function getDeviceList() {
  return request({
    url: '/api/v1/data/devices',
    method: 'get'
  })
}

