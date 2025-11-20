"""FastAPI application main entry point."""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse

from app.config import settings
from app.api.routes import design_router, analysis_router, health_router
from app import __version__

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.
    """
    # Startup
    logger.info("🔬 Starting NanoSynth Backend API")
    logger.info(f"Version: {__version__}")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    
    # Ensure directories exist
    Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    Path(settings.OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
    logger.info(f"Upload directory: {settings.UPLOAD_DIR}")
    logger.info(f"Output directory: {settings.OUTPUT_DIR}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down NanoSynth Backend API")


# Create FastAPI application
app = FastAPI(
    title="NanoSynth API",
    description="Backend API for microfluidics analysis and design generation",
    version=__version__,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL] + settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"]
)

# Include routers
app.include_router(health_router, tags=["Health"])
app.include_router(
    design_router,
    prefix=f"{settings.API_PREFIX}/design",
    tags=["Design"]
)
app.include_router(
    analysis_router,
    prefix=f"{settings.API_PREFIX}/analysis",
    tags=["Analysis"]
)

# Mount static files for downloads
if Path(settings.OUTPUT_DIR).exists():
    app.mount(
        "/outputs",
        StaticFiles(directory=settings.OUTPUT_DIR),
        name="outputs"
    )


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error",
            "details": str(exc) if settings.DEBUG else None
        }
    )


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "NanoSynth API",
        "version": __version__,
        "status": "running",
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info"
    )

