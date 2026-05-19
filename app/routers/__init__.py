from app.routers.admin import router as admin_router
from app.routers.chat import router as chat_router
from app.routers.ingest import router as ingest_router

__all__ = ["chat_router", "ingest_router", "admin_router"]
