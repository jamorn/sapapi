# Python FastAPI Development - Software Installation Guide

## 📋 **Required Software for Python FastAPI Development**

### 🐍 **1. Python Environment**

#### **Python 3.11+ (Recommended)**
```bash
# Download และติดตั้งจาก official website
https://www.python.org/downloads/

# เลือก Python 3.11.x หรือ 3.12.x (latest stable)
# ✅ เช็ค "Add Python to PATH" ตอนติดตั้ง
# ✅ เช็ค "Install pip" ตอนติดตั้ง

# ตรวจสอบการติดตั้ง
python --version
pip --version
```

#### **Python Version Manager (Optional แต่แนะนำ)**
```bash
# Windows: pyenv-win
https://github.com/pyenv-win/pyenv-win

# หรือใช้ conda
https://docs.conda.io/en/latest/miniconda.html
```

### 🗄️ **2. Database Drivers**

#### **Microsoft ODBC Driver 17 for SQL Server**
```bash
# Windows
https://docs.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server

# Download: ODBC Driver 17 for SQL Server
# ติดตั้งแบบ default settings

# ตรวจสอบการติดตั้ง
python -c "import pyodbc; print(pyodbc.drivers())"
# ควรเห็น: ['ODBC Driver 17 for SQL Server', ...]
```

### 💻 **3. Development Tools**

#### **Visual Studio Code**
```bash
# Download จาก
https://code.visualstudio.com/

# Extensions ที่จำเป็น:
# ✅ Python (Microsoft)
# ✅ Python Debugger (Microsoft) 
# ✅ Pylance (Microsoft) - Python language server
# ✅ autoDocstring - Generate docstrings
# ✅ Python Test Explorer
```

#### **VS Code Extensions สำหรับ Python FastAPI**
```bash
# Extensions เพิ่มเติมที่แนะนำ:
# ✅ FastAPI (42Crunch) - FastAPI support
# ✅ REST Client - ทดสอบ API
# ✅ Thunder Client - Alternative ของ Postman
# ✅ Docker - Container support
# ✅ YAML - สำหรับ docker-compose
# ✅ GitLens - Git integration
# ✅ Error Lens - แสดง errors inline
# ✅ Bracket Pair Colorizer - สี brackets
```

### 📦 **4. Package Management**

#### **Virtual Environment Tools**
```bash
# Built-in venv (มาพร้อม Python)
python -m venv --help

# หรือติดตั้ง virtualenv
pip install virtualenv

# หรือใช้ conda environments
conda create -n myproject python=3.11
```

#### **Package Installers**
```bash
# pip (มาพร้อม Python)
pip --version

# อัพเกรด pip เป็นเวอร์ชันล่าสุด
python -m pip install --upgrade pip
```

### 🐳 **5. Containerization (Optional แต่แนะนำ)**

#### **Docker Desktop**
```bash
# Download จาก
https://www.docker.com/products/docker-desktop/

# Windows: ต้องมี WSL2 enabled
# ติดตั้ง Docker Desktop with WSL2 backend

# ตรวจสอบการติดตั้ง
docker --version
docker-compose --version
```

### 🌐 **6. API Testing Tools**

#### **Postman (Optional)**
```bash
# Download จาก
https://www.postman.com/downloads/

# หรือใช้ VS Code REST Client extension แทน
```

#### **curl (มาพร้อม Windows 10+)**
```bash
# ตรวจสอบ
curl --version

# ถ้าไม่มี ให้ติดตั้งจาก
https://curl.se/windows/
```

### 📊 **7. Database Management Tools**

#### **SQL Server Management Studio (SSMS)**
```bash
# Download จาก
https://docs.microsoft.com/en-us/sql/ssms/download-sql-server-management-studio-ssms

# สำหรับจัดการ SQL Server database
```

#### **Azure Data Studio (Alternative)**
```bash
# Download จาก
https://docs.microsoft.com/en-us/sql/azure-data-studio/download-azure-data-studio

# Cross-platform SQL editor
```

### 🔧 **8. Development Utilities**

#### **Git**
```bash
# Download จาก
https://git-scm.com/downloads

# ตรวจสอบการติดตั้ง
git --version
```

#### **Node.js (สำหรับ tools บางอย่าง)**
```bash
# Download จาก
https://nodejs.org/

# เลือก LTS version
# ตรวจสอบการติดตั้ง
node --version
npm --version
```

## 🚀 **Quick Setup Script**

### **Windows PowerShell Script**
```powershell
# ตรวจสอบ Python
Write-Host "Checking Python installation..." -ForegroundColor Green
python --version
pip --version

# สร้าง virtual environment
Write-Host "Creating virtual environment..." -ForegroundColor Green
python -m venv venv

# เปิดใช้งาน virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Green
.\venv\Scripts\Activate.ps1

# อัพเกรด pip
Write-Host "Upgrading pip..." -ForegroundColor Green
python -m pip install --upgrade pip

# ติดตั้ง packages หลัก
Write-Host "Installing core packages..." -ForegroundColor Green
pip install fastapi uvicorn[standard] pydantic pydantic-settings pyodbc

# ติดตั้ง development tools
Write-Host "Installing development tools..." -ForegroundColor Green
pip install black flake8 isort mypy pytest httpx pytest-asyncio

Write-Host "Setup completed!" -ForegroundColor Green
Write-Host "Run 'pip list' to see installed packages" -ForegroundColor Yellow
```

