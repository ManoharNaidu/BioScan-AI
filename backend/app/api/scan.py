"""API endpoints for product scanning."""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from loguru import logger
import time

from app.models.scan import ScanRequest, ScanResult
from app.services.scan_service import scan_service

router = APIRouter(prefix="/api/v1/scan", tags=["Scanning"])


@router.post("/analyze", response_model=ScanResult)
async def analyze_product(request: ScanRequest):
    """
    Analyze a food product and return personalized health impact assessment.

    Accepts either:
    - barcode: For products in the Open Food Facts database
    - ocr_text: Raw text extracted from ingredient label via OCR

    Returns comprehensive analysis including:
    - Nutritional breakdown (macro/micro/chemical)
    - Personalized alerts based on user health profile
    - Body zone impact visualization data
    - Alternative product recommendations
    """
    logger.info(f"Received scan request: barcode={request.barcode}, ocr_text={bool(request.ocr_text)}")

    if not request.barcode and not request.ocr_text:
        raise HTTPException(
            status_code=400,
            detail="Either 'barcode' or 'ocr_text' must be provided"
        )

    try:
        result = await scan_service.scan_product(request)
        return result

    except Exception as e:
        logger.exception("Failed to analyze product")
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )


@router.post("/batch", response_model=list[ScanResult])
async def batch_analyze(requests: list[ScanRequest]):
    """
    Analyze multiple products in a single request.

    Useful for:
    - Processing shopping cart items
    - Historical data import
    - Comparison shopping
    """
    if len(requests) > 20:
        raise HTTPException(
            status_code=400,
            detail="Maximum 20 products per batch request"
        )

    results = []
    for request in requests:
        try:
            result = await scan_service.scan_product(request)
            results.append(result)
        except Exception as e:
            logger.warning(f"Batch item failed: {e}")
            # Include failed item as error result rather than failing entire batch
            results.append(ScanResult(
                product_name="Unknown",
                impact_score=0,
                confidence_score=0.0,
                processing_time_ms=0,
                alerts=[{
                    "level": "info",
                    "title": "Analysis Failed",
                    "message": str(e),
                    "ingredient": "",
                    "affected_zones": []
                }]
            ))

    return results
