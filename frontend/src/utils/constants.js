/**
 * 常量定义
 */

// API基础URL
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

// 传感器状态
export const SENSOR_STATUS = {
  NORMAL: 0,
  WARNING: 1,
  ALARM: 2
}

export const SENSOR_STATUS_TEXT = {
  0: '正常',
  1: '警告',
  2: '报警'
}

export const SENSOR_STATUS_COLOR = {
  0: '#67c23a',
  1: '#e6a23c',
  2: '#f56c6c'
}

// 紧急程度
export const EMERGENCY_LEVEL = {
  HIGH: '高',
  MEDIUM: '中',
  LOW: '低'
}

export const EMERGENCY_COLOR = {
  '高': '#f56c6c',
  '中': '#e6a23c',
  '低': '#67c23a'
}

// 反馈评分
export const FEEDBACK_RATING = {
  POSITIVE: 1,
  NEGATIVE: -1
}

