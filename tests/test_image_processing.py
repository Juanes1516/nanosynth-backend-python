"""Tests for image processing core functionality."""

import pytest
import numpy as np
import cv2
from pathlib import Path

from app.core.image_processing import ImageProcessor


@pytest.fixture
def processor():
    """Create ImageProcessor instance."""
    return ImageProcessor()


@pytest.fixture
def sample_image():
    """Create a sample RGB image."""
    image = np.zeros((100, 100, 3), dtype=np.uint8)
    
    # Create gradient
    for i in range(100):
        image[i, :] = [i * 2, i * 2, i * 2]
    
    return image


@pytest.fixture
def sample_regions():
    """Sample region positions."""
    return {
        'unmix': (10, 10),
        'CS1': (10, 30),
        'CI1': (10, 50),
        'CS2': (10, 70),
        'mix': (10, 90)
    }


def test_intensity_calculation(processor, sample_image, sample_regions):
    """Test intensity calculation for a region."""
    intensity = processor.intensity_calculation(
        sample_image,
        sample_regions,
        'CS1',
        width=5,
        height=5
    )
    
    assert isinstance(intensity, float)
    assert intensity >= 0
    assert intensity <= 255


def test_sigma_calculation(processor, sample_image, sample_regions):
    """Test sigma calculation."""
    sigma = processor.sigma_calculation(
        sample_image,
        sample_regions,
        'CS1',
        width=5,
        height=5
    )
    
    assert isinstance(sigma, float)
    assert -1 <= sigma <= 1  # Sigma can be negative in some cases


def test_list_sigma(processor, sample_image, sample_regions):
    """Test calculating sigma for all regions."""
    sigmas = processor.list_sigma(
        sample_image,
        sample_regions,
        width=5,
        height=5
    )
    
    assert isinstance(sigmas, list)
    assert len(sigmas) == len(sample_regions) - 2  # Excluding unmix and mix
    
    for sigma in sigmas:
        assert isinstance(sigma, float)


def test_rotate_image(processor, sample_image):
    """Test image rotation."""
    rotated = processor.rotate_image(sample_image, 45)
    
    assert rotated.shape == sample_image.shape
    assert rotated.dtype == sample_image.dtype


def test_analyze_mixing_advanced(processor, test_image_path):
    """Test complete mixing analysis."""
    result = processor.analyze_mixing_advanced(str(test_image_path))
    
    assert "mixingEfficiency" in result
    assert "stdDeviation" in result
    assert "chartData" in result
    
    assert 0 <= result["mixingEfficiency"] <= 100
    assert result["stdDeviation"] >= 0
    assert len(result["chartData"]) > 0


def test_analyze_piv(processor, test_image_path):
    """Test PIV analysis."""
    result = processor.analyze_piv(str(test_image_path))
    
    assert "metrics" in result
    assert "visualization" in result
    
    metrics = result["metrics"]
    assert "maxVelocity" in metrics
    assert "avgVorticity" in metrics
    
    viz = result["visualization"]
    assert "vectorFieldData" in viz
    assert len(viz["vectorFieldData"]) > 0


def test_analyze_mixing_with_rotation(processor, test_image_path):
    """Test mixing analysis with image rotation."""
    result = processor.analyze_mixing_advanced(
        str(test_image_path),
        angle=45.0
    )
    
    assert "mixingEfficiency" in result
    assert result["mixingEfficiency"] >= 0


def test_invalid_image_path(processor):
    """Test handling of invalid image path."""
    with pytest.raises(ValueError):
        processor.analyze_mixing_advanced("nonexistent.jpg")

