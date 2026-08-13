import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { ChatMessage } from '../types'

export const useChatStore = defineStore('chat', () => {
  const messages = ref<ChatMessage[]>([])
  const sessionId = ref<string>('')
  const agentMode = ref<string>('react')
  const isStreaming = ref<boolean>(false)
  const currentThink = ref<string>('')
  const currentAct = ref<string>('')
  const currentSql = ref<string>('')

  function addMessage(msg: ChatMessage) {
    messages.value.push(msg)
  }

  function clearMessages() {
    messages.value = []
    currentThink.value = ''
    currentAct.value = ''
    currentSql.value = ''
  }

  function setSessionId(id: string) {
    sessionId.value = id
  }

  function setAgentMode(mode: string) {
    agentMode.value = mode
  }

  function setStreaming(val: boolean) {
    isStreaming.value = val
  }

  function setThink(think: string) {
    currentThink.value = think
  }

  function setAct(act: string) {
    currentAct.value = act
  }

  function setSql(sql: string) {
    currentSql.value = sql
  }

  return {
    messages,
    sessionId,
    agentMode,
    isStreaming,
    currentThink,
    currentAct,
    currentSql,
    addMessage,
    clearMessages,
    setSessionId,
    setAgentMode,
    setStreaming,
    setThink,
    setAct,
    setSql
  }
})