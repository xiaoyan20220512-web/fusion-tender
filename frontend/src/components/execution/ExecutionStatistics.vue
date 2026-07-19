<script setup lang="ts">
import type { ExecutionStatistics } from '@/types/domain'

defineProps<{
  statistics: ExecutionStatistics
  compact?: boolean
}>()

const cards: Array<{ key: keyof ExecutionStatistics; label: string; tone: string }> = [
  { key: 'discovered_count', label: '原始发现', tone: 'blue' },
  { key: 'date_filtered_count', label: '时间过滤后', tone: 'cyan' },
  { key: 'topic_filtered_count', label: '主题过滤后', tone: 'violet' },
  { key: 'deduplicated_count', label: '去重后', tone: 'orange' },
  { key: 'final_count', label: '最终输出', tone: 'green' },
]
</script>

<template>
  <div class="stat-grid" :class="{ compact }">
    <div v-for="card in cards" :key="card.key" class="stat-card" :class="card.tone">
      <div class="stat-value">{{ statistics[card.key] }}</div>
      <div class="stat-label">{{ card.label }}</div>
    </div>
  </div>
</template>

<style scoped lang="scss">
.stat-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 12px;
}

.stat-card {
  position: relative;
  overflow: hidden;
  min-height: 104px;
  padding: 20px;
  border: 1px solid #e7ebf3;
  border-radius: 14px;
  background: #fff;
}

.stat-card::after {
  position: absolute;
  top: 17px;
  right: 16px;
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: currentColor;
  content: '';
  opacity: 0.7;
}

.stat-value {
  color: #1d2b45;
  font-size: 29px;
  font-weight: 760;
  letter-spacing: -1px;
}

.stat-label {
  margin-top: 7px;
  color: #7b899f;
  font-size: 11px;
}

.blue {
  color: #3d73ed;
}

.cyan {
  color: #1aa6b7;
}

.violet {
  color: #7859e8;
}

.orange {
  color: #e4872d;
}

.green {
  color: #22a06b;
}

.compact .stat-card {
  min-height: 88px;
  padding: 16px;
}

.compact .stat-value {
  font-size: 24px;
}

@media (max-width: 1050px) {
  .stat-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
