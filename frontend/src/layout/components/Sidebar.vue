<template>
  <div class="sidebar-container" :class="{ collapsed }">
    <div class="sidebar-logo">
      <span class="logo-icon">智</span>
      <span v-show="!collapsed" class="logo-title">智析智能体平台</span>
    </div>
    <el-scrollbar>
      <el-menu
        :default-active="activeMenu"
        :collapse="collapsed"
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409eff"
        :collapse-transition="false"
        router
      >
        <el-menu-item index="/chat">
          <el-icon><ChatDotRound /></el-icon>
          <template #title>智析对话</template>
        </el-menu-item>
        <el-menu-item index="/data">
          <el-icon><DataAnalysis /></el-icon>
          <template #title>数据分析</template>
        </el-menu-item>
      </el-menu>
    </el-scrollbar>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { ChatDotRound, DataAnalysis } from '@element-plus/icons-vue'

defineProps<{ collapsed: boolean }>()

const route = useRoute()
const activeMenu = computed(() => route.path)
</script>

<style scoped>
.sidebar-container {
  width: var(--ruoyi-sidebar-width);
  height: 100vh;
  background: var(--ruoyi-sidebar-bg);
  position: fixed;
  left: 0;
  top: 0;
  z-index: 1001;
  box-shadow: 2px 0 6px rgba(0, 21, 41, 0.15);
  transition: width 0.28s;
  overflow: hidden;
}

.sidebar-logo {
  height: 50px;
  display: flex;
  align-items: center;
  padding: 0 16px;
  background: #2b2f3a;
  color: #fff;
  gap: 10px;
}

.logo-icon {
  width: 32px;
  height: 32px;
  border-radius: 6px;
  background: #409eff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  flex-shrink: 0;
}

.logo-title {
  font-size: 14px;
  font-weight: 600;
  white-space: nowrap;
}

.el-menu {
  border-right: none;
}

:deep(.el-menu-item) {
  margin: 2px 8px;
  border-radius: 4px;
  height: 44px;
}

:deep(.el-menu-item.is-active) {
  background: rgba(64, 158, 255, 0.15) !important;
}

:deep(.el-menu-item:hover) {
  background: var(--ruoyi-sidebar-hover) !important;
}

.sidebar-container.collapsed {
  width: 64px;
}
</style>
