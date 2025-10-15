@echo off
REM GMX Trading MCP Server - Quick Setup Script for Windows
REM This script automates the installation and setup process

echo ============================================================
echo   GMX Trading MCP Server - Quick Setup
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.10 or higher from python.org
    pause
    exit /b 1
)

echo [1/5] Checking Python version...
python --version
echo.

echo [2/5] Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements-mcp.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)
echo.

echo [3/5] Running setup script...
python setup_mcp.py
echo.

echo [4/5] Running tests...
python test_mcp.py
if errorlevel 1 (
    echo.
    echo [WARNING] Some tests failed. Please check the output above.
    echo You may need to configure config.yaml before proceeding.
)
echo.

echo [5/5] Setup complete!
echo.
echo ============================================================
echo   Next Steps:
echo ============================================================
echo.
echo 1. Edit config.yaml with your wallet details
echo 2. Configure Claude Desktop (see mcp_config.json)
echo 3. Start trading with your AI assistant!
echo.
echo For detailed instructions, see QUICKSTART.md
echo.
pause
