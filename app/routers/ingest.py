from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_rag_service
from app.models.responses import IndexResponse
from app.services.rag_service import RagService
from app.validators import validate_tenant_id

router = APIRouter(prefix="/rag", tags=["Ingest"])


@router.post("/index/{tenant_id}", response_model=IndexResponse)
async def index_tenant(
    tenant_id: str,
    service: RagService = Depends(get_rag_service),
) -> IndexResponse:
    tenant_id = validate_tenant_id(tenant_id)
    try:
        return await service.index_tenant(tenant_id)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={"detail": str(e), "type": "internal_error"},
        )
