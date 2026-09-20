<template>
  <div class="chat-view">
    <el-card class="chat-card" shadow="never">
    <div class="chat-container">
      <div class="chat-messages" ref="messagesContainer">
        <div v-if="messages.length === 0" class="welcome-message">
          <div class="welcome-icon">🤖</div>
          <h2>欢迎使用智析智能体平台</h2>
          <p>我可以帮您查询数据、分析趋势、生成报告</p>
          <div class="suggestion-chips">
            <el-tag v-for="s in suggestions" :key="s" class="chip" effect="plain" @click="sendMessage(s)">
              {{ s }}
            </el-tag>
          </div>
        </div>

        <div v-for="msg in messages" :key="msg.id" :class="['message', msg.role]">
          <div class="message-avatar">
            {{ msg.role === 'user' ? '👤' : '🤖' }}
          </div>
          <div class="message-content">
            <div class="message-header">
              <span class="message-role">{{ msg.role === 'user' ? '你' : '智析助手' }}</span>
              <span class="message-type" v-if="msg.type !== 'TEXT'">[{{ typeLabel(msg.type) }}]</span>
            </div>
            <div class="message-body">
              <div v-if="msg.type === 'SQL'" class="sql-block">
                <pre><code>{{ msg.content }}</code></pre>
              </div>
              <template v-else-if="msg.type === 'DATA' && msg.sqlData">
                <div v-if="msg.sqlData.success === false && msg.sqlData.error" class="data-error">
                  {{ msg.sqlData.error }}
                </div>
                <div v-else>
                  <div class="data-meta" v-if="msg.sqlData.sql">
                    <span class="data-meta-label">执行耗时</span>
                    <span>{{ msg.sqlData.executionTimeMs }}ms</span>
                    <span class="data-meta-label">返回行数</span>
                    <span>{{ msg.sqlData.rowCount }}</span>
                    <template v-if="msg.sqlData.riskLevel">
                      <span class="data-meta-label">风险</span>
                      <span :class="['risk-tag', 'risk-' + (msg.sqlData.riskLevel || '').toLowerCase()]">
                        {{ msg.sqlData.riskLevel }}
                      </span>
                    </template>
                  </div>
                  <div class="table-wrap" v-if="msg.sqlData.data && msg.sqlData.data.length > 0">
                    <table class="data-table">
                      <thead>
                        <tr>
                          <th v-for="col in msg.sqlData.columns" :key="col">{{ col }}</th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr v-for="(row, ri) in msg.sqlData.data" :key="ri">
                          <td v-for="col in msg.sqlData.columns || []" :key="col">{{ formatCell(row[col]) }}</td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                  <div v-else class="data-empty">查询无结果</div>
                </div>
              </template>
              <div v-else class="message-text">{{ msg.content }}</div>
            </div>
          </div>
        </div>

        <div v-if="isStreaming" class="message assistant">
          <div class="message-avatar">🤖</div>
          <div class="message-content">
            <div class="streaming-indicator">
              <span v-if="currentThink" class="think-badge">思考中...</span>
              <span v-if="currentAct" class="act-badge">执行中...</span>
              <span class="dot-pulse"></span>
            </div>
          </div>
        </div>
      </div>

      <div class="chat-input-area">
        <el-input
          v-model="inputText"
          type="textarea"
          :rows="2"
          placeholder="输入您的问题，例如：查询上个月销售额Top10产品..."
          @keydown.enter.exact.prevent="sendMessage(inputText)"
          :disabled="isStreaming"
        />
        <el-button type="primary" @click="sendMessage(inputText)" :disabled="isStreaming || !inputText.trim()">
          发送
        </el-button>
      </div>
    </div>
    </el-card>

    <el-card v-if="currentSql || currentThink" class="side-panel" shadow="never">
      <ThinkingChain
        :think="currentThink"
        :act="currentAct"
        :sql="currentSql"
      />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick, watch } from 'vue'