### **Batch File Alternative (setup.bat)**
```batch
@echo off
echo Checking Python installation...
python --version
pip --version

echo Creating virtual environment...
python -m venv venv

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Upgrading pip...
python -m pip install --upgrade pip

echo Installing core packages...
pip install fastapi uvicorn[standard] pydantic pydantic-settings pyodbc

echo Installing development tools...
pip install black flake8 isort mypy pytest httpx pytest-asyncio

echo Setup completed!
echo Run 'pip list' to see installed packages
pause
```

## 📝 **Installation Checklist**

### **✅ Core Requirements**
- [ ] Python 3.11+ installed และอยู่ใน PATH
- [ ] pip working และ updated เป็นเวอร์ชันล่าสุด
- [ ] ODBC Driver 17 for SQL Server installed
- [ ] Virtual environment สร้างได้
- [ ] pyodbc import ได้ (ไม่มี error)

### **✅ Development Environment**
- [ ] VS Code installed
- [ ] Python extension installed
- [ ] Pylance extension installed
- [ ] REST Client หรือ Thunder Client installed
- [ ] Git installed และ configured

### **✅ Optional but Recommended**
- [ ] Docker Desktop installed และ working
- [ ] SSMS หรือ Azure Data Studio installed
- [ ] Postman installed (หรือใช้ VS Code extensions)

## 🔍 **Verification Tests**

### **Test Python Environment**
```python
# test_environment.py
import sys
import pyodbc
import fastapi
import uvicorn
import pydantic

print(f"Python version: {sys.version}")
print(f"FastAPI version: {fastapi.__version__}")
print(f"Uvicorn version: {uvicorn.__version__}")
print(f"Pydantic version: {pydantic.__version__}")
print(f"Available ODBC drivers: {pyodbc.drivers()}")
print("✅ All imports successful!")
```

### **Test Database Connection**
```python
# test_database.py
import pyodbc

# ทดสอบการเชื่อมต่อ database (ใส่ connection string จริง)
try:
    conn_str = "Driver={ODBC Driver 17 for SQL Server};Server=YOUR_SERVER;Database=YOUR_DB;UID=YOUR_USER;PWD=YOUR_PASSWORD;TrustServerCertificate=yes;"
    conn = pyodbc.connect(conn_str, timeout=10)
    print("✅ Database connection successful!")
    conn.close()
except Exception as e:
    print(f"❌ Database connection failed: {e}")
```

### **Test FastAPI**
```python
# test_fastapi.py
from fastapi import FastAPI
import uvicorn

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "FastAPI is working!"}

if __name__ == "__main__":
    print("Starting FastAPI test server...")
    print("Open http://localhost:8000 in browser")
    print("Press Ctrl+C to stop")
    uvicorn.run(app, host="127.0.0.1", port=8000)
```

## 🚨 **Common Issues & Solutions**

### **Python Installation Issues**
```bash
# Issue: Python not found in PATH
# Solution: 
# 1. Reinstall Python with "Add to PATH" checked
# 2. หรือเพิ่ม PATH manually: 
#    C:\Users\[USERNAME]\AppData\Local\Programs\Python\Python311\
#    C:\Users\[USERNAME]\AppData\Local\Programs\Python\Python311\Scripts\
```

### **ODBC Driver Issues**
```bash
# Issue: pyodbc import error
# Solution:
# 1. ติดตั้ง Microsoft Visual C++ Redistributable
# 2. ติดตั้ง ODBC Driver 17 for SQL Server
# 3. รีสตาร์ท command prompt/IDE
```

### **Virtual Environment Issues**
```bash
# Issue: Cannot activate virtual environment
# Windows PowerShell Solution:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Alternative: ใช้ Command Prompt แทน PowerShell
cmd
venv\Scripts\activate.bat
```

### **pip Install Issues**
```bash
# Issue: pip install fails
# Solutions:
# 1. อัพเกรด pip
python -m pip install --upgrade pip

# 2. ใช้ --user flag
pip install --user package_name

# 3. ใช้ conda แทน pip
conda install package_name
```

## 🎯 **Next Steps**

หลังจากติดตั้ง software ครบแล้ว:

1. **สร้าง virtual environment** สำหรับโปรเจค
2. **ติดตั้ง packages** ตาม requirements.txt
3. **Setup VS Code workspace** พร้อม settings
4. **ทดสอบ database connection**
5. **สร้าง FastAPI hello world**
6. **Setup logging และ middleware**

**Ready to start coding Python FastAPI! 🚀**