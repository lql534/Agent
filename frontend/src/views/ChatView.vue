<template>
  <div class="chat-view">
    <div class="chat-container">
      <div class="chat-messages" ref="messagesContainer">
        <div v-if="messages.length === 0" class="welcome-message">
          <div class="welcome-icon">🤖</div>
          <h2>欢迎使用智析智能体平台</h2>
          <p>我可以帮您查询数据、分析趋势、生成报告</p>
          <div class="suggestion-chips">
            <button v-for="s in suggestions" :key="s" class="chip" @click="sendMessage(s)">
              {{ s }}
            </button>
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
        <textarea
          v-model="inputText"
          class="chat-input"
          placeholder="输入您的问题，例如：查询上个月销售额Top10产品..."
          @keydown.enter.exact.prevent="sendMessage(inputText)"
          :disabled="isStreaming"
          rows="2"
        ></textarea>
        <button
          class="send-button"
          @click="sendMessage(inputText)"
          :disabled="isStreaming || !inputText.trim()"
        >
          发送
        </button>
      </div>
    </div>

    <div class="side-panel" v-if="currentSql || currentThink">
      <ThinkingChain
        :think="currentThink"
        :act="currentAct"
        :sql="currentSql"
      />
    </div>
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
    RESULT: '结果',
    ERROR: '错误'
  }
  return labels[type] || type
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
  height: 100%;
  gap: 0;
}

.chat-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  max-width: 900px;
  margin: 0 auto;
  width: 100%;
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
  padding: 8px 16px;
  border: 1px solid #d0d7de;
  border-radius: 20px;
  background: #fff;
  color: #1a73e8;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
}

.chip:hover {
  background: #e8f0fe;
  border-color: #1a73e8;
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
  background: #1a73e8;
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
  color: #1a73e8;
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
  border-top: 1px solid #e0e0e0;
  background: #fff;
}

.chat-input {
  flex: 1;
  padding: 10px 14px;
  border: 1px solid #d0d7de;
  border-radius: 8px;
  font-size: 14px;
  resize: none;
  outline: none;
  font-family: inherit;
  transition: border-color 0.2s;
}

.chat-input:focus {
  border-color: #1a73e8;
  box-shadow: 0 0 0 2px rgba(26, 115, 232, 0.15);
}

.send-button {
  padding: 10px 24px;
  background: #1a73e8;
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
  white-space: nowrap;
}

.send-button:hover:not(:disabled) {
  background: #1557b0;
}

.send-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.side-panel {
  width: 320px;
  border-left: 1px solid #e0e0e0;
  overflow-y: auto;
  flex-shrink: 0;
}
</style>