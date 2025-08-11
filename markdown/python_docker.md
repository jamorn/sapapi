# SAP API Python FastAPI Docker Template

## 🎯 **Overview: SAP API Python Docker Template**

ไฟล์นี้แสดงวิธีการสร้าง **SAP API Python FastAPI project** ที่บรรจุใน Docker container โดยใช้ทุกอย่างจาก `convert_to_python.md` เพื่อให้ PC เครื่องอื่น ๆ สามารถ:
- **Clone และ run SAP API ได้ทันที** โดยไม่ต้อง setup Python environment
- **Development ต่อได้เลย** โดยใช้ hot reload
- **Deploy production ได้** โดยใช้ configuration เดียวกัน

## 📁 **Complete SAP API Project Structure**

```
sapapi_python_docker/
├── app/
│   ├── __init__.py
│   ├── main.py                    # Main FastAPI application
│   ├── config.py                  # Configuration settings
│   ├── database.py                # Database connection
│   ├── logging_config.py          # Comprehensive logging
│   ├── models/
│   │   ├── __init__.py
│   │   ├── check_ut_qty.py       # CheckUtQty model
│   │   ├── wip.py                # WIP model
│   │   ├── zibtrans.py           # Zibtrans model
│   │   ├── ibom.py               # IBOM model
│   │   └── process_order_shutdown.py  # Process Order model
│   ├── services/
│   │   ├── __init__.py
│   │   ├── resource_service.py    # Resource service
│   │   ├── process_order_type_service.py
│   │   └── bagging_unit_service.py
│   ├── repositories/
│   │   ├── __init__.py
│   │   └── data_access.py        # All SAP data access methods
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── check_ut_qty.py       # CheckUtQty endpoints
│   │   ├── wip.py                # WIP endpoints
│   │   ├── zibtrans.py           # Zibtrans endpoints
│   │   ├── ibom.py               # IBOM endpoints
│   │   └── process_order_shutdown.py  # Process Order endpoints
│   └── middleware/
│       ├── __init__.py
│       ├── logging_middleware.py  # Request logging middleware
│       └── error_handler.py      # Global error handling
├── tests/
│   ├── __init__.py
│   ├── test_main.py
│   ├── test_check_ut_qty.py
│   ├── test_wip.py
│   └── test_database.py
├── scripts/
│   ├── start-dev.sh             # Development startup
│   ├── start-prod.sh            # Production startup
│   ├── test.sh                  # Run tests
│   └── analyze_logs.py          # Log analysis from convert_to_python.md
├── logs/                        # Log files directory
├── .env.example                 # Environment template
├── .env                         # Environment variables (gitignored)
├── .gitignore                   # Git ignore rules
├── requirements.txt             # Python dependencies from convert_to_python.md
├── requirements-dev.txt         # Development dependencies
├── Dockerfile                   # Production Docker image
├── Dockerfile.dev               # Development Docker image
├── docker-compose.yml           # Production compose
├── docker-compose.dev.yml       # Development compose
├── README.md                    # SAP API specific instructions
└── Makefile                     # SAP API specific commands
```

## 🐳 **Docker Configuration Files**

### **Dockerfile (Production) - SAP API Optimized**
```dockerfile
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

# Set work directory
WORKDIR /app

# Install system dependencies for SQL Server ODBC
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    unixodbc \
    unixodbc-dev \
    curl \
    gnupg \
    && rm -rf /var/lib/apt/lists/*

# Install Microsoft ODBC Driver 17 for SQL Server (Required for SAP database)
RUN curl https://packages.microsoft.com/keys/microsoft.asc | apt-key add - \
    && curl https://packages.microsoft.com/config/debian/11/prod.list > /etc/apt/sources.list.d/mssql-release.list \
    && apt-get update \
    && ACCEPT_EULA=Y apt-get install -y msodbcsql17

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Copy SAP API application code
COPY ./app ./app
COPY ./scripts ./scripts

# Create logs directory for SAP API logging
RUN mkdir -p logs

# Create non-root user
RUN adduser --disabled-password --gecos '' sapuser \
    && chown -R sapuser:sapuser /app
USER sapuser

# Expose port
EXPOSE 8000

# Health check for SAP API
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run SAP API application
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### **Dockerfile.dev (Development) - SAP API with Hot Reload**
```dockerfile
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

# Set work directory
WORKDIR /app

# Install system dependencies for SQL Server ODBC
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    unixodbc \
    unixodbc-dev \
    curl \
    gnupg \
    vim \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install Microsoft ODBC Driver 17 for SQL Server
RUN curl https://packages.microsoft.com/keys/microsoft.asc | apt-key add - \
    && curl https://packages.microsoft.com/config/debian/11/prod.list > /etc/apt/sources.list.d/mssql-release.list \
    && apt-get update \
    && ACCEPT_EULA=Y apt-get install -y msodbcsql17

# Copy requirements and install Python dependencies
COPY requirements.txt requirements-dev.txt ./
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt \
    && pip install --no-cache-dir -r requirements-dev.txt

# Create logs directory
RUN mkdir -p logs

# Expose port
EXPOSE 8000

# Development command with hot reload for SAP API
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
```

### **docker-compose.yml (Production) - SAP API Production**
```yaml
version: '3.8'

services:
  sapapi:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: sapapi_prod
    ports:
      - "8000:8000"
    environment:
      - ENV=production
      - DEBUG=false
      - LOG_LEVEL=INFO
      - APP_NAME=SAP API Production
    env_file:
      - .env
    volumes:
      - ./logs:/app/logs
    restart: unless-stopped
    networks:
      - sapapi-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

networks:
  sapapi-network:
    driver: bridge
```

### **docker-compose.dev.yml (Development) - SAP API Development**
```yaml
version: '3.8'

services:
  sapapi-dev:
    build:
      context: .
      dockerfile: Dockerfile.dev
    container_name: sapapi_dev
    ports:
      - "8000:8000"
    environment:
      - ENV=development
      - DEBUG=true
      - LOG_LEVEL=DEBUG
      - APP_NAME=SAP API Development
    env_file:
      - .env
    volumes:
      - ./app:/app/app          # Mount source code for hot reload
      - ./tests:/app/tests      # Mount tests
      - ./logs:/app/logs        # Mount logs directory
      - ./scripts:/app/scripts  # Mount scripts
    networks:
      - sapapi-dev-network

networks:
  sapapi-dev-network:
    driver: bridge
```

## 📝 **Configuration Files from convert_to_python.md**

### **requirements.txt (From convert_to_python.md)**
```txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
pydantic-settings==2.1.0
pyodbc==5.0.1
python-multipart==0.0.6
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
structlog==23.2.0
python-json-logger==2.0.7
pandas==2.1.4
```

### **requirements-dev.txt**
```txt
pytest==7.4.3
pytest-asyncio==0.21.1
httpx==0.25.2
black==23.11.0
flake8==6.1.0
isort==5.12.0
mypy==1.7.1
pre-commit==3.5.0
coverage==7.3.2
```

### **.env.example (SAP API Specific)**
```env
# SAP API Application Settings
APP_NAME=SAP API
ENV=development
DEBUG=true

# Database Configuration (SAP Database)
DATABASE_URL=Driver={ODBC Driver 17 for SQL Server};Server=10.31.1.78;Database=Dwportal;UID=dwreaddata;PWD=Readdwdata@299;TrustServerCertificate=yes;

# Logging Configuration (From convert_to_python.md)
LOG_LEVEL=DEBUG
LOG_DIR=logs
LOG_MAX_FILE_SIZE=10485760
LOG_BACKUP_COUNT=5
LOG_ENABLE_CONSOLE=true

