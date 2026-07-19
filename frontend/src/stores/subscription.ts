import { defineStore } from 'pinia'
import {
  createSubscription,
  deleteSubscription,
  listSubscriptions,
  pauseSubscription,
  resumeSubscription,
  runSubscriptionNow,
} from '@/api/subscriptions'
import type { Subscription, SubscriptionCreate } from '@/types/domain'

export const useSubscriptionStore = defineStore('subscription', {
  state: () => ({
    items: [] as Subscription[],
    loading: false,
  }),
  getters: {
    activeCount: (state) => state.items.filter((item) => item.status === 'active').length,
    pausedCount: (state) => state.items.filter((item) => item.status === 'paused').length,
  },
  actions: {
    async fetchAll() {
      this.loading = true
      try {
        const page = await listSubscriptions()
        this.items = page.items
      } finally {
        this.loading = false
      }
    },
    async create(payload: SubscriptionCreate) {
      const item = await createSubscription(payload)
      this.items.unshift(item)
      return item
    },
    async pause(id: string) {
      const updated = await pauseSubscription(id)
      this.replace(updated)
    },
    async resume(id: string) {
      const updated = await resumeSubscription(id)
      this.replace(updated)
    },
    async runNow(id: string) {
      return runSubscriptionNow(id)
    },
    async remove(id: string) {
      await deleteSubscription(id)
      this.items = this.items.filter((item) => item.id !== id)
    },
    replace(updated: Subscription) {
      const index = this.items.findIndex((item) => item.id === updated.id)
      if (index >= 0) this.items[index] = updated
    },
  },
})
