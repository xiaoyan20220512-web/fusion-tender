import { defineStore } from 'pinia'
import { parseIntent } from '@/api/intents'
import type { IntentParseResult } from '@/types/domain'

export const useQueryStore = defineStore('query', {
  state: () => ({
    originalQuery: '最近1个月安徽省服务器招标信息都有哪些',
    parseResult: null as IntentParseResult | null,
    parsing: false,
  }),
  actions: {
    async parse(query?: string) {
      if (query !== undefined) this.originalQuery = query
      this.parsing = true
      try {
        this.parseResult = await parseIntent({
          original_query: this.originalQuery.trim(),
          timezone: 'Asia/Shanghai',
        })
        return this.parseResult
      } finally {
        this.parsing = false
      }
    },
    reset() {
      this.parseResult = null
    },
  },
})
