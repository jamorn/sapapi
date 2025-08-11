from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from app.models.process_order_shutdown import ProcessOrderShutdown
from app.repositories.data_access import data_access
from app.logging_config import main_logger

router = APIRouter(prefix="/api/ProcessOrderShutdown", tags=["Process Order Shutdown"])

@router.get("/getShutdown", response_model=List[ProcessOrderShutdown])
async def get_shutdown(
    fromDate: Optional[str] = Query(None, description="Start date in YYYYMMDD format"),
    toDate: Optional[str] = Query(None, description="End date in YYYYMMDD format")
):
    """Get Process Order Shutdown data with optional date range"""
    try:
        main_logger.info(f"API call: get_shutdown started with date range: {fromDate} to {toDate}")
        data = data_access.get_process_order_shutdown(fromDate, toDate)
        
        if not data:
            main_logger.warning(f"No Process Order Shutdown data found for date range: {fromDate} to {toDate}")
        else:
            main_logger.info(f"Successfully retrieved {len(data)} Process Order records")
        
        result = [ProcessOrderShutdown(**item) for item in data]
        main_logger.info("API call: get_shutdown completed successfully")
        return result
        
    except Exception as e:
        main_logger.error(f"API call: get_shutdown failed - {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
