<template>
  <div class="data-view">
    <div class="data-header">
      <h2>数据分析工具</h2>
      <div class="data-tabs">
        <button
          v-for="tab in tabs"
          :key="tab.key"
          :class="['tab', { active: activeTab === tab.key }]"
          @click="activeTab = tab.key"
        >
          {{ tab.label }}
        </button>
      </div>
    </div>

    <div class="data-content">
      <div class="query-section">
        <textarea
          v-model="query"
          class="query-input"
          placeholder="输入查询描述..."
          rows="3"
        ></textarea>
        <div class="query-actions">
          <button class="btn btn-primary" @click="runTableRAG">TableRAG 检索</button>
          <button class="btn btn-primary" @click="runNL2SQL">生成 SQL</button>
          <button class="btn btn-primary" @click="runAnalysis">执行分析</button>
        </div>
      </div>

      <div class="results-section" v-if="results.length > 0">
        <div class="result-panel" v-for="(r, i) in results" :key="i">
          <div class="result-header">
            <span class="result-type">{{ r.type }}</span>
            <span class="result-time">{{ r.time }}</span>
          </div>
          <SqlPreview v-if="r.sql" :sql="r.sql" :explanation="r.explanation" />
          <ChartPanel v-if="r.chartData" :data="r.chartData" :type="r.chartType || 'line'" />
          <div class="result-json" v-else>
            <pre>{{ JSON.stringify(r.data, null, 2) }}</pre>
          </div>
        </div>
      </div>
    </div>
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
  height: 100%;
  padding: 24px;
  max-width: 1000px;
  margin: 0 auto;
  width: 100%;
}

.data-header {
  margin-bottom: 20px;
}

.data-header h2 {
  font-size: 20px;
  color: #333;
  margin: 0 0 12px 0;
}

.data-tabs {
  display: flex;
  gap: 4px;
  background: #e8f0fe;
  border-radius: 8px;
  padding: 4px;
}

.tab {
  padding: 8px 16px;
  border: none;
  background: transparent;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
  color: #555;
  transition: all 0.2s;
}

.tab.active {
  background: #fff;
  color: #1a73e8;
  font-weight: 600;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.data-content {
  flex: 1;
  overflow-y: auto;
}

.query-section {
  background: #fff;
  border-radius: 12px;
  padding: 16px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
  margin-bottom: 20px;
}

.query-input {
  width: 100%;
  padding: 10px 14px;
  border: 1px solid #d0d7de;
  border-radius: 8px;
  font-size: 14px;
  resize: none;
  outline: none;
  font-family: inherit;
  box-sizing: border-box;
}

.query-input:focus {
  border-color: #1a73e8;
}

.query-actions {
  display: flex;
  gap: 8px;
  margin-top: 12px;
}

.btn {
  padding: 8px 20px;
  border: none;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-primary {
  background: #1a73e8;
  color: #fff;
}

.btn-primary:hover {
  background: #1557b0;
}

.results-section {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.result-panel {
  background: #fff;
  border-radius: 12px;
  padding: 16px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #eee;
}

.result-type {
  font-weight: 600;
  font-size: 14px;
  color: #1a73e8;
}

.result-time {
  font-size: 12px;
  color: #999;
}

.result-json pre {
  font-size: 12px;
  background: #f8f9fa;
  padding: 12px;
  border-radius: 6px;
  overflow-x: auto;
  margin: 0;
}
</style>