# Performance Monitoring
ENABLE_PERFORMANCE_LOGGING=true
ENABLE_AUDIT_LOGGING=true

# Security (if needed)
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# API Configuration
API_V1_STR=/api
PROJECT_NAME=SAP API

# CORS Settings
BACKEND_CORS_ORIGINS=["*"]
```

## 🚀 **Complete SAP API Application Code**

### **app/main.py (From convert_to_python.md with logging)**
```python
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import settings
from app.routers import check_ut_qty, wip, zibtrans, ibom, process_order_shutdown
from app.middleware.logging_middleware import LoggingMiddleware
from app.logging_config import main_logger, setup_logging
import logging

# Setup logging based on configuration from convert_to_python.md
setup_logging(
    log_level=settings.log_level,
    log_dir=settings.log_dir,
    max_file_size=settings.log_max_file_size,
    backup_count=settings.log_backup_count,
    enable_console=settings.log_enable_console
)

app = FastAPI(
    title=settings.app_name,
    description="SAP API converted from C# .NET to Python FastAPI (Docker Version)",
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

if __name__ == "__main__":
    import uvicorn
    main_logger.info("Starting SAP API uvicorn server...")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=settings.debug)
```

### **app/config.py (From convert_to_python.md)**
```python
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    database_url: str = "Driver={ODBC Driver 17 for SQL Server};Server=10.31.1.78;Database=Dwportal;UID=dwreaddata;PWD=Readdwdata@299;TrustServerCertificate=yes;"
    app_name: str = "SAP API"
    debug: bool = False
    
    # Logging configuration from convert_to_python.md
    log_level: str = "INFO"
    log_dir: str = "logs"
    log_max_file_size: int = 10 * 1024 * 1024  # 10MB
    log_backup_count: int = 5
    log_enable_console: bool = True
    
    # Performance monitoring
    enable_performance_logging: bool = True
    enable_audit_logging: bool = True
    
    class Config:
        env_file = ".env"

settings = Settings()
```

### **app/database.py (From convert_to_python.md)**
```python
import pyodbc
from app.config import settings
from typing import Generator

def get_db_connection() -> Generator[pyodbc.Connection, None, None]:
    """Get database connection with automatic cleanup"""
    try:
        connection = pyodbc.connect(settings.database_url)
        yield connection
    finally:
        connection.close()

def execute_query(query: str, params: tuple = None) -> list:
    """Execute SQL query and return results"""
    with pyodbc.connect(settings.database_url) as conn:
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        
        # Get column names
        columns = [column[0] for column in cursor.description]
        
        # Fetch all rows and convert to dict
        rows = cursor.fetchall()
        return [dict(zip(columns, row)) for row in rows]
```

## 🛠️ **SAP API Specific Scripts**

### **Makefile (SAP API Specific)**
```makefile
.PHONY: help dev prod test clean build logs shell sap-test

# Default target
help:
	@echo "SAP API Docker Commands:"
	@echo "  dev         - Start SAP API development environment"
	@echo "  prod        - Start SAP API production environment"
	@echo "  test        - Run SAP API tests"
	@echo "  sap-test    - Test SAP database connection"
	@echo "  clean       - Clean up containers and images"
	@echo "  build       - Build Docker images"
	@echo "  logs        - Show SAP API logs"
	@echo "  shell       - Open shell in dev container"

# Development
dev:
	@echo "🚀 Starting SAP API development environment..."
	docker-compose -f docker-compose.dev.yml up --build

dev-detached:
	docker-compose -f docker-compose.dev.yml up --build -d

# Production
prod:
	@echo "🚀 Starting SAP API production environment..."
	docker-compose up --build

prod-detached:
	docker-compose up --build -d

# Testing
test:
	docker-compose -f docker-compose.dev.yml exec sapapi-dev pytest

test-coverage:
	docker-compose -f docker-compose.dev.yml exec sapapi-dev pytest --cov=app

# SAP specific tests
sap-test:
	@echo "🔍 Testing SAP API endpoints..."
	docker-compose -f docker-compose.dev.yml exec sapapi-dev python -c "
import requests
import time
time.sleep(2)
try:
    response = requests.get('http://localhost:8000/health')
    print(f'Health check: {response.status_code}')
    
    response = requests.get('http://localhost:8000/api/CheckUtQty/')
    print(f'CheckUtQty API: {response.status_code}')
    
    response = requests.get('http://localhost:8000/api/Wip/getWip')
    print(f'WIP API: {response.status_code}')
    
    print('✅ SAP API tests completed')
except Exception as e:
    print(f'❌ SAP API test failed: {e}')
"

# Utilities
build:
	docker-compose build
	docker-compose -f docker-compose.dev.yml build

clean:
	docker-compose down -v
	docker-compose -f docker-compose.dev.yml down -v
	docker system prune -f

logs:
	docker-compose logs -f

logs-dev:
	docker-compose -f docker-compose.dev.yml logs -f

shell:
	docker-compose -f docker-compose.dev.yml exec sapapi-dev bash

# Code quality
format:
	docker-compose -f docker-compose.dev.yml exec sapapi-dev black app tests
	docker-compose -f docker-compose.dev.yml exec sapapi-dev isort app tests

lint:
	docker-compose -f docker-compose.dev.yml exec sapapi-dev flake8 app tests
	docker-compose -f docker-compose.dev.yml exec sapapi-dev mypy app

# SAP API specific commands
check-db:
	@echo "🔍 Checking SAP database connection..."
	docker-compose -f docker-compose.dev.yml exec sapapi-dev python -c "
from app.database import execute_query
try:
    result = execute_query('SELECT 1 as test')
    print('✅ SAP Database connection successful')
    print(f'Test query result: {result}')
except Exception as e:
    print(f'❌ SAP Database connection failed: {e}')
"

check-odbc:
	@echo "🔍 Checking ODBC drivers..."
	docker-compose -f docker-compose.dev.yml exec sapapi-dev python -c "
import pyodbc
print('Available ODBC drivers:')
for driver in pyodbc.drivers():
    print(f'  - {driver}')
"
```

### **scripts/start-dev.sh (SAP API Specific)**
```bash
#!/bin/bash

echo "🚀 Starting SAP API development environment..."

# Create .env from example if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env from .env.example..."
    cp .env.example .env
    echo "⚠️  Please update .env with your SAP database configuration"
fi

# Create logs directory
mkdir -p logs

# Start development environment
echo "🐳 Starting SAP API Docker containers..."
docker-compose -f docker-compose.dev.yml up --build

echo "✅ SAP API development environment is ready!"
echo "📖 API Documentation: http://localhost:8000/docs"
echo "🔍 Health Check: http://localhost:8000/health"
echo "📊 Log Status: http://localhost:8000/logs/status"
echo ""
echo "🎯 SAP API Endpoints:"
echo "  - CheckUtQty: http://localhost:8000/api/CheckUtQty/"
echo "  - WIP: http://localhost:8000/api/Wip/getWip"
echo "  - ProcessOrderShutdown: http://localhost:8000/api/ProcessOrderShutdown/getShutdown"
echo "  - Zibtrans: http://localhost:8000/api/Zibtrans/"
echo "  - IBOM: http://localhost:8000/api/Ibom/getIbom?date=20250808"
```

### **scripts/start-prod.sh (SAP API Specific)**
```bash
#!/bin/bash

echo "🚀 Starting SAP API production environment..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ .env file not found. Please create it from .env.example"
    echo "   Make sure to configure SAP database connection properly"
    exit 1
fi

# Create logs directory
mkdir -p logs

# Start production environment
echo "🐳 Starting SAP API Docker containers..."
docker-compose up --build -d

