import { buildMockIntent } from './intents'
import type { Subscription } from '@/types/domain'

export const mockSubscriptions: Subscription[] = [
  {
    id: 'subscription-demo-001',
    original_query: '最近3个月上海充电桩招标信息，每天9:00汇总',
    parsed_intent: buildMockIntent('最近3个月上海充电桩招标信息，每天9:00汇总'),
    schedule_type: 'daily',
    schedule_time: '09:00',
    scheduled_at: null,
    weekday: null,
    timezone: 'Asia/Shanghai',
    status: 'active',
    next_run_time: '2026-07-16T09:00:00+08:00',
    last_run_time: '2026-07-15T09:00:03+08:00',
    last_execution_id: 'execution-demo-complete',
    created_at: '2026-07-01T10:20:00+08:00',
  },
  {
    id: 'subscription-demo-002',
    original_query: '最近1个月安徽省服务器招标信息，每周一9:30汇总',
    parsed_intent: buildMockIntent('最近1个月安徽服务器招标信息，每周一9:30汇总'),
    schedule_type: 'weekly',
    schedule_time: '09:30',
    scheduled_at: null,
    weekday: 1,
    timezone: 'Asia/Shanghai',
    status: 'paused',
    next_run_time: null,
    last_run_time: '2026-07-13T09:30:02+08:00',
    last_execution_id: 'execution-demo-complete',
    created_at: '2026-06-22T14:00:00+08:00',
  },
]
