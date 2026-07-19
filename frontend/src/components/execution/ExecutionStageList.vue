<script setup lang="ts">
import { Check, Loading } from '@element-plus/icons-vue'
import type { ExecutionStage } from '@/types/domain'

defineProps<{
  stages: ExecutionStage[]
}>()
</script>

<template>
  <div class="stage-list">
    <div v-for="(item, index) in stages" :key="item.stage" class="stage-row" :class="item.status">
      <div class="rail">
        <div class="stage-icon">
          <el-icon v-if="item.status === 'succeeded'"><Check /></el-icon>
          <el-icon v-else-if="item.status === 'running'" class="is-loading"><Loading /></el-icon>
          <span v-else>{{ index + 1 }}</span>
        </div>
        <div v-if="index < stages.length - 1" class="line"></div>
      </div>
      <div class="stage-content">
        <div class="stage-heading">
          <strong>{{ item.label }}</strong>
          <el-tag v-if="item.status === 'running'" type="primary" size="small" effect="light">
            进行中
          </el-tag>
          <span v-else-if="item.status === 'succeeded'" class="completed-label">已完成</span>
          <span v-else class="pending-label">等待中</span>
        </div>
        <p>{{ item.message }}</p>
        <el-progress
          v-if="item.status === 'running' && item.total_units"
          :percentage="Math.round(((item.completed_units ?? 0) / item.total_units) * 100)"
          :stroke-width="5"
          :show-text="false"
        />
      </div>
    </div>
  </div>
</template>

<style scoped lang="scss">
.stage-row {
  display: grid;
  grid-template-columns: 30px 1fr;
  gap: 14px;
  min-height: 72px;
}

.rail {
  display: flex;
  align-items: center;
  flex-direction: column;
}

.stage-icon {
  display: grid;
  width: 28px;
  height: 28px;
  flex: 0 0 auto;
  place-items: center;
  border: 1px solid #dbe2ee;
  border-radius: 9px;
  color: #9aa7ba;
  background: #fff;
  font-size: 11px;
  font-weight: 700;
}

.line {
  width: 1px;
  min-height: 44px;
  flex: 1;
  background: #e6eaf1;
}

.stage-row.succeeded .stage-icon {
  border-color: #bde7d5;
  color: #168b5c;
  background: #ecfbf4;
}

.stage-row.succeeded .line {
  background: #bde7d5;
}

.stage-row.running .stage-icon {
  border-color: #8cadff;
  color: #fff;
  background: #356df3;
  box-shadow: 0 5px 15px rgb(53 109 243 / 25%);
}

.stage-content {
  padding: 4px 0 18px;
}

.stage-heading {
  display: flex;
  align-items: center;
  gap: 10px;
}

.stage-heading strong {
  color: #273650;
  font-size: 13px;
}

.stage-content p {
  margin: 6px 0 0;
  color: #8995a8;
  font-size: 11px;
  line-height: 1.5;
}

.stage-content .el-progress {
  max-width: 320px;
  margin-top: 10px;
}

.completed-label,
.pending-label {
  font-size: 10px;
}

.completed-label {
  color: #29956c;
}

.pending-label {
  color: #a1aabc;
}
</style>
