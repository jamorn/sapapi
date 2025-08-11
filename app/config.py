from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    database_url: str = "Driver={ODBC Driver 17 for SQL Server};Server=10.31.1.78;Database=Dwportal;UID=dwreaddata;PWD=Readdwdata@299;TrustServerCertificate=yes;"
    app_name: str = "SAP API"
    debug: bool = False
    
    # Logging configuration
    log_level: str = "INFO"
    log_dir: str = "logs"
    log_max_file_size: int = 10 * 1024 * 1024  # 10MB
    log_backup_count: int = 5
    log_enable_console: bool = True
    
    # Performance monitoring
    enable_performance_logging: bool = True
    enable_audit_logging: bool = True
    
    model_config = {"env_file": ".env", "extra": "ignore"}

settings = Settings()
