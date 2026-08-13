<template>
  <div class="sql-preview">
    <div class="sql-header">
      <span class="sql-title">SQL 查询</span>
      <button class="copy-btn" @click="copySql">复制</button>
    </div>
    <pre class="sql-code"><code>{{ sql }}</code></pre>
    <div v-if="explanation" class="sql-explanation">
      <span class="explanation-label">说明：</span>{{ explanation }}
    </div>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  sql: string
  explanation?: string
}>()

function copySql() {
  const el = document.querySelector('.sql-code code')
  if (el) {
    navigator.clipboard.writeText(el.textContent || '')
  }
}
</script>

<style scoped>
.sql-preview {
  background: #1e1e1e;
  border-radius: 8px;
  overflow: hidden;
}

.sql-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: #2d2d2d;
}

.sql-title {
  font-size: 12px;
  font-weight: 600;
  color: #aaa;
}

.copy-btn {
  padding: 2px 8px;
  border: 1px solid #555;
  border-radius: 4px;
  background: transparent;
  color: #aaa;
  font-size: 11px;
  cursor: pointer;
}

.copy-btn:hover {
  background: #444;
  color: #fff;
}

.sql-code {
  margin: 0;
  padding: 12px;
  overflow-x: auto;
}

.sql-code code {
  font-family: 'Fira Code', monospace;
  font-size: 13px;
  color: #d4d4d4;
  line-height: 1.5;
}

.sql-explanation {
  padding: 8px 12px;
  font-size: 12px;
  color: #999;
  background: #252525;
  border-top: 1px solid #333;
}

.explanation-label {
  color: #888;
  font-weight: 600;
}
</style>