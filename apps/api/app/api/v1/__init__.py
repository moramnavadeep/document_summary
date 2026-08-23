from fastapi import APIRouter
from .auth import router as auth_router
from .documents import router as documents_router
from .chat import router as chat_router
from .search import router as search_router
from .summaries import router as summaries_router

api_v1_router = APIRouter()
api_v1_router.include_router(auth_router)
api_v1_router.include_router(documents_router)
api_v1_router.include_router(chat_router)
api_v1_router.include_router(search_router)
api_v1_router.include_router(summaries_router)

__all__ = ["api_v1_router"]
