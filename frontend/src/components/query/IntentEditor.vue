<script setup lang="ts">
import { computed } from 'vue'
import type { SearchIntent } from '@/types/domain'

const intent = defineModel<SearchIntent>({ required: true })

const dateRange = computed({
  get: (): [string, string] => [intent.value.start_date, intent.value.end_date],
  set: ([start, end]: [string, string]) => {
    intent.value.start_date = start
    intent.value.end_date = end
    intent.value.date_range_type = 'absolute'
    intent.value.relative_value = null
    intent.value.relative_unit = null
  },
})

const hasSchedule = computed(() => intent.value.execution_type !== 'immediate')
</script>

<template>
  <div class="intent-editor">
    <div class="form-grid">
      <el-form-item label="主题关键词" required>
        <el-select
          v-model="intent.keywords"
          multiple
          filterable
          allow-create
          default-first-option
          placeholder="输入后按回车添加"
        />
      </el-form-item>
      <el-form-item label="地区">
        <el-input v-model="intent.region" clearable placeholder="不限地区" />
      </el-form-item>
      <el-form-item label="排除关键词">
        <el-select
          v-model="intent.exclude_keywords"
          multiple
          filterable
          allow-create
          default-first-option
          placeholder="可选：输入后按回车添加"
        />
      </el-form-item>
      <el-form-item label="金额范围（元）">
        <div class="amount-range">
          <el-input-number
            v-model="intent.min_amount"
            :min="0"
            :step="10000"
            :controls="false"
            placeholder="最低金额"
          />
          <span>至</span>
          <el-input-number
            v-model="intent.max_amount"
            :min="0"
            :step="10000"
            :controls="false"
            placeholder="最高金额"
          />
        </div>
      </el-form-item>
      <el-form-item label="查询日期" required class="date-field">
        <el-date-picker
          v-model="dateRange"
          type="daterange"
          value-format="YYYY-MM-DD"
          range-separator="至"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
        />
        <div v-if="intent.date_range_type === 'relative'" class="field-hint">
          相对时间：最近 {{ intent.relative_value }}
          {{
            intent.relative_unit === 'day' ? '天' : intent.relative_unit === 'week' ? '周' : '个月'
          }}， 订阅执行时将重新计算。
        </div>
      </el-form-item>
      <el-form-item label="执行方式" required>
        <el-radio-group v-model="intent.execution_type">
          <el-radio-button value="immediate">立即执行</el-radio-button>
          <el-radio-button value="scheduled">仅定时</el-radio-button>
          <el-radio-button value="immediate_and_scheduled">立即并定时</el-radio-button>
        </el-radio-group>
      </el-form-item>
    </div>

    <div v-if="hasSchedule" class="schedule-panel">
      <div class="schedule-label">调度设置</div>
      <el-form-item label="频率" required>
        <el-select v-model="intent.schedule_type">
          <el-option label="一次性" value="once" />
          <el-option label="每天" value="daily" />
          <el-option label="每周" value="weekly" />
        </el-select>
      </el-form-item>
      <el-form-item v-if="intent.schedule_type === 'once'" label="执行时间" required>
        <el-date-picker
          v-model="intent.scheduled_at"
          type="datetime"
          value-format="YYYY-MM-DDTHH:mm:ssZ"
          placeholder="选择日期和时间"
        />
      </el-form-item>
      <el-form-item v-else label="执行时间" required>
        <el-time-select
          v-model="intent.schedule_time"
          start="00:00"
          step="00:30"
          end="23:30"
          placeholder="选择时间"
        />
      </el-form-item>
      <el-form-item v-if="intent.schedule_type === 'weekly'" label="星期" required>
        <el-select v-model="intent.weekday">
          <el-option
            v-for="day in 7"
            :key="day"
            :label="`周${'一二三四五六日'[day - 1]}`"
            :value="day"
          />
        </el-select>
      </el-form-item>
      <div class="timezone">时区：{{ intent.timezone }}</div>
    </div>
  </div>
</template>

<style scoped lang="scss">
.form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 2px 24px;
}

.form-grid :deep(.el-form-item) {
  display: block;
  margin-bottom: 20px;
}

:deep(.el-form-item__label) {
  margin-bottom: 7px;
  color: #506078;
  font-size: 12px;
  font-weight: 650;
}

:deep(.el-select),
:deep(.el-date-editor) {
  width: 100%;
}

.amount-range {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  gap: 8px;
}

.amount-range :deep(.el-input-number) {
  width: 100%;
}

.date-field {
  grid-column: span 1;
}

.field-hint {
  margin-top: 6px;
  color: #7d8ca4;
  font-size: 11px;
  line-height: 1.5;
}

.schedule-panel {
  display: grid;
  grid-template-columns: 90px repeat(3, minmax(150px, 1fr)) auto;
  align-items: end;
  gap: 16px;
  margin-top: 2px;
  padding: 18px;
  border: 1px solid #e2e9fb;
  border-radius: 12px;
  background: #f7f9ff;
}

.schedule-panel :deep(.el-form-item) {
  display: block;
  margin: 0;
}

.schedule-label {
  align-self: center;
  color: #315cc9;
  font-size: 12px;
  font-weight: 700;
}

.timezone {
  align-self: center;
  color: #8794a8;
  font-size: 11px;
  white-space: nowrap;
}

@media (max-width: 1050px) {
  .form-grid {
    grid-template-columns: 1fr;
  }

  .schedule-panel {
    grid-template-columns: 1fr 1fr;
  }
}
</style>
