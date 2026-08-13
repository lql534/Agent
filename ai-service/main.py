from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn

from config import settings
from models.schemas import (
    AgentRequest, AgentResponse, ThinkResult, PlanResult,
    NL2SQLRequest, SqlResult, TableRAGRequest, AnalysisRequest
)
from agent.agent_manager import agent_manager
from agent.nl2sql_agent import nl2sql_agent
from rag.table_rag import table_rag
from tools.analysis_tools import analysis_tools


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health():
    return {"status": "UP", "service": settings.PROJECT_NAME, "version": settings.VERSION}


@app.get("/api/agent/modes")
async def get_agent_modes():
    return {"modes": agent_manager.get_available_modes()}


@app.post("/api/agent/think")
async def agent_think(request: AgentRequest):
    try:
        result = agent_manager.think(
            query=request.query,
            history=request.history,
            mode=request.mode
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/agent/generate-plan")
async def generate_plan(request: AgentRequest):
    try:
        result = agent_manager.generate_plan(query=request.query)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/agent/evaluate-plan")
async def evaluate_plan(request: dict):
    try:
        result = agent_manager.evaluate_plan(
            query=request.get("query", ""),
            current_plan=request.get("current_plan", []),
            step_results=request.get("step_results", [])
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/nl2sql/generate")
async def nl2sql_generate(request: NL2SQLRequest):
    try:
        result = await nl2sql_agent.generate_sql(
            query=request.query,
            tables=[t.model_dump() for t in request.tables],
            fields=[f.model_dump() for f in request.fields]
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/nl2sql/rewrite")
async def nl2sql_rewrite(request: dict):
    try:
        result = await nl2sql_agent._rewrite_query(query=request.get("query", ""))
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/nl2sql/rank-fields")
async def nl2sql_rank_fields(request: dict):
    try:
        result = await nl2sql_agent._rank_fields(
            query=request.get("query", ""),
            fields=request.get("fields", [])
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/table-rag/retrieve-tables")
async def retrieve_tables(request: TableRAGRequest):
    try:
        tables = table_rag.retrieve_tables(query=request.query)
        return tables
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/table-rag/retrieve-fields")
async def retrieve_fields(request: TableRAGRequest):
    try:
        tables = [t.model_dump() for t in (request.tables or [])]
        fields = table_rag.retrieve_fields(query=request.query, tables=tables)
        return fields
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/table-rag/retrieve-all")
async def retrieve_all(request: TableRAGRequest):
    try:
        result = table_rag.retrieve_all(query=request.query)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analysis/{analysis_type}")
async def run_analysis(analysis_type: str, request: AnalysisRequest):
    try:
        data = request.params.get("data", [])
        result = {}

        if analysis_type == "trend":
            timestamps = request.params.get("timestamps")
            result = analysis_tools.trend_analysis(data, timestamps)
        elif analysis_type == "cycle":
            period = request.params.get("period")
            result = analysis_tools.cycle_analysis(data, period)
        elif analysis_type == "anomaly":
            method = request.params.get("method", "zscore")
            threshold = request.params.get("threshold", 3.0)
            result = analysis_tools.anomaly_detection(data, method, threshold)
        elif analysis_type == "correlation":
            y_data = request.params.get("y_data", [])
            result = analysis_tools.correlation_analysis(data, y_data)
        elif analysis_type == "causal":
            factors = request.params.get("factors", {})
            target = request.target_field or "target"
            result = analysis_tools.causal_analysis(
                {"target": data, **factors}, target
            )
        else:
            result = {"error": f"不支持的分析类型: {analysis_type}"}

        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True
    )