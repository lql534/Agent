<template>
  <div class="thinking-chain">
    <div class="chain-header">
      <h3>思维链</h3>
    </div>
    <div class="chain-content">
      <div v-if="think" class="chain-step think">
        <div class="step-icon">💭</div>
        <div class="step-body">
          <div class="step-label">思考</div>
          <div class="step-text">{{ think }}</div>
        </div>
      </div>
      <div v-if="act" class="chain-step act">
        <div class="step-icon">⚡</div>
        <div class="step-body">
          <div class="step-label">执行</div>
          <div class="step-text">{{ act }}</div>
        </div>
      </div>
      <div v-if="sql" class="chain-step sql">
        <div class="step-icon">📊</div>
        <div class="step-body">
          <div class="step-label">SQL / 计划</div>
          <div class="step-text">{{ sql }}</div>
        </div>
      </div>
      <div v-if="!think && !act && !sql" class="chain-empty">
        <p>等待智能体思考...</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  think: string
  act: string
  sql: string
}>()
</script>

<style scoped>
.thinking-chain {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: #fff;
}

.chain-header {
  padding: 16px;
  border-bottom: 1px solid #e0e0e0;
}

.chain-header h3 {
  margin: 0;
  font-size: 15px;
  color: #333;
}

.chain-content {
  flex: 1;
  overflow-y: auto;
  padding: 12px;
}

.chain-step {
  display: flex;
  gap: 10px;
  margin-bottom: 16px;
  padding: 12px;
  border-radius: 8px;
  background: #f8f9fa;
}

.chain-step.think {
  border-left: 3px solid #ffc107;
}

.chain-step.act {
  border-left: 3px solid #28a745;
}

.chain-step.sql {
  border-left: 3px solid #1a73e8;
}

.step-icon {
  font-size: 18px;
  flex-shrink: 0;
}

.step-body {
  flex: 1;
  min-width: 0;
}

.step-label {
  font-size: 11px;
  font-weight: 600;
  color: #666;
  text-transform: uppercase;
  margin-bottom: 4px;
}

.step-text {
  font-size: 13px;
  color: #333;
  line-height: 1.5;
  word-break: break-word;
}

.chain-empty {
  text-align: center;
  padding: 40px 16px;
  color: #999;
  font-size: 13px;
}
</style>