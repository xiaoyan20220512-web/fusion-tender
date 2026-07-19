import type AxiosMockAdapter from 'axios-mock-adapter'
import { mockTenderItems } from '../fixtures/tenders'
import { ok, parseBody } from '../helpers'
import { createMockExecution, getMockExecution, mockExecutionRecords } from '../state'
import type { Page } from '@/types/api'
import type { ExecutionCreate, GeneratedDocument, TenderItem } from '@/types/domain'

export function installExecutionHandlers(mock: AxiosMockAdapter): void {
  mock.onPost('/executions').reply((config) => {
    const payload = parseBody<ExecutionCreate>(config.data)
    return [202, ok(createMockExecution(payload))]
  })

  mock.onGet(/\/executions\/[^/]+\/items$/).reply(() => {
    const page: Page<TenderItem> = {
      items: mockTenderItems,
      page: 1,
      page_size: 20,
      total: mockTenderItems.length,
    }
    return [200, ok(page)]
  })

  mock.onGet(/\/executions\/[^/]+\/documents$/).reply((config) => {
    const executionId = config.url?.split('/')[2] ?? 'unknown'
    const documents: GeneratedDocument[] = [
      {
        id: 'document-demo-001',
        execution_id: executionId,
        filename: '最近1个月安徽省服务器招标信息_202607151420.docx',
        created_at: new Date().toISOString(),
        download_url: '/documents/document-demo-001/download',
      },
    ]
    return [200, ok(documents)]
  })

  mock.onPost(/\/executions\/[^/]+\/cancel$/).reply((config) => {
    const id = config.url?.split('/')[2] ?? ''
    const record = mockExecutionRecords.get(id)
    if (!record)
      return [404, { success: false, error: { code: 'NOT_FOUND', message: '任务不存在' } }]
    record.execution.status = 'cancelled'
    record.execution.finished_at = new Date().toISOString()
    return [200, ok(record.execution)]
  })

  mock.onPost(/\/executions\/[^/]+\/retry$/).reply((config) => {
    const id = config.url?.split('/')[2] ?? ''
    const execution = getMockExecution(id)
    if (!execution)
      return [404, { success: false, error: { code: 'NOT_FOUND', message: '任务不存在' } }]
    return [
      202,
      ok(
        createMockExecution({
          original_query: execution.original_query,
          intent: execution.intent_snapshot,
        }),
      ),
    ]
  })

  mock.onGet(/\/executions\/[^/]+$/).reply((config) => {
    const id = config.url?.split('/')[2] ?? ''
    const execution = getMockExecution(id)
    if (!execution)
      return [404, { success: false, error: { code: 'NOT_FOUND', message: '任务不存在' } }]
    return [200, ok(execution)]
  })
}
