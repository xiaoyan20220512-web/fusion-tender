import type AxiosMockAdapter from 'axios-mock-adapter'
import { ok, parseBody } from '../helpers'
import {
  buildExecutionForSubscription,
  calculateNextRunTime,
  createMockSubscription,
  mockSubscriptionRecords,
} from '../state'
import type { Page } from '@/types/api'
import type { Subscription, SubscriptionCreate } from '@/types/domain'

function findSubscription(url?: string): Subscription | undefined {
  const id = url?.split('/')[2] ?? ''
  return mockSubscriptionRecords.find((item) => item.id === id)
}

export function installSubscriptionHandlers(mock: AxiosMockAdapter): void {
  mock.onGet('/subscriptions').reply(() => {
    const page: Page<Subscription> = {
      items: structuredClone(mockSubscriptionRecords),
      page: 1,
      page_size: 20,
      total: mockSubscriptionRecords.length,
    }
    return [200, ok(page)]
  })

  mock.onPost('/subscriptions').reply((config) => {
    const payload = parseBody<SubscriptionCreate>(config.data)
    return [201, ok(createMockSubscription(payload))]
  })

  mock.onPost(/\/subscriptions\/[^/]+\/pause$/).reply((config) => {
    const item = findSubscription(config.url)
    if (!item) return [404]
    item.status = 'paused'
    item.next_run_time = null
    return [200, ok(structuredClone(item))]
  })

  mock.onPost(/\/subscriptions\/[^/]+\/resume$/).reply((config) => {
    const item = findSubscription(config.url)
    if (!item) return [404]
    item.status = 'active'
    item.next_run_time = calculateNextRunTime(
      item.schedule_type,
      item.schedule_time,
      item.weekday,
      item.scheduled_at,
    )
    return [200, ok(structuredClone(item))]
  })

  mock.onPost(/\/subscriptions\/[^/]+\/run-now$/).reply((config) => {
    const item = findSubscription(config.url)
    if (!item) return [404]
    const execution = buildExecutionForSubscription(item)
    item.last_execution_id = execution.id
    item.last_run_time = new Date().toISOString()
    return [202, ok(execution)]
  })

  mock.onDelete(/\/subscriptions\/[^/]+$/).reply((config) => {
    const id = config.url?.split('/')[2] ?? ''
    const index = mockSubscriptionRecords.findIndex((item) => item.id === id)
    if (index < 0) return [404]
    mockSubscriptionRecords.splice(index, 1)
    return [204]
  })
}
