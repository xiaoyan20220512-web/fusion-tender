import { http } from './http'
import type { ApiResponse, Page } from '@/types/api'
import type { Execution, ExecutionCreate, GeneratedDocument, TenderItem } from '@/types/domain'

export async function createExecution(payload: ExecutionCreate): Promise<Execution> {
  const response = await http.post<ApiResponse<Execution>>('/executions', payload)
  return response.data.data
}

export async function getExecution(id: string): Promise<Execution> {
  const response = await http.get<ApiResponse<Execution>>(`/executions/${id}`)
  return response.data.data
}

export async function getExecutionItems(
  id: string,
  page = 1,
  pageSize = 20,
): Promise<Page<TenderItem>> {
  const response = await http.get<ApiResponse<Page<TenderItem>>>(`/executions/${id}/items`, {
    params: { page, page_size: pageSize },
  })
  return response.data.data
}

export async function getExecutionDocuments(id: string): Promise<GeneratedDocument[]> {
  const response = await http.get<ApiResponse<GeneratedDocument[]>>(`/executions/${id}/documents`)
  return response.data.data
}

export async function retryExecution(id: string): Promise<Execution> {
  const response = await http.post<ApiResponse<Execution>>(`/executions/${id}/retry`)
  return response.data.data
}

export async function cancelExecution(id: string): Promise<Execution> {
  const response = await http.post<ApiResponse<Execution>>(`/executions/${id}/cancel`)
  return response.data.data
}
