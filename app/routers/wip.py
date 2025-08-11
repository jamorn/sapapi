from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from app.models.wip import Wip
from app.repositories.data_access import data_access
from app.logging_config import main_logger

router = APIRouter(prefix="/api/Wip", tags=["WIP"])

@router.get("/getWip", response_model=List[Wip])
async def get_wip(date: Optional[str] = Query(None, description="Date in YYYYMMDD format")):
    """Get WIP data from SAP view with optional date parameter"""
    try:
        main_logger.info(f"API call: get_wip started with date: {date}")
        data = data_access.get_wip_from_view(date)
        
        if not data:
            main_logger.warning(f"No WIP data found for date: {date}")
        else:
            main_logger.info(f"Successfully retrieved {len(data)} WIP records")
        
        result = [Wip(**item) for item in data]
        main_logger.info("API call: get_wip completed successfully")
        return result
        
    except Exception as e:
        main_logger.error(f"API call: get_wip failed - {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
