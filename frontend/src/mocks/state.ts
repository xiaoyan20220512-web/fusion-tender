import { buildMockIntent } from './fixtures/intents'
import { mockSubscriptions } from './fixtures/subscriptions'
import type {
  Execution,
  ExecutionCreate,
  ExecutionStage,
  ExecutionStageName,
  Subscription,
  SubscriptionCreate,
} from '@/types/domain'

const stageDefinitions: Array<{ stage: ExecutionStageName; label: string; message: string }> = [
  { stage: 'intent_parsing', label: '意图解析', message: '已确认查询关键词、地区与时间范围' },
  { stage: 'source_search', label: '搜索数据来源', message: '正在连接已配置的数据来源' },
  { stage: 'list_crawling', label: '抓取列表页', message: '正在收集候选公告列表' },
  { stage: 'detail_crawling', label: '抓取详情页', message: '正在读取公告正文和附件链接' },
  { stage: 'content_cleaning', label: '内容清洗', message: '正在清理页面结构和无关文本' },
  { stage: 'condition_filtering', label: '条件过滤', message: '正在应用日期、地区与主题条件' },
  { stage: 'deduplication', label: '跨来源去重', message: '正在识别重复和高度相似公告' },
  { stage: 'document_generation', label: 'Word 文件生成', message: '正在整理本次查询报告' },
  { stage: 'completed', label: '执行完成', message: '结果和报告已准备完成' },
]

interface MockExecutionRecord {
  execution: Execution
  createdAt: number
}

let sequence = 100
export const mockExecutionRecords = new Map<string, MockExecutionRecord>()
export const mockSubscriptionRecords = mockSubscriptions.map((item) => structuredClone(item))

export function calculateNextRunTime(
  scheduleType: Subscription['schedule_type'],
  scheduleTime: string | null,
  weekday: number | null,
  scheduledAt: string | null,
  now = new Date(),
): string | null {
  if (scheduleType === 'once') return scheduledAt

  const [hours, minutes] = (scheduleTime ?? '09:00').split(':').map(Number)
  const next = new Date(now)
  next.setHours(hours ?? 9, minutes ?? 0, 0, 0)

  if (scheduleType === 'daily') {
    if (next <= now) next.setDate(next.getDate() + 1)
    return next.toISOString()
  }

  const currentWeekday = next.getDay() === 0 ? 7 : next.getDay()
  let daysAhead = ((weekday ?? 1) - currentWeekday + 7) % 7
  if (daysAhead === 0 && next <= now) daysAhead = 7
  next.setDate(next.getDate() + daysAhead)
  return next.toISOString()
}

function createStages(): ExecutionStage[] {
  return stageDefinitions.map((definition) => ({
    ...definition,
    status: 'pending',
    completed_units: null,
    total_units: null,
    started_at: null,
    finished_at: null,
  }))
}

export function createMockExecution(
  payload: ExecutionCreate,
  subscriptionId: string | null = null,
): Execution {
  const id = `execution-demo-${++sequence}`
  const now = new Date().toISOString()
  const execution: Execution = {
    id,
    subscription_id: subscriptionId,
    original_query: payload.original_query,
    intent_snapshot: structuredClone(payload.intent),
    status: 'queued',
    current_stage: 'intent_parsing',
    progress_percent: 0,
    statistics: {
      discovered_count: 0,
      date_filtered_count: 0,
      region_filtered_count: 0,
      topic_filtered_count: 0,
      filtered_count: 0,
      deduplicated_count: 0,
      final_count: 0,
    },
    stages: createStages(),
    source_runs: [
      {
        source_name: '演示来源 A',
        status: 'pending',
        discovered_count: 0,
        error_message: null,
      },
      {
        source_name: '演示来源 B',
        status: 'pending',
        discovered_count: 0,
        error_message: null,
      },
    ],
    warnings: ['当前处于 Mock 开发模式，页面数据不是实际网站抓取结果。'],
    error_message: null,
    started_at: now,
    finished_at: null,
  }
  mockExecutionRecords.set(id, { execution, createdAt: Date.now() })
  return structuredClone(execution)
}

