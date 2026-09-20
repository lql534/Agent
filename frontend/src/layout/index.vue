<template>
  <div class="app-wrapper" :class="{ hideSidebar: collapsed }">
    <Sidebar :collapsed="collapsed" />
    <div class="main-container" :style="{ marginLeft: collapsed ? '64px' : 'var(--ruoyi-sidebar-width)' }">
      <div class="fixed-header">
        <Navbar :collapsed="collapsed" @toggle-sidebar="collapsed = !collapsed" />
      </div>
      <AppMain />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import Sidebar from './components/Sidebar.vue'
import Navbar from './components/Navbar.vue'
import AppMain from './components/AppMain.vue'

const collapsed = ref(false)
</script>

<style scoped>
.app-wrapper {
  position: relative;
  height: 100%;
  width: 100%;
}

.main-container {
  min-height: 100vh;
  transition: margin-left 0.28s;
}

.fixed-header {
  position: sticky;
  top: 0;
  z-index: 9;
}
</style>