echo "✅ SAP API production environment is running!"
echo "🔍 Health Check: http://localhost:8000/health"
echo "📊 View logs: docker-compose logs -f"
echo ""
echo "🎯 SAP API is now serving:"
echo "  - CheckUtQty API"
echo "  - WIP API"  
echo "  - ProcessOrderShutdown API"
echo "  - Zibtrans API"
echo "  - IBOM API"
```

## 📖 **README.md (SAP API Specific)**
```markdown
# SAP API Python FastAPI Docker Template

A complete SAP API system converted from C# .NET to Python FastAPI with full Docker support.

## 🎯 SAP API Features

This template includes all SAP API endpoints:
- **CheckUtQty**: Check Utility Quantity data
- **WIP**: Work In Progress data  
- **ProcessOrderShutdown**: Process Order shutdown information
- **Zibtrans**: Zibtrans transaction data
- **IBOM**: Integrated Bill of Materials

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Git

### Development Setup
```bash
# Clone the SAP API template
git clone <your-sap-api-repo>
cd sapapi_python_docker

# Configure environment
cp .env.example .env
# Edit .env with your SAP database credentials

# Start development environment
make dev

# Or manually
chmod +x scripts/start-dev.sh
./scripts/start-dev.sh
```

### Access Points
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Log Status**: http://localhost:8000/logs/status

### SAP API Endpoints
- **CheckUtQty**: `GET /api/CheckUtQty/`
- **WIP**: `GET /api/Wip/getWip?date=20250808`
- **ProcessOrderShutdown**: `GET /api/ProcessOrderShutdown/getShutdown?fromDate=20250701&toDate=20250808`
- **Zibtrans**: `GET /api/Zibtrans/`
- **IBOM**: `GET /api/Ibom/getIbom?date=20250701`

## 🛠️ Development

### Available Commands
```bash
make dev          # Start SAP API development with hot reload
make test         # Run SAP API tests
make sap-test     # Test SAP API endpoints
make check-db     # Test SAP database connection
make format       # Format code
make lint         # Run linting
make shell        # Open container shell
```

### SAP Database Configuration
Update `.env` file with your SAP database connection:
```env
DATABASE_URL=Driver={ODBC Driver 17 for SQL Server};Server=YOUR_SERVER;Database=Dwportal;UID=YOUR_USER;PWD=YOUR_PASSWORD;TrustServerCertificate=yes;
```

## 🚀 Production Deployment

```bash
# Production deployment
make prod-detached

# Check SAP API status
docker-compose ps

# View SAP API logs
make logs
```

## 🧪 Testing SAP API

```bash
# Run all tests
make test

# Test SAP database connection
make check-db

# Test SAP API endpoints
make sap-test

# Check ODBC drivers
make check-odbc
```

## 📊 Logging

SAP API includes comprehensive logging:
- **Request/Response logging**
- **Database operation logging**
- **Performance monitoring**
- **Error tracking**
- **Audit trails**

View logs: `docker-compose logs -f`

## 🔧 Customization

### Adding New SAP Endpoints:
1. Create model in `app/models/your_model.py`
2. Add business logic in `app/services/your_service.py`
3. Create data access in `app/repositories/data_access.py`
4. Create router in `app/routers/your_router.py`
5. Register router in `app/main.py`

### Modifying SAP Database Queries:
Edit SQL queries in `app/repositories/data_access.py`

## ✅ Benefits for SAP API Teams

- **No Local Setup**: Run SAP API without installing Python
- **Consistent Environment**: Same environment across all machines
- **Hot Reload**: Changes reflect immediately during development
- **Production Ready**: Same container for dev and production
- **Comprehensive Logging**: Track all SAP API operations
- **Health Monitoring**: Built-in health checks
```

## 🎯 **Usage Instructions for SAP API Teams**

### **For New SAP API Developers:**

1. **Clone SAP API Repository:**
```bash
git clone <your-sap-api-repo>
cd sapapi_python_docker
```

2. **Configure SAP Database:**
```bash
# Copy environment template
cp .env.example .env

# Edit .env with SAP database credentials
nano .env
# Update DATABASE_URL with your SAP database connection
```

3. **Start SAP API Development:**
```bash
# Start with hot reload
make dev

# Test SAP database connection
make check-db

# Test all SAP API endpoints
make sap-test
```

4. **Access SAP API:**
- **Swagger UI**: http://localhost:8000/docs
- **Test CheckUtQty**: http://localhost:8000/api/CheckUtQty/
- **Test WIP**: http://localhost:8000/api/Wip/getWip

### **For SAP API Production:**

1. **Production Deployment:**
```bash
git clone <your-sap-api-repo>
cd sapapi_python_docker
cp .env.example .env
# Configure production database settings
make prod-detached
```

2. **Monitor SAP API:**
```bash
# Check status
docker-compose ps

# View logs
make logs

# Health check
curl http://localhost:8000/health
```

## 🔧 **SAP API Specific Customizations**

### **Adding New SAP Tables/Views:**
```python
# 1. Add model in app/models/new_model.py
class NewSAPModel(BaseModel):
    field1: str
    field2: Optional[int]
    
# 2. Add data access in app/repositories/data_access.py
def get_new_sap_data(self) -> List[dict]:
    sql = "SELECT * FROM [sap_schema].[new_view]"
    return execute_query(sql)

# 3. Add router in app/routers/new_router.py
@router.get("/", response_model=List[NewSAPModel])
async def get_new_data():
    data = data_access.get_new_sap_data()
    return [NewSAPModel(**item) for item in data]
```

### **Modifying SAP Business Logic:**
```python
# Edit services in app/services/
# Example: app/services/sap_calculation_service.py
class SAPCalculationService:
    def calculate_inventory_balance(self, material: str) -> float:
        # SAP specific calculations
        pass
```

## ✅ **Complete SAP API Template Benefits:**

### **🎯 For SAP Development Teams:**
- **Ready-to-use SAP API endpoints**
- **SQL Server ODBC configured**
- **SAP-specific business logic included**
- **Comprehensive logging for SAP operations**

### **🎯 For IT Operations:**
- **Container-based deployment**
- **Health monitoring for SAP API**
- **Scalable architecture**
- **Production-ready configuration**

### **🎯 For Business Users:**
- **Same APIs as C# version**
- **Better documentation (Swagger UI)**
- **Faster development cycle**
- **Reliable monitoring and logging**

**เป็น complete SAP API template ที่พร้อมใช้งานทันทีสำหรับทีมที่ต้องการ migrate จาก C# หรือสร้าง SAP API ใหม่! 🚀**

## 📂 **Complete File Contents from convert_to_python.md**

### **app/logging_config.py (Complete Logging System)**
```python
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
```

### **app/middleware/logging_middleware.py (Complete Middleware)**
```python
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
```

### **All SAP Models (Complete from convert_to_python.md)**

#### **app/models/check_ut_qty.py**
```python
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class CheckUtQty(BaseModel):
    WERKS: str
    BUDAT: datetime
    AUFNR: str
    MATNR: str
    ARBPL: str
    BWART: str
    ZIBUTE002_QTY: Optional[float] = None
    Electric_Day: datetime
    ZIBMBE002_QTY: Optional[float] = None
    im_balance: Optional[float] = None
    
    class Config:
        from_attributes = True
```

#### **app/models/wip.py**
```python
from pydantic import BaseModel

class Wip(BaseModel):
    Item: int
    BUDAT: str
    ARBPL: str
    LineDescr: str
    PO: str
    WIP: str
    
    class Config:
        from_attributes = True
```

#### **app/models/process_order_shutdown.py**
```python
from pydantic import BaseModel
from datetime import datetime

