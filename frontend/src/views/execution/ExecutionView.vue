<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Close, Document, Refresh } from '@element-plus/icons-vue'
import { cancelExecution } from '@/api/executions'
import ExecutionStageList from '@/components/execution/ExecutionStageList.vue'
import ExecutionStatistics from '@/components/execution/ExecutionStatistics.vue'
import { useExecutionPolling } from '@/composables/useExecutionPolling'

const route = useRoute()
const router = useRouter()
const executionId = computed(() => String(route.params.executionId))
const { execution, loading, error, start, refresh } = useExecutionPolling()

const terminal = computed(() =>
  execution.value
    ? ['succeeded', 'partial_success', 'failed', 'cancelled'].includes(execution.value.status)
    : false,
)

const successful = computed(() =>
  execution.value ? ['succeeded', 'partial_success'].includes(execution.value.status) : false,
)

const statusText = computed(() => {
  const status = execution.value?.status
  return {
    queued: '等待执行',
    running: '执行中',
    partial_success: '部分完成',
    succeeded: '执行完成',
    failed: '执行失败',
    cancelled: '已取消',
  }[status ?? 'queued']
})

const currentStageLabel = computed(() => {
  const current = execution.value
  return current?.stages.find((item) => item.stage === current.current_stage)?.label ?? '等待开始'
})

async function handleCancel() {
  try {
    await cancelExecution(executionId.value)
    await refresh(executionId.value)
    ElMessage.success('任务已取消')
  } catch (caught) {
    ElMessage.error(caught instanceof Error ? caught.message : '取消失败')
  }
}

onMounted(() => void start(executionId.value))
</script>

<template>
  <div class="page execution-page">
    <header class="page-header">
      <div>
        <el-button link :icon="ArrowLeft" @click="router.push('/query')">返回智能查询</el-button>
        <div class="eyebrow">Execution Pipeline</div>
        <h1 class="page-title">查询执行过程</h1>
        <p class="page-description">页面展示接口返回的真实阶段状态，不在前端估算任务完成情况。</p>
      </div>
      <div class="header-actions">
        <el-button :icon="Refresh" :loading="loading" @click="refresh(executionId)"
          >刷新状态</el-button
        >
        <el-button
          v-if="execution && !terminal"
          type="danger"
          plain
          :icon="Close"
          @click="handleCancel"
        >
          取消任务
        </el-button>
      </div>
    </header>

    <el-alert v-if="error" :title="error" type="error" show-icon :closable="false" />

    <template v-if="execution">
      <section class="execution-hero surface-card">
        <div class="hero-progress">
          <el-progress
            type="dashboard"
            :percentage="execution.progress_percent ?? 0"
            :width="126"
            :stroke-width="10"
            :status="successful ? 'success' : undefined"
          />
        </div>
        <div class="hero-copy">
          <div class="status-line">
            <span class="pulse" :class="{ stopped: terminal }"></span>
            {{ statusText }}
          </div>
          <h2>{{ execution.original_query }}</h2>
          <p>
            当前阶段：<strong>{{ currentStageLabel }}</strong>
          </p>
          <div class="intent-chips">
            <span v-for="keyword in execution.intent_snapshot.keywords" :key="keyword">{{
              keyword
            }}</span>
            <span>{{ execution.intent_snapshot.region ?? '不限地区' }}</span>
            <span
              >{{ execution.intent_snapshot.start_date }} 至
              {{ execution.intent_snapshot.end_date }}</span
            >
          </div>
        </div>
        <div class="hero-id">
          <span>Execution ID</span>
          <code>{{ execution.id }}</code>
        </div>
      </section>

      <ExecutionStatistics :statistics="execution.statistics" compact class="statistics" />

      <div class="execution-grid">
        <el-card class="surface-card" shadow="never">
          <template #header>
            <h2 class="section-title"><span class="title-index">1</span>处理阶段</h2>
          </template>
          <ExecutionStageList :stages="execution.stages" />
        </el-card>

        <div class="right-column">
          <el-card class="surface-card" shadow="never">
            <template #header>
              <h2 class="section-title"><span class="title-index">2</span>数据来源</h2>
            </template>
            <div
              v-for="source in execution.source_runs"
              :key="source.source_name"
              class="source-row"
            >
              <div>
                <strong>{{ source.source_name }}</strong>
                <span>发现 {{ source.discovered_count }} 条</span>
              </div>
              <el-tag :type="source.status === 'succeeded' ? 'success' : 'primary'" effect="light">
                {{
                  source.status === 'succeeded'
                    ? '完成'
                    : source.status === 'running'
                      ? '处理中'
                      : '等待'
                }}
              </el-tag>
            </div>
          </el-card>

          <el-alert
            v-for="warning in execution.warnings"
            :key="warning"
            :title="warning"
            type="warning"
            :closable="false"
            show-icon
          />

          <el-card v-if="terminal" class="surface-card result-ready" shadow="never">
            <el-icon><Document /></el-icon>
            <div>
              <strong>{{ successful ? '查询结果已准备完成' : '本次任务未生成结果' }}</strong>
              <span v-if="successful"
                >共输出 {{ execution.statistics.final_count }} 条演示公告</span
              >
            </div>
            <el-button
              v-if="successful"
              type="primary"
              @click="router.push(`/executions/${execution.id}/results`)"
            >
              查看结果
            </el-button>
          </el-card>
        </div>
      </div>
    </template>

    <el-skeleton v-else :rows="8" animated class="surface-card loading-card" />
  </div>
