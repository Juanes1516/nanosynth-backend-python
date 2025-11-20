"""Tests for design generation endpoints."""

import pytest
from pathlib import Path


def test_generate_design_success(client, design_request):
    """Test successful design generation."""
    response = client.post("/api/design/generate", json=design_request)
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["success"] is True
    assert "designId" in data
    assert len(data["files"]) == 3
    
    # Check file types
    file_names = [f["name"] for f in data["files"]]
    assert "Geometría (.CAD)" in file_names
    assert any("Simulación" in name for name in file_names)
    assert any("Parámetros" in name for name in file_names)


def test_generate_design_missing_method(client):
    """Test design generation with missing method."""
    response = client.post(
        "/api/design/generate",
        json={"kinetics": "some kinetics"}
    )
    
    assert response.status_code == 422  # Validation error


def test_generate_design_missing_kinetics(client):
    """Test design generation with missing kinetics."""
    response = client.post(
        "/api/design/generate",
        json={"method": "3D Printing"}
    )
    
    assert response.status_code == 422  # Validation error


def test_generate_design_empty_strings(client):
    """Test design generation with empty strings."""
    response = client.post(
        "/api/design/generate",
        json={"method": "", "kinetics": ""}
    )
    
    assert response.status_code == 422  # Validation error


def test_download_file_not_found(client):
    """Test downloading non-existent file."""
    response = client.get("/api/design/download/invalid-id/file.txt")
    
    assert response.status_code == 404


def test_generate_and_download_file(client, design_request):
    """Test complete workflow: generate design and download file."""
    # Generate design
    response = client.post("/api/design/generate", json=design_request)
    assert response.status_code == 200
    
    data = response.json()
    design_id = data["designId"]
    
    # Try to download a file
    file_url = data["files"][0]["url"]
    # Extract filename from URL
    filename = file_url.split("/")[-1]
    
    download_response = client.get(f"/api/design/download/{design_id}/{filename}")
    assert download_response.status_code == 200
    assert len(download_response.content) > 0

