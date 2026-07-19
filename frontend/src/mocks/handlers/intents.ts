import type AxiosMockAdapter from 'axios-mock-adapter'
import { buildMockIntent } from '../fixtures/intents'
import { ok, parseBody } from '../helpers'
import type { IntentParseRequest } from '@/types/api'
import type { IntentParseResult } from '@/types/domain'

export function installIntentHandlers(mock: AxiosMockAdapter): void {
  mock.onPost('/intents/parse').reply((config) => {
    const payload = parseBody<IntentParseRequest>(config.data)
    const reference = payload.reference_time ? new Date(payload.reference_time) : new Date()
    const intent = buildMockIntent(payload.original_query, reference)
    const ambiguousFields: string[] = []
    const warnings: string[] = ['当前为 Mock 解析结果，请在执行前确认所有查询条件。']

    if (!intent.keywords.length) {
      ambiguousFields.push('keywords')
      warnings.push('没有识别出明确主题，请补充关键词。')
    }
    if (!intent.region) warnings.push('没有识别出地区，将按不限地区处理。')

    const result: IntentParseResult = {
      parse_id: crypto.randomUUID(),
      intent,
      warnings,
      ambiguous_fields: ambiguousFields,
      requires_confirmation: true,
      reference_time: reference.toISOString(),
    }
    return [200, ok(result)]
  })
}