import { useChatStore } from '../stores/chat'
import { chatApi } from '../services/api'
import ThinkingChain from '../components/ThinkingChain.vue'
import type { ChatMessage } from '../types'

const chatStore = useChatStore()
const messages = ref<ChatMessage[]>(chatStore.messages)
const inputText = ref('')
const isStreaming = ref(false)
const currentThink = ref('')
const currentAct = ref('')
const currentSql = ref('')
const messagesContainer = ref<HTMLElement>()

const suggestions = [
  '查询上个月销售额Top10产品',
  '分析最近一年的销售趋势',
  '检测本月异常交易数据',
  '分析用户留存率与哪些因素相关'
]

function typeLabel(type: string): string {
  const labels: Record<string, string> = {
    THINK: '思考',
    ACT: '行动',
    SQL: 'SQL',
    DATA: '数据',
    RESULT: '结果',
    ERROR: '错误'
  }
  return labels[type] || type
}

function formatCell(value: any): string {
  if (value === null || value === undefined) return '-'
  if (value instanceof Object) return JSON.stringify(value)
  return String(value)
}

function sendMessage(text: string) {
  if (!text.trim() || isStreaming.value) return
  const userMsg: ChatMessage = {
    id: Date.now().toString(),
    role: 'user',
    content: text,
    type: 'TEXT',
    timestamp: new Date().toISOString(),
    sessionId: chatStore.sessionId
  }
  messages.value.push(userMsg)
  chatStore.addMessage(userMsg)
  inputText.value = ''
  isStreaming.value = true
  chatStore.setStreaming(true)

  currentThink.value = ''
  currentAct.value = ''
  currentSql.value = ''

  const controller = chatApi.streamChat(
    '/api/chat/stream',
    {
      query: text,
      mode: chatStore.agentMode,
      sessionId: chatStore.sessionId || undefined
    },
    (eventType, data) => {
      handleSseEvent(eventType, data)
    },
    (error) => {
      const errMsg: ChatMessage = {
        id: Date.now().toString(),
        role: 'assistant',
        content: `错误: ${error}`,
        type: 'ERROR',
        timestamp: new Date().toISOString(),
        sessionId: chatStore.sessionId
      }
      messages.value.push(errMsg)
      chatStore.addMessage(errMsg)
      isStreaming.value = false
      chatStore.setStreaming(false)
    }
  )
}

function handleSseEvent(eventType: string, data: string) {
  currentThink.value = ''
  currentAct.value = ''

  switch (eventType) {
    case 'THINKING':
      currentThink.value = data
      chatStore.setThink(data)
      break
    case 'ACTING':
      currentAct.value = data
      chatStore.setAct(data)
      break
    case 'PLAN':
    case 'STEP':
    case 'SQL':
      currentSql.value = data
      chatStore.setSql(data)
      break
    case 'RESULT': {
      const resultMsg: ChatMessage = {
        id: Date.now().toString(),
        role: 'assistant',
        content: data,
        type: 'RESULT',
        timestamp: new Date().toISOString(),
        sessionId: chatStore.sessionId
      }
      messages.value.push(resultMsg)
      chatStore.addMessage(resultMsg)
      break
    }
    case 'DATA': {
      let sqlData: any = null
      try {
        sqlData = JSON.parse(data)
      } catch (e) {
        sqlData = { success: false, error: '无法解析查询结果' }
      }
      const dataMsg: ChatMessage = {
        id: Date.now().toString(),
        role: 'assistant',
        content: '',
        type: 'DATA',
        timestamp: new Date().toISOString(),
        sessionId: chatStore.sessionId,
        sqlData
      }
      messages.value.push(dataMsg)
      chatStore.addMessage(dataMsg)
      break
    }
    case 'ERROR': {
      const errMsg: ChatMessage = {
        id: Date.now().toString(),
        role: 'assistant',
        content: data,
        type: 'ERROR',
        timestamp: new Date().toISOString(),
        sessionId: chatStore.sessionId
      }
      messages.value.push(errMsg)
      chatStore.addMessage(errMsg)
      break
    }
    case 'DONE':
      isStreaming.value = false
      chatStore.setStreaming(false)
      currentThink.value = ''
      currentAct.value = ''
      break
  }
  scrollToBottom()
}

