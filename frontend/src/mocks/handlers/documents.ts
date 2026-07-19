import type AxiosMockAdapter from 'axios-mock-adapter'

export function installDocumentHandlers(mock: AxiosMockAdapter): void {
  mock.onGet(/\/documents\/[^/]+\/download$/).reply(501, {
    success: false,
    data: null,
    error: {
      code: 'MOCK_DOCUMENT_ONLY',
      message: 'Mock 模式不生成真实 Word 文件，文档生成将在阶段 6 实现。',
    },
    request_id: 'mock-document-request',
  })
}
