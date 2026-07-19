import type { RelativeUnit, SearchIntent } from '@/types/domain'

const regionNames = [
  '北京',
  '上海',
  '天津',
  '重庆',
  '安徽',
  '江苏',
  '浙江',
  '广东',
  '山东',
  '四川',
  '湖北',
  '湖南',
  '福建',
  '河南',
  '河北',
  '陕西',
]

function toDateString(date: Date): string {
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

function resolveDateRange(query: string, now: Date) {
  const absoluteMonth = query.match(/(20\d{2})年(\d{1,2})月/)
  if (absoluteMonth?.[1] && absoluteMonth[2]) {
    const year = Number(absoluteMonth[1])
    const month = Number(absoluteMonth[2])
    const end = new Date(year, month, 0)
    return {
      date_range_type: 'absolute' as const,
      start_date: `${year}-${String(month).padStart(2, '0')}-01`,
      end_date: toDateString(end),
      relative_value: null,
      relative_unit: null,
    }
  }

  const relative = query.match(/最近(\d+)个?(天|周|月)/)
  const value = relative?.[1] ? Number(relative[1]) : 1
  const unitLabel = relative?.[2] ?? '月'
  const start = new Date(now)

  if (unitLabel === '天') start.setDate(start.getDate() - value)
  if (unitLabel === '周') start.setDate(start.getDate() - value * 7)
  if (unitLabel === '月') start.setMonth(start.getMonth() - value)

  const relativeUnit: RelativeUnit =
    unitLabel === '天' ? 'day' : unitLabel === '周' ? 'week' : 'month'
  return {
    date_range_type: 'relative' as const,
    start_date: toDateString(start),
    end_date: toDateString(now),
    relative_value: value,
    relative_unit: relativeUnit,
  }
}

function resolveKeywords(query: string, region: string | null): string[] {
  const knownKeywords = ['服务器', '充电桩', '存储', '交换机', '数据库', '云计算', '算力']
  const matched = knownKeywords.filter((keyword) => query.includes(keyword))
  if (matched.length) return matched

  const cleaned = query
    .replace(/最近\d+个?(天|周|月)/g, '')
    .replace(/20\d{2}年\d{1,2}月份?/g, '')
    .replace(/每天|每周|定时|立即|汇总|发送给我|招投标|招标|信息|都有哪些/g, '')
    .replace(/\d{1,2}[:：]\d{2}/g, '')
    .replace(region ?? '', '')
    .replace(/[，。？?、\s]/g, '')

  return cleaned ? [cleaned.slice(0, 12)] : []
}

function resolveExcludeKeywords(query: string): string[] {
  const match = query.match(/(?:排除|不含|不要|剔除)\s*([^，。；,;]+)/)
  if (!match?.[1]) return []
  return match[1]
    .split(/[、/和与]/)
    .map((item) => item.trim())
    .filter(Boolean)
}

function amountMultiplier(unit?: string): number {
  if (unit === '亿') return 100_000_000
  if (unit === '万') return 10_000
  return 1
}

function resolveAmount(query: string): { min_amount: number | null; max_amount: number | null } {
  const minimum = query.match(/(\d+(?:\.\d+)?)\s*(万|亿)?\s*(?:元)?\s*(?:以上|不少于|不低于)/)
  const maximum = query.match(/(\d+(?:\.\d+)?)\s*(万|亿)?\s*(?:元)?\s*(?:以下|以内|不超过)/)
  return {
    min_amount: minimum?.[1]
      ? Number(minimum[1]) * amountMultiplier(minimum[2])
      : null,
    max_amount: maximum?.[1]
      ? Number(maximum[1]) * amountMultiplier(maximum[2])
      : null,
  }
}

export function buildMockIntent(originalQuery: string, referenceTime = new Date()): SearchIntent {
  const region = regionNames.find((name) => originalQuery.includes(name)) ?? null
  const daily = /每天/.test(originalQuery)
  const weekly = /每周/.test(originalQuery)
  const scheduled = daily || weekly || /定时|发送给我/.test(originalQuery)
  const runNow = /立即|马上|现在/.test(originalQuery)
  const timeMatch = originalQuery.match(/(\d{1,2})[:：](\d{2})/)
  const scheduleTime = timeMatch
    ? `${String(timeMatch[1]).padStart(2, '0')}:${timeMatch[2]}`
    : scheduled
      ? '09:00'
      : null

  return {
    original_query: originalQuery,
    keywords: resolveKeywords(originalQuery, region),
    exclude_keywords: resolveExcludeKeywords(originalQuery),
    region,
    ...resolveDateRange(originalQuery, referenceTime),
    ...resolveAmount(originalQuery),
    execution_type: scheduled ? (runNow ? 'immediate_and_scheduled' : 'scheduled') : 'immediate',
    schedule_type: daily ? 'daily' : weekly ? 'weekly' : scheduled ? 'daily' : 'none',
    scheduled_at: null,
    schedule_time: scheduleTime,
    weekday: weekly ? 1 : null,
    timezone: 'Asia/Shanghai',
  }
}