function scrollToBottom() {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}
</script>

<style scoped>
.chat-view {
  display: flex;
  height: calc(100vh - var(--ruoyi-navbar-height) - 32px);
  gap: 12px;
}

.chat-card {
  flex: 1;
  display: flex;
  flex-direction: column;
  border-radius: 4px;
}

.chat-card :deep(.el-card__body) {
  flex: 1;
  display: flex;
  flex-direction: column;
  padding: 0;
  height: 100%;
}

.chat-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  width: 100%;
  min-height: 0;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
}

.welcome-message {
  text-align: center;
  padding: 60px 20px;
}

.welcome-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.welcome-message h2 {
  font-size: 24px;
  color: #333;
  margin-bottom: 8px;
}

.welcome-message p {
  font-size: 14px;
  color: #666;
  margin-bottom: 24px;
}

.suggestion-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  justify-content: center;
}

.chip {
  cursor: pointer;
}

.message {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.message.user {
  flex-direction: row-reverse;
}

.message-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: #e8f0fe;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  flex-shrink: 0;
}

.message.user .message-avatar {
  background: #409eff;
  color: #fff;
}

.message-content {
  max-width: 75%;
  background: #fff;
  border-radius: 12px;
  padding: 12px 16px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
}

.message.user .message-content {
  background: #e8f0fe;
}

.message-header {
  display: flex;
  gap: 8px;
  margin-bottom: 6px;
  font-size: 12px;
}

.message-role {
  font-weight: 600;
  color: #333;
}

.message-type {
  color: #409eff;
  font-size: 11px;
}

.message-text {
  font-size: 14px;
  line-height: 1.6;
  color: #333;
  white-space: pre-wrap;
}

.sql-block {
  background: #1e1e1e;
  border-radius: 8px;
  padding: 12px;
  overflow-x: auto;
}

.sql-block pre {
  margin: 0;
}

.sql-block code {
  font-family: 'Fira Code', monospace;
  font-size: 13px;
  color: #d4d4d4;
  line-height: 1.5;
}

.streaming-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 0;
}

.data-error {
  color: #d93025;
  font-size: 13px;
  padding: 4px 0;
}

.data-meta {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: #666;
  margin-bottom: 8px;
}

.data-meta-label {
  color: #999;
}

.table-wrap {
  max-height: 320px;
  overflow: auto;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
}

.data-table th {
  position: sticky;
  top: 0;
  background: #f5f7fa;
  color: #333;
  font-weight: 600;
  text-align: left;
  padding: 8px 10px;
  border-bottom: 1px solid #e0e0e0;
  white-space: nowrap;
}

.data-table td {
  padding: 6px 10px;
  border-bottom: 1px solid #f0f0f0;
  color: #444;
  white-space: nowrap;
}

.data-table tbody tr:hover {
  background: #f8faff;
}

.data-empty {
  color: #999;
  font-size: 13px;
  padding: 8px 0;
}

.think-badge, .act-badge {
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 10px;
  background: #fff3cd;
  color: #856404;
}

.act-badge {
  background: #d4edda;
  color: #155724;
}

.dot-pulse {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #1a73e8;
  animation: pulse 1.5s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.3; }
}

.chat-input-area {
  display: flex;
  gap: 12px;
  padding: 16px 24px;
  border-top: 1px solid var(--ruoyi-border);
  background: #fff;
  align-items: flex-end;
}

.chat-input-area .el-textarea {
  flex: 1;
}

.side-panel {
  width: 320px;
  flex-shrink: 0;
  border-radius: 4px;
  overflow-y: auto;
}
</style>