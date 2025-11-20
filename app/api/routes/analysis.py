"""Analysis endpoints for mixing, statistics, and PIV."""

from fastapi import APIRouter, File, UploadFile, HTTPException, Form
from typing import Optional
import logging
import json

from app.models.schemas import (
    MixingAnalysisResponse,
    MixingAnalysisRequest,
    StatisticsResponse,
    PIVResponse
)
from app.core.image_processing import ImageProcessor
from app.core.statistics import StatisticsAnalyzer
from app.utils.file_utils import save_upload_file, cleanup_file
from app.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/mixing", response_model=MixingAnalysisResponse)
async def analyze_mixing(
    image: UploadFile = File(...),
    regions_data: Optional[str] = Form(None),
    angle: float = Form(0.0)
):
    """
    Analyze mixing efficiency from microscopy image.
    
    Args:
        image: Uploaded image file (JPG, PNG, TIFF)
        regions_data: Optional JSON string with custom regions
        angle: Rotation angle in degrees
        
    Returns:
        Mixing efficiency, std deviation, and region data
    """
    file_path = None
    try:
        # Validate file type
        if not image.content_type or not image.content_type.startswith('image/'):
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Please upload an image file."
            )
        
        # Save uploaded file
        file_path = await save_upload_file(image, settings.UPLOAD_DIR)
        
        # Parse custom regions if provided
        custom_regions = None
        if regions_data:
            try:
                custom_regions = json.loads(regions_data)
            except json.JSONDecodeError:
                logger.warning("Failed to parse regions_data, using default regions")
        
        # Process image
        processor = ImageProcessor()
        result = processor.analyze_mixing_advanced(
            file_path,
            custom_regions=custom_regions,
            angle=angle
        )
        
        # Convert to response model
        return MixingAnalysisResponse(
            success=True,
            mixingEfficiency=result["mixingEfficiency"],
            stdDeviation=result["stdDeviation"],
            chartData=result["chartData"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in mixing analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if file_path:
            cleanup_file(file_path)


@router.post("/statistics", response_model=StatisticsResponse)
async def analyze_statistics(csv_file: UploadFile = File(...)):
    """
    Analyze statistical data from CSV file.
    
    Args:
        csv_file: Uploaded CSV file
        
    Returns:
        Summary statistics and plot data
    """
    file_path = None
    try:
        # Validate file type
        if not csv_file.filename or not csv_file.filename.endswith('.csv'):
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Please upload a CSV file."
            )
        
        # Save uploaded file
        file_path = await save_upload_file(csv_file, settings.UPLOAD_DIR)
        
        # Process CSV
        analyzer = StatisticsAnalyzer()
        result = analyzer.analyze_csv(file_path)
        
        return StatisticsResponse(
            success=True,
            summary=result["summary"],
            plots=result["plots"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in statistics analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if file_path:
            cleanup_file(file_path)


@router.post("/piv", response_model=PIVResponse)
async def analyze_piv(image: UploadFile = File(...)):
    """
    Perform PIV (Particle Image Velocimetry) analysis.
    
    Args:
        image: Uploaded image file
        
    Returns:
        Flow metrics and vector field visualization data
    """
    file_path = None
    try:
        # Validate file type
        if not image.content_type or not image.content_type.startswith('image/'):
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Please upload an image file."
            )
        
        # Save uploaded file
        file_path = await save_upload_file(image, settings.UPLOAD_DIR)
        
        # Process PIV
        processor = ImageProcessor()
        result = processor.analyze_piv(file_path)
        
        return PIVResponse(
            success=True,
            metrics=result["metrics"],
            visualization=result["visualization"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in PIV analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if file_path:
            cleanup_file(file_path)