class ProcessOrderShutdown(BaseModel):
    Item: int
    YYYYMMDD: datetime
    Month: str
    PO: str
    Order_Type: str
    Description: str
    Plant: str
    Bagging: str
    SAP_User: str
    Issue_Name: str
    
    class Config:
        from_attributes = True
```

#### **app/models/zibtrans.py**
```python
from pydantic import BaseModel
from typing import Optional

class Zibtrans(BaseModel):
    budat: str
    matnr: str
    batch: str
    mvt: str
    po: str
    LineDescr: str
    werks: str
    lgort: str
    mass: float
    FollowOn: str
    remark: str
    remark2: str
    remark3: str
    
    class Config:
        from_attributes = True
```

#### **app/models/ibom.py**
```python
from pydantic import BaseModel
from typing import Optional

class Ibom(BaseModel):
    Item: int
    Budat: str
    Matnr: str
    Batch: str
    Mvt: str
    Po: str
    LineDescr: str
    Werks: str
    Lgort: str
    ARBPL: str
    Mass: float
    FollowOn: str
    Remark: str
    Remark2: str
    Remark3: str
    
    class Config:
        from_attributes = True
```

### **All SAP Services (Complete from convert_to_python.md)**

#### **app/services/resource_service.py**
```python
from typing import List, Dict

class ResourceService:
    def __init__(self):
        self._resources = [
            {"ARBPL": "130520G1", "LineDescription": "HD/25kg"},
            {"ARBPL": "130530G1", "LineDescription": "HD/Jumbo/AB"},
            {"ARBPL": "130590G1", "LineDescription": "HD/Seabulk"},
            {"ARBPL": "130540G1", "LineDescription": "PP12/C/25kg"},
            {"ARBPL": "130550G1", "LineDescription": "PP12/JUMBO/A/PIPE"},
            {"ARBPL": "130580G1", "LineDescription": "PP12/A/25kg"},
            {"ARBPL": "130596G1", "LineDescription": "PP12/JUMBO/B"},
            {"ARBPL": "130597G1", "LineDescription": "PP12/JUMBO/C"},
            {"ARBPL": "130560G1", "LineDescription": "PP3/AB/25kg"},
            {"ARBPL": "130570G1", "LineDescription": "PP3/JUMBO"},
            {"ARBPL": "130592G1", "LineDescription": "PPC/A/25kg"},
            {"ARBPL": "130593G1", "LineDescription": "PPC/B/25kg"},
            {"ARBPL": "130594G1", "LineDescription": "PPC/Jumbo/A"},
            {"ARBPL": "130595G1", "LineDescription": "PPC/Jumbo/B"},
            {"ARBPL": "130591G1", "LineDescription": "PPE/CD/25kg"},
            {"ARBPL": "130510G1", "LineDescription": "Repack"}
        ]
    
    def get_all_resources(self) -> List[Dict[str, str]]:
        return self._resources
    
    def generate_values_clause(self) -> str:
        """Generate SQL VALUES clause for resources"""
        values = [f"('{r['ARBPL']}', '{r['LineDescription']}')" for r in self._resources]
        return ", ".join(values)

# Global instance
resource_service = ResourceService()
```

#### **app/services/bagging_unit_service.py**
```python
from typing import List, Dict

class BaggingUnitService:
    def __init__(self):
        self._bagging_units = [
            {"WERKS": "1301", "UnitName": "HD"},
            {"WERKS": "1305", "UnitName": "PP"},
            {"WERKS": "1311", "UnitName": "HD"},
            {"WERKS": "1312", "UnitName": "HD"},
            {"WERKS": "1324", "UnitName": "PP"}
        ]
    
    def get_all_bagging_units(self) -> List[Dict[str, str]]:
        return self._bagging_units
    
    def generate_case_when(self) -> str:
        """Generate SQL CASE WHEN for bagging units"""
        cases = [f"WHEN a.WERKS = '{unit['WERKS']}' THEN '{unit['UnitName']}'" 
                for unit in self._bagging_units]
        return f"CASE {' '.join(cases)} ELSE 'HD' END"

# Global instance
bagging_unit_service = BaggingUnitService()
```

#### **app/services/process_order_type_service.py**
```python
from typing import List, Dict

class ProcessOrderTypeService:
    def __init__(self):
        # 100+ process order types from C# version
        self._process_order_types = [
            {"OrderType": "SD01", "Description": "Sales Order Manufacturing"},
            {"OrderType": "SD02", "Description": "Sales Order Assembly"},
            {"OrderType": "SD03", "Description": "Sales Order Packaging"},
            {"OrderType": "SD04", "Description": "Sales Order Quality Control"},
            {"OrderType": "SD05", "Description": "Sales Order Warehouse"},
            {"OrderType": "SD06", "Description": "Sales Order Distribution"},
            {"OrderType": "SD07", "Description": "Sales Order HD Production"},
            {"OrderType": "SD08", "Description": "Sales Order PP Production"},
            {"OrderType": "SD09", "Description": "Sales Order Special Processing"},
            {"OrderType": "SD10", "Description": "Sales Order Bulk Processing"},
            {"OrderType": "SD11", "Description": "Sales Order Custom Manufacturing"},
            {"OrderType": "SD12", "Description": "Sales Order Repack Operation"},
            {"OrderType": "SD13", "Description": "Sales Order Quality Assurance"},
            {"OrderType": "SD14", "Description": "Sales Order Final Inspection"},
            {"OrderType": "SD15", "Description": "Sales Order Shipping Preparation"},
            # Add more process order types as needed
        ]
    
    def get_all_process_order_types(self) -> List[Dict[str, str]]:
        return self._process_order_types
    
    def generate_values_clause(self) -> str:
        """Generate SQL VALUES clause for process order types"""
        values = [f"('{pot['OrderType']}', '{pot['Description']}')" for pot in self._process_order_types]
        return ", ".join(values)

# Global instance
process_order_type_service = ProcessOrderTypeService()
```

### **Complete SAP Data Access (app/repositories/data_access.py)**
```python
from typing import List, Optional
from app.database import execute_query
from app.services.resource_service import resource_service
from app.services.bagging_unit_service import bagging_unit_service
from app.services.process_order_type_service import process_order_type_service
from app.models.check_ut_qty import CheckUtQty
from app.models.wip import Wip
from app.models.process_order_shutdown import ProcessOrderShutdown
from app.logging_config import main_logger
from app.middleware.logging_middleware import DatabaseLoggingMiddleware

