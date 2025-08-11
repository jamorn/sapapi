from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import JSONResponse
from typing import List
from datetime import datetime, timedelta
from app.services.fuel_service import get_fuelbagging_data, get_fuel_sasb
from app.logging_config import main_logger

router = APIRouter(prefix="/api/fuel", tags=["Fuel"])

@router.get("/bagging", response_model=List[dict])
async def get_fuelbaggingPL(start_date: str = Query(None), end_date: str = Query(None)):
    """Fetch fuel usage data for bagging_pl."""
    try:
        # Set default dates if not provided
        if not start_date:
            start_date = (datetime.now() - timedelta(days=datetime.now().day)).replace(day=1).strftime('%Y%m%d')
        if not end_date:
            end_date = (datetime.now() - timedelta(days=1)).strftime('%Y%m%d')

        main_logger.info(f"API call: get_fuelbaggingPL with start_date={start_date} and end_date={end_date}")
        data = get_fuelbagging_data(start_date, end_date)

        if not data:
            main_logger.warning("No fuelbagging data found")
        else:
            main_logger.info(f"Successfully retrieved {len(data)} fuelbagging records")

        return data
    except Exception as e:
        main_logger.error(f"API call: get_fuelbaggingPL failed - {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch fuelbagging data")

@router.get("/sasb")
async def read_fuel_sasb(start_date: str = Query(None), end_date: str = Query(None)):
    """Fetch fuel SASB data."""
    try:
        # Set default dates if not provided
        if not start_date:
            first_day_last_month = (datetime.now().replace(day=1) - timedelta(days=1)).replace(day=1)
            start_date = first_day_last_month.strftime('%Y%m%d')
        if not end_date:
            end_date = (datetime.now() - timedelta(days=1)).strftime('%Y%m%d')

        main_logger.info(f"API call: read_fuel_sasb with start_date={start_date} and end_date={end_date}")
        data = get_fuel_sasb(start_date, end_date)

        # Format THB to 2 decimal places
        for record in data:
            record["THB"] = round(record["THB"], 2)

        if not data:
            main_logger.warning("No fuel SASB data found")
        else:
            main_logger.info(f"Successfully retrieved {len(data)} fuel SASB records")

        return JSONResponse(content=data)
    except Exception as e:
        main_logger.error(f"API call: read_fuel_sasb failed - {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch fuel SASB data")
