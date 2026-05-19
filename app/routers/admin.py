from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_rag_service
from app.models.responses import CacheInvalidateResponse, StatusResponse
from app.services.rag_service import RagService
from app.validators import validate_tenant_id

router = APIRouter(prefix="/rag", tags=["Admin"])


@router.get("/status/{tenant_id}", response_model=StatusResponse)
async def get_status(
    tenant_id: str,
    service: RagService = Depends(get_rag_service),
) -> StatusResponse:
    tenant_id = validate_tenant_id(tenant_id)
    try:
        return await service.get_index_status(tenant_id)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={"detail": str(e), "type": "internal_error"},
        )


@router.post("/cache/{tenant_id}/invalidate", response_model=CacheInvalidateResponse)
async def invalidate_cache(
    tenant_id: str,
    service: RagService = Depends(get_rag_service),
) -> CacheInvalidateResponse:
    tenant_id = validate_tenant_id(tenant_id)
    service.invalidate_cache(tenant_id)
    return CacheInvalidateResponse(tenant_id=tenant_id, message="cache cleared")
