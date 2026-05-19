from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_rag_service
from app.models.requests import QueryRequest
from app.models.responses import QueryResponse
from app.services.rag_service import RagService
from app.validators import validate_tenant_id

router = APIRouter(prefix="/rag", tags=["RAG"])


@router.post("/query", response_model=QueryResponse)
async def query(
    request: QueryRequest,
    service: RagService = Depends(get_rag_service),
) -> QueryResponse:
    validate_tenant_id(request.tenant_id)
    try:
        return await service.process_query(request)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={"detail": str(e), "type": "internal_error"},
        )
