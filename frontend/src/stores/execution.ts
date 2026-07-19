import { defineStore } from 'pinia'
import { getExecution, getExecutionDocuments, getExecutionItems } from '@/api/executions'
import type { Execution, GeneratedDocument, TenderItem } from '@/types/domain'

export const useExecutionStore = defineStore('execution', {
  state: () => ({
    current: null as Execution | null,
    items: [] as TenderItem[],
    documents: [] as GeneratedDocument[],
    loading: false,
    error: null as string | null,
  }),
  actions: {
    async fetchExecution(id: string) {
      this.current = await getExecution(id)
      return this.current
    },
    async fetchResult(id: string) {
      this.loading = true
      this.error = null
      try {
        const [execution, itemsPage, documents] = await Promise.all([
          getExecution(id),
          getExecutionItems(id),
          getExecutionDocuments(id),
        ])
        this.current = execution
        this.items = itemsPage.items
        this.documents = documents
      } catch (error) {
        this.error = error instanceof Error ? error.message : '结果加载失败'
        throw error
      } finally {
        this.loading = false
      }
    },
  },
})
