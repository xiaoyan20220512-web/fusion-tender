import AxiosMockAdapter from 'axios-mock-adapter'
import { http } from '@/api/http'
import { installDocumentHandlers } from './handlers/documents'
import { installExecutionHandlers } from './handlers/executions'
import { installIntentHandlers } from './handlers/intents'
import { installSubscriptionHandlers } from './handlers/subscriptions'

let adapter: AxiosMockAdapter | null = null

export function installMockServer(): AxiosMockAdapter {
  if (adapter) return adapter
  adapter = new AxiosMockAdapter(http, { delayResponse: 180 })
  installIntentHandlers(adapter)
  installExecutionHandlers(adapter)
  installSubscriptionHandlers(adapter)
  installDocumentHandlers(adapter)
  adapter.onAny().passThrough()
  return adapter
}

export function restoreMockServer(): void {
  adapter?.restore()
  adapter = null
}
