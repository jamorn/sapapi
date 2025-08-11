from fastapi import APIRouter, HTTPException
from typing import List
from app.models.check_ut_qty import CheckUtQty
from app.repositories.data_access import data_access
from app.logging_config import main_logger

router = APIRouter(prefix="/api/CheckUtQty", tags=["CheckUtQty"])

@router.get("/", response_model=List[CheckUtQty])
async def get_check_ut_qty():
    """Get all CheckUtQty data from SAP view"""
    try:
        main_logger.info("API call: get_check_ut_qty started")
        data = data_access.get_check_ut_qty_from_view()
        
        # Log business logic
        if not data:
            main_logger.warning("No CheckUtQty data found")
        else:
            main_logger.info(f"Successfully retrieved {len(data)} CheckUtQty records")
            
            # Log specific business conditions if needed - safely handle string/numeric comparison
            try:
                high_quantity_records = []
                for d in data:
                    qty = d.get('ZIBUTE002_QTY', 0)
                    # Convert to numeric for comparison
                    if qty and str(qty).replace('.','').isdigit():
                        if float(qty) > 1000:
                            high_quantity_records.append(d)
                
                if high_quantity_records:
                    main_logger.info(f"Found {len(high_quantity_records)} high quantity records")
            except Exception as qty_log_error:
                main_logger.warning(f"Error in quantity logging: {qty_log_error}")
        
        result = [CheckUtQty(**item) for item in data]
        main_logger.info("API call: get_check_ut_qty completed successfully")
        return result
        
    except Exception as e:
        main_logger.error(f"API call: get_check_ut_qty failed - {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
