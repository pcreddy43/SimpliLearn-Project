@echo off
REM Setup script for Banking AI Support System (Windows)

echo ==========================================
echo Banking AI Support System - Setup
echo ==========================================

REM Check Python version
echo Checking Python version...
python --version

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo Installing dependencies...
pip install -r requirements.txt

REM Create necessary directories
echo Creating directories...
if not exist data mkdir data
if not exist logs mkdir logs
if not exist evaluation_reports mkdir evaluation_reports

REM Copy environment template
echo Setting up environment variables...
if not exist .env (
    copy .env.example .env
    echo ⚠️  Please edit .env and add your OPENAI_API_KEY
) else (
    echo ✅ .env file already exists
)

REM Initialize database
echo Initializing database...
python database\db_setup.py

echo.
echo ==========================================
echo ✅ Setup Complete!
echo ==========================================
echo.
echo Next steps:
echo 1. Edit .env and add your OpenAI API key
echo 2. Run 'streamlit run app.py' to start the application
echo 3. Or run 'python orchestrator.py' for a demo
echo.
pause
