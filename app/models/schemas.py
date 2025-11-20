"""Pydantic schemas for request and response validation."""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


# Design schemas
class DesignRequest(BaseModel):
    """Request model for design generation."""
    method: str = Field(..., min_length=1, description="Manufacturing method")
    kinetics: str = Field(..., min_length=1, description="Kinetics parameters")


class DesignFile(BaseModel):
    """Model for a generated design file."""
    name: str
    url: str
    type: str


class DesignResponse(BaseModel):
    """Response model for design generation."""
    success: bool = True
    designId: str
    files: List[DesignFile]


# Analysis schemas
class RegionData(BaseModel):
    """Model for region mixing data."""
    region: str
    efficiency: float


class CustomRegion(BaseModel):
    """Model for custom region definition."""
    name: str
    x: int
    y: int
    width: int
    height: int


class MixingAnalysisRequest(BaseModel):
    """Request model for mixing analysis with custom regions."""
    regions: List[CustomRegion]
    rotationAngle: float = 0.0


class MixingAnalysisResponse(BaseModel):
    """Response model for mixing analysis."""
    success: bool = True
    mixingEfficiency: float
    stdDeviation: float
    chartData: List[RegionData]


class StatisticsSummary(BaseModel):
    """Statistical summary data."""
    mean: float
    median: float
    variance: float
    stdDev: float


class BoxPlotData(BaseModel):
    """Box plot data point."""
    x: str
    min: float
    q1: float
    median: float
    q3: float
    max: float


class HistogramData(BaseModel):
    """Histogram data point."""
    bin: str
    count: int


class StatisticsPlots(BaseModel):
    """Plots data for statistics."""
    boxPlotData: List[BoxPlotData]
    histogramData: List[HistogramData]


class StatisticsResponse(BaseModel):
    """Response model for statistics analysis."""
    success: bool = True
    summary: StatisticsSummary
    plots: StatisticsPlots


class VectorFieldPoint(BaseModel):
    """Point in vector field."""
    x: float
    y: float
    u: float
    v: float


class PIVMetrics(BaseModel):
    """PIV analysis metrics."""
    maxVelocity: float
    avgVorticity: float


class PIVVisualization(BaseModel):
    """PIV visualization data."""
    vectorFieldData: List[VectorFieldPoint]


class PIVResponse(BaseModel):
    """Response model for PIV analysis."""
    success: bool = True
    metrics: PIVMetrics
    visualization: PIVVisualization


# Error and health schemas
class ErrorResponse(BaseModel):
    """Error response model."""
    success: bool = False
    error: str
    details: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    backend: str
    dependencies: Dict[str, str]

