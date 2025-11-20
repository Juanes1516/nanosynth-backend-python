"""Design generation endpoints."""

from fastapi import APIRouter, HTTPException, Path as PathParam
from fastapi.responses import FileResponse
from pathlib import Path
import logging

from app.models.schemas import DesignRequest, DesignResponse, ErrorResponse
from app.core.design_generator import DesignGenerator
from app.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/generate", response_model=DesignResponse)
async def generate_design(request: DesignRequest):
    """
    Generate microfluidic device design based on parameters.
    
    Args:
        request: Design parameters (method, kinetics)
        
    Returns:
        Generated design ID and file URLs
    """
    try:
        generator = DesignGenerator(output_dir=settings.OUTPUT_DIR)
        result = generator.generate_design(request.method, request.kinetics)
        
        return DesignResponse(
            success=True,
            designId=result["designId"],
            files=result["files"]
        )
        
    except Exception as e:
        logger.error(f"Error generating design: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/download/{design_id}/{filename}")
async def download_file(
    design_id: str = PathParam(..., description="Design ID"),
    filename: str = PathParam(..., description="Filename to download")
):
    """
    Download a generated design file.
    
    Args:
        design_id: Unique design identifier
        filename: Name of file to download
        
    Returns:
        File download response
    """
    try:
        file_path = Path(settings.OUTPUT_DIR) / design_id / filename
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="File not found")
        
        return FileResponse(
            path=str(file_path),
            filename=filename,
            media_type="application/octet-stream"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading file: {e}")
        raise HTTPException(status_code=500, detail=str(e))

