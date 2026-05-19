import re

from fastapi import HTTPException

_TENANT_ID_RE = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")


def validate_tenant_id(tenant_id: str) -> str:
    if not _TENANT_ID_RE.match(tenant_id):
        raise HTTPException(
            status_code=400,
            detail={"detail": "invalid tenant_id", "type": "invalid_request"},
        )
    return tenant_id