</template>

<style scoped lang="scss">
.execution-page > .page-header .el-button.is-link {
  margin: 0 0 14px -2px;
  padding: 0;
}

.header-actions {
  display: flex;
  gap: 8px;
}

.execution-hero {
  display: grid;
  grid-template-columns: 150px minmax(300px, 1fr) auto;
  align-items: center;
  gap: 22px;
  padding: 26px 30px;
  background:
    linear-gradient(110deg, rgb(255 255 255 / 96%), rgb(247 250 255 / 98%)),
    radial-gradient(circle at 80% 20%, #dfe9ff, transparent 35%);
}

.hero-progress {
  display: grid;
  place-items: center;
}

.status-line {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #356df3;
  font-size: 11px;
  font-weight: 750;
  letter-spacing: 0.8px;
  text-transform: uppercase;
}

.pulse {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #356df3;
  box-shadow: 0 0 0 5px rgb(53 109 243 / 12%);
  animation: pulse 1.4s ease infinite;
}

.pulse.stopped {
  background: #23a26d;
  box-shadow: 0 0 0 5px rgb(35 162 109 / 12%);
  animation: none;
}

@keyframes pulse {
  50% {
    box-shadow: 0 0 0 8px rgb(53 109 243 / 4%);
  }
}

.hero-copy h2 {
  margin: 9px 0 7px;
  color: #202e47;
  font-size: 20px;
  line-height: 1.45;
}

.hero-copy p {
  margin: 0;
  color: #7c899d;
  font-size: 11px;
}

.intent-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
  margin-top: 13px;
}

.intent-chips span {
  padding: 5px 8px;
  border: 1px solid #e0e6f0;
  border-radius: 7px;
  color: #617089;
  background: #fff;
  font-size: 10px;
}

.hero-id {
  max-width: 180px;
  padding: 12px 14px;
  border: 1px solid #e6eaf2;
  border-radius: 10px;
  background: #fff;
}

.hero-id span,
.hero-id code {
  display: block;
}

.hero-id span {
  color: #9ba5b4;
  font-size: 9px;
  text-transform: uppercase;
}

.hero-id code {
  overflow: hidden;
  margin-top: 5px;
  color: #526078;
  font-size: 10px;
  text-overflow: ellipsis;
}

.statistics {
  margin-top: 16px;
}

.execution-grid {
  display: grid;
  grid-template-columns: minmax(420px, 1.3fr) minmax(300px, 0.7fr);
  gap: 18px;
  margin-top: 18px;
}

.right-column {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.source-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 13px 0;
  border-bottom: 1px solid #edf0f4;
}

.source-row:last-child {
  border: 0;
}

.source-row strong,
.source-row span {
  display: block;
}

.source-row strong {
  color: #34425a;
  font-size: 12px;
}

.source-row span {
  margin-top: 4px;
  color: #96a0b0;
  font-size: 10px;
}

.result-ready :deep(.el-card__body) {
  display: grid;
  grid-template-columns: 38px 1fr auto;
  align-items: center;
  gap: 12px;
}

.result-ready > :deep(.el-card__body) > .el-icon {
  width: 38px;
  height: 38px;
  border-radius: 11px;
  color: #258a63;
  background: #eaf8f2;
  font-size: 18px;
}

.result-ready strong,
.result-ready span {
  display: block;
}

.result-ready strong {
  color: #334157;
  font-size: 11px;
}

.result-ready span {
  margin-top: 4px;
  color: #909aab;
  font-size: 10px;
}

.loading-card {
  padding: 30px;
}

@media (max-width: 1050px) {
  .execution-hero {
    grid-template-columns: 130px 1fr;
  }

  .hero-id {
    display: none;
  }

  .execution-grid {
    grid-template-columns: 1fr;
  }
}
</style>
