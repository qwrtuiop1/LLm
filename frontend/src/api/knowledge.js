/**
 * 知识图谱相关API
 */
import request from './index'

/**
 * 查询知识图谱
 */
export function queryKnowledge(data) {
  return request({
    url: '/api/v1/knowledge/query',
    method: 'post',
    data
  })
}

/**
 * 获取图谱可视化数据
 */
export function getGraphData(params) {
  return request({
    url: '/api/v1/knowledge/graph',
    method: 'get',
    params
  })
}

/**
 * 搜索节点
 */
export function searchNodes(params) {
  return request({
    url: '/api/v1/knowledge/search',
    method: 'get',
    params
  })
}

/**
 * 获取节点详情
 */
export function getNodeDetail(nodeId) {
  return request({
    url: `/api/v1/knowledge/node/${nodeId}`,
    method: 'get'
  })
}

/**
 * 获取图谱统计信息
 */
export function getGraphStatistics() {
  return request({
    url: '/api/v1/knowledge/statistics',
    method: 'get'
  })
}

/**
 * 创建节点（管理员）
 */
export function createNode(data) {
  return request({
    url: '/api/v1/knowledge/node',
    method: 'post',
    data
  })
}

/**
 * 更新节点（管理员）
 */
export function updateNode(nodeId, data) {
  return request({
    url: `/api/v1/knowledge/node/${nodeId}`,
    method: 'put',
    data
  })
}

/**
 * 删除节点（管理员）
 */
export function deleteNode(nodeId) {
  return request({
    url: `/api/v1/knowledge/node/${nodeId}`,
    method: 'delete'
  })
}

/**
 * 创建关系（管理员）
 */
export function createRelationship(data) {
  return request({
    url: '/api/v1/knowledge/relationship',
    method: 'post',
    data
  })
}

/**
 * 删除关系（管理员）
 */
export function deleteRelationship(relId) {
  return request({
    url: `/api/v1/knowledge/relationship/${relId}`,
    method: 'delete'
  })
}

