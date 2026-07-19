<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { isMockEnabled } from '@/api/http'
import { parseIntent } from '@/api/intents'
import IntentEditor from '@/components/query/IntentEditor.vue'
import type { SearchIntent, SubscriptionCreate } from '@/types/domain'

const visible = defineModel<boolean>({ required: true })
const emit = defineEmits<{
  submit: [payload: SubscriptionCreate]
}>()

const query = ref('最近3个月上海充电桩招标信息，每天9:00汇总发送给我')
const intent = ref<SearchIntent | null>(null)
const parsing = ref(false)

async function handleParse() {
  if (!query.value.trim()) return
  parsing.value = true
  try {
    const result = await parseIntent({
      original_query: query.value.trim(),
      timezone: 'Asia/Shanghai',
    })
    intent.value = result.intent
    if (intent.value.execution_type === 'immediate') intent.value.execution_type = 'scheduled'
    if (intent.value.schedule_type === 'none') intent.value.schedule_type = 'daily'
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '解析失败')
  } finally {
    parsing.value = false
  }
}

function handleSubmit() {
  if (!intent.value?.keywords.length) {
    ElMessage.warning('请至少填写一个关键词')
    return
  }
  if (intent.value.schedule_type === 'once' && !intent.value.scheduled_at) {
    ElMessage.warning('请选择一次性任务的执行时间')
    return
  }
  if (intent.value.schedule_type !== 'once' && !intent.value.schedule_time) {
    ElMessage.warning('请选择执行时间')
    return
  }
  if (intent.value.schedule_type === 'weekly' && !intent.value.weekday) {
    ElMessage.warning('请选择每周执行日期')
    return
  }
  emit('submit', {
    original_query: query.value.trim(),
    parsed_intent: intent.value,
  })
}
</script>

<template>
  <el-dialog v-model="visible" title="创建查询订阅" width="760px" destroy-on-close>
    <div class="dialog-copy">
      {{
        isMockEnabled
          ? '当前为 Mock 模式，订阅仅用于交互演示。'
          : '输入自然语言并确认定时条件，系统将创建可持续执行的增量订阅。'
      }}
    </div>
    <div class="query-row">
      <el-input
        v-model="query"
        type="textarea"
        :rows="2"
        resize="none"
        aria-label="订阅查询"
        placeholder="描述需要定期查询的信息"
      />
      <el-button type="primary" :loading="parsing" :disabled="!query.trim()" @click="handleParse">
        解析条件
      </el-button>
    </div>
    <el-alert
      v-if="!intent"
      title="解析后可检查关键词、地区、日期与调度设置"
      type="info"
      :closable="false"
      show-icon
    />
    <div v-else class="intent-block">
      <IntentEditor v-model="intent" />
    </div>
    <template #footer>
      <el-button @click="visible = false">取消</el-button>
      <el-button type="primary" :disabled="!intent" @click="handleSubmit">创建订阅</el-button>
    </template>
  </el-dialog>
</template>

<style scoped lang="scss">
.dialog-copy {
  margin: -5px 0 16px;
  color: #7a879b;
  font-size: 12px;
}

.query-row {
  display: grid;
  grid-template-columns: 1fr auto;
  align-items: end;
  gap: 12px;
  margin-bottom: 18px;
}

.intent-block {
  max-height: 52vh;
  overflow-y: auto;
  padding: 18px 5px 0;
  border-top: 1px solid #edf0f5;
}
</style>
