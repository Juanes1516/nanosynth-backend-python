"""API route modules."""

from .design import router as design_router
from .analysis import router as analysis_router
from .health import router as health_router

__all__ = ["design_router", "analysis_router", "health_router"]

