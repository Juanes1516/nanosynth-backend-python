"""Tests for health check endpoint."""

import pytest


def test_health_check(client):
    """Test health check endpoint returns correct status."""
    response = client.get("/health")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "ok"
    assert "version" in data
    assert data["backend"] == "Python/FastAPI"
    assert "dependencies" in data
    assert "opencv" in data["dependencies"]
    assert "numpy" in data["dependencies"]


def test_root_endpoint(client):
    """Test root endpoint returns API information."""
    response = client.get("/")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["name"] == "NanoSynth API"
    assert "version" in data
    assert data["status"] == "running"

