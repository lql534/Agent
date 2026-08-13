import os
from typing import Optional


class Settings:
    PROJECT_NAME: str = "智析智能体平台 AI Service"
    VERSION: str = "1.0.0"
    HOST: str = os.getenv("AI_SERVICE_HOST", "0.0.0.0")
    PORT: int = int(os.getenv("AI_SERVICE_PORT", "8000"))

    QDRANT_HOST: str = os.getenv("QDRANT_HOST", "localhost")
    QDRANT_PORT: int = int(os.getenv("QDRANT_PORT", "6333"))
    QDRANT_COLLECTION: str = os.getenv("QDRANT_COLLECTION", "table_schema")
    QDRANT_VECTOR_SIZE: int = int(os.getenv("QDRANT_VECTOR_SIZE", "768"))
    QDRANT_TOP_K: int = int(os.getenv("QDRANT_TOP_K", "10"))

    ES_HOST: str = os.getenv("ES_HOST", "localhost")
    ES_PORT: int = int(os.getenv("ES_PORT", "9200"))
    ES_INDEX: str = os.getenv("ES_INDEX", "table_cells")

    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "openai")
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "")
    LLM_BASE_URL: str = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o")
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.1"))
    LLM_MAX_TOKENS: int = int(os.getenv("LLM_MAX_TOKENS", "4096"))

    DGP_PROTOCOL_VERSION: str = os.getenv("DGP_PROTOCOL_VERSION", "v1.0")
    DGP_GOVERNANCE_ENABLED: bool = os.getenv("DGP_GOVERNANCE_ENABLED", "true").lower() == "true"

    REACT_MAX_ITERATIONS: int = int(os.getenv("REACT_MAX_ITERATIONS", "10"))
    PLAN_MAX_STEPS: int = int(os.getenv("PLAN_MAX_STEPS", "8"))

    NL2SQL_REWRITE_ENABLED: bool = os.getenv("NL2SQL_REWRITE_ENABLED", "true").lower() == "true"
    NL2SQL_FIELD_RERANK_TOPK: int = int(os.getenv("NL2SQL_FIELD_RERANK_TOPK", "5"))

    TABLE_RAG_STAGE1_TOPK: int = int(os.getenv("TABLE_RAG_STAGE1_TOPK", "5"))
    TABLE_RAG_STAGE2_TOPK: int = int(os.getenv("TABLE_RAG_STAGE2_TOPK", "10"))
    TABLE_RAG_VECTOR_WEIGHT: float = float(os.getenv("TABLE_RAG_VECTOR_WEIGHT", "0.6"))
    TABLE_RAG_CELL_WEIGHT: float = float(os.getenv("TABLE_RAG_CELL_WEIGHT", "0.4"))
    TABLE_RAG_M_SCHEMA_VALIDATE: bool = os.getenv("TABLE_RAG_M_SCHEMA_VALIDATE", "true").lower() == "true"


settings = Settings()