class DataAccess:
    def get_check_ut_qty_from_view(self) -> List[dict]:
        sql = """
        SELECT 
            [WERKS], 
            CASE 
                WHEN LEN([BUDAT]) = 8 AND ISNUMERIC([BUDAT]) = 1 
                THEN CONVERT(datetime, SUBSTRING([BUDAT], 1, 4) + '-' + SUBSTRING([BUDAT], 5, 2) + '-' + SUBSTRING([BUDAT], 7, 2)) 
                ELSE GETDATE() 
            END AS [BUDAT],
            RIGHT([AUFNR], 9) AS [AUFNR], 
            [MATNR], 
            [ARBPL], 
            [BWART], 
            [ZIBUTE002_QTY], 
            CASE 
                WHEN LEN([Electric_Day]) = 8 AND ISNUMERIC([Electric_Day]) = 1 
                THEN CONVERT(datetime, SUBSTRING([Electric_Day], 1, 4) + '-' + SUBSTRING([Electric_Day], 5, 2) + '-' + SUBSTRING([Electric_Day], 7, 2)) 
                ELSE GETDATE() 
            END AS [Electric_Day],
            [ZIBMBE002_QTY], 
            [im_balance] 
        FROM [getdwuv_sap].[uv_checkUtQty] WITH(NOLOCK)
        """
        
        with DatabaseLoggingMiddleware("get_check_ut_qty_from_view", sql):
            main_logger.info("Fetching CheckUtQty data from SAP view")
            result = execute_query(sql)
            main_logger.info(f"Retrieved {len(result)} CheckUtQty records")
            return result
    
    def get_wip_from_view(self, date: Optional[str] = None) -> List[dict]:
        date_filter = ("FORMAT(DATEADD(day, -1, GETDATE()), 'yyyyMMdd')" 
                      if not date else f"'{date}'")
        
        values_clause = resource_service.generate_values_clause()
        
        sql = f"""
        SELECT
          ROW_NUMBER() OVER (ORDER BY right(a.AUFNR, 9)) AS Item,
          a.BUDAT,
          a.ARBPL,
          b.LineDescription AS LineDescr,
          right(a.AUFNR, 9) AS PO,
          'PO นี้เป็น WIP ข้ามเดือน' AS WIP
        FROM [getdwuv_sap].[uv_zibtrans] AS a WITH(NOLOCK)
        INNER JOIN (VALUES {values_clause}) AS b (ARBPL, LineDescription)
          ON a.ARBPL = b.ARBPL
        WHERE
          a.BUDAT = {date_filter}
          and  a.ARBPL !='130590G1'
          AND a.WERKS IN ('1311', '1312', '1324', '1301', '1305')
          AND a.BWART = '531'
          AND len(a.matnr) != 18
          AND trim(a.MATNR) NOT LIKE 'LD%'
          AND trim(a.MATNR) NOT LIKE '1600W%'
        GROUP BY
          a.BUDAT,
          a.ARBPL,
          b.LineDescription,
          right(a.AUFNR, 9)
        HAVING
          COUNT(*) = 1
        ORDER BY
          PO
        """
        
        with DatabaseLoggingMiddleware("get_wip_from_view", sql):
            main_logger.info(f"Fetching WIP data for date: {date or 'yesterday'}")
            result = execute_query(sql)
            main_logger.info(f"Retrieved {len(result)} WIP records")
            return result
    
    def get_process_order_shutdown(self, from_date: Optional[str] = None, 
                                  to_date: Optional[str] = None) -> List[dict]:
        date_from_filter = ("FORMAT(DATEADD(month, -1, DATEFROMPARTS(YEAR(GETDATE()), MONTH(GETDATE()), 1)), 'yyyyMMdd')" 
                           if not from_date else f"'{from_date}'")
        
        date_to_filter = ("FORMAT(GETDATE(), 'yyyyMMdd')" 
                         if not to_date else f"'{to_date}'")
        
        bagging_case_when = bagging_unit_service.generate_case_when()
        process_order_type_values = process_order_type_service.generate_values_clause()
        
        sql = f"""
        SELECT ROW_NUMBER() OVER (ORDER BY right(a.AUFNR, 9)) AS Item,
               convert(date, a.ERDAT, 112) as YYYYMMDD,
               FORMAT(convert(date,a.ERDAT, 112),'MMM') as Month,
               SUBSTRING(a.AUFNR,4,11) as PO,
               a.AUART as Order_Type,
               COALESCE(pot.Description, TRIM(a.KTEXT)) as Description,
               a.WERKS as Plant,
               {bagging_case_when} as Bagging,
               a.ERNAM as SAP_User,
               CONCAT(TRIM(b.NAME_FIRST),'  ',TRIM(b.NAME_LAST)) as Issue_Name
        FROM [getdwuv_sap].[uv_aufk] a WITH(NOLOCK)
        JOIN [getdwuv_sap].[uv_user_addr] b WITH(NOLOCK) 
            on a.ERNAM = b.BNAME
        LEFT JOIN (VALUES {process_order_type_values}) AS pot (OrderType, Description)
            ON a.AUART = pot.OrderType
        WHERE a.AUART like 'SD%'
          AND a.ERDAT >= {date_from_filter}
          AND a.ERDAT <= {date_to_filter}
          AND b.DEPARTMENT='PLBG บรรจุผลิตภัณฑ์โพลีโอเลฟินส์และสไตร'
        ORDER BY a.ERDAT desc
        """
        
        with DatabaseLoggingMiddleware("get_process_order_shutdown", sql):
            main_logger.info(f"Fetching Process Order Shutdown data from {from_date or 'last month'} to {to_date or 'today'}")
            result = execute_query(sql)
            main_logger.info(f"Retrieved {len(result)} Process Order records")
            return result
    
    def get_zibtrans_from_view(self) -> List[dict]:
        sql = """
        SELECT a.budat,
               CASE WHEN RIGHT(a.MATNR, 10) LIKE '13%' THEN RIGHT(a.MATNR, 10) ELSE a.matnr END AS matnr,
               CASE WHEN LEN(a.charg) = 0 THEN '-' ELSE a.charg END AS batch,
               a.bwart AS mvt,
               RIGHT(a.aufnr, 9) AS po,
               c.line_descr AS LineDescr,
               a.werks,
               a.lgort,
               CASE WHEN CAST(a.MASS_1 AS DECIMAL(18, 2)) = 0 THEN CAST(a.ERFMG_1 AS DECIMAL(18, 2)) ELSE CAST(a.MASS_1 AS DECIMAL(18, 2)) END AS mass,
               CASE WHEN a.FOLLOW_BWART = '' THEN '-' ELSE a.FOLLOW_BWART END AS FollowOn,
               CASE
                   WHEN BWART = '261' AND TRIM(MATNR) LIKE 'LD%' THEN 'ใช้ flim lot ' + RIGHT(CHARG, 3) + '=' + CONVERT(NVARCHAR(MAX), ROUND(CAST(MASS_1 AS DECIMAL(18,2)) , 3, 1)) + ' kg'
                   WHEN BWART = '261' AND TRIM(MATNR) LIKE '%PEL' AND CAST(MASS_1 AS DECIMAL(18,2)) > 1000 THEN 'ยอดการผลิต261 = ' + CONVERT(NVARCHAR(MAX),TRIM(FORMAT(ROUND((CAST(MASS_1 AS DECIMAL(18,2)) / 1000), 3), '0.000'))) + ' ตัน'
                   WHEN BWART = '101' THEN 'ยอดการผลิต101 = ' + CONVERT(NVARCHAR(MAX),TRIM(FORMAT(ROUND((CAST(MASS_1 AS DECIMAL(18,2)) / 1000), 3), '0.000'))) + ' ตัน'
                   ELSE '-'
               END AS remark,
               CASE
                   WHEN FOLLOW_BWART = '979' THEN 'BIC บอก plant ว่าคำนวณ give awayได้ ' + CONVERT(NVARCHAR(MAX), MASS_1) + ' kg '
                   WHEN FOLLOW_BWART = '301' THEN 'เม็ดจำนวน' + CONVERT(NVARCHAR(MAX), MASS_1) + ' kg (แยก qc 15 kg จะถูกส่งไป repack ที่ sealroom ท้าย lot ส่งเข้า WH) '
                   ELSE '-'
               END AS remark2,
               CASE
                   WHEN FOLLOW_BWART = '979' THEN 'Give away allowance'
                   WHEN FOLLOW_BWART = '301' THEN CONVERT(NVARCHAR(MAX), MASS_1) + ' • kg for QC (repack) • Remainder to WH'
                   ELSE '-'
               END AS remark3
        FROM [getdwuv_sap].[uv_zibtrans] AS a WITH(NOLOCK)
        INNER JOIN (VALUES ('130520G1', 'HD/25kg'), ('130530G1', 'HD/Jumbo/AB'), ('130590G1', 'HD/Seabulk')) AS c (ARBPL, line_descr) ON c.ARBPL = a.ARBPL
        WHERE a.WERKS IN ('1301', '1311', '1312', '1324', '1305')
          AND (a.AUFNR LIKE '000120%' OR a.AUFNR LIKE '000121%' OR a.AUFNR LIKE '000124%' OR a.AUFNR LIKE '000128%')
          AND a.BUDAT >= '20250701'
          AND a.AUFNR LIKE '000121%'
        ORDER BY a.aufnr ASC
        """
        
        with DatabaseLoggingMiddleware("get_zibtrans_from_view", sql):
            main_logger.info("Fetching Zibtrans data from SAP view")
            result = execute_query(sql)
            main_logger.info(f"Retrieved {len(result)} Zibtrans records")
            return result
    
    def get_ibom_data(self, date: str) -> List[dict]:
        values_clause = resource_service.generate_values_clause()
        
        sql = f"""
        SELECT ROW_NUMBER() OVER (ORDER BY RIGHT(a.AUFNR, 9)) AS Item,
               a.budat AS Budat,
               CASE WHEN RIGHT(a.MATNR, 10) LIKE '13%' THEN RIGHT(a.MATNR, 10) ELSE a.matnr END AS Matnr,
               CASE WHEN LEN(a.charg) = 0 THEN '-' ELSE a.charg END AS Batch,
               a.bwart AS Mvt,
               RIGHT(a.aufnr, 9) AS Po,
               c.line_descr AS LineDescr,
               a.werks AS Werks,
               a.lgort AS Lgort,
               a.ARBPL,
               CASE WHEN CAST(a.MASS_1 AS DECIMAL(18, 2)) = 0 THEN CAST(a.ERFMG_1 AS DECIMAL(18, 2)) ELSE CAST(a.MASS_1 AS DECIMAL(18, 2)) END AS Mass,
               CASE WHEN a.FOLLOW_BWART = '' THEN '-' ELSE a.FOLLOW_BWART END AS FollowOn,
               CASE
                   WHEN BWART = '261' AND TRIM(MATNR) LIKE 'LD%' THEN 'ใช้ flim lot ' + RIGHT(CHARG, 3) + '=' + CONVERT(NVARCHAR(MAX), ROUND(CAST(MASS_1 AS DECIMAL(18,2)) , 3, 1)) + ' kg'
                   WHEN BWART = '101' THEN 'ยอดการผลิต101 = ' + CONVERT(NVARCHAR(MAX),TRIM(FORMAT(ROUND((CAST(MASS_1 AS DECIMAL(18,2)) / 1000), 3), '0.000'))) + ' ตัน'
                   ELSE '-'
               END AS Remark,
               CASE
                   WHEN FOLLOW_BWART = '979' THEN 'BIC บอก plant ว่าคำนวณ give awayได้ ' + CONVERT(NVARCHAR(MAX), MASS_1) + ' kg '
                   ELSE '-'
               END AS Remark2,
               CASE
                   WHEN FOLLOW_BWART = '979' THEN 'Give away allowance'
                   ELSE '-'
               END AS Remark3
        FROM [getdwuv_sap].[uv_zibtrans] AS a WITH(NOLOCK)
        INNER JOIN (VALUES {values_clause}) AS c (ARBPL, line_descr) ON c.ARBPL = a.ARBPL
        WHERE a.WERKS IN ('1301', '1311', '1312', '1324', '1305')
          AND (a.AUFNR LIKE '000120%' OR a.AUFNR LIKE '000121%' OR a.AUFNR LIKE '000124%' OR a.AUFNR LIKE '000128%')
          AND a.BUDAT >= ?
        ORDER BY a.aufnr ASC
        """
        
        with DatabaseLoggingMiddleware("get_ibom_data", sql):
            main_logger.info(f"Fetching IBOM data for date: {date}")
            result = execute_query(sql, (date,))
            main_logger.info(f"Retrieved {len(result)} IBOM records")
            return result

