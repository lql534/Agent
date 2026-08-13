<template>
  <div id="app">
    <header class="app-header">
      <div class="header-left">
        <h1 class="app-title">智析智能体平台</h1>
        <span class="app-subtitle">多智能体数据分析平台</span>
      </div>
      <nav class="header-nav">
        <router-link to="/" class="nav-link" active-class="active">智析对话</router-link>
        <router-link to="/data" class="nav-link" active-class="active">数据分析</router-link>
      </nav>
      <div class="header-right">
        <select v-model="agentMode" class="mode-select" @change="onModeChange">
          <option value="react">ReAct 模式</option>
          <option value="plan_executor">Plan&Executor 模式</option>
        </select>
      </div>
    </header>
    <main class="app-main">
      <router-view />
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useChatStore } from './stores/chat'

const chatStore = useChatStore()
const agentMode = ref(chatStore.agentMode)

function onModeChange() {
  chatStore.setAgentMode(agentMode.value)
}
</script>

<style scoped>
#app {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: #f5f7fa;
}

.app-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  height: 56px;
  background: linear-gradient(135deg, #1a73e8, #0d47a1);
  color: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
  flex-shrink: 0;
}

.header-left {
  display: flex;
  align-items: baseline;
  gap: 12px;
}

.app-title {
  font-size: 20px;
  font-weight: 700;
  margin: 0;
}

.app-subtitle {
  font-size: 12px;
  opacity: 0.8;
}

.header-nav {
  display: flex;
  gap: 8px;
}

.nav-link {
  color: rgba(255, 255, 255, 0.8);
  text-decoration: none;
  padding: 6px 16px;
  border-radius: 6px;
  font-size: 14px;
  transition: all 0.2s;
}

.nav-link:hover {
  background: rgba(255, 255, 255, 0.15);
  color: #fff;
}

.nav-link.active {
  background: rgba(255, 255, 255, 0.25);
  color: #fff;
  font-weight: 600;
}

.header-right {
  display: flex;
  align-items: center;
}

.mode-select {
  padding: 6px 12px;
  border-radius: 6px;
  border: 1px solid rgba(255, 255, 255, 0.3);
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
  font-size: 13px;
  cursor: pointer;
  outline: none;
}

.mode-select option {
  color: #333;
  background: #fff;
}

.app-main {
  flex: 1;
  overflow: hidden;
}
</style>