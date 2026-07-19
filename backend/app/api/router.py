from fastapi import APIRouter

from app.api.v1.documents import router as documents_router
from app.api.v1.executions import router as executions_router
from app.api.v1.health import router as health_router
from app.api.v1.intents import router as intents_router
from app.api.v1.subscriptions import router as subscriptions_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(intents_router)
api_router.include_router(executions_router)
api_router.include_router(subscriptions_router)
api_router.include_router(documents_router)
