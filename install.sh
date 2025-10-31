#!/bin/bash
# Installation script for RAM Monitor

set -e  # Exit on error

PROJECT_DIR="/home/distiller/projects/ram-stopper"

echo "========================================"
echo "RAM Monitor Installation"
echo "========================================"
echo

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "❌ Error: uv is not installed"
    echo "Please install uv: curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

echo "✓ uv found"

# Check if venv exists
if [ ! -d "$PROJECT_DIR/.venv" ]; then
    echo "Creating virtual environment..."
    cd "$PROJECT_DIR"
    uv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Install psutil
echo "Installing psutil..."
cd "$PROJECT_DIR"
uv pip install psutil
echo "✓ psutil installed"

# Make scripts executable
echo "Making scripts executable..."
chmod +x "$PROJECT_DIR/ram_monitor.py"
chmod +x "$PROJECT_DIR/ram_hog_test.py"
echo "✓ Scripts are executable"

echo
echo "========================================"
echo "Installation complete!"
echo "========================================"
echo
echo "Quick Start:"
echo "  1. Test the monitor manually:"
echo "     sudo $PROJECT_DIR/ram_monitor.py"
echo
echo "  2. In another terminal, run the test:"
echo "     $PROJECT_DIR/ram_hog_test.py"
echo
echo "  3. Install as systemd service:"
echo "     sudo cp $PROJECT_DIR/ram-monitor.service /etc/systemd/system/"
echo "     sudo systemctl daemon-reload"
echo "     sudo systemctl enable ram-monitor.service"
echo "     sudo systemctl start ram-monitor.service"
echo
echo "See README.md for more details."
