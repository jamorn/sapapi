from app.repositories.data_access import data_access
from app.logging_config import main_logger

def get_fuelbagging_data(start_date: str, end_date: str):
    """Fetch fuel usage data for bagging_pl."""
    try:
        main_logger.info("Fetching fuelbagging data from repository")
        return data_access.get_fuel_bagging_data(start_date, end_date)
    except Exception as e:
        main_logger.error(f"Failed to fetch fuelbagging data: {str(e)}", exc_info=True)
        raise

def get_fuel_sasb(start_date: str, end_date: str):
    """Fetch fuel SASB data."""
    try:
        main_logger.info("Fetching fuel SASB data from repository")
        return data_access.get_fuel_sasb(start_date, end_date)
    except Exception as e:
        main_logger.error(f"Failed to fetch fuel SASB data: {str(e)}", exc_info=True)
        raise
