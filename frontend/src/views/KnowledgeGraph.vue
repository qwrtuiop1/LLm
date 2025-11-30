<template>
  <div class="knowledge-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>知识图谱可视化</span>
          <div class="header-actions">
            <el-button @click="refreshGraph" :loading="loading">刷新</el-button>
            <el-button @click="showStatistics" type="primary">统计信息</el-button>
            <el-button v-if="isAdmin.value" @click="showNodeDialog = true" type="success">添加节点</el-button>
          </div>
        </div>
      </template>

      <div class="knowledge-content">
        <!-- 搜索栏 -->
        <div class="search-bar">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索节点（名称、ID、描述）"
            clearable
            @keyup.enter="handleSearch"
            style="width: 300px; margin-right: 10px"
          >
            <template #append>
              <el-button @click="handleSearch" :loading="searchLoading">搜索</el-button>
            </template>
          </el-input>
          <el-select v-model="nodeTypeFilter" placeholder="节点类型" clearable style="width: 150px; margin-right: 10px">
            <el-option label="设备" value="Device" />
            <el-option label="部件" value="Component" />
            <el-option label="故障" value="Fault" />
            <el-option label="解决方案" value="Solution" />
          </el-select>
          <el-input-number
            v-model="graphDepth"
            :min="1"
            :max="5"
            label="深度"
            style="width: 120px; margin-right: 10px"
          />
          <el-input-number
            v-model="nodeLimit"
            :min="10"
            :max="200"
            label="节点数"
            style="width: 120px"
          />
        </div>

        <!-- 图谱可视化区域 -->
        <div class="graph-container" ref="graphContainer">
          <div v-if="!graphData.nodes || graphData.nodes.length === 0" class="empty-state">
            <el-empty description="暂无数据，请搜索或刷新">
              <el-button @click="refreshGraph" type="primary">加载图谱</el-button>
            </el-empty>
          </div>
          <div v-else id="knowledge-graph" style="width: 100%; height: 600px"></div>
        </div>

        <!-- 节点详情面板 -->
        <el-drawer v-model="showNodeDetail" title="节点详情" size="400px">
          <div v-if="selectedNode" class="node-detail">
            <el-descriptions :column="1" border>
              <el-descriptions-item label="节点ID">{{ selectedNode.id }}</el-descriptions-item>
              <el-descriptions-item label="节点类型">{{ selectedNode.label }}</el-descriptions-item>
              <el-descriptions-item label="属性">
                <pre>{{ JSON.stringify(selectedNode.properties, null, 2) }}</pre>
              </el-descriptions-item>
              <el-descriptions-item label="连接数">{{ selectedNode.connections?.length || 0 }}</el-descriptions-item>
            </el-descriptions>
            <div v-if="selectedNode.connections && selectedNode.connections.length > 0" class="connections">
              <h4>连接关系：</h4>
              <el-table :data="selectedNode.connections" size="small">
                <el-table-column prop="relationship" label="关系类型" />
                <el-table-column prop="direction" label="方向" />
                <el-table-column prop="node.label" label="连接节点" />
              </el-table>
            </div>
            <div v-if="isAdmin.value" class="admin-actions" style="margin-top: 20px">
              <el-button @click="editNode" type="primary">编辑</el-button>
              <el-button @click="deleteNodeConfirm" type="danger">删除</el-button>
            </div>
          </div>
        </el-drawer>

        <!-- 统计信息对话框 -->
        <el-dialog v-model="showStatsDialog" title="图谱统计信息" width="600px">
          <el-descriptions :column="2" border v-if="statistics">
            <el-descriptions-item label="节点类型数">{{ statistics.nodes?.length || 0 }}</el-descriptions-item>
            <el-descriptions-item label="关系类型数">{{ statistics.relationships?.length || 0 }}</el-descriptions-item>
          </el-descriptions>
          <el-table :data="statistics?.nodes || []" style="margin-top: 20px">
            <el-table-column prop="label" label="节点类型" />
            <el-table-column prop="count" label="数量" />
          </el-table>
          <el-table :data="statistics?.relationships || []" style="margin-top: 20px">
            <el-table-column prop="type" label="关系类型" />
            <el-table-column prop="count" label="数量" />
          </el-table>
        </el-dialog>

        <!-- 添加/编辑节点对话框 -->
        <el-dialog v-model="showNodeDialog" :title="editingNode ? '编辑节点' : '添加节点'" width="500px">
          <el-form :model="nodeForm" label-width="100px">
            <el-form-item label="节点类型" required>
              <el-select v-model="nodeForm.label" placeholder="选择节点类型">
                <el-option label="设备" value="Device" />
                <el-option label="部件" value="Component" />
                <el-option label="故障" value="Fault" />
                <el-option label="解决方案" value="Solution" />
              </el-select>
            </el-form-item>
            <el-form-item label="属性（JSON）" required>
              <el-input
                v-model="nodeForm.propertiesJson"
                type="textarea"
                :rows="6"
                placeholder='{"id": "PECVD_01", "name": "PECVD设备", "type": "PECVD"}'
              />
            </el-form-item>
          </el-form>
          <template #footer>
            <el-button @click="showNodeDialog = false">取消</el-button>
            <el-button @click="saveNode" type="primary">保存</el-button>
          </template>
        </el-dialog>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import * as echarts from 'echarts'
