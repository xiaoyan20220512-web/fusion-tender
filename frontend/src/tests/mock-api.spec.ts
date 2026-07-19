import { afterAll, beforeAll, describe, expect, it } from 'vitest'
import { parseIntent } from '@/api/intents'
import { createExecution, getExecutionItems } from '@/api/executions'
import { installMockServer, restoreMockServer } from '@/mocks'

describe('mock API contract', () => {
  beforeAll(() => installMockServer())
  afterAll(() => restoreMockServer())

  it('returns the same typed contract used by live API', async () => {
    const result = await parseIntent({
      original_query: '最近1个月安徽省服务器招标信息都有哪些',
      timezone: 'Asia/Shanghai',
    })
    const execution = await createExecution({
      parse_id: result.parse_id,
      original_query: result.intent.original_query,
      intent: result.intent,
    })
    const page = await getExecutionItems(execution.id)

    expect(result.intent.keywords).toContain('服务器')
    expect(execution.status).toBe('queued')
    expect(page.total).toBeGreaterThan(0)
    expect(page.items.every((item) => item.source_name.startsWith('演示来源'))).toBe(true)
  })
})
