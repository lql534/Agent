<template>
  <div class="chart-panel">
    <div class="chart-header">
      <span class="chart-title">{{ type }}</span>
    </div>
    <div class="chart-placeholder">
      <div class="chart-visual">
        <div v-if="type === 'line' || type === 'line_chart'" class="line-chart">
          <svg viewBox="0 0 300 150" class="chart-svg">
            <polyline
              :points="linePoints"
              fill="none"
              stroke="#1a73e8"
              stroke-width="2"
            />
            <circle
              v-for="(p, i) in chartPoints"
              :key="i"
              :cx="p.x"
              :cy="p.y"
              r="3"
              fill="#1a73e8"
            />
          </svg>
        </div>
        <div v-else-if="type === 'bar' || type === 'bar_chart'" class="bar-chart">
          <svg viewBox="0 0 300 150" class="chart-svg">
            <rect
              v-for="(bar, i) in chartBars"
              :key="i"
              :x="bar.x"
              :y="bar.y"
              :width="bar.width"
              :height="bar.height"
              fill="#1a73e8"
              rx="2"
            />
          </svg>
        </div>
        <div v-else class="chart-fallback">
          📊 {{ type }}
        </div>
      </div>
      <div class="chart-summary" v-if="summary">{{ summary }}</div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  data: any
  type: string
  summary?: string
}>()

const chartPoints = computed(() => {
  const values = Array.isArray(props.data) ? props.data : props.data?.values || []
  if (!values.length) return []
  const max = Math.max(...values, 1)
  const padding = 20
  const w = 300 - padding * 2
  const h = 150 - padding * 2
  return values.map((v: number, i: number) => ({
    x: padding + (i / (values.length - 1 || 1)) * w,
    y: padding + h - (v / max) * h
  }))
})

const linePoints = computed(() => {
  return chartPoints.value.map(p => `${p.x},${p.y}`).join(' ')
})

const chartBars = computed(() => {
  const values = Array.isArray(props.data) ? props.data : props.data?.values || []
  if (!values.length) return []
  const max = Math.max(...values, 1)
  const padding = 20
  const w = 300 - padding * 2
  const h = 150 - padding * 2
  const barWidth = Math.max(8, w / values.length - 4)
  return values.map((v: number, i: number) => {
    const barH = (v / max) * h
    return {
      x: padding + i * (w / values.length) + (w / values.length - barWidth) / 2,
      y: padding + h - barH,
      width: barWidth,
      height: barH
    }
  })
})
</script>

<style scoped>
.chart-panel {
  background: #fff;
  border-radius: 8px;
  border: 1px solid #e0e0e0;
  overflow: hidden;
}

.chart-header {
  padding: 10px 14px;
  border-bottom: 1px solid #eee;
}

.chart-title {
  font-size: 13px;
  font-weight: 600;
  color: #555;
  text-transform: capitalize;
}

.chart-placeholder {
  padding: 16px;
}

.chart-svg {
  width: 100%;
  height: auto;
}

.chart-fallback {
  text-align: center;
  padding: 40px;
  font-size: 24px;
  color: #999;
}

.chart-summary {
  margin-top: 12px;
  font-size: 13px;
  color: #666;
  line-height: 1.5;
}
</style>