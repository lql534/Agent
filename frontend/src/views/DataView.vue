<template>
  <div class="data-view">
    <el-card shadow="never" class="query-card">
      <template #header>
        <div class="card-header">
          <span class="card-title">数据分析工具</span>
          <el-tabs v-model="activeTab" class="header-tabs">
            <el-tab-pane v-for="tab in tabs" :key="tab.key" :label="tab.label" :name="tab.key" />
          </el-tabs>
        </div>
      </template>

      <el-input
        v-model="query"
        type="textarea"
        :rows="3"
        placeholder="输入查询描述，例如：分析最近三个月销售趋势..."
      />
      <div class="query-actions">
        <el-button type="primary" @click="runTableRAG">TableRAG 检索</el-button>
        <el-button type="primary" plain @click="runNL2SQL">生成 SQL</el-button>
        <el-button type="success" @click="runAnalysis">执行分析</el-button>
      </div>
    </el-card>

    <div class="results-section" v-if="results.length > 0">
      <el-card v-for="(r, i) in results" :key="i" shadow="hover" class="result-panel">
        <template #header>
          <div class="result-header">
            <el-tag type="primary" effect="plain">{{ r.type }}</el-tag>
            <span class="result-time">{{ r.time }}</span>
          </div>
        </template>
        <SqlPreview v-if="r.sql" :sql="r.sql" :explanation="r.explanation" />
        <ChartPanel v-if="r.chartData" :data="r.chartData" :type="r.chartType || 'line'" />
        <div class="result-json" v-else>
          <pre>{{ JSON.stringify(r.data, null, 2) }}</pre>
        </div>
      </el-card>
    </div>

    <el-empty v-else description="输入查询后点击上方按钮开始分析" />
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { dataApi } from '../services/api'
import SqlPreview from '../components/SqlPreview.vue'
import ChartPanel from '../components/ChartPanel.vue'

const activeTab = ref('query')
const query = ref('')
const results = ref<any[]>([])

const tabs = [
  { key: 'query', label: '数据查询' },
  { key: 'trend', label: '趋势分析' },
  { key: 'anomaly', label: '异常检测' },
  { key: 'correlation', label: '相关性分析' }
]

async function runTableRAG() {
  if (!query.value.trim()) return
  try {
    const res = await dataApi.retrieveAll(query.value)
    results.value.unshift({
      type: 'TableRAG 检索结果',
      time: new Date().toLocaleTimeString(),
      data: res.data
    })
  } catch (e: any) {
    results.value.unshift({ type: '错误', time: new Date().toLocaleTimeString(), data: { error: e.message } })
  }
}

async function runNL2SQL() {
  if (!query.value.trim()) return
  try {
    const ragRes = await dataApi.retrieveAll(query.value)
    const tables = ragRes.data.tables || []
    const fields = ragRes.data.fields || []
    const res = await dataApi.generateSql(query.value, tables, fields)
    results.value.unshift({
      type: 'SQL 生成结果',
      time: new Date().toLocaleTimeString(),
      sql: res.data.sql,
      explanation: res.data.explanation,
      data: res.data
    })
  } catch (e: any) {
    results.value.unshift({ type: '错误', time: new Date().toLocaleTimeString(), data: { error: e.message } })
  }
}

async function runAnalysis() {
  if (!query.value.trim()) return
  try {
    const res = await dataApi.analyzeByType(activeTab.value, {
      query: query.value,
      table_name: '',
      target_field: ''
    })
    results.value.unshift({
      type: `${activeTab.value} 分析结果`,
      time: new Date().toLocaleTimeString(),
      data: res.data
    })
  } catch (e: any) {
    results.value.unshift({ type: '错误', time: new Date().toLocaleTimeString(), data: { error: e.message } })
  }
}
</script>

<style scoped>
.data-view {
  display: flex;
  flex-direction: column;
  gap: 16px;
  max-width: 1100px;
}

.query-card {
  border-radius: 4px;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--ruoyi-text);
}

.header-tabs {
  margin-bottom: -8px;
}

.header-tabs :deep(.el-tabs__header) {
  margin: 0;
}

.query-actions {
  display: flex;
  gap: 8px;
  margin-top: 12px;
}

.results-section {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.result-panel {
  border-radius: 4px;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.result-time {
  font-size: 12px;
  color: #909399;
}

.result-json pre {
  font-size: 12px;
  background: #f5f7fa;
  padding: 12px;
  border-radius: 4px;
  overflow-x: auto;
  margin: 0;
}
</style>
