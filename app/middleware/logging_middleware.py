import time
import uuid
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Callable
import logging
from app.logging_config import main_logger, performance_logger, audit_logger

class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware to log all SAP API requests and responses"""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Generate unique request ID
        request_id = str(uuid.uuid4())[:8]
        
        # Log request start
        start_time = time.time()
        client_ip = request.client.host if request.client else "unknown"
        user_agent = request.headers.get("user-agent", "unknown")
        
        main_logger.info(
            f"REQUEST_START | ID: {request_id} | "
            f"Method: {request.method} | URL: {request.url} | "
            f"Client: {client_ip} | User-Agent: {user_agent[:100]}"
        )
        
        try:
            # Process request
            response = await call_next(request)
            
            # Calculate processing time
            process_time = time.time() - start_time
            
            # Log request completion
            main_logger.info(
                f"REQUEST_END | ID: {request_id} | "
                f"Status: {response.status_code} | "
                f"Time: {process_time:.3f}s"
            )
            
            # Log performance metrics
            performance_logger.info(
                f"{request.method},{request.url.path},{response.status_code},"
                f"{process_time:.3f},{client_ip}"
            )
            
            # Log to audit if needed (for sensitive SAP endpoints)
            if self._is_sensitive_endpoint(request.url.path):
                audit_logger.info(
                    f"ID: {request_id} | User: {client_ip} | "
                    f"Action: {request.method} {request.url.path} | "
                    f"Status: {response.status_code}"
                )
            
            # Add request ID to response headers
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Process-Time"] = str(process_time)
            
            return response
            
        except Exception as e:
            process_time = time.time() - start_time
            
            # Log error
            main_logger.error(
                f"REQUEST_ERROR | ID: {request_id} | "
                f"Error: {str(e)} | Time: {process_time:.3f}s",
                exc_info=True
            )
            
            # Re-raise exception
            raise
    
    def _is_sensitive_endpoint(self, path: str) -> bool:
        """Check if SAP endpoint should be audited"""
        sensitive_paths = [
            "/api/ProcessOrderShutdown",
            "/api/CheckUtQty",
            "/api/Wip",
            "/api/Zibtrans",
            "/api/Ibom"
        ]
        return any(path.startswith(sp) for sp in sensitive_paths)

class DatabaseLoggingMiddleware:
    """Context manager for SAP database operation logging"""
    
    def __init__(self, operation: str, query: str = None):
        self.operation = operation
        self.query = query[:200] + "..." if query and len(query) > 200 else query
        self.start_time = None
        
    def __enter__(self):
        self.start_time = time.time()
        main_logger.debug(f"DB_START | Operation: {self.operation} | Query: {self.query}")
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = time.time() - self.start_time
        
        if exc_type:
            main_logger.error(
                f"DB_ERROR | Operation: {self.operation} | "
                f"Duration: {duration:.3f}s | Error: {str(exc_val)}"
            )
        else:
            main_logger.debug(
                f"DB_SUCCESS | Operation: {self.operation} | Duration: {duration:.3f}s"
            )
            
            # Log slow queries
            if duration > 1.0:  # Queries taking more than 1 second
                main_logger.warning(
                    f"SLOW_QUERY | Operation: {self.operation} | "
                    f"Duration: {duration:.3f}s | Query: {self.query}"
                )
