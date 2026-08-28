import time
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.exceptions import AppException, app_exception_handler, generic_exception_handler
from app.controllers.v1.api import api_v1_router

tags_metadata = [
    {
        "name": "System Health",
        "description": "Multi-DB infrastructure round-trip health check and latency diagnostics.",
    },
    {
        "name": "Job Listings",
        "description": "High-scale full-text search, multi-attribute faceted filtering, and CRUD operations.",
    },
    {
        "name": "Companies",
        "description": "Company directory and active recruitment statistics.",
    },
]

app = FastAPI(
    title=settings.APP_NAME,
    description="High-Scale AI-Powered Job Aggregator & Search Platform RESTful API.",
    version="1.0.0",
    openapi_tags=tags_metadata,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/api/v1/openapi.json",
)

# 1. Timing & Profiling Middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.perf_counter()
    response = await call_next(request)
    process_time = (time.perf_counter() - start_time) * 1000
    response.headers["X-Process-Time"] = f"{process_time:.2f}ms"
    return response

# 2. CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. Global Exception Handlers
app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)

# 4. Include API v1 Router
app.include_router(api_v1_router, prefix=settings.API_V1_STR)


import os
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse

# 5. Serve Frontend UI Static Files if available
FRONTEND_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "frontend"
)
if os.path.exists(FRONTEND_DIR):
    app.mount("/styles", StaticFiles(directory=os.path.join(FRONTEND_DIR, "styles")), name="styles")
    app.mount("/scripts", StaticFiles(directory=os.path.join(FRONTEND_DIR, "scripts")), name="scripts")

    @app.get("/ui", tags=["Web UI"], summary="Web Application UI")
    def serve_frontend_ui():
        return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))


@app.get("/", tags=["Root"], summary="Root Health & Discovery")
def root_endpoint():
    return {
        "app": settings.APP_NAME,
        "version": "1.0.0",
        "environment": settings.APP_ENV,
        "docs_url": "/docs",
        "web_ui": "/ui",
        "api_v1": f"{settings.API_V1_STR}",
        "status": "online"
    }
