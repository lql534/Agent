export interface ChatMessage {
  id: string
  role: 'user' | 'assistant' | 'system'
  content: string
  type: MessageType
  timestamp: string
  sessionId: string
}

export type MessageType = 'TEXT' | 'THINK' | 'ACT' | 'SQL' | 'RESULT' | 'ERROR'

export interface AgentRequest {
  query: string
  mode: string
  sessionId?: string
  context?: Record<string, any>
}

export interface AgentResponse {
  sessionId: string
  status: string
  think: string
  act: string
  result: string
  steps: Step[]
  sql: string
  data: Record<string, any>[]
  plan: string
  planSteps: string[]
  currentStep: number
}

export interface Step {
  step: number
  thought: string
  action: string
  observation: Record<string, any>
}

export interface SseEvent {
  eventType: string
  sessionId: string
  data: string
  timestamp: number
}

export interface TableInfo {
  tableName: string
  tableAlias: string
  description: string
  relevanceScore: number
  fields: FieldInfo[]
  metadata: Record<string, any>
}

export interface FieldInfo {
  fieldName: string
  fieldAlias: string
  dataType: string
  description: string
  relevanceScore: number
  isPrimaryKey: boolean
  isForeignKey: boolean
  refTable: string
  metadata: Record<string, any>
}

export interface SqlResult {
  sql: string
  explanation: string
  data: Record<string, any>[]
  columns: string[]
  rowCount: number
  executionTimeMs: number
  success: boolean
  error: string
}

export interface AnalysisRequest {
  query: string
  analysisType: 'TREND' | 'CYCLE' | 'ANOMALY' | 'CORRELATION' | 'CAUSAL'
  tableName: string
  targetField: string
  params: Record<string, any>
  sessionId: string
}