from fastapi import APIRouter, HTTPException, Query
from typing import List
from datetime import datetime, timedelta
from app.models.ibom import Ibom
from app.repositories.data_access import data_access
from app.logging_config import main_logger

router = APIRouter(prefix="/api/Ibom", tags=["IBOM"])

@router.get("/getIbom", response_model=List[Ibom])
async def get_ibom(date: str = Query(None, description="Date in YYYYMMDD format (default: yesterday)")):
    """Get IBOM data from SAP view with date parameter (defaults to yesterday)"""
    try:
        # If no date provided, use yesterday
        if not date:
            yesterday = datetime.now() - timedelta(days=1)
            date = yesterday.strftime("%Y%m%d")
            main_logger.info(f"No date provided, using yesterday: {date}")
        
        main_logger.info(f"API call: get_ibom started with date: {date}")
        data = data_access.get_ibom_data(date)
        
        if not data:
            main_logger.warning(f"No IBOM data found for date: {date}")
        else:
            main_logger.info(f"Successfully retrieved {len(data)} IBOM records")
        
        result = [Ibom(**item) for item in data]
        main_logger.info("API call: get_ibom completed successfully")
        return result
        
    except Exception as e:
        main_logger.error(f"API call: get_ibom failed - {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
