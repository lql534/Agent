<template>
  <div class="navbar">
    <div class="navbar-left">
      <el-icon class="hamburger" @click="$emit('toggle-sidebar')">
        <Fold v-if="!collapsed" />
        <Expand v-else />
      </el-icon>
      <el-breadcrumb separator="/">
        <el-breadcrumb-item :to="{ path: '/chat' }">首页</el-breadcrumb-item>
        <el-breadcrumb-item>{{ currentTitle }}</el-breadcrumb-item>
      </el-breadcrumb>
    </div>
    <div class="navbar-right">
      <span class="mode-label">Agent 模式</span>
      <el-select v-model="agentMode" size="small" style="width: 160px" @change="onModeChange">
        <el-option label="ReAct 模式" value="react" />
        <el-option label="Plan&Executor" value="plan_executor" />
      </el-select>
      <el-dropdown trigger="click">
        <span class="user-info">
          <el-avatar :size="28">管</el-avatar>
          <span class="user-name">管理员</span>
          <el-icon><ArrowDown /></el-icon>
        </span>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item>个人中心</el-dropdown-item>
            <el-dropdown-item divided>退出登录</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRoute } from 'vue-router'
import { Fold, Expand, ArrowDown } from '@element-plus/icons-vue'
import { useChatStore } from '../../stores/chat'

defineProps<{ collapsed: boolean }>()
defineEmits<{ 'toggle-sidebar': [] }>()

const route = useRoute()
const chatStore = useChatStore()
const agentMode = ref(chatStore.agentMode)

const currentTitle = computed(() => (route.meta.title as string) || '智析对话')

function onModeChange() {
  chatStore.setAgentMode(agentMode.value)
}
</script>

<style scoped>
.navbar {
  height: var(--ruoyi-navbar-height);
  background: var(--ruoyi-navbar-bg);
  border-bottom: 1px solid var(--ruoyi-border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 16px;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
}

.navbar-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.hamburger {
  font-size: 20px;
  cursor: pointer;
  color: var(--ruoyi-text-secondary);
}

.hamburger:hover {
  color: #409eff;
}

.navbar-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.mode-label {
  font-size: 13px;
  color: var(--ruoyi-text-secondary);
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}

.user-name {
  font-size: 13px;
  color: var(--ruoyi-text);
}
</style>
