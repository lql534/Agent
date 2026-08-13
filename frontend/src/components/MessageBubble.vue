<template>
  <div class="message-bubble" :class="message.role">
    <div class="bubble-avatar">
      {{ message.role === 'user' ? '👤' : '🤖' }}
    </div>
    <div class="bubble-content">
      <div class="bubble-header">
        <span class="bubble-role">{{ message.role === 'user' ? '你' : '智析助手' }}</span>
        <span class="bubble-type" v-if="message.type !== 'TEXT'">
          {{ typeLabel(message.type) }}
        </span>
      </div>
      <div class="bubble-body">
        <div v-if="message.type === 'SQL'" class="sql-block">
          <pre><code>{{ message.content }}</code></pre>
        </div>
        <div v-else class="bubble-text">{{ message.content }}</div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { ChatMessage } from '../types'

defineProps<{
  message: ChatMessage
}>()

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
</script>

<style scoped>
.message-bubble {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.message-bubble.user {
  flex-direction: row-reverse;
}

.bubble-avatar {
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

.message-bubble.user .bubble-avatar {
  background: #1a73e8;
  color: #fff;
}

.bubble-content {
  max-width: 75%;
  background: #fff;
  border-radius: 12px;
  padding: 12px 16px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
}

.message-bubble.user .bubble-content {
  background: #e8f0fe;
}

.bubble-header {
  display: flex;
  gap: 8px;
  margin-bottom: 6px;
  font-size: 12px;
}

.bubble-role {
  font-weight: 600;
  color: #333;
}

.bubble-type {
  color: #1a73e8;
  font-size: 11px;
}

.bubble-text {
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
</style>