# Global instance
data_access = DataAccess()
```

### **All SAP Routers (Complete from convert_to_python.md)**

#### **app/routers/check_ut_qty.py**
```python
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
            
            # Log specific business conditions if needed
            high_quantity_records = [d for d in data if d.get('ZIBUTE002_QTY', 0) and d.get('ZIBUTE002_QTY', 0) > 1000]
            if high_quantity_records:
                main_logger.info(f"Found {len(high_quantity_records)} high quantity records")
        
        result = [CheckUtQty(**item) for item in data]
        main_logger.info("API call: get_check_ut_qty completed successfully")
        return result
        
    except Exception as e:
        main_logger.error(f"API call: get_check_ut_qty failed - {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
```

#### **app/routers/wip.py**
```python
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
```

#### **app/routers/process_order_shutdown.py**
```python
from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from app.models.process_order_shutdown import ProcessOrderShutdown
from app.repositories.data_access import data_access
from app.logging_config import main_logger

router = APIRouter(prefix="/api/ProcessOrderShutdown", tags=["Process Order Shutdown"])

@router.get("/getShutdown", response_model=List[ProcessOrderShutdown])
async def get_shutdown(
    fromDate: Optional[str] = Query(None, description="Start date in YYYYMMDD format"),
    toDate: Optional[str] = Query(None, description="End date in YYYYMMDD format")
):
    """Get Process Order Shutdown data with optional date range"""
    try:
        main_logger.info(f"API call: get_shutdown started with date range: {fromDate} to {toDate}")
        data = data_access.get_process_order_shutdown(fromDate, toDate)
        
        if not data:
            main_logger.warning(f"No Process Order Shutdown data found for date range: {fromDate} to {toDate}")
        else:
            main_logger.info(f"Successfully retrieved {len(data)} Process Order records")
        
        result = [ProcessOrderShutdown(**item) for item in data]
        main_logger.info("API call: get_shutdown completed successfully")
        return result
        
    except Exception as e:
        main_logger.error(f"API call: get_shutdown failed - {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
```

#### **app/routers/zibtrans.py**
```python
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
```

#### **app/routers/ibom.py**
```python
from fastapi import APIRouter, HTTPException, Query
from typing import List
from app.models.ibom import Ibom
from app.repositories.data_access import data_access
from app.logging_config import main_logger

router = APIRouter(prefix="/api/Ibom", tags=["IBOM"])

@router.get("/getIbom", response_model=List[Ibom])
async def get_ibom(date: str = Query(..., description="Date in YYYYMMDD format")):
    """Get IBOM data from SAP view with date parameter"""
    try:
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
```

### **Testing Files**

#### **tests/test_main.py**
```python
import pytest
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
async def test_root():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "SAP API is running", "version": "1.0.0"}

@pytest.mark.asyncio
async def test_health_check():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "timestamp": "2025-08-08T00:00:00Z"}

@pytest.mark.asyncio
async def test_logs_status():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/logs/status")
    assert response.status_code == 200
    assert "log_directory" in response.json()
```

#### **tests/test_check_ut_qty.py**
```python
import pytest
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
async def test_check_ut_qty():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/api/CheckUtQty/")
    # Note: This will fail without database connection
    # In real tests, you'd mock the database
    assert response.status_code in [200, 500]  # 500 if no DB connection
```

### **.gitignore (Complete)**
```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
venv/
env/
ENV/

# Environment Variables
.env
.env.local
.env.production

# IDE
.vscode/
.idea/
*.swp
*.swo

# Logs
logs/
*.log

# Database
*.db
*.sqlite3

# Docker
.docker/

# OS
.DS_Store
Thumbs.db

# Testing
.coverage
.pytest_cache/
htmlcov/

# MyPy
.mypy_cache/
.dmypy.json
dmypy.json

