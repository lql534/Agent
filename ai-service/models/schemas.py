from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum


class AgentMode(str, Enum):
    REACT = "react"
    PLAN_EXECUTOR = "plan_executor"


class AnalysisType(str, Enum):
    TREND = "trend"
    CYCLE = "cycle"
    ANOMALY = "anomaly"
    CORRELATION = "correlation"
    CAUSAL = "causal"


class TableInfo(BaseModel):
    table_name: str
    table_alias: str = ""
    description: str = ""
    relevance_score: float = 0.0
    fields: List["FieldInfo"] = []
    metadata: Dict[str, Any] = {}


class FieldInfo(BaseModel):
    field_name: str
    field_alias: str = ""
    data_type: str = ""
    description: str = ""
    relevance_score: float = 0.0
    is_primary_key: bool = False
    is_foreign_key: bool = False
    ref_table: str = ""
    metadata: Dict[str, Any] = {}


class AgentRequest(BaseModel):
    query: str
    mode: str = "react"
    session_id: Optional[str] = None
    context: Dict[str, Any] = {}
    history: List[Dict[str, Any]] = []


class AgentResponse(BaseModel):
    session_id: str
    status: str
    think: str = ""
    act: str = ""
    result: str = ""
    steps: List[Dict[str, Any]] = []
    sql: str = ""
    data: List[Dict[str, Any]] = []
    plan: str = ""
    plan_steps: List[str] = []
    current_step: int = 0


class ThinkResult(BaseModel):
    thought: str
    action: str
    answer: str = ""


class PlanResult(BaseModel):
    plan: List[str]
    reasoning: str = ""


class SqlResult(BaseModel):
    sql: str
    explanation: str = ""
    columns: List[str] = []
    data: List[Dict[str, Any]] = []
    row_count: int = 0
    execution_time_ms: int = 0
    success: bool = True
    error: str = ""


class NL2SQLRequest(BaseModel):
    query: str
    tables: List[TableInfo] = []
    fields: List[FieldInfo] = []


class TableRAGRequest(BaseModel):
    query: str
    tables: Optional[List[TableInfo]] = None


class AnalysisRequest(BaseModel):
    query: str
    analysis_type: AnalysisType = AnalysisType.TREND
    table_name: str = ""
    target_field: str = ""
    params: Dict[str, Any] = {}


class DGPTableSchema(BaseModel):
    table_name: str
    table_alias: str
    description: str
    fields: List[FieldInfo]
    governance_rules: Dict[str, Any] = {}


class MCPToolDefinition(BaseModel):
    name: str
    description: str
    input_schema: Dict[str, Any]
    output_schema: Dict[str, Any] = {}