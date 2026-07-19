import { http } from './http'

export async function downloadDocument(id: string): Promise<Blob> {
  const response = await http.get(`/documents/${id}/download`, { responseType: 'blob' })
  return response.data as Blob
}
