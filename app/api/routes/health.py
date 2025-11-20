"""Health check endpoint."""

from fastapi import APIRouter
import cv2
import numpy as np
from app.models.schemas import HealthResponse
from app import __version__

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint to verify server is running.
    
    Returns:
        Health status and version information
    """
    return {
        "status": "ok",
        "version": __version__,
        "backend": "Python/FastAPI",
        "dependencies": {
            "opencv": cv2.__version__,
            "numpy": np.__version__
        }
    }

