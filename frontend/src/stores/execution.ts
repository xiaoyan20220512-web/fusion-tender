import { defineStore } from 'pinia'
import { getExecution, getExecutionDocuments, getExecutionItems } from '@/api/executions'
import type { Execution, GeneratedDocument, TenderItem } from '@/types/domain'

export const useExecutionStore = defineStore('execution', {
  state: () => ({
    current: null as Execution | null,
    items: [] as TenderItem[],
    itemsPage: 1,
    itemsPageSize: 20,
    itemsTotal: 0,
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
      this.itemsPage = 1
      try {
        const [execution, itemsPage, documents] = await Promise.all([
          getExecution(id),
          getExecutionItems(id, this.itemsPage, this.itemsPageSize),
          getExecutionDocuments(id),
        ])
        this.current = execution
        this.items = itemsPage.items
        this.itemsPage = itemsPage.page
        this.itemsPageSize = itemsPage.page_size
        this.itemsTotal = itemsPage.total
        this.documents = documents
      } catch (error) {
        this.error = error instanceof Error ? error.message : '结果加载失败'
        throw error
      } finally {
        this.loading = false
      }
    },
    async fetchItems(id: string, page: number) {
      this.loading = true
      this.error = null
      try {
        const result = await getExecutionItems(id, page, this.itemsPageSize)
        this.items = result.items
        this.itemsPage = result.page
        this.itemsPageSize = result.page_size
        this.itemsTotal = result.total
      } catch (error) {
        this.error = error instanceof Error ? error.message : '结果加载失败'
        throw error
      } finally {
        this.loading = false
      }
    },
  },
})
