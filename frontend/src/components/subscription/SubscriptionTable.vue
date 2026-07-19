<script setup lang="ts">
import { VideoPause, VideoPlay } from '@element-plus/icons-vue'
import { formatDateTime, weekdayLabels } from '@/utils/date'
import type { Subscription } from '@/types/domain'

defineProps<{
  items: Subscription[]
  loading?: boolean
}>()

const emit = defineEmits<{
  pause: [id: string]
  resume: [id: string]
  run: [id: string]
  remove: [id: string]
}>()

function scheduleText(item: Subscription): string {
  if (item.schedule_type === 'once') return `一次 · ${formatDateTime(item.scheduled_at)}`
  if (item.schedule_type === 'weekly') {
    return `每${weekdayLabels[item.weekday ?? 1]} · ${item.schedule_time}`
  }
  return `每天 · ${item.schedule_time}`
}
</script>

<template>
  <el-table :data="items" v-loading="loading" row-key="id" class="subscription-table">
    <el-table-column label="订阅查询" min-width="320">
      <template #default="{ row }">
        <div class="query-title">{{ row.original_query }}</div>
        <div class="keywords">
          <el-tag
            v-for="keyword in row.parsed_intent.keywords"
            :key="keyword"
            size="small"
            effect="plain"
          >
            {{ keyword }}
          </el-tag>
          <span>{{ row.parsed_intent.region ?? '不限地区' }}</span>
        </div>
      </template>
    </el-table-column>
    <el-table-column label="执行计划" min-width="150">
      <template #default="{ row }">
        <div class="schedule">{{ scheduleText(row) }}</div>
        <span class="timezone">{{ row.timezone }}</span>
      </template>
    </el-table-column>
    <el-table-column label="下次执行" width="170">
      <template #default="{ row }">{{ formatDateTime(row.next_run_time) }}</template>
    </el-table-column>
    <el-table-column label="上次执行" width="170">
      <template #default="{ row }">{{ formatDateTime(row.last_run_time) }}</template>
    </el-table-column>
    <el-table-column label="状态" width="90">
      <template #default="{ row }">
        <el-tag
          :type="row.status === 'active' ? 'success' : row.status === 'paused' ? 'warning' : 'info'"
        >
          {{ row.status === 'active' ? '已启用' : row.status === 'paused' ? '已暂停' : '已完成' }}
        </el-tag>
      </template>
    </el-table-column>
    <el-table-column label="操作" width="228" fixed="right" align="right">
      <template #default="{ row }">
        <el-button link type="primary" @click="emit('run', row.id)">立即运行</el-button>
        <el-button
          v-if="row.status === 'active'"
          link
          type="warning"
          :icon="VideoPause"
          @click="emit('pause', row.id)"
        >
          暂停
        </el-button>
        <el-button v-else link type="success" :icon="VideoPlay" @click="emit('resume', row.id)">
          启用
        </el-button>
        <el-popconfirm title="确定删除该订阅吗？" @confirm="emit('remove', row.id)">
          <template #reference>
            <el-button link type="danger">删除</el-button>
          </template>
        </el-popconfirm>
      </template>
    </el-table-column>
  </el-table>
</template>

<style scoped lang="scss">
.subscription-table {
  --el-table-header-bg-color: #f7f9fc;
  --el-table-border-color: #edf0f5;
  --el-table-row-hover-bg-color: #f8faff;
}

.query-title {
  max-width: 500px;
  overflow: hidden;
  color: #2b3951;
  font-size: 13px;
  font-weight: 650;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.keywords {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 7px;
  color: #8d99aa;
  font-size: 10px;
}

.schedule {
  color: #43516a;
  font-size: 12px;
  font-weight: 600;
}

.timezone {
  color: #9aa4b4;
  font-size: 10px;
}
</style>
