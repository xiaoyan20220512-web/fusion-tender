export type ExecutionType = 'immediate' | 'scheduled' | 'immediate_and_scheduled'
export type ScheduleType = 'none' | 'once' | 'daily' | 'weekly'
export type DateRangeType = 'absolute' | 'relative'
export type RelativeUnit = 'day' | 'week' | 'month'

export interface SearchIntent {
  original_query: string
  keywords: string[]
  exclude_keywords: string[]
  region: string | null
  date_range_type: DateRangeType
  start_date: string
  end_date: string
  relative_value: number | null
  relative_unit: RelativeUnit | null
  min_amount: number | null
  max_amount: number | null
  execution_type: ExecutionType
  schedule_type: ScheduleType
  scheduled_at: string | null
  schedule_time: string | null
  weekday: number | null
  timezone: string
}

export interface IntentParseResult {
  parse_id: string
  intent: SearchIntent
  warnings: string[]
  ambiguous_fields: string[]
  requires_confirmation: boolean
  reference_time: string
}

export interface AttachmentLink {
  name: string | null
  url: string
}

export interface TenderItem {
  id: string
  title: string
  publish_date: string
  source_name: string
  source_url: string
  content: string
  summary: string
  attachment_urls: AttachmentLink[]
  region: string | null
  project_number: string | null
  purchaser: string | null
  fingerprint: string
  amount: number | null
  evidence: Record<string, unknown>
}

export type ExecutionStatus =
  'queued' | 'running' | 'partial_success' | 'succeeded' | 'failed' | 'cancelled'

export type StageStatus = 'pending' | 'running' | 'succeeded' | 'failed' | 'skipped'

export type ExecutionStageName =
  | 'intent_parsing'
  | 'source_search'
  | 'list_crawling'
  | 'detail_crawling'
  | 'content_cleaning'
  | 'condition_filtering'
  | 'deduplication'
  | 'document_generation'
  | 'completed'

export interface ExecutionStage {
  stage: ExecutionStageName
  label: string
  status: StageStatus
  message: string | null
  completed_units: number | null
  total_units: number | null
  started_at: string | null
  finished_at: string | null
}

export interface ExecutionStatistics {
  discovered_count: number
  date_filtered_count: number
  region_filtered_count: number
  topic_filtered_count: number
  filtered_count: number
  deduplicated_count: number
  final_count: number
}

export interface SourceRun {
  source_name: string
  status: 'pending' | 'running' | 'succeeded' | 'failed'
  discovered_count: number
  error_message: string | null
}

export interface Execution {
  id: string
  subscription_id: string | null
  original_query: string
  intent_snapshot: SearchIntent
  status: ExecutionStatus
  current_stage: ExecutionStageName
  progress_percent: number | null
  statistics: ExecutionStatistics
  stages: ExecutionStage[]
  source_runs: SourceRun[]
  warnings: string[]
  error_message: string | null
  started_at: string | null
  finished_at: string | null
}

export type SubscriptionStatus = 'active' | 'paused' | 'completed'

export interface Subscription {
  id: string
  original_query: string
  parsed_intent: SearchIntent
  schedule_type: Exclude<ScheduleType, 'none'>
  schedule_time: string | null
  scheduled_at: string | null
  weekday: number | null
  timezone: string
  status: SubscriptionStatus
  next_run_time: string | null
  last_run_time: string | null
  last_execution_id: string | null
  created_at: string
}

export interface GeneratedDocument {
  id: string
  execution_id: string
  filename: string
  created_at: string
  download_url: string
}

export interface ExecutionCreate {
  parse_id?: string
  original_query: string
  intent: SearchIntent
}

export interface SubscriptionCreate {
  original_query: string
  parsed_intent: SearchIntent
}