import { getGraphData, searchNodes, getNodeDetail, getGraphStatistics, createNode, updateNode, deleteNode } from '@/api/knowledge'
import { useUserStore } from '@/stores/user'
import { computed } from 'vue'

const userStore = useUserStore()
const isAdmin = computed(() => userStore.user?.role === 'admin')

const graphContainer = ref(null)
const graphChart = ref(null)
const loading = ref(false)
const searchLoading = ref(false)
const searchKeyword = ref('')
const nodeTypeFilter = ref('')
const graphDepth = ref(2)
const nodeLimit = ref(50)

const graphData = ref({ nodes: [], edges: [] })
const selectedNode = ref(null)
const showNodeDetail = ref(false)
const showStatsDialog = ref(false)
const showNodeDialog = ref(false)
const editingNode = ref(null)
const statistics = ref(null)

const nodeForm = ref({
  label: '',
  propertiesJson: '{}'
})

onMounted(() => {
  refreshGraph()
  loadStatistics()
})

const refreshGraph = async () => {
  loading.value = true
  try {
    const data = await getGraphData({
      depth: graphDepth.value,
      limit: nodeLimit.value
    })
    graphData.value = data
    await nextTick()
    renderGraph()
  } catch (error) {
    ElMessage.error('加载图谱数据失败: ' + (error.message || '未知错误'))
  } finally {
    loading.value = false
  }
}

const renderGraph = () => {
  if (!graphData.value.nodes || graphData.value.nodes.length === 0) {
    return
  }

  const container = document.getElementById('knowledge-graph')
  if (!container) return

  if (graphChart.value) {
    graphChart.value.dispose()
  }

  graphChart.value = echarts.init(container)

  // 准备数据
  const nodes = graphData.value.nodes.map(node => ({
    id: node.id,
    name: node.properties?.name || node.properties?.id || `节点${node.id}`,
    category: node.label,
    value: 1,
    ...node.properties
  }))

  const edges = graphData.value.edges.map(edge => ({
    source: edge.start,
    target: edge.end,
    value: edge.type
  }))

  const categories = [...new Set(nodes.map(n => n.category))].map(cat => ({ name: cat }))

  const option = {
    tooltip: {
      trigger: 'item',
      formatter: (params) => {
        if (params.dataType === 'node') {
          return `${params.data.name}<br/>类型: ${params.data.category}`
        } else {
          return `${params.data.source} → ${params.data.target}<br/>关系: ${params.data.value}`
        }
      }
    },
    legend: {
      data: categories.map(c => c.name),
      orient: 'vertical',
      left: 'left'
    },
    series: [{
      type: 'graph',
      layout: 'force',
      data: nodes,
      links: edges,
      categories: categories,
      roam: true,
      label: {
        show: true,
        position: 'right',
        formatter: '{b}'
      },
      labelLayout: {
        hideOverlap: true
      },
      lineStyle: {
        color: 'source',
        curveness: 0.3
      },
      emphasis: {
        focus: 'adjacency',
        lineStyle: {
          width: 10
        }
      },
      force: {
        repulsion: 1000,
        gravity: 0.1,
        edgeLength: 100,
        layoutAnimation: true
      }
    }]
  }

  graphChart.value.setOption(option)

  // 点击节点事件
  graphChart.value.on('click', async (params) => {
    if (params.dataType === 'node') {
      await loadNodeDetail(params.data.id)
    }
  })
}

