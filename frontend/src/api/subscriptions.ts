import { http } from './http'
import type { ApiResponse, Page } from '@/types/api'
import type { Execution, Subscription, SubscriptionCreate } from '@/types/domain'

export async function listSubscriptions(): Promise<Page<Subscription>> {
  const response = await http.get<ApiResponse<Page<Subscription>>>('/subscriptions')
  return response.data.data
}

export async function createSubscription(payload: SubscriptionCreate): Promise<Subscription> {
  const response = await http.post<ApiResponse<Subscription>>('/subscriptions', payload)
  return response.data.data
}

export async function pauseSubscription(id: string): Promise<Subscription> {
  const response = await http.post<ApiResponse<Subscription>>(`/subscriptions/${id}/pause`)
  return response.data.data
}

export async function resumeSubscription(id: string): Promise<Subscription> {
  const response = await http.post<ApiResponse<Subscription>>(`/subscriptions/${id}/resume`)
  return response.data.data
}

export async function runSubscriptionNow(id: string): Promise<Execution> {
  const response = await http.post<ApiResponse<Execution>>(`/subscriptions/${id}/run-now`)
  return response.data.data
}

export async function deleteSubscription(id: string): Promise<void> {
  await http.delete(`/subscriptions/${id}`)
}
