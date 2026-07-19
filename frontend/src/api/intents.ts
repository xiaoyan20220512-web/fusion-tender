import { http } from './http'
import type { ApiResponse, IntentParseRequest } from '@/types/api'
import type { IntentParseResult } from '@/types/domain'

export async function parseIntent(payload: IntentParseRequest): Promise<IntentParseResult> {
  const response = await http.post<ApiResponse<IntentParseResult>>('/intents/parse', payload)
  return response.data.data
}
