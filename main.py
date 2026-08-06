"""
Multi-Agent AI Customer Support System — FastAPI entrypoint.

Endpoints:
  POST /support/query   -> run the full multi-agent workflow on a customer message
  GET  /health            -> service health check
"""
import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.orchestrator import run_support_workflow
from app.schemas import SupportRequest, SupportResponse, HealthResponse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("support_system")

app = FastAPI(title=settings.API_TITLE, version=settings.API_VERSION)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse)
def health_check():
    return HealthResponse(status="ok", llm_model=settings.LLM_MODEL)


@app.post("/support/query", response_model=SupportResponse)
def handle_support_query(request: SupportRequest):
    try:
        result = run_support_workflow(request.customer_id, request.message)

        return SupportResponse(
            customer_id=request.customer_id,
            intent=result.get("intent", "general"),
            urgency=result.get("urgency", "medium"),
            entities=result.get("entities", {}),
            ticket_id=result.get("ticket_id"),
            ticket_priority=result.get("ticket_priority"),
            needs_ticket=result.get("needs_ticket", False),
            response=result.get("final_response", ""),
            knowledge_sources=result.get("knowledge_sources", []),
            agent_trace=result.get("trace", []),
        )
    except Exception as e:
        logger.exception("Support workflow failed")
        raise HTTPException(status_code=500, detail=f"Workflow failed: {e}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8001, reload=True)
