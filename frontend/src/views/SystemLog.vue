<template>
  <div class="system-log-page">
    <el-tabs v-model="activeTab" type="border-card">
      <!-- 系统统计 -->
      <el-tab-pane label="系统统计" name="stats">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>系统统计信息</span>
              <div>
                <el-select v-model="statsDays" @change="loadStats" style="width: 150px; margin-right: 10px">
                  <el-option label="最近7天" :value="7" />
                  <el-option label="最近30天" :value="30" />
                  <el-option label="最近90天" :value="90" />
                  <el-option label="最近365天" :value="365" />
                </el-select>
                <el-button @click="loadStats" :loading="statsLoading">刷新</el-button>
              </div>
            </div>
          </template>

          <div v-if="systemStats" class="stats-content">
            <el-row :gutter="20">
              <el-col :span="6">
                <el-statistic title="总用户数" :value="systemStats.total_users" />
              </el-col>
              <el-col :span="6">
                <el-statistic title="总交互数" :value="systemStats.total_interactions" />
              </el-col>
              <el-col :span="6">
                <el-statistic title="总反馈数" :value="systemStats.feedback_stats?.total || 0" />
              </el-col>
              <el-col :span="6">
                <el-statistic
                  title="好评率"
                  :value="(systemStats.feedback_stats?.positive_rate || 0) * 100"
                  suffix="%"
                  :precision="2"
                />
              </el-col>
            </el-row>

            <el-divider />

            <div class="feedback-stats">
              <h3>反馈统计</h3>
              <el-row :gutter="20">
                <el-col :span="8">
                  <el-card>
                    <el-statistic title="点赞数" :value="systemStats.feedback_stats?.positive || 0" />
                  </el-card>
                </el-col>
                <el-col :span="8">
                  <el-card>
                    <el-statistic title="点踩数" :value="systemStats.feedback_stats?.negative || 0" />
                  </el-card>
                </el-col>
                <el-col :span="8">
                  <el-card>
                    <el-statistic
                      title="平均评分"
                      :value="systemStats.feedback_stats?.positive_rate || 0"
                      :precision="2"
                    />
                  </el-card>
                </el-col>
              </el-row>
            </div>

            <el-divider />

            <div class="daily-chart">
              <h3>每日交互趋势</h3>
              <div id="daily-interactions-chart" style="width: 100%; height: 300px"></div>
            </div>
          </div>
        </el-card>
      </el-tab-pane>

      <!-- 交互日志 -->
      <el-tab-pane label="交互日志" name="logs">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>交互日志</span>
              <div>
                <el-date-picker
                  v-model="dateRange"
                  type="datetimerange"
                  range-separator="至"
                  start-placeholder="开始日期"
                  end-placeholder="结束日期"
                  @change="loadLogs"
                  style="margin-right: 10px"
                />
                <el-select v-model="ratingFilter" @change="loadLogs" clearable placeholder="评分过滤" style="width: 120px; margin-right: 10px">
                  <el-option label="点赞" :value="1" />
                  <el-option label="点踩" :value="-1" />
                </el-select>
                <el-input
                  v-model="userIdFilter"
                  placeholder="用户ID"
                  clearable
                  @clear="loadLogs"
                  @keyup.enter="loadLogs"
                  style="width: 150px; margin-right: 10px"
                />
                <el-button @click="loadLogs" :loading="logsLoading">刷新</el-button>
              </div>
            </div>
          </template>

          <el-table :data="interactionLogs" v-loading="logsLoading" stripe>
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="session_id" label="会话ID" width="200" />
            <el-table-column prop="user_id" label="用户ID" width="100" />
            <el-table-column prop="query" label="用户查询" show-overflow-tooltip min-width="200" />
            <el-table-column prop="answer" label="AI回答" show-overflow-tooltip min-width="200" />
            <el-table-column prop="rating" label="评分" width="80">
              <template #default="{ row }">
                <el-tag v-if="row.rating === 1" type="success">👍</el-tag>
                <el-tag v-else-if="row.rating === -1" type="danger">👎</el-tag>
                <span v-else>-</span>
              </template>
            </el-table-column>
            <el-table-column prop="comment" label="评论" show-overflow-tooltip min-width="150" />
            <el-table-column prop="created_at" label="时间" width="180">
              <template #default="{ row }">
                {{ formatDate(row.created_at) }}
              </template>
            </el-table-column>
          </el-table>

          <el-pagination
            v-model:current-page="logPage"
            v-model:page-size="logPageSize"
            :total="logTotal"
            :page-sizes="[10, 20, 50, 100]"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="loadLogs"
            @current-change="loadLogs"
            style="margin-top: 20px; justify-content: flex-end"
          />
        </el-card>
      </el-tab-pane>

      <!-- 系统日志 -->
      <el-tab-pane label="系统日志" name="system-logs">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>系统日志</span>
              <div>
                <el-select v-model="logLevel" @change="loadSystemLogs" clearable placeholder="日志级别" style="width: 120px; margin-right: 10px">
                  <el-option label="DEBUG" value="DEBUG" />
                  <el-option label="INFO" value="INFO" />
                  <el-option label="WARNING" value="WARNING" />
                  <el-option label="ERROR" value="ERROR" />
                </el-select>
                <el-input-number
                  v-model="logLines"
                  :min="10"
                  :max="1000"
                  label="行数"
                  style="width: 120px; margin-right: 10px"
                />
                <el-button @click="loadSystemLogs" :loading="systemLogsLoading">刷新</el-button>
              </div>
            </div>
          </template>

          <el-scrollbar height="600px">
            <pre class="log-content">{{ systemLogsText }}</pre>
          </el-scrollbar>
        </el-card>
      </el-tab-pane>

      <!-- 系统配置 -->
      <el-tab-pane label="系统配置" name="config">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>系统配置</span>
              <el-button @click="loadConfig" :loading="configLoading">刷新</el-button>
            </div>
          </template>

          <el-descriptions :column="2" border v-if="systemConfig">
            <el-descriptions-item label="应用名称">{{ systemConfig.app_name }}</el-descriptions-item>
            <el-descriptions-item label="应用版本">{{ systemConfig.app_version }}</el-descriptions-item>
            <el-descriptions-item label="调试模式">
              <el-tag :type="systemConfig.debug ? 'warning' : 'success'">
                {{ systemConfig.debug ? '开启' : '关闭' }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="最大并发请求">{{ systemConfig.max_concurrent_requests }}</el-descriptions-item>
            <el-descriptions-item label="请求超时">{{ systemConfig.request_timeout }}秒</el-descriptions-item>
            <el-descriptions-item label="LLM模型">{{ systemConfig.llm_model_name }}</el-descriptions-item>
            <el-descriptions-item label="LLM模型路径">
              <el-tag :type="systemConfig.llm_model_path === '已配置' ? 'success' : 'info'">
                {{ systemConfig.llm_model_path }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="数据库状态" :span="2">
              <el-space wrap>
                <el-tag>PostgreSQL: {{ systemConfig.databases?.postgresql }}</el-tag>
                <el-tag :type="systemConfig.databases?.neo4j === '已连接' ? 'success' : 'warning'">
                  Neo4j: {{ systemConfig.databases?.neo4j }}
                </el-tag>
                <el-tag :type="systemConfig.databases?.influxdb === '已连接' ? 'success' : 'warning'">
                  InfluxDB: {{ systemConfig.databases?.influxdb }}
                </el-tag>
                <el-tag>MinIO: {{ systemConfig.databases?.minio }}</el-tag>
              </el-space>
            </el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-tab-pane>

      <!-- 健康检查 -->
      <el-tab-pane label="健康检查" name="health">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>系统健康状态</span>
              <el-button @click="loadHealth" :loading="healthLoading">检查</el-button>
            </div>
          </template>

          <div v-if="healthStatus">
            <el-alert
              :title="healthStatus.status === 'healthy' ? '系统运行正常' : '系统部分服务异常'"
              :type="healthStatus.status === 'healthy' ? 'success' : 'warning'"
              :closable="false"
              style="margin-bottom: 20px"
            />

            <el-descriptions :column="2" border>
              <el-descriptions-item label="检查时间">
                {{ formatDate(healthStatus.timestamp) }}
              </el-descriptions-item>
              <el-descriptions-item label="整体状态">
                <el-tag :type="healthStatus.status === 'healthy' ? 'success' : 'warning'">
                  {{ healthStatus.status === 'healthy' ? '健康' : '降级' }}
                </el-tag>
              </el-descriptions-item>
            </el-descriptions>

            <el-divider />

            <h3>服务状态</h3>
            <el-table :data="Object.entries(healthStatus.services || {})" style="margin-top: 20px">
              <el-table-column prop="0" label="服务名称" />
              <el-table-column prop="1.status" label="状态">
                <template #default="{ row }">
                  <el-tag :type="row[1].status === 'healthy' ? 'success' : 'danger'">
                    {{ row[1].status === 'healthy' ? '正常' : '异常' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="1.message" label="消息" />
            </el-table>
          </div>
        </el-card>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import {
  getSystemStats,
  getInteractionLogs,
  getSystemLogs,
  getSystemConfig,
  getSystemHealth
} from '@/api/admin'
import { formatTime } from '@/utils/format'

const activeTab = ref('stats')

// 统计相关
const statsDays = ref(7)
const statsLoading = ref(false)
const systemStats = ref(null)

// 日志相关
const logsLoading = ref(false)
const interactionLogs = ref([])
const logPage = ref(1)
const logPageSize = ref(20)
const logTotal = ref(0)
const dateRange = ref(null)
const ratingFilter = ref(null)
const userIdFilter = ref('')

// 系统日志
const systemLogsLoading = ref(false)
const systemLogsText = ref('')
const logLevel = ref(null)
const logLines = ref(100)

// 配置相关
const configLoading = ref(false)
const systemConfig = ref(null)

// 健康检查
const healthLoading = ref(false)
const healthStatus = ref(null)

onMounted(() => {
  loadStats()
  loadLogs()
  loadConfig()
  loadHealth()
})

const loadStats = async () => {
  statsLoading.value = true
  try {
    systemStats.value = await getSystemStats(statsDays.value)
    await nextTick()
    renderDailyChart()
  } catch (error) {
    ElMessage.error('加载统计信息失败: ' + (error.message || '未知错误'))
  } finally {
    statsLoading.value = false
  }
}

const renderDailyChart = () => {
  if (!systemStats.value?.daily_interactions) return

  const chartDom = document.getElementById('daily-interactions-chart')
  if (!chartDom) return

  const chart = echarts.init(chartDom)
  const data = systemStats.value.daily_interactions

  chart.setOption({
    tooltip: {
      trigger: 'axis'
    },
    xAxis: {
      type: 'category',
      data: data.map(d => d.date)
    },
    yAxis: {
      type: 'value'
    },
    series: [{
      data: data.map(d => d.count),
      type: 'line',
      smooth: true,
      areaStyle: {}
    }]
  })
}

const loadLogs = async () => {
  logsLoading.value = true
  try {
    const params = {
      page: logPage.value,
      page_size: logPageSize.value
    }
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0].toISOString()
      params.end_date = dateRange.value[1].toISOString()
    }
    if (ratingFilter.value !== null) {
      params.rating = ratingFilter.value
    }
    if (userIdFilter.value) {
      params.user_id = parseInt(userIdFilter.value)
    }

    const result = await getInteractionLogs(params)
    interactionLogs.value = result.logs || []
    logTotal.value = result.total || 0
  } catch (error) {
    ElMessage.error('加载日志失败: ' + (error.message || '未知错误'))
  } finally {
    logsLoading.value = false
  }
}

const loadSystemLogs = async () => {
  systemLogsLoading.value = true
  try {
    const result = await getSystemLogs({
      lines: logLines.value,
      level: logLevel.value || undefined
    })
    systemLogsText.value = result.logs?.join('') || result.message || '暂无日志'
  } catch (error) {
    ElMessage.error('加载系统日志失败: ' + (error.message || '未知错误'))
  } finally {
    systemLogsLoading.value = false
  }
}

const loadConfig = async () => {
  configLoading.value = true
  try {
    systemConfig.value = await getSystemConfig()
  } catch (error) {
    ElMessage.error('加载配置失败: ' + (error.message || '未知错误'))
  } finally {
    configLoading.value = false
  }
}

const loadHealth = async () => {
  healthLoading.value = true
  try {
    healthStatus.value = await getSystemHealth()
  } catch (error) {
    ElMessage.error('健康检查失败: ' + (error.message || '未知错误'))
  } finally {
    healthLoading.value = false
  }
}

const formatDate = formatTime
</script>

<style scoped>
.system-log-page {
  height: calc(100vh - 120px);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.stats-content {
  padding: 20px;
}

.feedback-stats {
  margin-top: 20px;
}

.daily-chart {
  margin-top: 20px;
}

.log-content {
  font-family: 'Courier New', monospace;
  font-size: 12px;
  line-height: 1.6;
  padding: 10px;
  background: #1e1e1e;
  color: #d4d4d4;
  margin: 0;
}
</style>
