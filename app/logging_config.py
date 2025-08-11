import logging
import logging.handlers
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

def setup_logging(
    log_level: str = "INFO",
    log_dir: str = "logs",
    max_file_size: int = 10 * 1024 * 1024,  # 10MB
    backup_count: int = 5,
    enable_console: bool = True
) -> logging.Logger:
    """
    Setup comprehensive logging for the SAP API application
    """
    
    # Create logs directory if it doesn't exist
    Path(log_dir).mkdir(exist_ok=True)
    
    # Create logger
    logger = logging.getLogger("sapapi")
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        fmt='%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    simple_formatter = logging.Formatter(
        fmt='%(asctime)s | %(levelname)-8s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # File handler for all logs (rotating)
    all_logs_file = os.path.join(log_dir, "sapapi_all.log")
    file_handler = logging.handlers.RotatingFileHandler(
        all_logs_file,
        maxBytes=max_file_size,
        backupCount=backup_count,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    logger.addHandler(file_handler)
    
    # Separate file handler for errors only
    error_logs_file = os.path.join(log_dir, "sapapi_errors.log")
    error_handler = logging.handlers.RotatingFileHandler(
        error_logs_file,
        maxBytes=max_file_size,
        backupCount=backup_count,
        encoding='utf-8'
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(detailed_formatter)
    logger.addHandler(error_handler)
    
    # Daily rotating file handler for operational logs
    daily_logs_file = os.path.join(log_dir, "sapapi_daily.log")
    daily_handler = logging.handlers.TimedRotatingFileHandler(
        daily_logs_file,
        when='midnight',
        interval=1,
        backupCount=30,  # Keep 30 days
        encoding='utf-8'
    )
    daily_handler.setLevel(logging.INFO)
    daily_handler.setFormatter(detailed_formatter)
    logger.addHandler(daily_handler)
    
    # Console handler (optional)
    if enable_console:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(simple_formatter)
        logger.addHandler(console_handler)
    
    return logger

# Create performance logger for API timing
def setup_performance_logger(log_dir: str = "logs") -> logging.Logger:
    """Setup separate logger for performance metrics"""
    Path(log_dir).mkdir(exist_ok=True)
    
    perf_logger = logging.getLogger("sapapi.performance")
    perf_logger.setLevel(logging.INFO)
    
    # Performance log file (CSV format for easy analysis)
    perf_file = os.path.join(log_dir, "performance.log")
    perf_handler = logging.handlers.RotatingFileHandler(
        perf_file,
        maxBytes=50 * 1024 * 1024,  # 50MB
        backupCount=3,
        encoding='utf-8'
    )
    
    # CSV format for performance logs
    perf_formatter = logging.Formatter(
        '%(asctime)s,%(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    perf_handler.setFormatter(perf_formatter)
    perf_logger.addHandler(perf_handler)
    
    return perf_logger

# Create audit logger for tracking user actions
def setup_audit_logger(log_dir: str = "logs") -> logging.Logger:
    """Setup separate logger for audit trail"""
    Path(log_dir).mkdir(exist_ok=True)
    
    audit_logger = logging.getLogger("sapapi.audit")
    audit_logger.setLevel(logging.INFO)
    
    # Audit log file (never rotate - for compliance)
    audit_file = os.path.join(log_dir, f"audit_{datetime.now().strftime('%Y')}.log")
    audit_handler = logging.FileHandler(audit_file, encoding='utf-8')
    
    audit_formatter = logging.Formatter(
        '%(asctime)s | AUDIT | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    audit_handler.setFormatter(audit_formatter)
    audit_logger.addHandler(audit_handler)
    
    return audit_logger

# Initialize loggers (to be imported by other modules)
main_logger = setup_logging()
performance_logger = setup_performance_logger()
audit_logger = setup_audit_logger()
