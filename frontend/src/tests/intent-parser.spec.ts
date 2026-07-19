import { describe, expect, it } from 'vitest'
import { buildMockIntent } from '@/mocks/fixtures/intents'
import { calculateNextRunTime } from '@/mocks/state'

describe('mock intent parser', () => {
  it('parses absolute month, region and keyword', () => {
    const intent = buildMockIntent(
      '2026年3月份上海充电桩招标信息都有哪些',
      new Date('2026-07-15T08:00:00+08:00'),
    )

    expect(intent.region).toBe('上海')
    expect(intent.keywords).toEqual(['充电桩'])
    expect(intent.date_range_type).toBe('absolute')
    expect(intent.start_date).toBe('2026-03-01')
    expect(intent.end_date).toBe('2026-03-31')
    expect(intent.execution_type).toBe('immediate')
  })

  it('keeps relative range and schedule semantics', () => {
    const intent = buildMockIntent(
      '最近3个月上海充电桩招标信息，每天9:00汇总发送给我',
      new Date('2026-07-15T08:00:00+08:00'),
    )

    expect(intent.date_range_type).toBe('relative')
    expect(intent.relative_value).toBe(3)
    expect(intent.relative_unit).toBe('month')
    expect(intent.schedule_type).toBe('daily')
    expect(intent.schedule_time).toBe('09:00')
    expect(intent.execution_type).toBe('scheduled')
  })

  it('calculates the next daily run at the configured time', () => {
    const nextRun = calculateNextRunTime(
      'daily',
      '09:00',
      null,
      null,
      new Date('2026-07-15T10:00:00+08:00'),
    )
    const resolved = new Date(nextRun ?? '')

    expect(resolved.getDate()).toBe(16)
    expect(resolved.getHours()).toBe(9)
    expect(resolved.getMinutes()).toBe(0)
  })
})
