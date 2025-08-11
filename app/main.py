from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import settings
from app.routers import check_ut_qty, wip, zibtrans, ibom, process_order_shutdown, fuel
from app.middleware.logging_middleware import LoggingMiddleware
from app.logging_config import main_logger, setup_logging
import logging
from datetime import datetime, timedelta
from app.database import get_db_connection

# Setup logging based on configuration
setup_logging(
    log_level=settings.log_level,
    log_dir=settings.log_dir,
    max_file_size=settings.log_max_file_size,
    backup_count=settings.log_backup_count,
    enable_console=settings.log_enable_console
)

app = FastAPI(
    title=settings.app_name,
    description="SAP API converted from C# .NET to Python FastAPI",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add logging middleware
app.add_middleware(LoggingMiddleware)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure according to your needs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global exception handler with logging
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    main_logger.error(
        f"UNHANDLED_EXCEPTION | URL: {request.url} | "
        f"Method: {request.method} | Error: {str(exc)}",
        exc_info=True
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "error_id": "See logs for details"}
    )

# Include SAP API routers
app.include_router(check_ut_qty.router)
app.include_router(wip.router)
app.include_router(zibtrans.router)
app.include_router(ibom.router)
app.include_router(process_order_shutdown.router)
app.include_router(fuel.router)

@app.on_event("startup")
async def startup_event():
    main_logger.info("=== SAP API Application Starting ===")
    main_logger.info(f"Debug mode: {settings.debug}")
    main_logger.info(f"Log level: {settings.log_level}")
    main_logger.info("SAP API startup completed")

@app.on_event("shutdown")
async def shutdown_event():
    main_logger.info("=== SAP API Application Shutting Down ===")

@app.get("/")
async def root():
    main_logger.info("Root endpoint accessed")
    return {"message": "SAP API is running", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": "2025-08-08T00:00:00Z"}

@app.get("/logs/status")
async def logs_status():
    """Endpoint to check SAP API logging status"""
    import os
    log_dir = settings.log_dir
    log_files = []
    
    if os.path.exists(log_dir):
        for file in os.listdir(log_dir):
            if file.endswith('.log'):
                file_path = os.path.join(log_dir, file)
                file_size = os.path.getsize(file_path)
                log_files.append({
                    "name": file,
                    "size_mb": round(file_size / (1024 * 1024), 2),
                    "path": file_path
                })
    
    return {
        "log_directory": log_dir,
        "log_files": log_files,
        "total_files": len(log_files)
    }
