# SAP API Python FastAPI

A complete SAP API system converted from C# .NET to Python FastAPI with comprehensive logging and Docker support.

## 🎯 SAP API Features

This project includes all SAP API endpoints:
- **CheckUtQty**: Check Utility Quantity data
- **WIP**: Work In Progress data  
- **ProcessOrderShutdown**: Process Order shutdown information
- **Zibtrans**: Zibtrans transaction data
- **IBOM**: Integrated Bill of Materials

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- SQL Server ODBC Driver 17
- Docker (optional)

### Local Development Setup
```bash
# Copy environment template
cp .env.example .env
# Edit .env with your SAP database credentials

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Run the application
python -m uvicorn app.main:app --reload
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

## 🐳 Docker Development

### Development with Docker
```bash
# Start development environment with hot reload
docker-compose -f docker-compose.dev.yml up --build

# Or use production environment
docker-compose up --build
```

## 🛠️ Development

### Install Development Dependencies
```bash
pip install -r requirements-dev.txt
```

### Code Quality
```bash
# Format code
black app tests

# Sort imports
isort app tests

# Lint code
flake8 app tests

# Type checking
mypy app
```

### Testing
```bash
# Run tests
pytest

# Run with coverage
pytest --cov=app
```

## 📊 Logging

SAP API includes comprehensive logging:
- **Request/Response logging**
- **Database operation logging**  
- **Performance monitoring**
- **Error tracking**
- **Audit trails**

Logs are stored in the `logs/` directory with different log files:
- `sapapi_all.log` - All application logs
- `sapapi_errors.log` - Error logs only
- `sapapi_daily.log` - Daily rotating logs
- `performance.log` - API performance metrics
- `audit_2025.log` - Audit trail

## 🔧 Configuration

### Database Configuration
Update `.env` file with your SAP database connection:
```env
DATABASE_URL=Driver={ODBC Driver 17 for SQL Server};Server=YOUR_SERVER;Database=Dwportal;UID=YOUR_USER;PWD=YOUR_PASSWORD;TrustServerCertificate=yes;
```

### Logging Configuration
```env
LOG_LEVEL=DEBUG
LOG_DIR=logs
LOG_MAX_FILE_SIZE=10485760
LOG_BACKUP_COUNT=5
LOG_ENABLE_CONSOLE=true
```

## 📈 Performance Monitoring

The application includes built-in performance monitoring:
- Response time tracking
- Slow query detection
- Request volume monitoring
- Error rate tracking

## 🔐 Security

- Database connections use proper connection strings
- Request logging includes audit trails
- Error handling prevents information leakage
- CORS configuration is customizable

## 🚀 Production Deployment

```bash
# Build and run production container
docker-compose up --build -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

## 🧪 Testing SAP Endpoints

### Using Swagger UI
1. Open http://localhost:8000/docs
2. Try out the endpoints interactively

### Using curl
```bash
# Health check
curl http://localhost:8000/health

# CheckUtQty API
curl http://localhost:8000/api/CheckUtQty/

# WIP API with date
curl "http://localhost:8000/api/Wip/getWip?date=20250808"

# ProcessOrderShutdown with date range
curl "http://localhost:8000/api/ProcessOrderShutdown/getShutdown?fromDate=20250701&toDate=20250808"
```

## 📝 API Documentation

Complete API documentation is automatically generated and available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## 🆚 Differences from C# Version

- **Framework**: FastAPI instead of ASP.NET Core
- **Language**: Python instead of C#
- **Database**: pyodbc instead of Microsoft.Data.SqlClient
- **Logging**: Comprehensive structured logging system
- **Documentation**: Auto-generated Swagger UI
- **Deployment**: Docker containerization
- **Performance**: Similar performance with better development experience

## ✅ Benefits

- **Faster Development**: Python's simpler syntax
- **Better Documentation**: Interactive Swagger UI
- **Comprehensive Logging**: 5 types of logs with rotation
- **Container Ready**: Docker support for all environments
- **Performance Monitoring**: Built-in request tracking
- **Easy Maintenance**: Clear code structure and separation of concerns

## 🔍 Troubleshooting

### ODBC Driver Issues
```bash
# Check available drivers
python -c "import pyodbc; print(pyodbc.drivers())"

# Should see: ['ODBC Driver 17 for SQL Server', ...]
```

### Database Connection Issues
```bash
# Test connection manually
python -c "
from app.database import execute_query
try:
    result = execute_query('SELECT 1 as test')
    print('Database connection successful')
except Exception as e:
    print(f'Database connection failed: {e}')
"
```

### Log File Issues
Check `logs/` directory permissions and disk space.

## 📞 Support

For issues related to:
- **SAP Database**: Contact SAP administrators
- **Application**: Check logs in `logs/` directory
- **API Usage**: Refer to Swagger documentation at `/docs`