const handleSearch = async () => {
  if (!searchKeyword.value.trim()) {
    ElMessage.warning('请输入搜索关键词')
    return
  }

  searchLoading.value = true
  try {
    const result = await searchNodes({
      keyword: searchKeyword.value,
      node_type: nodeTypeFilter.value || undefined,
      limit: 20
    })

    if (result.nodes && result.nodes.length > 0) {
      // 以第一个节点为中心展开
      const centerId = result.nodes[0].properties?.id || result.nodes[0].id
      const data = await getGraphData({
        center_node_id: centerId,
        depth: graphDepth.value,
        limit: nodeLimit.value
      })
      graphData.value = data
      await nextTick()
      renderGraph()
      ElMessage.success(`找到 ${result.total} 个节点`)
    } else {
      ElMessage.info('未找到匹配的节点')
    }
  } catch (error) {
    ElMessage.error('搜索失败: ' + (error.message || '未知错误'))
  } finally {
    searchLoading.value = false
  }
}

const loadNodeDetail = async (nodeId) => {
  try {
    const detail = await getNodeDetail(nodeId)
    selectedNode.value = detail
    showNodeDetail.value = true
  } catch (error) {
    ElMessage.error('加载节点详情失败: ' + (error.message || '未知错误'))
  }
}

const showStatistics = async () => {
  try {
    statistics.value = await getGraphStatistics()
    showStatsDialog.value = true
  } catch (error) {
    ElMessage.error('加载统计信息失败: ' + (error.message || '未知错误'))
  }
}

const loadStatistics = async () => {
  try {
    statistics.value = await getGraphStatistics()
  } catch (error) {
    console.error('加载统计信息失败:', error)
  }
}

const saveNode = async () => {
  try {
    const properties = JSON.parse(nodeForm.value.propertiesJson)
    
    if (editingNode.value) {
      await updateNode(editingNode.value.id, { properties })
      ElMessage.success('节点更新成功')
    } else {
      await createNode({
        label: nodeForm.value.label,
        properties
      })
      ElMessage.success('节点创建成功')
    }
    
    showNodeDialog.value = false
    editingNode.value = null
    nodeForm.value = { label: '', propertiesJson: '{}' }
    await refreshGraph()
  } catch (error) {
    ElMessage.error('保存失败: ' + (error.message || '未知错误'))
  }
}

const editNode = () => {
  if (!selectedNode.value) return
  editingNode.value = selectedNode.value
  nodeForm.value = {
    label: selectedNode.value.labels?.[0] || '',
    propertiesJson: JSON.stringify(selectedNode.value.properties, null, 2)
  }
  showNodeDetail.value = false
  showNodeDialog.value = true
}

const deleteNodeConfirm = async () => {
  if (!selectedNode.value) return
  
  try {
    await ElMessageBox.confirm('确定要删除此节点吗？', '确认删除', {
      type: 'warning'
    })
    
    await deleteNode(selectedNode.value.id)
    ElMessage.success('节点已删除')
    showNodeDetail.value = false
    await refreshGraph()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败: ' + (error.message || '未知错误'))
    }
  }
}
</script>

<style scoped>
.knowledge-page {
  height: calc(100vh - 120px);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.knowledge-content {
  padding: 20px;
}

.search-bar {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
  flex-wrap: wrap;
  gap: 10px;
}

.graph-container {
  width: 100%;
  min-height: 600px;
  border: 1px solid #e4e7ed;
  border-radius: 4px;
  position: relative;
}

.empty-state {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 600px;
}

.node-detail {
  padding: 10px;
}

.node-detail pre {
  background: #f5f7fa;
  padding: 10px;
  border-radius: 4px;
  overflow-x: auto;
  font-size: 12px;
}

.connections {
  margin-top: 20px;
}

.admin-actions {
  display: flex;
  gap: 10px;
}
</style>
