from fastapi import APIRouter, HTTPException
from typing import List
from app.models.zibtrans import Zibtrans
from app.repositories.data_access import data_access
from app.logging_config import main_logger

router = APIRouter(prefix="/api/Zibtrans", tags=["Zibtrans"])

@router.get("/", response_model=List[Zibtrans])
async def get_zibtrans():
    """Get all Zibtrans data from SAP view"""
    try:
        main_logger.info("API call: get_zibtrans started")
        data = data_access.get_zibtrans_from_view()
        
        if not data:
            main_logger.warning("No Zibtrans data found")
        else:
            main_logger.info(f"Successfully retrieved {len(data)} Zibtrans records")
        
        result = [Zibtrans(**item) for item in data]
        main_logger.info("API call: get_zibtrans completed successfully")
        return result
        
    except Exception as e:
        main_logger.error(f"API call: get_zibtrans failed - {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
