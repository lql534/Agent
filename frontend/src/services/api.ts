import axios from 'axios'
import type { AgentRequest, TableInfo, FieldInfo, SqlResult, AnalysisRequest } from '../types'

const api = axios.create({
  baseURL: '/api',
  timeout: 300000
})

export function fetchEventSource(
  url: string,
  body: AgentRequest,
  onEvent: (eventType: string, data: string) => void,
  onError: (error: string) => void
): AbortController {
  const controller = new AbortController()

  fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
    signal: controller.signal
  }).then(async (response) => {
    if (!response.ok) {
      onError(`HTTP ${response.status}`)
      return
    }
    const reader = response.body?.getReader()
    if (!reader) {
      onError('无法读取响应流')
      return
    }
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() || ''

      let eventType = ''
      for (const line of lines) {
        if (line.startsWith('event:')) {
          eventType = line.slice(6).trim()
        } else if (line.startsWith('data:')) {
          const data = line.slice(5).trim()
          if (eventType && data) {
            onEvent(eventType, data)
          }
        }
      }
    }
  }).catch((err) => {
    if (err.name !== 'AbortError') {
      onError(err.message)
    }
  })

  return controller
}

export const chatApi = {
  streamChat: fetchEventSource
}

export const agentApi = {
  getModes: () => api.get('/agent/modes'),
  setMode: (mode: string) => api.post('/agent/mode', { mode })
}

export const dataApi = {
  retrieveTables: (query: string) =>
    api.post<TableInfo[]>('/data/table-rag/tables', { query }),
  retrieveFields: (query: string, tables: TableInfo[]) =>
    api.post<FieldInfo[]>('/data/table-rag/fields', { query, tables }),
  retrieveAll: (query: string) =>
    api.post('/data/table-rag/all', { query }),
  generateSql: (query: string, tables: TableInfo[], fields: FieldInfo[]) =>
    api.post<SqlResult>('/data/nl2sql', { query, tables, fields }),
  rewriteQuery: (query: string) =>
    api.post('/data/nl2sql/rewrite', { query }),
  analyze: (request: AnalysisRequest) =>
    api.post('/data/analysis', request),
  analyzeByType: (type: string, params: Record<string, any>) =>
    api.post(`/data/analysis/${type}`, params)
}

export default api