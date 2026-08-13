<template>
  <div class="chat-panel">
    <div class="panel-header">
      <h3>对话</h3>
      <button class="clear-btn" @click="$emit('clear')">清空</button>
    </div>
    <div class="panel-messages" ref="panelRef">
      <MessageBubble
        v-for="msg in messages"
        :key="msg.id"
        :message="msg"
      />
    </div>
    <div class="panel-input">
      <textarea
        :value="modelValue"
        @input="$emit('update:modelValue', ($event.target as HTMLTextAreaElement).value)"
        placeholder="输入消息..."
        rows="2"
        @keydown.enter.exact.prevent="$emit('send')"
      ></textarea>
      <button @click="$emit('send')" class="send-btn">发送</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import MessageBubble from './MessageBubble.vue'
import type { ChatMessage } from '../types'

defineProps<{
  messages: ChatMessage[]
  modelValue: string
}>()

defineEmits<{
  'update:modelValue': [value: string]
  send: []
  clear: []
}>()

const panelRef = ref<HTMLElement>()
</script>

<style scoped>
.chat-panel {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: #fff;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  border-bottom: 1px solid #e0e0e0;
}

.panel-header h3 {
  margin: 0;
  font-size: 15px;
  color: #333;
}

.clear-btn {
  padding: 4px 12px;
  border: 1px solid #d0d7de;
  border-radius: 4px;
  background: #fff;
  color: #666;
  font-size: 12px;
  cursor: pointer;
}

.clear-btn:hover {
  background: #f0f0f0;
}

.panel-messages {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
}

.panel-input {
  display: flex;
  gap: 8px;
  padding: 12px 16px;
  border-top: 1px solid #e0e0e0;
}

.panel-input textarea {
  flex: 1;
  padding: 8px 12px;
  border: 1px solid #d0d7de;
  border-radius: 6px;
  font-size: 13px;
  resize: none;
  outline: none;
}

.panel-input textarea:focus {
  border-color: #1a73e8;
}

.send-btn {
  padding: 8px 16px;
  background: #1a73e8;
  color: #fff;
  border: none;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
}

.send-btn:hover {
  background: #1557b0;
}
</style>