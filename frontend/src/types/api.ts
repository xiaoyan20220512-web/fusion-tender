export interface ApiError {
  code: string
  message: string
  details?: Record<string, unknown>
}

export interface ApiResponse<T> {
  success: boolean
  data: T
  error: ApiError | null
  request_id: string
}

export interface Page<T> {
  items: T[]
  page: number
  page_size: number
  total: number
}

export interface IntentParseRequest {
  original_query: string
  reference_time?: string
  timezone: string
}
