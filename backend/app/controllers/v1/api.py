from fastapi import APIRouter
from app.controllers.v1.health import router as health_router
from app.controllers.v1.jobs import router as jobs_router
from app.controllers.v1.companies import router as companies_router
from app.controllers.v1.hybrid_search import router as hybrid_search_router

api_v1_router = APIRouter()
api_v1_router.include_router(health_router)
api_v1_router.include_router(jobs_router)
api_v1_router.include_router(companies_router)
api_v1_router.include_router(hybrid_search_router)
