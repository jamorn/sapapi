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
echo "🐳 Starting SAP API server..."
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

echo "✅ SAP API development environment is ready!"
echo "📖 API Documentation: http://127.0.0.1:8000/docs"
echo "🔍 Health Check: http://127.0.0.1:8000/health"
echo "📊 Log Status: http://127.0.0.1:8000/logs/status"
echo ""
echo "🎯 SAP API Endpoints:"
echo "  - CheckUtQty: http://127.0.0.1:8000/api/CheckUtQty/"
echo "  - WIP: http://127.0.0.1:8000/api/Wip/getWip"
echo "  - ProcessOrderShutdown: http://127.0.0.1:8000/api/ProcessOrderShutdown/getShutdown"
echo "  - Zibtrans: http://127.0.0.1:8000/api/Zibtrans/"
echo "  - IBOM: http://127.0.0.1:8000/api/Ibom/getIbom?date=20250808"