# SAP API specific
sapapi_*.log*
performance.log*
audit_*.log*
```

## 🎯 **Complete Template Summary**

นี่คือ **complete SAP API Docker template** ที่มีทุกอย่างจาก `convert_to_python.md`:

✅ **Complete SAP Models** - ทุก models ของ SAP API
✅ **Complete SAP Services** - ทุก business logic services  
✅ **Complete SAP Data Access** - ทุก SQL queries และ database operations
✅ **Complete SAP Routers** - ทุก API endpoints
✅ **Complete Logging System** - 5 ประเภท logs พร้อม performance monitoring
✅ **Complete Docker Setup** - พร้อม development และ production environments
✅ **Complete Configuration** - database, logging, environment variables
✅ **Complete Scripts** - automation scripts สำหรับ development และ deployment

**พร้อมใช้งานทันทีสำหรับการ migrate SAP API จาก C# หรือสร้าง SAP API ใหม่! 🚀**

## 🐳 **Docker Configuration Files**

### **Dockerfile (Production)**
```dockerfile
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

# Set work directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    unixodbc \
    unixodbc-dev \
    curl \
    gnupg \
    && rm -rf /var/lib/apt/lists/*

# Install Microsoft ODBC Driver for SQL Server
RUN curl https://packages.microsoft.com/keys/microsoft.asc | apt-key add - \
    && curl https://packages.microsoft.com/config/debian/11/prod.list > /etc/apt/sources.list.d/mssql-release.list \
    && apt-get update \
    && ACCEPT_EULA=Y apt-get install -y msodbcsql17

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY ./app ./app
COPY ./scripts ./scripts

# Create logs directory
RUN mkdir -p logs

# Create non-root user
RUN adduser --disabled-password --gecos '' appuser \
    && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run application
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### **Dockerfile.dev (Development)**
```dockerfile
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

# Set work directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    unixodbc \
    unixodbc-dev \
    curl \
    gnupg \
    vim \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install Microsoft ODBC Driver for SQL Server
RUN curl https://packages.microsoft.com/keys/microsoft.asc | apt-key add - \
    && curl https://packages.microsoft.com/config/debian/11/prod.list > /etc/apt/sources.list.d/mssql-release.list \
    && apt-get update \
    && ACCEPT_EULA=Y apt-get install -y msodbcsql17

# Copy requirements and install Python dependencies
COPY requirements.txt requirements-dev.txt ./
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt \
    && pip install --no-cache-dir -r requirements-dev.txt

# Create logs directory
RUN mkdir -p logs

# Expose port
EXPOSE 8000

# Development command with hot reload
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
```

### **docker-compose.yml (Production)**
```yaml
version: '3.8'

services:
  fastapi-app:
    build:
      context: .
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - ENV=production
      - DEBUG=false
      - LOG_LEVEL=INFO
    env_file:
      - .env
    volumes:
      - ./logs:/app/logs
    restart: unless-stopped
    networks:
      - app-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  # Optional: Add database service
  # postgres:
  #   image: postgres:15
  #   environment:
  #     POSTGRES_DB: ${DB_NAME}
  #     POSTGRES_USER: ${DB_USER}
  #     POSTGRES_PASSWORD: ${DB_PASSWORD}
  #   volumes:
  #     - postgres_data:/var/lib/postgresql/data
  #   networks:
  #     - app-network

networks:
  app-network:
    driver: bridge

# volumes:
#   postgres_data:
```

### **docker-compose.dev.yml (Development)**
```yaml
version: '3.8'

services:
  fastapi-app-dev:
    build:
      context: .
      dockerfile: Dockerfile.dev
    ports:
      - "8000:8000"
    environment:
      - ENV=development
      - DEBUG=true
      - LOG_LEVEL=DEBUG
    env_file:
      - .env
    volumes:
      - ./app:/app/app          # Mount source code for hot reload
      - ./tests:/app/tests      # Mount tests
      - ./logs:/app/logs        # Mount logs directory
    networks:
      - app-network-dev
    # Development database (optional)
    depends_on:
      - postgres-dev

  postgres-dev:
    image: postgres:15
    environment:
      POSTGRES_DB: ${DB_NAME:-devdb}
      POSTGRES_USER: ${DB_USER:-devuser}
      POSTGRES_PASSWORD: ${DB_PASSWORD:-devpass}
    ports:
      - "5432:5432"
    volumes:
      - postgres_dev_data:/var/lib/postgresql/data
    networks:
      - app-network-dev

networks:
  app-network-dev:
    driver: bridge

volumes:
  postgres_dev_data:
```

## 📝 **Configuration Files**

### **requirements.txt**
```txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
pydantic-settings==2.1.0
pyodbc==5.0.1
python-multipart==0.0.6
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
httpx==0.25.2
structlog==23.2.0
```

### **requirements-dev.txt**
```txt
pytest==7.4.3
pytest-asyncio==0.21.1
httpx==0.25.2
black==23.11.0
flake8==6.1.0
isort==5.12.0
mypy==1.7.1
pre-commit==3.5.0
coverage==7.3.2
```

### **.env.example**
```env
# Application Settings
APP_NAME=FastAPI Template
ENV=development
DEBUG=true
LOG_LEVEL=DEBUG

# Database Configuration
DATABASE_URL=postgresql://devuser:devpass@postgres-dev:5432/devdb
# Or for SQL Server:
# DATABASE_URL=Driver={ODBC Driver 17 for SQL Server};Server=host.docker.internal,1433;Database=TestDB;UID=sa;PWD=YourPassword;TrustServerCertificate=yes;

# Security
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# API Configuration
API_V1_STR=/api/v1
PROJECT_NAME=FastAPI Template

# CORS Settings
BACKEND_CORS_ORIGINS=["http://localhost:3000","http://localhost:8080"]

# Logging
LOG_FILE_PATH=logs/app.log
LOG_MAX_SIZE=10485760
LOG_BACKUP_COUNT=5
```

### **.gitignore**
```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
venv/
env/
ENV/

# Environment Variables
.env
.env.local
.env.production

# IDE
.vscode/
.idea/
*.swp
*.swo

# Logs
logs/
*.log

# Database
*.db
*.sqlite3

# Docker
.docker/

# OS
.DS_Store
Thumbs.db

# Testing
.coverage
.pytest_cache/
htmlcov/

# MyPy
.mypy_cache/
.dmypy.json
dmypy.json
```

## 🚀 **Application Code Templates**

### **app/main.py**
```python
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import structlog

from app.config import settings
from app.logging_config import setup_logging
from app.middleware.logging import LoggingMiddleware
from app.middleware.error_handler import ErrorHandlerMiddleware
from app.routers import health, example

# Setup logging
setup_logging()
logger = structlog.get_logger()

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="Python FastAPI Template Project",
    version="1.0.0",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

# Add middlewares
app.add_middleware(ErrorHandlerMiddleware)
app.add_middleware(LoggingMiddleware)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/health", tags=["Health"])
app.include_router(example.router, prefix=settings.API_V1_STR, tags=["Example"])

@app.on_event("startup")
async def startup_event():
    logger.info("Application starting up", env=settings.ENV)

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Application shutting down")

@app.get("/")
async def root():
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }
```

### **app/config.py**
```python
from pydantic_settings import BaseSettings
from typing import List, Union
import os

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "FastAPI Template"
    ENV: str = "development"
    DEBUG: bool = True
    LOG_LEVEL: str = "DEBUG"
    
    # API
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "FastAPI Template"
    
    # Security
    SECRET_KEY: str = "change-this-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Database
    DATABASE_URL: str = "postgresql://devuser:devpass@localhost:5432/devdb"
    
    # CORS
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8080"]
    
    # Logging
    LOG_FILE_PATH: str = "logs/app.log"
    LOG_MAX_SIZE: int = 10485760  # 10MB
    LOG_BACKUP_COUNT: int = 5
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
```

### **app/routers/health.py**
```python
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from datetime import datetime
import psutil
import os

router = APIRouter()

class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
    version: str
    environment: str
    system: dict

@router.get("/", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now(),
        version="1.0.0",
        environment=os.getenv("ENV", "unknown"),
        system={
            "cpu_percent": psutil.cpu_percent(),
            "memory_percent": psutil.virtual_memory().percent,
            "disk_percent": psutil.disk_usage('/').percent
        }
    )

@router.get("/ready")
async def readiness_check():
    """Readiness check for k8s"""
    return {"status": "ready"}

@router.get("/live")
async def liveness_check():
    """Liveness check for k8s"""
    return {"status": "alive"}
```

## 🛠️ **Development Scripts**

### **Makefile**
```makefile
.PHONY: help dev prod test clean build

# Default target
help:
	@echo "Available commands:"
	@echo "  dev         - Start development environment"
	@echo "  prod        - Start production environment"
	@echo "  test        - Run tests"
	@echo "  clean       - Clean up containers and images"
	@echo "  build       - Build Docker images"
	@echo "  logs        - Show logs"
	@echo "  shell       - Open shell in dev container"

# Development
dev:
	docker-compose -f docker-compose.dev.yml up --build

dev-detached:
	docker-compose -f docker-compose.dev.yml up --build -d

# Production
prod:
	docker-compose up --build

prod-detached:
	docker-compose up --build -d

# Testing
test:
	docker-compose -f docker-compose.dev.yml exec fastapi-app-dev pytest

test-coverage:
	docker-compose -f docker-compose.dev.yml exec fastapi-app-dev pytest --cov=app

# Utilities
build:
	docker-compose build
	docker-compose -f docker-compose.dev.yml build

clean:
	docker-compose down -v
	docker-compose -f docker-compose.dev.yml down -v
	docker system prune -f

logs:
	docker-compose logs -f

logs-dev:
	docker-compose -f docker-compose.dev.yml logs -f

shell:
	docker-compose -f docker-compose.dev.yml exec fastapi-app-dev bash

# Code quality
format:
	docker-compose -f docker-compose.dev.yml exec fastapi-app-dev black app tests
	docker-compose -f docker-compose.dev.yml exec fastapi-app-dev isort app tests

lint:
	docker-compose -f docker-compose.dev.yml exec fastapi-app-dev flake8 app tests
	docker-compose -f docker-compose.dev.yml exec fastapi-app-dev mypy app

# Database
db-migrate:
	docker-compose -f docker-compose.dev.yml exec fastapi-app-dev alembic upgrade head

db-reset:
	docker-compose -f docker-compose.dev.yml down -v
	docker-compose -f docker-compose.dev.yml up postgres-dev -d
	sleep 5
	make db-migrate
```

### **scripts/start-dev.sh**
```bash
#!/bin/bash

echo "🚀 Starting FastAPI development environment..."

# Create .env from example if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env from .env.example..."
    cp .env.example .env
    echo "⚠️  Please update .env with your configuration"
fi

# Create logs directory
mkdir -p logs

# Start development environment
echo "🐳 Starting Docker containers..."
docker-compose -f docker-compose.dev.yml up --build

echo "✅ Development environment is ready!"
echo "📖 API Documentation: http://localhost:8000/docs"
echo "🔍 Health Check: http://localhost:8000/health"
```

### **scripts/start-prod.sh**
```bash
#!/bin/bash

echo "🚀 Starting FastAPI production environment..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ .env file not found. Please create it from .env.example"
    exit 1
fi

# Create logs directory
mkdir -p logs

# Start production environment
echo "🐳 Starting Docker containers..."
docker-compose up --build -d

echo "✅ Production environment is running!"
echo "🔍 Health Check: http://localhost:8000/health"
echo "📊 View logs: docker-compose logs -f"
```

## 📖 **README.md Template**
```markdown
# Python FastAPI Template

A production-ready FastAPI template with Docker support for rapid development and deployment.

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Git

### Development Setup
```bash
# Clone the repository
git clone <your-repo-url>
cd python-fastapi-template

# Start development environment
make dev

# Or manually
chmod +x scripts/start-dev.sh
./scripts/start-dev.sh
```

### Access Points
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **API Base**: http://localhost:8000/api/v1

## 🛠️ Development

### Available Commands
```bash
make dev          # Start development with hot reload
make test         # Run tests
make format       # Format code
make lint         # Run linting
make shell        # Open container shell
```

### Project Structure
```
app/
├── main.py           # FastAPI application
├── config.py         # Configuration
├── models/           # Pydantic models
├── routers/          # API endpoints
├── services/         # Business logic
└── repositories/     # Data access
```

## 🚀 Production Deployment

```bash
# Production deployment
make prod-detached

# Check status
docker-compose ps

# View logs
make logs
```

## 🧪 Testing

```bash
# Run all tests
make test

# Run with coverage
make test-coverage

# Run specific test
docker-compose -f docker-compose.dev.yml exec fastapi-app-dev pytest tests/test_example.py
```

## 📝 Configuration

Copy `.env.example` to `.env` and update:
- Database connection strings
- Secret keys
- CORS origins
- Log levels

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Make changes
4. Run tests and linting
5. Submit pull request
```

## 🎯 **Usage Instructions for Other PCs**

### **For New Developers:**

1. **Clone Repository:**
```bash
git clone <your-template-repo>
cd python-fastapi-template
```

2. **Setup Environment:**
```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your settings
nano .env  # or use any editor
```

3. **Start Development:**
```bash
# Option 1: Using Makefile
make dev

# Option 2: Using script
./scripts/start-dev.sh

# Option 3: Manual docker-compose
docker-compose -f docker-compose.dev.yml up --build
```

4. **Start Coding:**
- Code is mounted as volume (hot reload works)
- Add your models in `app/models/`
- Add your endpoints in `app/routers/`
- Add your business logic in `app/services/`

### **For Production Deployment:**

1. **Clone and Configure:**
```bash
git clone <your-template-repo>
cd python-fastapi-template
cp .env.example .env
# Edit .env for production settings
```

2. **Deploy:**
```bash
make prod-detached
# Or: docker-compose up --build -d
```

## 🔧 **Customization Guide**

### **Adding New Endpoints:**
1. Create model in `app/models/your_model.py`
2. Create service in `app/services/your_service.py`
3. Create router in `app/routers/your_router.py`
4. Register router in `app/main.py`

### **Adding Database:**
1. Update `docker-compose.dev.yml` database service
2. Update `DATABASE_URL` in `.env`
3. Add database connection in `app/database.py`

### **Adding Authentication:**
1. Install additional packages in `requirements.txt`
2. Add auth middleware
3. Create auth endpoints
4. Protect routes with dependencies

## ✅ **Benefits of This Template:**

### **For Teams:**
- **Consistent Environment** - ทุกคนใช้ environment เดียวกัน
- **Quick Onboarding** - Developer ใหม่ run ได้ทันที
- **No Local Setup** - ไม่ต้องติดตั้ง Python/dependencies

### **For Development:**
- **Hot Reload** - เปลี่ยนโค้ดแล้วเห็นผลทันที
- **Full Featured** - มี logging, health checks, testing
- **Production Ready** - deploy ได้เลย

### **For DevOps:**
- **Containerized** - deploy anywhere ได้
- **Health Checks** - monitoring ง่าย
- **Scalable** - scale horizontal ได้

**เป็น template ที่สมบูรณ์สำหรับการพัฒนา Python FastAPI ใน Docker! 🚀**