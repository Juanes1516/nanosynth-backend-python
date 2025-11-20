"""Tests for analysis endpoints."""

import pytest
import io


def test_mixing_analysis_success(client, test_image_bytes):
    """Test successful mixing analysis."""
    response = client.post(
        "/api/analysis/mixing",
        files={"image": ("test.jpg", test_image_bytes, "image/jpeg")}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["success"] is True
    assert "mixingEfficiency" in data
    assert "stdDeviation" in data
    assert "chartData" in data
    
    # Validate ranges
    assert 0 <= data["mixingEfficiency"] <= 100
    assert data["stdDeviation"] >= 0
    assert len(data["chartData"]) > 0
    
    # Check chart data structure
    for region in data["chartData"]:
        assert "region" in region
        assert "efficiency" in region
        assert 0 <= region["efficiency"] <= 100


def test_mixing_analysis_invalid_file(client):
    """Test mixing analysis with invalid file type."""
    response = client.post(
        "/api/analysis/mixing",
        files={"image": ("test.txt", b"not an image", "text/plain")}
    )
    
    assert response.status_code == 400


def test_mixing_analysis_no_file(client):
    """Test mixing analysis without file."""
    response = client.post("/api/analysis/mixing")
    
    assert response.status_code == 422


def test_statistics_analysis_success(client, test_csv_bytes):
    """Test successful statistics analysis."""
    response = client.post(
        "/api/analysis/statistics",
        files={"csv_file": ("data.csv", test_csv_bytes, "text/csv")}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["success"] is True
    assert "summary" in data
    assert "plots" in data
    
    # Check summary statistics
    summary = data["summary"]
    assert "mean" in summary
    assert "median" in summary
    assert "variance" in summary
    assert "stdDev" in summary
    
    # Check plots
    plots = data["plots"]
    assert "histogramData" in plots
    assert "boxPlotData" in plots
    assert len(plots["histogramData"]) > 0
    assert len(plots["boxPlotData"]) > 0


def test_statistics_analysis_invalid_file(client):
    """Test statistics analysis with non-CSV file."""
    response = client.post(
        "/api/analysis/statistics",
        files={"csv_file": ("test.txt", b"not a csv", "text/plain")}
    )
    
    assert response.status_code == 400


def test_piv_analysis_success(client, test_image_bytes):
    """Test successful PIV analysis."""
    response = client.post(
        "/api/analysis/piv",
        files={"image": ("test.jpg", test_image_bytes, "image/jpeg")}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["success"] is True
    assert "metrics" in data
    assert "visualization" in data
    
    # Check metrics
    metrics = data["metrics"]
    assert "maxVelocity" in metrics
    assert "avgVorticity" in metrics
    assert metrics["maxVelocity"] >= 0
    assert metrics["avgVorticity"] >= 0
    
    # Check visualization
    viz = data["visualization"]
    assert "vectorFieldData" in viz
    assert len(viz["vectorFieldData"]) > 0
    
    # Check vector field structure
    for point in viz["vectorFieldData"][:5]:  # Check first 5 points
        assert "x" in point
        assert "y" in point
        assert "u" in point
        assert "v" in point


def test_piv_analysis_invalid_file(client):
    """Test PIV analysis with invalid file."""
    response = client.post(
        "/api/analysis/piv",
        files={"image": ("test.txt", b"not an image", "text/plain")}
    )
    
    assert response.status_code == 400

