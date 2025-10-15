#!/bin/bash
# GMX Trading MCP Server - Quick Setup Script for Unix/Linux/macOS
# This script automates the installation and setup process

echo "============================================================"
echo "  GMX Trading MCP Server - Quick Setup"
echo "============================================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python is not installed"
    echo "Please install Python 3.10 or higher"
    exit 1
fi

echo "[1/5] Checking Python version..."
python3 --version
echo ""

echo "[2/5] Installing dependencies..."
python3 -m pip install --upgrade pip
pip3 install -r requirements-mcp.txt
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to install dependencies"
    exit 1
fi
echo ""

echo "[3/5] Running setup script..."
python3 setup_mcp.py
echo ""

echo "[4/5] Running tests..."
python3 test_mcp.py
if [ $? -ne 0 ]; then
    echo ""
    echo "[WARNING] Some tests failed. Please check the output above."
    echo "You may need to configure config.yaml before proceeding."
fi
echo ""

echo "[5/5] Setup complete!"
echo ""
echo "============================================================"
echo "  Next Steps:"
echo "============================================================"
echo ""
echo "1. Edit config.yaml with your wallet details"
echo "2. Configure Claude Desktop (see mcp_config.json)"
echo "3. Start trading with your AI assistant!"
echo ""
echo "For detailed instructions, see QUICKSTART.md"
echo ""
