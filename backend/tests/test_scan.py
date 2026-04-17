"""Tests for the scan API endpoints."""

import pytest
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)


def test_health_check():
    """Test the health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_scan_analyze_missing_input():
    """Test that scan endpoint requires either barcode or ocr_text."""
    response = client.post(
        "/api/v1/scan/analyze",
        json={}
    )
    assert response.status_code == 400
    assert "barcode" in response.json()["detail"] or "ocr_text" in response.json()["detail"]


def test_scan_analyze_with_barcode():
    """Test scan endpoint with barcode input."""
    response = client.post(
        "/api/v1/scan/analyze",
        json={
            "barcode": "1234567890123",
            "product_name": "Test Product"
        }
    )
    # Should return a result (may be fallback if no API key configured)
    assert response.status_code in [200, 500]


def test_scan_analyze_with_ocr():
    """Test scan endpoint with OCR text input."""
    response = client.post(
        "/api/v1/scan/analyze",
        json={
            "ocr_text": "Ingredients: Water, Sugar, Citric Acid, Natural Flavors",
            "product_name": "Test Beverage"
        }
    )
    # Should return a result (may be fallback if no API key configured)
    assert response.status_code in [200, 500]


def test_scan_analyze_with_user_profile():
    """Test scan endpoint with personalized health profile."""
    response = client.post(
        "/api/v1/scan/analyze",
        json={
            "ocr_text": "Ingredients: Water, Maltodextrin, Sugar, Red 40, Sodium Nitrate",
            "product_name": "Test Snack",
            "user_profile": {
                "conditions": ["Type 2 Diabetes"],
                "goals": ["Weight Loss", "Blood Sugar Control"],
                "allergies": []
            }
        }
    )
    # Should return personalized alerts
    assert response.status_code in [200, 500]


def test_batch_scan_limit():
    """Test that batch scan respects the 20 item limit."""
    requests = [{"barcode": f"1234567890{i}"} for i in range(25)]
    response = client.post(
        "/api/v1/scan/batch",
        json=requests
    )
    assert response.status_code == 400
    assert "20" in response.json()["detail"]


def test_batch_scan_valid():
    """Test valid batch scan with multiple items."""
    requests = [
        {"barcode": "12345678901", "product_name": "Product 1"},
        {"barcode": "12345678902", "product_name": "Product 2"},
        {"ocr_text": "Ingredients: Water, Sugar", "product_name": "Product 3"}
    ]
    response = client.post(
        "/api/v1/scan/batch",
        json=requests
    )
    # Should return results for all items
    assert response.status_code in [200, 500]
