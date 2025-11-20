"""Pytest configuration and fixtures."""

import pytest
import numpy as np
import cv2
from pathlib import Path
from fastapi.testclient import TestClient
import io

from app.main import app


@pytest.fixture
def client():
    """FastAPI test client."""
    return TestClient(app)


@pytest.fixture
def test_image_path(tmp_path):
    """Create a test image and return its path."""
    # Create a simple test image (gradient for mixing simulation)
    image = np.zeros((200, 200, 3), dtype=np.uint8)
    
    # Create gradient effect
    for i in range(200):
        for j in range(200):
            # Horizontal gradient
            value = int((i / 200) * 255)
            image[i, j] = [value, value, value]
    
    # Add some color variation
    image[:, :, 0] = np.clip(image[:, :, 0] + 30, 0, 255)  # Red channel
    image[:, :, 1] = np.clip(image[:, :, 1] - 20, 0, 255)  # Green channel
    
    file_path = tmp_path / "test_image.jpg"
    cv2.imwrite(str(file_path), image)
    
    yield file_path
    
    # Cleanup
    if file_path.exists():
        file_path.unlink()


@pytest.fixture
def test_image_bytes(test_image_path):
    """Return test image as bytes."""
    with open(test_image_path, 'rb') as f:
        return f.read()


@pytest.fixture
def test_csv_path(tmp_path):
    """Create a test CSV file."""
    file_path = tmp_path / "test_data.csv"
    
    # Generate sample data
    data = np.random.normal(5.0, 1.0, 100)
    
    with open(file_path, 'w') as f:
        f.write("value\n")
        for val in data:
            f.write(f"{val:.2f}\n")
    
    yield file_path
    
    # Cleanup
    if file_path.exists():
        file_path.unlink()


@pytest.fixture
def test_csv_bytes(test_csv_path):
    """Return test CSV as bytes."""
    with open(test_csv_path, 'rb') as f:
        return f.read()


@pytest.fixture
def design_request():
    """Sample design request payload."""
    return {
        "method": "3D Printing",
        "kinetics": "Rate constant k = 0.5 mol/L*s, Activation energy Ea = 50 kJ/mol"
    }


@pytest.fixture
def setup_test_directories(tmp_path):
    """Setup test directories."""
    upload_dir = tmp_path / "uploads"
    output_dir = tmp_path / "outputs"
    
    upload_dir.mkdir(exist_ok=True)
    output_dir.mkdir(exist_ok=True)
    
    return {
        "upload_dir": str(upload_dir),
        "output_dir": str(output_dir)
    }

