<script setup lang="ts">
import { ref } from 'vue'
import { storeToRefs } from 'pinia'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Check, InfoFilled } from '@element-plus/icons-vue'
import QueryInput from '@/components/query/QueryInput.vue'
import IntentEditor from '@/components/query/IntentEditor.vue'
import { createExecution } from '@/api/executions'
import { createSubscription } from '@/api/subscriptions'
import { useQueryStore } from '@/stores/query'

const router = useRouter()
const store = useQueryStore()
const { originalQuery, parseResult, parsing } = storeToRefs(store)
const submitting = ref(false)

async function handleParse() {
  if (!originalQuery.value.trim()) return
  try {
    await store.parse()
    ElMessage.success('解析完成，请确认查询条件')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '意图解析失败')
  }
}

function validateIntent(): boolean {
  const intent = parseResult.value?.intent
  if (!intent?.keywords.length) {
    ElMessage.warning('请至少填写一个主题关键词')
    return false
  }
  if (!intent.start_date || !intent.end_date) {
    ElMessage.warning('请确认查询日期范围')
    return false
  }
  if (intent.execution_type !== 'immediate') {
    if (intent.schedule_type === 'none') {
      ElMessage.warning('请选择调度频率')
      return false
    }
    if (intent.schedule_type === 'once' && !intent.scheduled_at) {
      ElMessage.warning('请选择一次性任务的执行时间')
      return false
    }
    if (intent.schedule_type !== 'once' && !intent.schedule_time) {
      ElMessage.warning('请选择定时执行时间')
      return false
    }
  }
  return true
}

async function handleConfirm() {
  if (!parseResult.value || !validateIntent()) return
  const intent = parseResult.value.intent
  submitting.value = true
  try {
    if (intent.execution_type !== 'immediate') {
      await createSubscription({
        original_query: originalQuery.value,
        parsed_intent: intent,
      })
      ElMessage.success('订阅已创建')
    }

    if (intent.execution_type !== 'scheduled') {
      const execution = await createExecution({
        parse_id: parseResult.value.parse_id,
        original_query: originalQuery.value,
        intent,
      })
      await router.push(`/executions/${execution.id}`)
      return
    }

    await router.push('/subscriptions')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '任务创建失败')
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="page query-page">
    <header class="page-header">
      <div>
        <div class="eyebrow">Intelligent Search</div>
        <h1 class="page-title">智能查询</h1>
        <p class="page-description">把复杂的检索条件交给系统解析，执行前仍由你做最终确认。</p>
      </div>
      <div class="header-note"><InfoFilled /> 数据范围与来源将在执行时由后端确认</div>
    </header>

    <QueryInput v-model="originalQuery" :loading="parsing" @parse="handleParse" />

    <el-card v-if="parseResult" class="surface-card intent-card" shadow="never">
      <template #header>
        <div class="card-header">
          <div>
            <h2 class="section-title"><span class="title-index">2</span>确认解析结果</h2>
            <p>字段均可修改，提交时会再次校验。</p>
          </div>
          <el-tag type="success" effect="light"><Check /> 结构化完成</el-tag>
        </div>
      </template>

      <el-alert
        v-for="warning in parseResult.warnings"
        :key="warning"
        :title="warning"
        type="warning"
        :closable="false"
        show-icon
        class="warning"
      />
      <IntentEditor v-model="parseResult.intent" />

      <div class="confirm-bar">
        <div>
          <strong>准备提交查询</strong>
          <span>系统将按照上方确认后的条件创建执行或订阅。</span>
        </div>
        <div class="confirm-actions">
          <el-button @click="store.reset()">重新输入</el-button>
          <el-button type="primary" size="large" :loading="submitting" @click="handleConfirm">
            确认并继续
          </el-button>
        </div>
      </div>
    </el-card>
  </div>
</template>

<style scoped lang="scss">
.header-note {
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 10px 13px;
  border: 1px solid #dfe6f1;
  border-radius: 9px;
  color: #718099;
  background: #fff;
  font-size: 11px;
}

.header-note svg {
  width: 14px;
  color: #4d78df;
}

.intent-card {
  margin-top: 24px;
}

.intent-card :deep(.el-card__header) {
  padding: 20px 24px;
}

.intent-card :deep(.el-card__body) {
  padding: 22px 24px 0;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.card-header p {
  margin: 6px 0 0 34px;
  color: #8a96a9;
  font-size: 11px;
}

.warning {
  margin-bottom: 14px;
}

.confirm-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  margin: 8px -24px 0;
  padding: 18px 24px;
  border-top: 1px solid #ebeff5;
  border-radius: 0 0 16px 16px;
  background: #fafbfd;
}

.confirm-bar strong,
.confirm-bar span {
  display: block;
}

.confirm-bar strong {
  color: #344259;
  font-size: 12px;
}

.confirm-bar span {
  margin-top: 4px;
  color: #8b97a9;
  font-size: 10px;
}

.confirm-actions {
  display: flex;
  gap: 8px;
}

@media (max-width: 700px) {
  .confirm-bar {
    align-items: stretch;
    flex-direction: column;
  }
}
</style>
