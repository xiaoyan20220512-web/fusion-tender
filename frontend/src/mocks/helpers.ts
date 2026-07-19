import type { ApiResponse } from '@/types/api'

export function ok<T>(data: T): ApiResponse<T> {
  return {
    success: true,
    data,
    error: null,
    request_id: crypto.randomUUID(),
  }
}

export function parseBody<T>(body?: string): T {
  return JSON.parse(body ?? '{}') as T
}