export function getMockExecution(id: string): Execution | undefined {
  const record = mockExecutionRecords.get(id)
  if (!record) return undefined
  const elapsed = Date.now() - record.createdAt
  const completedStageCount = Math.min(Math.floor(elapsed / 550), stageDefinitions.length)
  const activeIndex = Math.min(completedStageCount, stageDefinitions.length - 1)
  const finished = completedStageCount >= stageDefinitions.length
  const startedAt = record.execution.started_at ?? new Date().toISOString()

  record.execution.status = finished ? 'succeeded' : 'running'
  record.execution.current_stage = stageDefinitions[activeIndex]?.stage ?? 'completed'
  record.execution.progress_percent = finished
    ? 100
    : Math.max(4, Math.round((completedStageCount / stageDefinitions.length) * 100))
  record.execution.finished_at = finished ? new Date().toISOString() : null

  record.execution.stages = record.execution.stages.map((stage, index) => {
    const succeeded = index < completedStageCount
    const running = index === activeIndex && !finished
    return {
      ...stage,
      status: succeeded || finished ? 'succeeded' : running ? 'running' : 'pending',
      started_at: index <= activeIndex ? startedAt : null,
      finished_at: succeeded || finished ? new Date().toISOString() : null,
      completed_units:
        stage.stage === 'detail_crawling' ? (succeeded ? 9 : running ? 4 : null) : null,
      total_units: stage.stage === 'detail_crawling' ? 9 : null,
    }
  })

  if (completedStageCount >= 3) record.execution.statistics.discovered_count = 12
  if (completedStageCount >= 6) {
    record.execution.statistics.date_filtered_count = 10
    record.execution.statistics.region_filtered_count = 9
    record.execution.statistics.topic_filtered_count = 7
    record.execution.statistics.filtered_count = 7
  }
  if (completedStageCount >= 7) record.execution.statistics.deduplicated_count = 4
  if (completedStageCount >= 8) record.execution.statistics.final_count = 4

  record.execution.source_runs = record.execution.source_runs.map((source, index) => ({
    ...source,
    status: completedStageCount < 2 ? 'pending' : finished ? 'succeeded' : 'running',
    discovered_count: completedStageCount >= 3 ? (index === 0 ? 7 : 5) : 0,
  }))

  return structuredClone(record.execution)
}

export function createMockSubscription(payload: SubscriptionCreate): Subscription {
  const now = new Date()
  const schedule = payload.parsed_intent.schedule_type
  const normalizedSchedule = schedule === 'none' ? 'daily' : schedule
  const item: Subscription = {
    id: `subscription-demo-${++sequence}`,
    original_query: payload.original_query,
    parsed_intent: structuredClone(payload.parsed_intent),
    schedule_type: normalizedSchedule,
    schedule_time: payload.parsed_intent.schedule_time,
    scheduled_at: payload.parsed_intent.scheduled_at,
    weekday: payload.parsed_intent.weekday,
    timezone: payload.parsed_intent.timezone,
    status: 'active',
    next_run_time: calculateNextRunTime(
      normalizedSchedule,
      payload.parsed_intent.schedule_time,
      payload.parsed_intent.weekday,
      payload.parsed_intent.scheduled_at,
      now,
    ),
    last_run_time: null,
    last_execution_id: null,
    created_at: now.toISOString(),
  }
  mockSubscriptionRecords.unshift(item)
  return structuredClone(item)
}

export function buildExecutionForSubscription(subscription: Subscription): Execution {
  return createMockExecution(
    {
      original_query: subscription.original_query,
      intent: subscription.parsed_intent,
    },
    subscription.id,
  )
}

export function createDefaultExecution(): Execution {
  const query = '最近1个月安徽省服务器招标信息都有哪些'
  return createMockExecution({ original_query: query, intent: buildMockIntent(query) })
}
